"""Project cases directly from the deterministic M15 cursor into the offline viewer."""
from collections import Counter
import argparse
import json
from pathlib import Path

import replay as cursor_mod
import visor
from expectativas import FRAMES, SCHEMA, TERMINAL, canonical, digest
from reproducir import private_immutable


def report(dbpath):
    traces, cases, examples = {}, {}, {}
    counts = Counter()
    with cursor_mod.open_replay(dbpath) as (engine, capture):
        def observe(delta, case):
            key = delta["scenario_id"]
            if delta["stage"] == "EN_ESPERA":
                cases[key] = dict(case)
                traces[key] = []
        previous = None
        while (tick := engine.step(observe)) is not None:
            for delta in tick["changes"]:
                key, stage = delta["scenario_id"], delta["stage"]
                traces[key].append({"state": stage, "reason": delta["what"],
                    "evidence": delta["detail"], "observed_at": tick["epoch"]})
                if stage not in TERMINAL:
                    continue
                counts[stage] += 1
                gap = ({"previous": previous, "next": tick["epoch"], "seconds": tick["epoch"] - previous}
                       if stage == "SIN_EVIDENCIA" and previous is not None
                       and tick["epoch"] - previous > 900 else None)
                item = {"scenario": cases.pop(key), "trace": traces.pop(key), "gap": gap}
                if stage not in examples or (gap and not examples[stage]["gap"]):
                    examples[stage] = item
            previous = tick["epoch"]
        if not examples:
            raise ValueError("No completed cases to visualize.")
        final = json.loads(engine.pause())
        packet = {"schema": SCHEMA, "replay_kind": "M15_DETERMINISTA", "entry_authorized": False,
            "capture_id": capture["capture_id"], "row_sha256": capture["row_sha256"],
            "dataset_kind": capture.get("dataset_kind"), "card": {"symbol": capture["symbol"]},
            "examples": examples, "summary": dict(counts), "closed_m15": len(engine.ticks),
            "state_sha256": final["state_sha256"]}
    dest = (cursor_mod.LOCAL / "Fase8").resolve()
    if not dest.is_relative_to(cursor_mod.LOCAL):
        raise ValueError("Visual report escaped the laboratory.")
    dest.mkdir(exist_ok=True)
    filename = dest / f"{capture['symbol']}-{digest(packet)[:16]}-informe-visor-determinista.json"
    private_immutable(filename, canonical(packet) + b"\n")
    return filename, packet


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("stores", nargs="+", type=Path)
    ap.add_argument("--browser", type=Path)
    args = ap.parse_args()
    for store in args.stores:
        filename, packet = report(store)
        if args.browser:
            from probar_visor import check
            viewer = check(filename, args.browser, cursor_store=store)
        else:
            viewer = visor.document(filename, cursor_store=store).name
        print(json.dumps({"symbol":packet["card"]["symbol"], "viewer":viewer,
          "report":filename.name, "outcomes":packet["summary"], "closed_m15":packet["closed_m15"],
          "state_sha256":packet["state_sha256"], "edge":bool(args.browser)}), flush=True)


if __name__ == "__main__":
    main()
