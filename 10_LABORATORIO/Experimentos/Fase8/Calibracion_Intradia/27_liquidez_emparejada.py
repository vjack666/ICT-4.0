import sys,json,datetime as d,collections as C,hashlib
from pathlib import Path
r,s=map(Path,sys.argv[1:]);sys.path.insert(0,str(s/'10_LABORATORIO/Experimentos/Fase8'))
import replay
lab=r/'10_LABORATORIO/Backtesting/Local';p=lab/'Piloto_EURUSD/Recibos_20261221';replay.LOCAL=lab.resolve();replay.SOURCE=(r/'03_DATOS_MERCADO/Snapshots/Local').resolve()
paths={'GBPUSD':'GBPUSD-a201dd998537.sqlite3','EURUSD':'EURUSD-d445bf975bbf.sqlite3','USDJPY':'USDJPY-c775da80efe6.sqlite3'}
frames=('D1_PREV','H4','H1','M15');utc=d.timezone.utc; epoch=lambda y:int(d.datetime(y,1,1,tzinfo=utc).timestamp());lo,hi=epoch(2024),epoch(2026)
def classify(high,low,op,c,side,level,known,opened):
 up=side=='UP'; hit=high>level if up else low<level
 if not hit:return 'OBS'
 if known>=opened:return 'TARDE'
 if (op>level if up else op<level):return 'SALTO'
 if c==level:return 'IGUAL'
 return 'BARRIDA' if (c<level if up else c>level) else 'TOMADA'
def arm(flags,covered):
 return 'INDETERM' if not covered else ('CON' if 'BARRIDA' in flags else ('SIN' if 'OBS' in flags or 'TOMADA' in flags else 'INDETERM'))
assert classify(12,8,9,10,'UP',10,0,1)=='IGUAL'
assert classify(12,8,9,9,'UP',10,1,1)=='TARDE'
assert classify(12,8,9,9,'UP',10,0,1)=='BARRIDA'
assert classify(12,8,11,9,'UP',10,0,1)=='SALTO'
assert classify(-8,-12,-9,-9,'DOWN',-10,0,1)=='BARRIDA'
assert arm(['OBS'],False)=='INDETERM' and arm([],True)=='INDETERM'
assert [t for t in (15,30) if t<30]==[15]
def load(f):return json.loads(f.read_text(encoding='utf8'))
def pairs(rows,mode):
 g={}
 for x in rows:
  if x['arm'] not in ('CON','SIN') or x['quality'][0]=='INDETERMINADA':continue
  k=x['wait'] if mode=='exacta' else (x['wait']-1)//4
  g.setdefault((x['side'],k),{'CON':[],'SIN':[]})[x['arm']].append(x)
 out=[]
 for groups in g.values():
  aa,bb=map(lambda a:sorted(a,key=lambda x:(x['t'],x['id'])),(groups['CON'],groups['SIN']))
  # Fixed closest lag, chronological tie-break; exact matching unaffected.
  while aa and bb:
   _,_,_,i,j=min((abs(a['wait']-b['wait']),a['t'],b['t'],i,j) for i,a in enumerate(aa) for j,b in enumerate(bb))
   out.append((aa.pop(i),bb.pop(j)))
 return out
