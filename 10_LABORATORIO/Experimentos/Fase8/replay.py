"""Deterministic M15 lab cursor over the existing sealed Phase 8 event stream."""
from bisect import bisect_left
from collections import Counter
from contextlib import contextmanager
from hashlib import sha256
from itertools import groupby
import argparse
import json
from pathlib import Path

from reproducir import LOCAL, SOURCE, metadata, open_ro, validate, private_immutable
from expectativas import FRAMES, MODE, advance, daily_card, canonical, digest, initial

SCHEMA = "ict4.replay_m15/1"


def m15_gap(events, previous):
    """A derived availability warning, not a candle or a guessed market closure."""
    m = next((e for e in events if e["frame"] == "M15" and e["kind"] == "CANDLE"), None)
    if (m is not None and previous is not None and m["available_at"] - previous > 900
            and not any(e["frame"] == "M15" and e["kind"] == "GAP" for e in events)):
        # The seal can release a stretched candle at the next opening. Mark the
        # uncertain interval at the first observed close, before evaluating its price.
        return [{**m, "kind": "GAP", "object_id": None, "parent_id": None,
                 "payload": {"next_open": m["available_at"], "previous_close": previous,
                             "classification": "SALTO_CIERRES_M15_NO_CLASIFICADO"}}, *events]
    return events


class Replay:
    def __init__(self, db, manifest, capture):
        if (manifest.get("schema") != "ict4.memoria/1"
                or manifest.get("engine") != "ICT4_MEMORY_V1_LAB_D"
                or manifest.get("entry_authorized") is not False
                or any(manifest[k] != capture[k] for k in ("capture_id", "symbol", "row_sha256"))):
            raise ValueError("Capture and sealed memory differ.")
        fingerprint = sha256()
        count = last = 0
        for seq, stamp, raw in db.execute("SELECT seq,available,body FROM events ORDER BY seq"):
            count += 1
            if seq != count or stamp < last:
                raise ValueError("Sealed sequence is unordered or missing events.")
            last = stamp
            fingerprint.update(raw.encode() + b"\n")
        if count != manifest["event_count"] or fingerprint.hexdigest() != manifest["event_sha256"]:
            raise ValueError("Sealed memory hash mismatch.")
        self.db = db
        self.source = {k: manifest[k] for k in ("capture_id", "symbol", "row_sha256", "event_sha256")}
        self.bars = {f: {r["closed_by_broker_epoch"]: r for r in capture["frames"][f]["rows"]} for f in FRAMES}
        self.ticks = tuple(self.bars["M15"])
        if not self.ticks or sorted(set(self.ticks)) != list(self.ticks):
            raise ValueError("M15 closes must be unique and ordered.")
        self.position, self.state, self.history = -1, initial(self.source["symbol"]), []
        self._scan(None)
        self.anchors = {-1: self.pause()}

    def _scan(self, stamp):
        if hasattr(self, "_rows"):
            self._rows.close()
        self._rows = self.db.execute(
            "SELECT available,body FROM events WHERE available>? ORDER BY available,seq",
            (-1 if stamp is None else stamp,))
        self._groups = groupby(self._rows, lambda row: row[0])
        self._next = next(self._groups, None)

    def step(self, observe=None, *, observe_batch=None):
        """Return a compact delta for one closed M15, or None at end."""
        if self.position + 1 == len(self.ticks):
            return None
        target = self.ticks[self.position + 1]
        seen_m15 = False
        delta = []
        while self._next is not None and self._next[0] <= target:
            t, group = self._next
            events = [json.loads(raw) for _, raw in group]
            if any(e["available_at"] != t for e in events):
                raise ValueError("Indexed close does not match sealed event.")
            bars = {e["frame"]: self.bars[e["frame"]][t] for e in events if e["kind"] == "CANDLE"}
            prior = dict(self.state["pending"])
            batch = m15_gap(events, self.state["frames"]["M15"])
            tick = advance(self.state, batch, bars)
            if observe_batch is not None:
                observe_batch(batch)
            if tick["m15"]:
                if t != target:
                    raise ValueError("M15 event does not match cursor.")
                seen_m15 = True
            for e in tick["changes"]:
                case = self.state["pending"].get(e["case_id"]) or prior[e["case_id"]]
                zone = case["zone"]
                delta.append({"frame": e["evidence"]["frame"], "epoch": e["evidence"]["known_at"],
                              "scenario_id": case["id"], "zone_id": zone["id"],
                              "state": "EN_ESPERA" if e["state"] == "TOCADO_H1" else e["state"],
                              "stage": e["state"],
                              "what": e["reason"], "detail": e["evidence"], "levels": [zone["low"], zone["high"]],
                              "invalidates_beyond": case["invalidates_beyond"],
                              "expected": ("RANGO_DE_VELA_H1_CERRADA_TOCANDO_ZONA" if e["state"] == "EN_ESPERA" else
                                           "BOS_M15_POSTERIOR" if e["state"] == "TOCADO_H1" else None)})
                if observe is not None:
                    observe(delta[-1], case)
            self._next = next(self._groups, None)
        if not seen_m15:
            raise ValueError("M15 candle absent in sealed stream.")
        self.position += 1
        self.history.extend(delta)
        return {"index": self.position, "epoch": target, "changes": delta,
                "context": "DISPONIBLE" if daily_card(self.state["daily"])["status"] == "SUFICIENTE" else "SIN_CONTEXTO"}

    def pause(self):
        """Return stable JSON; no prices outside the selected close."""
        data = {"schema": SCHEMA, "source": self.source, "index": self.position,
                "state": self.state, "pending_order": list(self.state["pending"]), "history": self.history}
        return canonical({**data, "state_sha256": digest(data)})

    def load(self, raw):
        snap = json.loads(raw)
        expected = snap.pop("state_sha256")
        i, stamp = snap["index"], snap["state"]["stamp"]
        if (snap["schema"] != SCHEMA or snap["source"] != self.source or digest(snap) != expected
                or snap["state"]["symbol"] != self.source["symbol"] or type(i) is not int
                or not -1 <= i < len(self.ticks) or stamp != (None if i == -1 else self.ticks[i])):
            raise ValueError("Checkpoint does not match the capture, hash or close.")
        order, pending = snap["pending_order"], snap["state"]["pending"]
        if len(order) != len(pending) or set(order) != set(pending):
            raise ValueError("Invalid pending order.")
        snap["state"]["pending"] = {key: pending[key] for key in order}
        self.position, self.state, self.history = i, snap["state"], snap["history"]
        self._scan(stamp)

    def seek(self, index):
        """Rewind to a prior checkpoint if needed, then replay to the exact index."""
        if not -1 <= index < len(self.ticks):
            raise IndexError(index)
        saved = max(k for k in self.anchors if k <= index)
        if self.position > index or self.position < saved:
            self.load(self.anchors[saved])
        while self.position < index:
            self.step()
        return self.pause()

    def at_epoch(self, stamp):
        i = bisect_left(self.ticks, stamp)
        if i == len(self.ticks) or self.ticks[i] != stamp:
            raise ValueError("Not an observed M15 close.")
        return self.seek(i)

    def save_anchor(self):
        self.anchors[self.position] = self.pause()
        return self.anchors[self.position]

    def short_card(self):
        last = self.history[-1] if self.history else None
        return canonical({"mode": MODE, "symbol": self.source["symbol"], "cut": self.state["stamp"],
                          "last_change": last, "context": ("DISPONIBLE" if daily_card(self.state["daily"])["status"]
                                                         == "SUFICIENTE" else "SIN_CONTEXTO")})


