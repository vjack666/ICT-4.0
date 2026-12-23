"""Exporta la proyección MSG V2 GBP/USD H4 (SHA 12ba49b1…) al paquete JSON que consume el visor existente.

Solo lectura sobre el almacén; no copia, no mueve ni modifica fuentes. El JSON se escribe en la
copia aislada d_vista_20261222/datos/. No inventa vínculos: copia delta.nodes/edges tal como persisten.
"""
import argparse, hashlib, json, os, sqlite3, sys
from pathlib import Path

METHODS = ("A", "B", "C", "D")
EXPECTED_SHA = "12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f"
EXPECTED_PER_METHOD = 3112


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--limit", type=int, default=0, help="cortes por método (0 = todos)")
    a = ap.parse_args()

    src = a.source.resolve()
    out = a.output.resolve()
    if not src.is_file():
        print(f"ERROR: no existe la proyección: {src}", file=sys.stderr)
        return 2
    if out == src or src in out.parents:
        print("ERROR: la salida no puede estar dentro del almacén de origen", file=sys.stderr)
        return 2

    before = digest(src)
    if before != EXPECTED_SHA:
        print(f"ERROR: SHA inesperado {before} (se esperaba {EXPECTED_SHA})", file=sys.stderr)
        return 2

    frames = {m: [] for m in METHODS}
    cuts = {}
    with sqlite3.connect(src.as_uri() + "?mode=ro", uri=True) as db:
        db.execute("PRAGMA query_only=ON")
        for m in METHODS:
            rows = db.execute(
                "SELECT cut, payload FROM frames WHERE method=? ORDER BY cut", (m,)
            ).fetchall()
            if a.limit:
                rows = rows[: a.limit]
            cuts[m] = [r[0] for r in rows]
            if len(rows) != EXPECTED_PER_METHOD and not a.limit:
                print(f"ERROR: método {m} con {len(rows)} frames (se esperaba {EXPECTED_PER_METHOD})", file=sys.stderr)
                return 2
            for cut, payload in rows:
                frames[m].append(json.loads(payload))
            if any(b >= x for b, x in zip(cuts[m], cuts[m][1:])):
                print(f"ERROR: cortes no estrictamente crecientes en {m}", file=sys.stderr)
                return 2

    packet = {"schema": "MSG_V2", "synthetic": False, "frame": "H4", "frames": frames}
    data = json.dumps(packet, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(out.suffix + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, out)

    print(json.dumps({
        "source": str(src),
        "source_sha256": before,
        "output": str(out),
        "output_sha256": hashlib.sha256(data).hexdigest(),
        "output_bytes": len(data),
        "methods": {m: len(frames[m]) for m in METHODS},
        "cut_range": {m: [cuts[m][0], cuts[m][-1]] for m in METHODS},
        "note": "delta copiado sin transformación; el visor aplica replay causal",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())