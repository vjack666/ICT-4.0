import collections as C,csv,datetime as dt,io,json,os,pathlib,sys,time,zipfile
root=pathlib.Path.home()/'Desktop'/'ICT 4.0'
sys.path.insert(0,str(root/'02_INFRAESTRUCTURA'/'MT5'))
import abrir_mt5 as demo
mt=demo.mt5
base=root/'10_LABORATORIO'/'Backtesting'/'Local'
lab=base/'Auditoria_A_20261222'/'Hermes_AI'
out=pathlib.Path(os.environ['TEMP'])/'ict4-orden'
lo,hi=1704067200,1767225600
with zipfile.ZipFile(base/'Auditoria_OHLCV'/'ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip') as z:
    bars={int(x['open_broker_epoch']):x for x in csv.DictReader(io.TextIOWrapper(z.open('CSV/GBPUSD/M15_OHLCV.csv'),'utf-8-sig')) if lo<=int(x['open_broker_epoch'])<hi}
groups=[]
for line in (lab/'recibos'/'c_v1_ventanas.jsonl').open(encoding='utf-8'):
    r=json.loads(line)
    if not r['empate']: continue
    t={v['candle_open_epoch'] for v in r['first_visit']}
    if len(t)!=1: raise RuntimeError('empate sin una única vela')
    t=t.pop()
    if not lo<=t<t+900<=hi: raise RuntimeError('fuera del desarrollo permitido')
    lv=sorted({round(v['price']*100000) for v in r['first_visit']})
    groups.append((t,lv))
print("inventario",len(groups),"solo_identidades_mismo_precio",sum(len(l)==1 for _,l in groups),flush=True)
if not mt.initialize(str(demo.EXE),timeout=12000): raise RuntimeError('No conecta API demo: '+str(mt.last_error()[0]))
try:
    for i in range(16):
        try:
            ti=mt.terminal_info()
            demo.validar_demo(ti,mt.account_info())
            if ti.trade_allowed: raise RuntimeError('AutoTrading habilitado: consulta cancelada')
            break
        except RuntimeError:
            if i==15: raise
            time.sleep(0.5)
    si=mt.symbol_info('GBPUSD')
    if not si or si.name!='GBPUSD' or si.digits!=5: raise RuntimeError('Símbolo o precisión inesperados')
    def quote(t):
        # Numeric epoch offsets are accepted only when the returned BID reproduces archived OHLC.
        if not lo<=t<t+900<=hi: return None
        x=mt.copy_ticks_range('GBPUSD',dt.datetime.fromtimestamp(t,dt.UTC),dt.datetime.fromtimestamp(t+900,dt.UTC),mt.COPY_TICKS_INFO)
        if x is None or not len(x): return None
        seq=[(int(r['time_msc']),round(float(r['bid'])*100000)) for r in x if t*1000<=int(r['time_msc'])<(t+900)*1000 and float(r['bid'])>0]
        if not seq or any(a[0]>b[0] for a,b in zip(seq,seq[1:])): return None
        return seq
    def matches(t,seq):
        if not seq or t not in bars: return False
        p=[q for _,q in seq]
        b=bars[t]
        return [p[0],max(p),min(p),p[-1]]==[round(float(b[k])*100000) for k in ('open','high','low','close')]
    def verdict(t,lv,s,offset):
        hits={}
        for i,(tm,q) in enumerate(s):
            prior=s[i-1][1] if i else q
            for l in lv:
                if l not in hits and min(prior,q)<=l<=max(prior,q):
                    hits[l]=(tm,"quote_exacta" if q==l else "cruce_entre_cotizaciones")
            if len(hits)==len(lv): break
        order=[[k,v[0]-((t+offset)*1000),v[1]] for k,v in sorted(hits.items(),key=lambda kv:(kv[1][0],kv[0]))]
        return {"candle_broker_epoch":t,"shift_seconds":offset,"distinct_prices":len(lv),"tick_count":len(s),
                "first_touch_order_price_1e5_ms_from_candle":order,
                "verdict":"same_price" if len(lv)==1 else "undetermined" if len(hits)!=len(lv) else "strict_order" if len({a[1] for a in order})==len(order) else "partial_tie"}
    def find(t,lv, offsets):
        good=[(o,s) for o in offsets if matches(t,s:=quote(t+o))]
        return verdict(t,lv,good[0][1],good[0][0]) if len(good)==1 else {"candle_broker_epoch":t,"distinct_prices":len(lv),"offset_matches":[a[0] for a in good],"verdict":"no_unique_exact_ohlc"}
    chosen={}
    for g in groups:
        month=dt.datetime.fromtimestamp(g[0],dt.UTC).strftime('%Y-%m')
        if len(g[1])>1: chosen.setdefault(month,g)
    offsets=(0,-10800,-7200,7200,10800)
    trials=[find(t,lv,offsets) for t,lv in chosen.values()]
    champion=C.Counter(x["shift_seconds"] for x in trials if "shift_seconds" in x)
    obj={"source":"ForexClub MT5 demo / GBPUSD / BID / 2024-2025","scope":"C eligible tied windows; offset must uniquely match original OHLC; no ordering inside a single observed update; do not read reserves",
         "population_ties":len(groups),"same_price_only":sum(len(l)==1 for _,l in groups),"monthly_probe":trials,"candidate_shift_counts":dict(champion)}
    (out/'prueba.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
    print("sonda",dict(C.Counter(x['verdict'] for x in trials)),"reloj",dict(champion),flush=True)
    if not champion: raise RuntimeError('Ninguna reproducción OHLC; no se asigna orden.')
    # Recheck each exact frame with the only shifts attested by the monthly probes.
    full=[find(t,lv,tuple(champion)) for t,lv in groups]
    obj["results"]=full; obj["aggregate"]=dict(C.Counter(x['verdict'] for x in full))
    (out/'orden_c_ties_forexclub.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
    print("total",obj['aggregate'],flush=True)
    print("ejemplo",next((x for x in full if x['verdict']=='strict_order'),None),flush=True)
finally:
    mt.shutdown()
