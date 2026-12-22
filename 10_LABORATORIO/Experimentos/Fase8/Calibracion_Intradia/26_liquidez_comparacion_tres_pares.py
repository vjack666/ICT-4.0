import json,sys,bisect,collections as C,time
from pathlib import Path
r=Path(sys.argv[1]);p=r/'10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Recibos_20261221'
syms=('GBPUSD','EURUSD','USDJPY');frames=('D1_PREV','H4','H1','M15')
valid=('AVANCE','NEUTRA','BORDE_OPUESTO')
out={};agg={}
for sym in syms:
 q=p/f'25_liquidez_por_marco_{sym}.json'
 for i in range(45):
  try:liq=json.loads(q.read_text(encoding='utf8'));break
  except (FileNotFoundError,json.JSONDecodeError):time.sleep(1)
 else: raise ValueError(f'No complete receipt for {sym}')
 x=json.loads((p/f'24_calibracion_m15_{sym}.json').read_text(encoding='utf8')); assert liq['source']==x['source']
 z=json.loads((r/'03_DATOS_MERCADO/Snapshots/Local'/x['source']['capture_id']/'velas.json').read_text(encoding='utf8'))
 bars={a['closed_by_broker_epoch']:a['open_broker_epoch'] for a in z['frames']['H1']['rows']}
 del z
 out[sym]={}
 for rule,rows in x['signals'].items():
  out[sym][rule]={}
  for f in frames:
   ev=[e for e in liq['sweeps'] if e['f']==f];ts=[e['t'] for e in ev]; assert ts==sorted(ts)
   for window in ('desde_apertura_toque','solo_despues_del_cierre_toque'):
    cc=C.Counter()
    for a in rows:
     te=a['TOCADO_H1']; st=bars[te] if window=='desde_apertura_toque' else te
     i=bisect.bisect_right(ts,st);j=bisect.bisect_right(ts,a['t'])
     yes=any((e['side']=='DOWN')==(a['side']=='UP') for e in ev[i:j])
     key='con_' if yes else 'sin_'; cc[key+'n']+=1
     q,re=a['quality']
     if q in valid:cc[key+'medibles']+=1
     if q=='AVANCE':cc[key+'avances']+=1
     if re:cc[key+'reingresos']+=1
    out[sym][rule].setdefault(window,{})[f]=dict(cc)
    agg.setdefault(rule,{}).setdefault(window,{}).setdefault(f,C.Counter()).update(cc)
with (p/'26_liquidez_comparacion_tres_pares.json').open('x',encoding='utf8') as h:
 json.dump({'details':out,'aggregate':agg,'note':'Contrast includes the closed H1 touch candle when indicated; no market orders, no change to baseline. Predictive value not validated; related signals not independent.'},h,indent=2)
print(json.dumps(agg),flush=True)
