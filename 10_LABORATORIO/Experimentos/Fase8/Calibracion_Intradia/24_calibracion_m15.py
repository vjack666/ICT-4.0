import bisect,collections as C,datetime as d,inspect,json,sys
from pathlib import Path
r,s=map(Path,sys.argv[1:]);sys.path.insert(0,str(s/'10_LABORATORIO/Experimentos/Fase8'))
import replay,expectativas as exp
lab=r/'10_LABORATORIO/Backtesting/Local';p=lab/'Piloto_EURUSD/Recibos_20261221'
replay.LOCAL=lab.resolve();replay.SOURCE=(r/'03_DATOS_MERCADO/Snapshots/Local').resolve()
paths={'GBPUSD':'GBPUSD-a201dd998537.sqlite3','EURUSD':'EURUSD-d445bf975bbf.sqlite3','USDJPY':'USDJPY-c775da80efe6.sqlite3'}
utc=d.timezone.utc; epoch=lambda y:int(d.datetime(y,1,1,tzinfo=utc).timestamp()); lo,mid,hi=map(epoch,(2024,2025,2026))
def ny(t,off):
 u=d.datetime.fromtimestamp(t-off*3600,utc)
 mar=d.datetime(u.year,3,8,7,tzinfo=utc); nov=d.datetime(u.year,11,1,6,tzinfo=utc)
 st=mar+d.timedelta(days=(6-mar.weekday())%7); en=nov+d.timedelta(days=(6-nov.weekday())%7)
 return u-d.timedelta(hours=4 if st<=u<en else 5)
source=inspect.getsource(exp.advance)
needle='''                bos = events_bos.get(case["direction"])
                if (case["touch"] and case["touch"]["known_at"] < t and bos
                        and (close > zone["high"] if up else close < zone["low"])):
                    transition(case, "CONFIRMADO", "BOS_M15_POSTERIOR_AL_TOQUE_H1", bos)'''
replace='''                outside = close > zone["high"] if up else close < zone["low"]
                if case["touch"] and case["touch"]["known_at"] < t:
                    previous = case.get("_lab_last_outside")
                    case["_lab_last_outside"] = t if outside else None
                    if outside and (LAB_N == 1 or previous == t - 900):
                        transition(case, "CONFIRMADO", "LAB_CIERRE_M15_FUERA", candles[frame])'''
assert source.count(needle)==1
original=exp.advance
def variant(n):
 ns=dict(vars(exp),LAB_N=n);exec(compile(source.replace(needle,replace),f'<isolated lab M15 {n}>','exec'),ns)
 return ns['advance']
def metric(t,side,levels,ticks,bars):
 a,b=levels;c0=bars[t]['close']; width=b-a; sign=1 if side=='UP' else -1; end=t+7200
 q=ticks[bisect.bisect_right(ticks,t):bisect.bisect_right(ticks,end)]
 if end>=hi or list(q)!=list(range(t+900,end+1,900)): return ('INDETERMINADA',None)
 reentry=False; first='NEUTRA'
 for u in q:
  c=bars[u]['close']; reentry|=(c<=b if sign==1 else c>=a)
  if first=='NEUTRA':
   if sign*(c-c0)>=width: first='AVANCE'
   elif c<a if sign==1 else c>b: first='BORDE_OPUESTO'
 return first,reentry
def score(rows):
 k=C.Counter(x['quality'][0] for x in rows);k['TOTAL']=len(rows);k['REINGRESO']=sum(x['quality'][1] is True for x in rows)
 return dict(k)
def pick(rows,off):
 chosen={}
 for x in sorted(rows,key=lambda x:(x['t'],x['id'])):
  t=ny(x['t'],off)
  if t.weekday()<5 and 8<=t.hour<11:chosen.setdefault(str(t.date()),x)
 return chosen
for sym,filename in paths.items():
 out={};all_rows={};birth_ref=None
 for label,f in [('A_BOS',original),('B_UN_CIERRE',variant(1)),('C_DOS_CIERRES',variant(2))]:
  replay.advance=f; rec={}
  with replay.open_replay(lab/'Memoria'/filename) as (w,cap):
   assert w.source['symbol']==sym and cap['entry_authorized'] is False and w.ticks[0]<lo and w.ticks[-1]>=hi-86400*5
   def obs(z,case):
    t=z['epoch'];i=case['id']; k=z['stage']
    if not lo<=t<hi:return
    if k=='EN_ESPERA':rec[i]={'id':i,'born':t,'side':case['direction'],'levels':z['levels']}
    if i in rec:rec[i][k]=t
   for t in w.ticks:
    if t>=hi:break
    w.step(obs)
   if birth_ref is None:birth_ref={i:z['EN_ESPERA'] for i,z in rec.items()}
   assert birth_ref=={i:z['EN_ESPERA'] for i,z in rec.items()}
   rows=[]
   for x in rec.values():
    if 'CONFIRMADO' not in x:continue
    t=x['CONFIRMADO']; assert x['born']<x['TOCADO_H1']<t
    rows.append(dict(x,t=t,quality=metric(t,x['side'],x['levels'],w.ticks,w.bars['M15'])))
   if sym=='GBPUSD' and label=='A_BOS':assert len(rec)==80 and len(rows)==17
   if sym=='GBPUSD' and label=='B_UN_CIERRE':assert len(rows)==34
   out[label]={'zones':len(rec),'touches':sum('TOCADO_H1' in x for x in rec.values()),'all':score(rows),'2024':score([x for x in rows if x['t']<mid]),'2025':score([x for x in rows if x['t']>=mid]),'NY_offset_sensitivity':{str(h):score(list(pick(rows,h).values())) for h in (2,3)}}
   all_rows[label]=rows
 ids={x['id'] for x in all_rows['A_BOS']}
 for label in ('B_UN_CIERRE','C_DOS_CIERRES'):
  out[label]['signals_on_cases_never_confirmed_in_A']=score([x for x in all_rows[label] if x['id'] not in ids])
 receipt={'sym':sym,'period':'2024-2025 development, no OOS','rules':'Same H4/H1 and gap policy. M15 A existing BOS, B first outside close, C two consecutive outside closes (at least 15 min later). Two-hour close-only diagnostic: advance one original zone width from signal or opposite edge loss, plus internal reentry; missing bar makes diagnostic indeterminate. Measures structure, not P/L; no market orders. Fixed bid/ask execution and fee remain unchanged, not scored here. NY 08-11 offset sensitivity, not independent time attestation.','source':w.source,'metrics':out,'signals':all_rows}
 with (p/f'24_calibracion_m15_{sym}.json').open('x',encoding='utf8') as h:json.dump(receipt,h,indent=2)
 print(sym,json.dumps(out),flush=True)
