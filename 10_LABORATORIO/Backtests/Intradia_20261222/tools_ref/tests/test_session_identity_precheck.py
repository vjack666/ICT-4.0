"""Session identity / observe-only precheck (minimal alternative).

Alternative to session_certification.py.ref, which cannot be ported: it imports
export_london, motor_smc.instrumentos (33-symbol catalog) and provider_routing,
none of which exist in this worktree, and it validates Dukascopy archive proofs
and MT5 tick-clock samples that need real data/terminal.

This module tests the pure, deterministic gates the pilot needs: session identity
(window/date/cutoff/id prefix), observe-only flags and artifact inventory. The
full certification remains BLOCKED (see REPORT_TOOLING_REF.md).
Synthetic manifests only; no market data.
"""

import unittest
from datetime import date

from adapters.session_identity_precheck import (
    EXPECTED_MODE,
    check_identity,
    check_inventory,
    check_observe_only,
    expected_artifact_paths,
    expected_snapshot_id_prefix,
    precheck,
)
from adapters.session_schedule import SESSIONS


def _entry(path, digest="a" * 64, size=10):
    return {"path": path, "sha256": digest, "bytes": size}


def _manifest(day, cutoff, session="london_0815", symbols=("EURUSD",),
              files=None, engine_mode=EXPECTED_MODE, entry_authorized=False):
    paths = files if files is not None else sorted(expected_artifact_paths(symbols))
    return {
        "schema_version": "london-snapshot/v1",
        "snapshot_id": f"{session.replace('_', '')}_{day:%Y%m%d}_{cutoff}_0001",
        "session_date": str(day),
        "session": session,
        "snapshot_cutoff_utc": cutoff,
        "snapshot_cutoff_local": SESSIONS[session].cutoff(day).isoformat(),
        "expected_cutoff_from_date": cutoff,
        "cutoff_matches_date": True,
        "engine_mode": engine_mode,
        "symbols_requested": list(symbols),
        "file_count": len(paths),
        "files": [_entry(p) for p in paths],
        "entry_authorized": entry_authorized,
    }


def _validation(day, cutoff, session="london_0815"):
    return {"session": session, "session_date": str(day), "cutoff": cutoff,
            "snapshot_id": f"{session.replace('_', '')}_{day:%Y%m%d}_{cutoff}_0001",
            "status": "PASS"}


def _opening(day, cutoff, session="london_0815"):
    return {"session": session, "session_date": str(day), "cutoff_epoch": cutoff,
            "snapshot_id": f"{session.replace('_', '')}_{day:%Y%m%d}_{cutoff}_0001"}


def _capture(day, cutoff, session="london_0815", entry_authorized=False):
    return {"session": session, "session_date": str(day),
            "account_mode": "DEMO", "entry_authorized": entry_authorized,
            "captured_at_epoch": cutoff}


class TestIdentityPrecheck(unittest.TestCase):
    def setUp(self):
        self.day = date(2026, 11, 23)
        self.window = SESSIONS["london_0815"]
        self.cutoff = int(self.window.cutoff(self.day).timestamp())
        self.manifest = _manifest(self.day, self.cutoff)
        self.validation = _validation(self.day, self.cutoff)
        self.opening = _opening(self.day, self.cutoff)
        self.capture = _capture(self.day, self.cutoff)

    def test_expected_id_prefix(self):
        self.assertEqual(
            expected_snapshot_id_prefix("london_0815", self.day, self.cutoff),
            f"london0815_{self.day:%Y%m%d}_{self.cutoff}_",
        )

    def test_good_bundle_passes(self):
        self.assertEqual(check_identity(self.manifest, self.validation, self.opening,
                                       self.capture, self.window, self.day, self.cutoff), [])
        self.assertEqual(check_observe_only(self.manifest, self.capture), [])
        self.assertEqual(check_inventory(self.manifest), [])
        result = precheck(self.manifest, self.validation, self.opening, self.capture,
                          self.window, self.day, self.cutoff)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["eligible"])
        self.assertFalse(result["promotable"])

    def test_wrong_session_date_is_rejected(self):
        bad = dict(self.manifest, session_date=str(self.day.replace(day=24)))
        issues = check_identity(bad, self.validation, self.opening, self.capture,
                                self.window, self.day, self.cutoff)
        self.assertTrue(any("session_date" in e for e in issues))

    def test_cutoff_mismatch_is_rejected(self):
        bad = dict(self.manifest, snapshot_cutoff_utc=self.cutoff + 1)
        issues = check_identity(bad, self.validation, self.opening, self.capture,
                                self.window, self.day, self.cutoff)
        self.assertTrue(any("cutoff" in e for e in issues))

    def test_wrong_id_prefix_is_rejected(self):
        bad = dict(self.manifest,
                   snapshot_id=f"london0815_{self.day:%Y%m%d}_{self.cutoff + 1}_0001")
        issues = check_identity(bad, self.validation, self.opening, self.capture,
                                self.window, self.day, self.cutoff)
        self.assertTrue(any("prefijo" in e for e in issues))

    def test_entry_authorized_true_is_rejected(self):
        bad = dict(self.manifest, entry_authorized=True)
        issues = check_observe_only(bad, self.capture)
        self.assertTrue(issues)
        result = precheck(bad, self.validation, self.opening, self.capture,
                          self.window, self.day, self.cutoff)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["eligible"])

    def test_execution_key_is_rejected(self):
        bad = dict(self.manifest, order={"side": "BUY"})
        self.assertTrue(check_observe_only(bad, self.capture))

    def test_missing_or_extra_inventory_is_rejected(self):
        files = [e for e in self.manifest["files"] if e["path"] != "validation.json"]
        bad = dict(self.manifest, files=files, file_count=len(files))
        issues = check_inventory(bad)
        self.assertTrue(any("faltantes" in e for e in issues))

        extra = self.manifest["files"] + [_entry("instruments/EURUSD/extra.json")]
        bad2 = dict(self.manifest, files=extra, file_count=len(extra))
        issues2 = check_inventory(bad2)
        self.assertTrue(any("inesperadas" in e for e in issues2))

    def test_bad_digest_or_path_is_rejected(self):
        bad = dict(self.manifest,
                   files=[dict(self.manifest["files"][0], sha256="xyz")])
        bad["file_count"] = len(bad["files"])
        self.assertTrue(any("sha256 invalido" in e for e in check_inventory(bad)))

        bad2 = dict(self.manifest,
                    files=[dict(self.manifest["files"][0], path="/etc/passwd")])
        bad2["file_count"] = len(bad2["files"])
        self.assertTrue(any("ruta no segura" in e for e in check_inventory(bad2)))

    def test_precheck_is_never_promotable(self):
        result = precheck(self.manifest, self.validation, self.opening, self.capture,
                          self.window, self.day, self.cutoff)
        self.assertFalse(result["promotable"])
        self.assertEqual(result["engine_mode"], EXPECTED_MODE)
        self.assertFalse(result["entry_authorized"])


if __name__ == "__main__":
    unittest.main()