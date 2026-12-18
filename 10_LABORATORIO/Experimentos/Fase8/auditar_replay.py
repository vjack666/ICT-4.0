"""Audit real sealed pairs in order, proving restart, rewind, prefix and gap behavior."""
from bisect import bisect_left
from collections import Counter
import argparse
import json
from pathlib import Path

from auditar import independent_prefix
from expectativas import canonical, digest, TERMINAL
from replay import m15_gap, open_replay, output_folder, private_immutable

ORDER = ("EURUSD", "GBPUSD", "USDJPY")


def require(condition, note):
    if not condition:
        raise AssertionError(note)


def audit(store, symbol):
    with open_replay(store) as (engine, capture):
        require(engine.source["symbol"] == symbol, "Run EURUSD, GBPUSD, USDJPY in that order.")
        count = len(engine.ticks)
        checkpoints = {count * n // 4 for n in (1, 2, 3)}
        refs, next_delta, gap_example = {}, {}, None
        outcomes = Counter()
        unchanged = 0
        while (step := engine.step()) is not None:
            i = step["index"]
            if i in checkpoints:
                refs[i] = engine.save_anchor()
            if i - 1 in checkpoints:
                next_delta[i - 1] = step
            unchanged += not step["changes"]
            for e in step["changes"]:
                require(e["epoch"] <= step["epoch"], "Future event")
                if e["state"] in TERMINAL:
                    outcomes[e["state"]] += 1
                if gap_example is None and e["state"] == "SIN_EVIDENCIA" and e["frame"] == "M15":
                    j = bisect_left(engine.ticks, e["epoch"])
                    if not (j > 0 and engine.ticks[j] == e["epoch"] and engine.ticks[j] - engine.ticks[j - 1] > 900):
                        continue
                    gap_example = {"from": engine.ticks[j - 1], "to": e["epoch"],
                                   "seconds": e["epoch"] - engine.ticks[j - 1], "scenario_id": e["scenario_id"],
                                   "state": e["state"], "reason": e["what"]}
        require(set(outcomes) == TERMINAL, "Expected all three real outcomes.")
        require(gap_example is not None, "Expected a documented real M15 gap.")
        final = engine.pause()
        full = json.loads(final)
        require(engine.position + 1 == count, "M15 coverage mismatch.")
        history = [(x["scenario_id"], x["stage"], x["epoch"]) for x in full["history"]]
        require(len(set(history)) == len(history), "Duplicated change.")
        note = engine.short_card()
        require(len(note) * 10 < len(final), "Short card is not materially smaller.")
        for i in sorted(checkpoints):
            snapshot = json.loads(refs[i])
            t = engine.ticks[i]
            # Independent structural engine starts from physically truncated candle inputs.
            prefix_hash, _ = independent_prefix(capture, t, m15_gap)
            require(prefix_hash == digest(snapshot["state"]), f"Prefix differs at {t}.")
            require(all(e["epoch"] <= t for e in snapshot["history"]), "Future leaked in prefix history.")
        for i in (max(checkpoints), min(checkpoints)):
            t = engine.ticks[i]
            require(engine.at_epoch(t) == refs[i], "Rewind anchor differs.")
            # Force replay from an earlier checkpoint, not merely loading the target anchor.
            del engine.anchors[i]
            engine.load(engine.anchors[max(k for k in engine.anchors if k < i)])
            require(engine.seek(i) == refs[i], "Recomputed rewind state differs.")
            engine.load(refs[i])  # Real round-trip through stable JSON.
            require(engine.step() == next_delta[i], "First step after reloading differs.")
            require(engine.seek(count - 1) == final, "Restored full timeline differs.")
        result = {
            "symbol": symbol, "mode": "OBSERVE_ONLY_NO_ORDER", "broker_clock": "closed_by_broker_epoch",
            "bars_processed": count, "bars_by_frame": {f: sum(t <= engine.ticks[-1] for t in bars)
                                                        for f, bars in engine.bars.items()},
            "m15_without_changes": unchanged, "counts": dict(outcomes),
            "causality_failures": 0, "real_gap": gap_example, "short_card_bytes": len(note),
            "full_state_bytes": len(final), "state_sha256": full["state_sha256"],
            "checkpoints": [{"index": i, "epoch": engine.ticks[i],
                             "state_sha256": json.loads(raw)["state_sha256"]} for i, raw in sorted(refs.items())],
            "tests": {"A_independent_prefixes": 3, "B_json_resume": 2, "C_recomputed_rewind": 2,
                      "D_no_future": True, "real_gap": True}}
        target = output_folder()
        stem = f"{symbol}-{full['state_sha256'][:12]}"
        for name, raw in (("informe", canonical(result)), ("ficha", note), ("checkpoint", final)):
            private_immutable(target / f"{stem}-{name}.json", raw + b"\n")
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stores", nargs=3, type=Path, metavar="STORE")
    args = parser.parse_args()
    for symbol, store in zip(ORDER, args.stores):
        print(json.dumps(audit(store, symbol)), flush=True)
