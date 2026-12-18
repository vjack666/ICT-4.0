"""Project sealed replay batches for the offline viewer, without detecting setups."""
from copy import deepcopy
from pathlib import Path
import sys

from expectativas import FRAMES, MODE, briefing, digest
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "04_MOTOR_TECNICO/Memoria"))
from estado_mercado import apply, empty
sys.path.insert(0, str(ROOT / "04_MOTOR_TECNICO/Multitemporal/D1"))
from contexto_diario import contexto_diario


SCHEMA = "ict4.cursor_visual/1"


class Projection:
    def __init__(self):
        self.market = empty()
        self.gaps = {}
        self.visual_changes = []
        self.known_at = None

    def observe(self, events):
        for event in events:
            t, frame, kind = (event[k] for k in ("available_at", "frame", "kind"))
            if self.known_at is not None and t < self.known_at:
                raise ValueError("Out-of-order projection.")
            self.known_at = t
            data = event["payload"]
            if kind == "GAP":
                lo, hi = data["previous_close"], data["next_open"]
                self.gaps[frame] = {"frame": frame, "from": lo, "to": hi, "known_at": t,
                                    "reason": data.get("classification", "NO_VERIFICADO")}
            # Geometry coordinates belong to the original event. Object updates
            # may change state and availability but cannot move origin or prices.
            if kind in ("STRUCTURE", "OBJECT_CREATED"):
                data = {**data, "origin": event["origin_time"], "formed": t,
                        "source_open": event["source_open"]}
            if kind in ("STRUCTURE", "OBJECT_CREATED", "OBJECT_STATE") and data["type"] in ("BOS", "CHoCH", "FVG", "LIQUIDEZ"):
                self.visual_changes.append({"frame": frame, "kind": kind, "id": event["object_id"],
                                            "known_at": t, "origin": event["origin_time"],
                                            "type": data["type"], "state": data.get("state")})
            if kind == "OBJECT_STATE":
                data = {k: data[k] for k in ("type", "state")}
            if kind in ("STRUCTURE", "CANDLE", "GAP") or (
                    kind in ("OBJECT_CREATED", "OBJECT_STATE") and data["type"] in ("FVG", "LIQUIDEZ")):
                apply(self.market, {**event, "payload": data})

    def packet(self, replay, step):
        cut = step["epoch"]
        if cut != replay.state["stamp"] or cut != self.known_at:
            raise ValueError("Visual projection must use the cursor's current closed candle.")
        frames = {}
        for frame in FRAMES:
            obj = self.market[frame]
            if obj["last_time"] != replay.state["frames"][frame]:
                raise ValueError("Frame cutoff differs from replay.")
            items = [item for item in (obj["last_bos"], obj["last_choch"]) if item]
            items += sorted(obj["objects"].values(), key=lambda x: (x["formed"], x["id"]))
            if any(not x["origin"] <= x["formed"] <= x["known"] <= cut for x in items):
                raise ValueError("Future object in visual projection.")
            frames[frame] = {"closed": obj["last_time"], "structure": obj["structure"],
                             "objects": items, "gap": self.gaps.get(frame)}
        brief = briefing(replay.state)
        context = contexto_diario(brief["D1"], self.market["D1"], cut)
        return deepcopy({
            "schema": SCHEMA, "mode": MODE, "entry_authorized": False,
            "source": replay.source, "cut": cut, "clock": "BROKER_ORIGINAL_NO_UTC_CERTIFICADO", "state_sha256": digest(replay.state),
            "frames": frames, "briefing": brief, "contexto_d1": context, "changes": step["changes"],
            "object_changes": self.visual_changes,
        })


def snapshots(replay, windows):
    """Walk once from the sealed prefix; emit only selected observed closes."""
    selected = tuple((int(a), int(b)) for a, b in windows)
    if not selected or any(a > b for a, b in selected):
        raise ValueError("Invalid visual window.")
    projection = Projection()
    limit = max(b for _, b in selected)
    while replay.position + 1 < len(replay.ticks) and replay.ticks[replay.position + 1] <= limit:
        projection.visual_changes.clear()
        step = replay.step(observe_batch=projection.observe)
        if any(a <= step["epoch"] <= b for a, b in selected):
            yield projection.packet(replay, step)
