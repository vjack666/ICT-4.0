import bisect,collections as C,datetime as d,json,sys
from pathlib import Path
r,s=map(Path,sys.argv[1:]);sys.path.insert(0,str(s/'10_LABORATORIO/Experimentos/Fase8'))
import replay
lab=r/'10_LABORATORIO/Backtesting/Local';p=lab/'Piloto_EURUSD/Recibos_20261221'
replay.LOCAL=lab.resolve();replay.SOURCE=(r/'03_DATOS_MERCADO/Snapshots/Local').resolve()
paths={'GBPUSD':'GBPUSD-a201dd998537.sqlite3','EURUSD':'EURUSD-d445bf975bbf.sqlite3','USDJPY':'USDJPY-c775da80efe6.sqlite3'}
utc=d.timezone.utc; epoch=lambda y:int(d.datetime(y,1,1,tzinfo=utc).timestamp()); lo,hi=epoch(2024),epoch(2026)
frames=('D1_PREV','H4','H1','M15')
for sym,file in paths.items():
 active={};sweeps={k:[] for k in frames};counts=C.Counter();last=None;pending=[];tape=[]
 with replay.open_replay(lab/'Memoria'/file) as (w,cap):
  assert w.source['symbol']==sym and cap['entry_authorized'] is False
  def seen(batch):
   global last
   t=batch[0]['available_at']; m=next((e for e in batch if e['frame']=='M15' and e['kind']=='CANDLE'),None)
   if m:
    b=w.bars['M15'][t]; op=b['open_broker_epoch']
    if last==op and t-op==900:
     for key,(price,known,obj) in list(active.items()):
      if known>=op:continue
      f,side=key;up=side=='UP'
      if (b['high']>price if up else b['low']<price):
       if (b['open']>price if up else b['open']<price): kind='SALTO_NO_BARRIDO'
       elif (b['close']<price if up else b['close']>price): kind='BARRIDA'
       else:kind='TOMADA_O_IGUAL'
       active.pop(key)
       if lo<=t<hi:
        counts[f+':'+kind]+=1
        if kind=='BARRIDA':
         sweeps[f].append((t,side,obj,known));tape.append({'f':f,'t':t,'side':side,'id':obj,'known':known})
    else:
     for key,(price,known,obj) in list(active.items()):
      if known<op and (b['high']>price if key[1]=='UP' else b['low']<price):
       active.pop(key)
       if lo<=t<hi:counts[key[0]+':HUECO_NO_BARRIDO']+=1
    last=t
   for e in batch:
    f=e['frame'];k=e['kind'];z=e['payload']
    if f=='D1' and k=='CANDLE':
     b=w.bars['D1'][t]
     for side in ('UP','DOWN'):
      active[('D1_PREV',side)]=(b['high'] if side=='UP' else b['low'],t,f'D1:{t}:{side}')
    if f not in ('H4','H1','M15') or z.get('type')!='LIQUIDEZ':continue
    if k=='OBJECT_CREATED':
     active[(f,z['direction'])]=(z['level'],t,e['object_id'])
     if lo<=t<hi:counts[f+':NATIVO_CREADO']+=1
    elif k=='OBJECT_STATE':
     if lo<=t<hi:counts[f+':NATIVO_'+z['state']]+=1
     for key,item in list(active.items()):
      if key[0]==f and item[2]==e['object_id']:active.pop(key)
  for t in w.ticks:
   if t>=hi:break
   w.step(observe_batch=seen)
 src=w.source
 base=json.loads((p/f'24_calibracion_m15_{sym}.json').read_text(encoding='utf8')); assert base['source']==src
 count_setup={}
 for variant,rows in base['signals'].items():
  count_setup[variant]={}
  for f in frames:
   ts=[e[0] for e in sweeps[f]];groups={'con_barrido_opuesto':[],'sin_barrido_opuesto':[]}
   for x in rows:
    a=bisect.bisect_right(ts,x['TOCADO_H1']);b=bisect.bisect_right(ts,x['t'])
    match=any((e[1]=='DOWN')==(x['side']=='UP') for e in sweeps[f][a:b])
    groups['con_barrido_opuesto' if match else 'sin_barrido_opuesto'].append(x)
   count_setup[variant][f]={k:{'n':len(g),'avance':sum(x['quality'][0]=='AVANCE' for x in g),'reingreso':sum(x['quality'][1] is True for x in g),'indeterminado':sum(x['quality'][0]=='INDETERMINADA' for x in g)} for k,g in groups.items()}
 out={'symbol':sym,'source':src,'period':'2024-25 development','definition':'Reference from last closed D1 high/low or native available liquidity of H4/H1/M15; watch each on closed M15. Level known strictly before opening; actual penetration and close back inside; gap or price opening beyond not a sweep. Favorable context only after first closed H1 touch, no later than signal close, opposite side to eventual trade direction. Uses existing latest per side native event lifecycle; no claim about old superseded levels, order-book liquidity, or profitability.','events_by_origin':dict(counts),'setup_context':count_setup,'sweeps':tape}
 with (p/f'25_liquidez_por_marco_{sym}.json').open('x',encoding='utf8') as h:json.dump(out,h,indent=2)
 print(sym,json.dumps({'counts':dict(counts),'context':count_setup}),flush=True)