@contextmanager
def open_replay(store):
    store = store.resolve(strict=True)
    if not store.is_relative_to(LOCAL):
        raise ValueError("Use only a sealed laboratory store.")
    with open_ro(store) as db:
        manifest = metadata(db)
        source = (SOURCE / manifest["capture_id"] / "velas.json").resolve(strict=True)
        if not source.is_relative_to(SOURCE):
            raise ValueError("Source escaped the private lab.")
        capture = validate(json.loads(source.read_bytes()))
        yield Replay(db, manifest, capture), capture


def output_folder():
    target = (LOCAL / "Replay_Determinista").resolve()
    if not target.is_relative_to(LOCAL):
        raise ValueError("Output escaped the private lab.")
    target.mkdir(exist_ok=True)
    return target


def cli():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("store", type=Path)
    ap.add_argument("--index", type=int)
    ap.add_argument("--epoch", type=int)
    ap.add_argument("--resume", type=Path)
    ap.add_argument("--step", action="store_true")
    ns = ap.parse_args()
    if sum((ns.index is not None, ns.epoch is not None, ns.step)) > 1:
        ap.error("Choose index, epoch or one step.")
    output = output_folder()
    with open_replay(ns.store) as (replay, _):
        if ns.resume is not None:
            path = ns.resume.resolve(strict=True)
            if not path.is_relative_to(output):
                raise ValueError("Checkpoint outside the private lab.")
            replay.load(path.read_bytes())
            replay.save_anchor()
        if ns.step:
            replay.step()
        elif ns.epoch is not None:
            replay.at_epoch(ns.epoch)
        elif ns.index is not None:
            replay.seek(ns.index)
        elif ns.resume is None:
            replay.seek(0)
        data = replay.pause()
        name = f"{replay.source['symbol']}-{digest(json.loads(data))[:16]}-checkpoint.json"
        private_immutable(output / name, data + b"\n")
        print(json.dumps({"index": replay.position, "checkpoint": name, "ficha": json.loads(replay.short_card())}))


if __name__ == "__main__":
    cli()
