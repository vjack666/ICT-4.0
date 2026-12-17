"""Run with Python 3, without MT5, Internet or third-party libraries."""
from pathlib import Path
from hashlib import sha256
import csv, json
from regla_bos_choch import confirmed_structure
root = Path(__file__).resolve().parent
m = json.loads((root / "manifiesto.json").read_bytes())
for name, digest in m["sha256"].items():
    assert sha256((root / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == digest, name
with (root / m["csv"]).open(newline="", encoding="utf8") as f:
    records = list(csv.DictReader(f))
assert len(records) == 20
assert sum(int(r["velas_cerradas"]) for r in records if r["muestra"]=="HISTORICO_GUARDADO") == 296040
assert sum(int(r["velas_cerradas"]) for r in records if r["muestra"]=="DEMO_NUEVA") == 800
case = json.loads((root / "caso_sintetico.json").read_bytes())
for n in range(1, len(case["rows"])+1):
    rows=case["rows"][:n]
    got=[[t,k,stage] for t,k,_,stage,_ in confirmed_structure(rows,900,case["pivots"])]
    assert got == [v for v in case["expected"] if v[0] <= rows[-1]["closed_by_broker_epoch"]]
print("PASS: manifest, aggregates and causal synthetic replay")