results={}
for sym,file in paths.items():
 base=load(p/f'24_calibracion_m15_{sym}.json'); old=load(p/f'25_liquidez_por_marco_{sym}.json')
 assert old['source']==base['source']
 active={}; barmap={};last=[None]
 with replay.open_replay(lab/'Memoria'/file) as (w,cap):
  assert w.source==base['source'] and cap['entry_authorized'] is False
  def seen(batch):
   t=batch[0]['available_at'];m=next((e for e in batch if e['frame']=='M15' and e['kind']=='CANDLE'),None)
   if m:
    b=w.bars['M15'][t];op=b['open_broker_epoch'];ok=last[0]==op and t-op==900
    info={}
    for key,(level,known,obj) in list(active.items()):
     labl=classify(b['high'],b['low'],b['open'],b['close'],key[1],level,known,op)
     if not ok and labl!='OBS':labl='HUECO'
     if labl!='OBS':active.pop(key)
     if known<op or labl=='TARDE':info[key]=(labl,obj,known)
    last[0]=t
    if t>=lo:barmap[t]=(ok,info)
   for e in batch:
    f,k,z=e['frame'],e['kind'],e['payload']
    if f=='D1' and k=='CANDLE':
     b=w.bars['D1'][t]
     for side in ('UP','DOWN'):
      active[('D1_PREV',side)]=(b['high'] if side=='UP' else b['low'],t,f'D1:{t}:{side}')
    if f not in ('H4','H1','M15') or z.get('type')!='LIQUIDEZ':continue
    if k=='OBJECT_CREATED':active[(f,z['direction'])]=(z['level'],t,e['object_id'])
    elif k=='OBJECT_STATE':
     for key,it in list(active.items()):
      if key[0]==f and it[2]==e['object_id']:active.pop(key)
  for t in w.ticks:
   if t>=hi:break
   w.step(observe_batch=seen)
 results[sym]={}
 for variant,signals in base['signals'].items():
  results[sym][variant]={}
  for frame in frames:
   rows=[]; diag=C.Counter()
   for x in signals:
    t=x['t']; h=x['TOCADO_H1']; assert t>h and (t-h)%900==0
    key=(frame,'DOWN' if x['side']=='UP' else 'UP')
    prior=list(range(h+900,t,900)); coverage=bool(prior) and all(barmap.get(y,(False,))[0] for y in prior)
    obs=[(y,*barmap[y][1][key]) for y in prior if y in barmap and key in barmap[y][1]]
    flags=[a[1] for a in obs]; u=barmap.get(t,(False,{}))[1].get(key)
    if u and u[0]=='BARRIDA':diag['EMPATE_SENAL']+=1
    if 'IGUAL' in flags:diag['IGUAL']+=1
    if 'TARDE' in flags:diag['TARDE']+=1
    if not coverage:diag['SIN_VELA_PREVIA_O_HUECO']+=1
    label=arm(flags,coverage)
    rows.append(dict(x,arm=label,wait=(t-h)//900,witness=[a for a in obs if a[1]=='BARRIDA']))
   q={'N':len(rows),'labels':dict(C.Counter(x['arm'] for x in rows)),'diagnostics':dict(diag),'without_outcome':sum(x['quality'][0]=='INDETERMINADA' for x in rows)}
   for mode in ('exacta','bloques_60m'):
    mm=pairs(rows,mode)
    q[mode]={'n':len(mm),'av_con':sum(a['quality'][0]=='AVANCE' for a,b in mm),'av_sin':sum(b['quality'][0]=='AVANCE' for a,b in mm),'return_con':sum(a['quality'][1] is True for a,b in mm),'return_sin':sum(b['quality'][1] is True for a,b in mm),'unmatched':sum(x['arm'] in ('CON','SIN') and x['quality'][0]!='INDETERMINADA' for x in rows)-2*len(mm),'pairs':[[a['id'],b['id'],a['wait'],b['wait']] for a,b in mm]}
   q['private_labels']=[{k:x[k] for k in ('id','t','wait','side','arm','quality','witness')} for x in rows]
   results[sym][variant][frame]=q
 print(sym, json.dumps({v:{f:{k:x for k,x in q.items() if k!='private_labels'} for f,q in y.items()} for v,y in results[sym].items()}),flush=True)
 out=p/f'27_liquidez_emparejada_{sym}.json'
 with out.open('x',encoding='utf8') as fp:json.dump({'source':base['source'],'policy':'After closed H1 touch, before signal strictly, same pair/variant/source/side; exact M15 lag and prespecified one-hour lag bins; gaps or no opportunity INDETERM. Signal counts and two-hour OHLC continuation only. Broker clock; no verified New York generalization. Baseline IDs and daily first-attempt rule unchanged. No reserves or order submission.','results':results[sym]},fp,indent=2)
