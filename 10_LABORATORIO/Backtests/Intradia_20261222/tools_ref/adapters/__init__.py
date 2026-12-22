"""Adapters for the Fase 8 intraday pilot (Intradia_20261222).

Each module here is an adaptation of a `.ref` source kept unmodified in the
worktree. Provenance (source path, commit, blob SHA-256, adaptation mode) is
recorded in PROVENANCE.md next to this README; MANIFEST.sha256 covers every
file in tools_ref/.

Rules for this package:
  * stdlib only (no pandas, no numpy, no MT5, no network);
  * no market data, no credentials, no order paths;
  * offline research only (OBSERVE_ONLY_NO_ORDER, entry_authorized=false).
"""

__all__ = [
    "lineage",
    "market_object",
    "invalidation",
    "poi_anchor",
    "ict3_contract",
    "freshness",
    "session_schedule",
    "session_identity_precheck",
]