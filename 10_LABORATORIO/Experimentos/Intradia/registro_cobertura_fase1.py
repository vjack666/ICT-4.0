"""Private, read-only reconciliation of sealed EUR/USD development receipts."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "10_LABORATORIO/Backtesting/Local"
SOURCE = LOCAL / "Memoria/Certificacion"
DEST = LOCAL / "Piloto_EURUSD/Fase1"
SYMBOL = "EURUSD"
SCOPE = {"account_mode": "DEMO", "broker": "ForexClub", "frame": "M15",
         "provider": "MetaTrader5", "server": "ForexClub-MT5 Demo Server", "symbol": SYMBOL}
FILES = ("tramos-9f0f4a954577.json", "relectura-m15-bbf69ebcf655.json",
         "diagnostico-ticks-m15-f528d41170f1.json")


def receive(name):
    raw = (SOURCE / name).read_bytes()
    digest = sha256(raw).hexdigest()
    if not digest.startswith(Path(name).stem.rsplit("-", 1)[1]):
        raise ValueError("La huella del recibo guardado no coincide.")
    return json.loads(raw), digest


def index(records, left, right):
    out = {}
    for row in records:
        if row.get("symbol") != SYMBOL:
            continue
        key = (row[left], row[right])
        if key in out:
            raise ValueError("Diagnóstico duplicado.")
        out[key] = row
    return out


def reconcile(inventory, reread, ticks):
    frame = inventory["reports"][SYMBOL]["M15"]
    if (frame["scope"] != SCOPE or reread["requested_receipt"] != FILES[0]
            or ticks["source"] != FILES[1]
            or any(r.get("entry_authorized") is not False for r in (inventory, reread, ticks))
            or any(r.get("account_mode") != "DEMO" for r in (reread, ticks))
            or reread.get("read_only") is not True or ticks.get("candles_modified") is not False):
        raise ValueError("Origen o identidad de recibos incompatibles.")
    rmap = index(reread["checks"], "before", "after")
    tmap = index(ticks["checks"], "left_broker_epoch", "right_broker_epoch")
    current = []
    used = set()
    previous = None
    for gap in frame["gaps"]:
        left = gap["preceding_open_broker_epoch"]
        end = gap["next_known_boundary_broker_epoch"]
        begin = gap["expected_boundary_broker_epoch"]
        peers = gap["same_boundary_in_other_pairs"]
        key = (left, end)
        if ((previous is not None and previous >= left) or left + 900 != begin or end <= begin
                or end - begin != gap["seconds_delta"] or peers not in (0, 1, 2)
                or gap["calendar_receipt_sha256"] is not None
                or gap["status"] != "SIN_EVIDENCIA_CALENDARIO"):
            raise ValueError("Inventario desordenado, inconsistente o con evidencia nueva pendiente de revisión.")
        previous = left
        observation = "BORDE_COMPARTIDO_NO_PRUEBA_CIERRE"
        if peers != 2:
            if key not in rmap or key not in tmap:
                raise ValueError("Falta diagnóstico para un borde no compartido con ambos pares.")
            r, t = rmap[key], tmap[key]
            if (r["endpoint_match"] is not True or r["recovered_slots"] != 0
                    or r["state"] != "HUECO_PERSISTE_CAUSA_NO_ACREDITADA"
                    or t["state"] not in ("SIN_TICKS_EN_HUECO", "TICKS_NO_DISPONIBLES")):
                raise ValueError("Nueva evidencia que requiere validación antes de reclasificar el borde.")
            used.add(key)
            observation = t["state"]
        current.append({"left_broker_epoch": left, "start_broker_epoch": begin,
                        "end_broker_epoch": end, "other_instruments_same_boundary": peers,
                        "observation": observation, "cause": "SIN_EVIDENCIA_CALENDARIO",
                        "start_utc": None, "end_utc": None})
    if used != set(rmap) or used != set(tmap):
        raise ValueError("Diagnóstico que no corresponde al inventario.")
    return {"schema": "ict4.piloto.fase1.cobertura/1", "entry_authorized": False,
            "account_mode": "DEMO", "symbol": SYMBOL, "frame": "M15",
            "historical_utc_accredited": False, "server_calendar_accredited": False,
            "inventory_count": len(current), "by_observation": dict(Counter(x["observation"] for x in current)),
            "release_state": "BLOQUEADO_PARA_SIMULACION_CERTIFICADA", "intervals": current}


def build_report():
    received = [receive(name) for name in FILES]
    result = reconcile(*(d for d, _ in received))
    result["source_receipt_sha256"] = {name: val[1] for name, val in zip(FILES, received)}
    return result, received[0][0]["capture_ids"][SYMBOL]


def encode_report(result):
    return json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main():
    result, _ = build_report()
    raw = encode_report(result)
    digest = sha256(raw).hexdigest()
    DEST.mkdir(parents=True, exist_ok=True)
    path = DEST / ("registro-bordes-" + digest[:12] + ".json")
    if path.exists() and path.read_bytes() != raw:
        raise ValueError("Ruta ocupada por un recibo diferente.")
    path.write_bytes(raw)
    print(json.dumps({"receipt": path.name, "sha256": digest,
                      "total": result["inventory_count"], "counts": result["by_observation"]}))


if __name__ == "__main__":
    main()
