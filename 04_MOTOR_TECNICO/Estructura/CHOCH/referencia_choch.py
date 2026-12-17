"""Find per-frame reference from sealed snapshots of the same approved feed."""
import json

from contrato_velas import FRAMES

IDENTITY = ("symbol", "provider", "broker", "server", "account_mode")


def make_reference(capture, frame, event):
    return {
        "capture_id": capture["capture_id"],
        "capture_cutoff_utc_epoch": capture["cutoff_utc_epoch"],
        "row_sha256": capture["row_sha256"][frame],
        "event": event,
    }


def latest_choch(capture, current, earlier, analyze):
    found = {frame: make_reference(capture, frame, data["choch"][-1]) if data["choch"] else None
             for frame, data in current["frames"].items()}
    for other in earlier:
        if (other.get("capture_id") == capture["capture_id"]
                or any(other.get(key) != capture[key] for key in IDENTITY)
                or type(other.get("cutoff_utc_epoch")) is not int
                or other["cutoff_utc_epoch"] >= capture["cutoff_utc_epoch"]):
            continue
        try:
            reading = analyze(other)
        except (KeyError, TypeError, ValueError, OverflowError):
            continue  # Unsealed/damaged historical input must never become a reference.
        for frame in FRAMES:
            old = found[frame]
            past = reading["frames"][frame]["choch"]
            if not past:
                continue
            last = past[-1]
            closed = last["break_closed_by_broker_epoch"]
            if closed > capture["frames"][frame]["excluded_head_broker_epoch"]:
                continue
            if old is None or closed > old["event"]["break_closed_by_broker_epoch"]:
                found[frame] = make_reference(other, frame, last)
    return found


def prior_captures(root):
    base = (root / "03_DATOS_MERCADO/Snapshots/Local").resolve()
    if not base.is_relative_to(root.resolve()):
        raise ValueError("Histórico fuera del proyecto.")
    for p in sorted(base.glob("fxc-*/velas.json")):
        if not p.resolve().is_relative_to(base):
            continue
        try:
            data = json.loads(p.read_bytes())
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("capture_id") == p.parent.name:
            yield data
