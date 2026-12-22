import sys,json,datetime as d,collections as C,bisect,hashlib
from pathlib import Path
r,s=map(Path,sys.argv[1:]);sys.path.insert(0,str(s/'10_LABORATORIO/Experimentos/Fase8'))
import replay
lab=r/'10_LABORATORIO/Backtesting/Local';replay.LOCAL=lab.resolve();replay.SOURCE=(r/'03_DATOS_MERCADO/Snapshots/Local').resolve()
lo=int(d.datetime(2024,1,1,tzinfo=d.timezone.utc).timestamp());hi=int(d.datetime(2026,1,1,tzinfo=d.timezone.utc).timestamp())
records={}
with replay.open_replay(lab/'Memoria/GBPUSD-a201dd998537.sqlite3') as (w,cap):
 assert w.source['symbol']=='GBPUSD' and cap['entry_authorized'] is False
 def observe(delta,case):
  t=delta['epoch']; i=case['id']; stage=delta['stage']
  if not lo<=t<hi:return
  if stage=='EN_ESPERA': records[i]={'birth':t,'side':case['direction'],'levels':delta['levels']}
  if i in records:records[i][stage]=t
 for t in w.ticks:
  if t>=hi:break
  w.step(observe)
 ticks=w.ticks; bars=w.bars['M15']
 for x in records.values():
  if 'TOCADO_H1' not in x:continue
  ts=x['TOCADO_H1'];end=min(x.get('SIN_EVIDENCIA',hi)-1,x.get('INVALIDADO',hi)-1,x.get('CONFIRMADO',hi-1),hi-1)
  for t in ticks[bisect.bisect_right(ticks,ts):bisect.bisect_right(ticks,end)]:
   a,b=x['levels']; c=bars[t]['close']
   if (c>b if x['side']=='UP' else c<a): x['first_close_only']=t;break
base=sum('CONFIRMADO' in x for x in records.values()); assert len(records)==80 and base==17
out={'scope':'GBPUSD 2024-2025, development, signal counts only','source':w.source,'cases':len(records),'terminal_by_touch':{},'confirmation_unchanged':base,'confirmation_edge_only':sum('first_close_only' in x for x in records.values()),'edge_only_no_original_confirmation':sum('first_close_only' in x and 'CONFIRMADO' not in x for x in records.values()),'edge_only_earlier_than_original':sum('first_close_only' in x and 'CONFIRMADO' in x and x['first_close_only']<x['CONFIRMADO'] for x in records.values()),'orders':False}
for t in (False,True):
 out['terminal_by_touch'][str(t)]={k:sum(('TOCADO_H1' in x)==t and k in x for x in records.values()) for k in ('CONFIRMADO','INVALIDADO','SIN_EVIDENCIA','first_close_only')}
def ny(t,off):
 u=d.datetime.fromtimestamp(t-off*3600,d.timezone.utc)
 march=d.datetime(u.year,3,8,7,tzinfo=d.timezone.utc); start=march+d.timedelta(days=(6-march.weekday())%7)
 nov=d.datetime(u.year,11,1,6,tzinfo=d.timezone.utc); stop=nov+d.timedelta(days=(6-nov.weekday())%7)
 return u-d.timedelta(hours=4 if start<=u<stop else 5)
def picked(key,off,a,b):
 days={}
 for i,x in records.items():
  if key not in x:continue
  t=ny(x[key],off)
  if a<=t.hour<b and t.weekday()<5:
   q=(t,i); days[t.date()]=min(days.get(t.date(),q),q)
 return days
out['new_york_offset_sensitivity']={}
for off in (2,3):
 v={}
 for a,b in ((8,11),(8,12),(3,6),(0,16),(0,24)):
  A=picked('CONFIRMADO',off,a,b);B=picked('first_close_only',off,a,b)
  v[f'{a}-{b}']={'original':len(A),'edge_only':len(B),'days_only_new':len(B.keys()-A.keys()),'days_lost':len(A.keys()-B.keys()),'same_dates_diff_entry':sum(A[t]!=B[t] for t in A.keys()&B.keys())}
 out['new_york_offset_sensitivity'][off]=v
print(json.dumps(out),flush=True)
p=lab/'Piloto_EURUSD/Recibos_20261221/23_gbpusd_embudo_confirmacion_horario.json'
with p.open('x',encoding='utf-8') as f: json.dump(out,f,indent=2)
