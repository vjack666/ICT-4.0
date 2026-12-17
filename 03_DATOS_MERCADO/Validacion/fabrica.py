"""ICT 4.0 factory: read-only intake and quality gate for ICT 3.0 snapshots."""
from __future__ import annotations

import argparse
from datetime import datetime
from hashlib import sha256
import json
from math import isfinite
from pathlib import Path, PurePosixPath
import re
import sys

FRAMES = {"D1", "H4", "H1", "M15"}
OILS = {"UKOUSD": "Brent", "USOUSD": "WTI"}
MODE = "OBSERVE_ONLY_NO_ORDER"
HASH_BASIS = "SHA-256 computed over UTF-8 bytes with line endings normalized to LF; byte counts are the actual file sizes; the manifest excludes itself."
NAME = re.compile(r"[A-Z0-9]{2,16}")


def strict_json(raw: bytes):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result
    def bad_constant(value):
        raise ValueError(f"invalid JSON number: {value}")
    return json.loads(raw, object_pairs_hook=unique, parse_constant=bad_constant)


def verified_artifacts(root: Path, manifest: dict) -> tuple[dict, dict]:
    listed = manifest["files"]
    if not isinstance(listed, list) or not listed or len(listed) != manifest["file_count"]:
        raise ValueError("invalid artifact inventory")
    seen = set()
    opening = None
    analyses = {}
    for row in listed:
        name = row["path"]
        rel = PurePosixPath(name)
        if (name in seen or rel.is_absolute() or "\\" in name or ":" in name
                or str(rel) != name or ".." in rel.parts):
            raise ValueError(f"unsafe or duplicate artifact: {name}")
        seen.add(name)
        path = (root / name).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"artifact outside snapshot: {name}")
        raw = path.read_bytes()
        if len(raw) != row["bytes"] or sha256(raw.replace(b"\r\n", b"\n")).hexdigest() != row["sha256"]:
            raise ValueError(f"artifact integrity failed: {name}")
        if name == "opening_m15.json":
            opening = strict_json(raw)
        match = re.fullmatch(r'instruments/([A-Z0-9]{2,16})/analysis\.json', name)
        if match:
            analyses[match.group(1)] = (strict_json(raw), row['sha256'])
    if not isinstance(opening, dict):
        raise ValueError("opening_m15.json missing from verified inventory")
    return opening, analyses


def matches_candle(candles, cutoff):
    if not isinstance(candles, list) or len(candles) != 1 or not isinstance(candles[0], dict):
        return False
    bar = candles[0]
    prices = [bar.get(k) for k in ("low", "open", "close", "high")]
    if not all(type(p) in (float, int) and isfinite(p) and p > 0 for p in prices):
        return False
    low, op, close, high = prices
    return (bar.get("finalized") is True and bar.get("open_utc_epoch") == cutoff - 900
            and bar.get("close_utc_epoch") == cutoff and low <= min(op, close) <= max(op, close) <= high)


