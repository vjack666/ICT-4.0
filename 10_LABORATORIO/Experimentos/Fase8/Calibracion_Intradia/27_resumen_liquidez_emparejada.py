import sys,json,datetime as d,collections as C,time,hashlib
from pathlib import Path
p=Path(sys.argv[1]);out={}
def read(name):return json.loads((p/name).read_text(encoding='utf-8'))
utc=d.timezone.utc
def ny(t,m):
 u=d.datetime.fromtimestamp(t-60*m,utc)
 a=d.datetime(u.year,3,8,7,tzinfo=utc);b=d.datetime(u.year,11,1,6,tzinfo=utc)
 return u-d.timedelta(hours=4 if a+d.timedelta(days=(6-a.weekday())%7)<=u<b+d.timedelta(days=(6-b.weekday())%7) else 5)
clocks={'EURUSD':'13_reloj_independiente_UTC_recibo.json','GBPUSD':'22_gbpusd_reloj_UTC_recibo.json','USDJPY':None}
names=[]
for s,f in clocks.items():
 name=f'27_liquidez_emparejada_{s}.json';names.append(name)
 for _ in range(180):
  try: z=read(name);break
  except (FileNotFoundError,json.JSONDecodeError):time.sleep(2)
 else:raise FileNotFoundError(name)
 if f:names.append(f)
 certified={day:v['winner_minutes'] for day,v in (read(f)['results'] if f else {}).items() if v.get('accepted') is True}
 out[s]={}
 for k,zr in z['results'].items():
  x=zr['M15']; selection={};unknown=0
  for a in sorted(x['private_labels'],key=lambda a:(a['t'],a['id'])):
   good=[ny(a['t'],m) for day,m in certified.items() if str(ny(a['t'],m).date())==day]
   if not good:
    unknown+=1; continue
   assert len(good)==1
   t=good[0]
   if t.weekday()<5 and 8<=t.hour<11:selection.setdefault(str(t.date()),a)
  elig=list(selection.values())
  strata={}
  for a in elig:
   if a['arm'] in ('CON','SIN') and a['quality'][0]!='INDETERMINADA':strata.setdefault((a['side'],a['wait']),C.Counter())[a['arm']]+=1
  def shrink(x):return {k:v for k,v in x.items() if k not in ('private_labels',)}
  out[s][k]={'M15':shrink(x),'coarse':{f:shrink(zr[f]) for f in ('D1_PREV','H4','H1')},'ny_anchors_only':{'accepted_clock_days':len(certified),'eligible_first_attempts':len(elig),'signals_without_verified_clock_day':unknown,'states':dict(C.Counter(y['arm'] for y in elig)),'same_side_lag_pairs':sum(min(c['CON'],c['SIN']) for c in strata.values())}}
hashes={i:hashlib.sha256((p/i).read_bytes()).hexdigest() for i in names}
with (p/'27_resumen_liquidez_emparejada.json').open('x',encoding='utf8') as h:json.dump({'results':out,'sha256':hashes,'NY':'Only dates backed by persistent receipts; no extrapolation of shift; baseline daily first attempt retained.'},h,indent=2)
for s,u in out.items():
 for k,x in u.items():
  def sm(q):return [q['labels'],[q['exacta'][i] for i in ('n','av_con','av_sin','return_con','return_sin','unmatched')],[q['bloques_60m'][i] for i in ('n','av_con','av_sin','return_con','return_sin','unmatched')]]
  print(s,k,'M15',sm(x['M15']),'NY',x['ny_anchors_only'])
  if k=='A_BOS':print('Coarse',[(f,sm(q)) for f,q in x['coarse'].items()])
