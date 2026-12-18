"""Offline documentary intake for the exact EUR/USD development feed.

A receipt under review is not evidence acknowledged by a reviewer. This module
checks identity, attached bytes and covering intervals; it never maps candles or
unlocks a replay. It is independent of any account login.
"""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re

REQUIRED = {"CLOCK", "SESSION_CALENDAR", "BID_ASK", "ROUND_TRIP_FEE"}
HEX = re.compile(r"[a-f0-9]{64}\Z")


@dataclass(frozen=True)
class Identity:
    provider: str
    server: str
    account_mode: str
    symbol: str
    capture_id: str


@dataclass(frozen=True)
class Receipt:
    kind: str
    identity: Identity
    begin_broker_epoch: int
    end_broker_epoch: int
    file: str
    sha256: str
    origin: str


def triage(receipts, *, root, identity, begin, end):
    """A missing, mismatched or partial receipt cannot satisfy a dossier slot."""
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or type(begin) is not int or type(end) is not int or not 0 <= begin < end:
        raise ValueError("Require a private directory and original broker-clock interval.")
    if (identity.symbol != "EURUSD" or identity.account_mode != "DEMO"
            or any(not x for x in (identity.provider, identity.server, identity.capture_id))):
        raise ValueError("This review is limited to the original EURUSD demo capture.")
    reviewed = []
    eligible = set()
    for item in receipts:
        reason = None
        path = Path(item.file)
        if item.kind not in REQUIRED:
            reason = "UNKNOWN_KIND"
        elif item.identity != identity:
            reason = "EVIDENCE_FROM_ANOTHER_SOURCE"
        elif (type(item.begin_broker_epoch) is not int or type(item.end_broker_epoch) is not int
              or not 0 <= item.begin_broker_epoch <= begin < end <= item.end_broker_epoch):
            reason = "INTERVAL_NOT_COVERED"
        elif not item.origin.strip():
            reason = "ORIGIN_NOT_IDENTIFIED"
        elif not HEX.fullmatch(item.sha256):
            reason = "INVALID_FINGERPRINT"
        elif path.is_absolute() or ".." in path.parts or ":" in str(path) or not path.name:
            reason = "UNSAFE_ATTACHMENT"
        else:
            attachment = (root / path).resolve()
            if not attachment.is_relative_to(root):
                reason = "UNSAFE_ATTACHMENT"
            elif not attachment.is_file() or sha256(attachment.read_bytes()).hexdigest() != item.sha256:
                reason = "MISSING_OR_CHANGED_ATTACHMENT"
        if reason is None:
            eligible.add(item.kind)
        reviewed.append({"kind":item.kind, "sha256":item.sha256 if reason is None else None,
                         "state":reason or "READY_FOR_HUMAN_EVIDENCE_REVIEW"})
    return {"state":"DOCUMENTARY_REVIEW_REQUIRED" if eligible == REQUIRED else "MISSING_OR_INVALID_RECEIPTS",
            "slots_ready_for_review":sorted(eligible), "missing_slots":sorted(REQUIRED-eligible),
            "items":reviewed, "can_simulate_historical":False, "entry_authorized":False}