def intake(root: Path) -> dict:
    """Check a pre-existing snapshot; never connect to a broker or send orders."""
    root = root.resolve(strict=True)
    if (root / "manifest.json").is_symlink():
        raise ValueError("manifest must belong to the selected directory")
    raw = (root / "manifest.json").read_bytes()
    manifest = strict_json(raw)
    if (manifest["hash_basis"] != HASH_BASIS or manifest["engine_mode"] != MODE
            or manifest.get("entry_authorized") is True or set(manifest["profile"]) != FRAMES
            or manifest["validation_status"] != "PASS"):
        raise ValueError("unexpected snapshot contract, mode or structural result")
    cut = manifest["snapshot_cutoff_utc_iso"]
    if not cut.endswith("Z"):
        raise ValueError("cutoff is not expressed in UTC")
    stamp = datetime.fromisoformat(cut)
    date = manifest["session_date"]
    session = manifest["session"]
    if (session not in {"london_0815", "newyork_0815"} or date != stamp.date().isoformat()
            or stamp.minute != 15 or stamp.second or stamp.microsecond):
        raise ValueError("unexpected session or cutoff")
    cutoff = int(stamp.timestamp())
    if manifest["snapshot_cutoff_utc"] != cutoff:
        raise ValueError("inconsistent cutoff")
    opening, analyses = verified_artifacts(root, manifest)
    if (opening["session"] != session or opening["session_date"] != date
            or opening["cutoff_epoch"] != cutoff):
        raise ValueError("opening receipt belongs to a different session or cutoff")
    requested = manifest["symbols_requested"]
    if (len(requested) != 33 or len(set(requested)) != 33
            or not set(OILS) <= set(requested) or not all(NAME.fullmatch(s) for s in requested)
            or set(requested) != set(opening["symbols"])):
        raise ValueError("unexpected instrument inventory")
    rows = []
    for symbol in sorted(requested):
        provider = "Dukascopy" if symbol in OILS else "MetaTrader5"
        routing = manifest["provider_by_symbol"].get(symbol, {})
        candle = opening["symbols"][symbol]
        frames = manifest["coverage"]["coverage_by_symbol_tf"].get(symbol, {})
        reason = None
        if (routing.get("provider") != provider
                or (provider == "Dukascopy" and (routing.get("status") != "VERIFIED"
                    or routing.get("provider_instrument") != OILS[symbol]))):
            reason = "PROVIDER_NOT_VERIFIED"
        elif candle.get("status") != "VERIFIED" or not matches_candle(candle.get("bars"), cutoff):
            reason = "M15_CUTOFF_NOT_VERIFIED"
        elif (not FRAMES <= frames.keys()
              or any(frames[tf].get("present") is not True or frames[tf].get("provider") != provider
                     or not frames[tf].get("last_closed_utc") for tf in FRAMES)
              or frames["M15"]["last_closed_utc"] != cut
              or any(datetime.fromisoformat(frames[tf]["last_closed_utc"]) > stamp for tf in FRAMES)):
            reason = "TIMEFRAME_COVERAGE_NOT_VERIFIED"
        rows.append({"symbol": symbol, "provider": provider, "state": "READY" if not reason else "ISOLATED",
                     "reason": reason})
    readings = []
    for row in rows:
        sym = row["symbol"]
        if row["state"] != "READY":
            continue
        a, digest = analyses.get(sym, ({}, None))
        frames = a.get("exported_frames", {})
        # The compact artifact carries a reading, not full chart OHLC.
        if (a.get("symbol") != sym or a.get("enabled") is not True
                or a.get("frame") != "M15" or set(frames) != FRAMES
                or not all(frames[tf].get("enabled") is True for tf in FRAMES)
                or a.get("latest_closed_real_utc") != cut or a.get("snapshot_cutoff_utc_iso") != cut
                or not all(isinstance(a.get(k),str) for k in ("bias", "status"))):
            readings.append({"symbol": sym, "state": "NOT_VERIFIED",
                             "reason": "ANALYSIS_FOR_THIS_CUTOFF_NOT_VERIFIED"})
            continue
        readings.append({"id": f"{manifest['snapshot_id']}:{sym}", "symbol": sym,
                         "state": "SOURCE_READING", "cutoff_utc": cut, "analysis_sha256": digest,
                         "bias": a["bias"], "source_status": a["status"], "source_reason": a.get("context_reason"),
                         "chart_ohlc_parity": "NOT_VERIFIED", "entry_authorized": False})
    ready = sum(row["state"] == "READY" for row in rows)
    return {"contract": "ict4.factory.intake/v1", "snapshot_id": manifest["snapshot_id"],
            "session": session, "date": date, "cutoff_utc": cut, "manifest_sha256": sha256(raw).hexdigest(),
            "files_verified": manifest["file_count"], "expected": len(rows), "ready": ready,
            "state": "FULL" if ready == len(rows) else "PARTIAL" if ready else "NO_DATA",
            "mode": MODE, "entry_authorized": False, "certification_credit": False, "instruments": rows, "technical_readings": readings}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("snapshot", type=Path)
    ns = ap.parse_args(argv)
    try:
        result = intake(ns.snapshot)
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as err:
        print(json.dumps({"state": "BLOCKED", "error": str(err), "entry_authorized": False,
                          "certification_credit": False}, ensure_ascii=True))
        return 2
    print(json.dumps(result, ensure_ascii=True))
    return 2 if result["state"] == "NO_DATA" else 0


if __name__ == "__main__":
    sys.exit(main())
