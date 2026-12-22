"""ICT3 observational contract: four authorities, no execution keys, cutoff.

Adapter: adapters.ict3_contract (verbatim port of
04_MOTOR_TECNICO/Multitemporal/Fuentes_ICT3/ict3_contract.py.ref; stdlib only).
Tests are synthetic: no market data, no MT5, no orders.
"""

import unittest

from adapters.ict3_contract import (
    AUTHORITY_TIMEFRAMES,
    FORBIDDEN_KEYS,
    MODE,
    SCHEMA_VERSION,
    assert_valid,
    classify_wait,
    describe,
    validate,
)


def event(**overrides):
    base = {
        "event_id": "EV-1",
        "symbol": "EURUSD",
        "session_open": 1_700_000_000,
        "observed_at": 1_700_000_100,
        "state_time": 1_700_000_100,
        "accept_time": 1_700_000_120,
        "level_name": "PDH",
        "level": 1.1000,
        "direction": 1,
        "force": {"body_ratio": 0.5, "range": 0.0010},
        "link_state": "LINKED",
        "current_state": "RETESTING_POI",
        "retest_at": 1_700_000_200,
        "poi_candidates": ["zone-1"],
        "primary_poi": "zone-1",
        "transition_history": [{"from": "WAIT", "to": "RETESTING_POI",
                                "at": 1_700_000_120, "reason": "accept"}],
        "window_results": {"M15": "RETEST"},
        "observation_windows": [{"tf": "M15", "from": 1_700_000_000, "to": 1_700_000_900}],
        "pending_evidence": [],
        "wait_reason": "OBSERVATION_ONLY",
        "entry_authorized": False,
        "mode": MODE,
    }
    base.update(overrides)
    return base


def block(**event_overrides):
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": MODE,
        "authority_timeframes": list(AUTHORITY_TIMEFRAMES),
        "events": [event(**event_overrides)],
        "load": {
            "m5_loaded": False,
            "m1_loaded": False,
            "last_closed_m5": None,
            "last_closed_m1": None,
            "coverage": {"m5_bars_closed": 0, "m1_bars_closed": 0,
                         "m5_first_closed": None, "m1_first_closed": None,
                         "events_requested": 0},
            "load_reason": "NOT_USED_M15_AUTHORITY",
        },
    }


class TestIct3Contract(unittest.TestCase):
    def test_valid_block_has_zero_issues(self):
        self.assertEqual(validate(block(), cutoff=1_700_000_900), [])
        self.assertTrue(assert_valid(block(), cutoff=1_700_000_900))

    def test_four_authority_timeframes_required(self):
        self.assertEqual(tuple(AUTHORITY_TIMEFRAMES), ("D1", "H4", "H1", "M15"))
        bad = block()
        bad["authority_timeframes"] = ["D1", "H4", "H1"]
        self.assertTrue(any("perfil de autoridad" in e for e in validate(bad, cutoff=1)))

    def test_forbidden_execution_keys(self):
        bad = block()
        bad["events"][0]["order"] = {"side": "BUY"}
        issues = validate(bad, cutoff=1)
        self.assertTrue(any("clave prohibida" in e for e in issues))
        self.assertTrue(any("order" in e for e in issues))
        self.assertNotIn("order", FORBIDDEN_KEYS - {"order"})

    def test_entry_authorized_must_be_false(self):
        issues = validate(block(entry_authorized=True), cutoff=1)
        self.assertTrue(any("entry_authorized" in e and "false" in e for e in issues))

    def test_mode_must_be_observe_only(self):
        issues = validate(block(mode="LIVE_TRADING"), cutoff=1)
        self.assertTrue(any("politica inesperada" in e for e in issues))

    def test_timestamp_after_cutoff_rejected(self):
        issues = validate(block(observed_at=1_700_001_000), cutoff=1_700_000_900)
        self.assertTrue(any("posterior al corte" in e for e in issues))
        # Exactly at the cutoff is allowed.
        self.assertEqual(validate(block(observed_at=1_700_000_900), cutoff=1_700_000_900), [])

    def test_missing_required_field_rejected(self):
        bad = block()
        del bad["events"][0]["level"]
        self.assertTrue(any("campo ausente" in e for e in validate(bad, cutoff=1)))

    def test_load_coverage_required(self):
        bad = block()
        bad["load"]["coverage"] = {"m5_bars_closed": 0}
        self.assertTrue(any("ict3.load.coverage.m1_bars_closed" in e for e in validate(bad, cutoff=1)))

    def test_legacy_confirmation_fields_are_allowed(self):
        legacy = event(
            confirmation_state="M5_CONFIRMED",
            defense_at=1_700_000_300,
            m5_structure_kind="BOS",
            m5_structure_at=1_700_000_280,
            m1_structure_kind="CHOCH",
            m1_structure_at=1_700_000_290,
            stop_basis="STRUCTURE",
            stop_price=1.0990,
            stop_observed_at=1_700_000_295,
            target_policy_status="FIXED_2R",
            target_price=1.1020,
            target_liquidity=[{"kind": "PDH", "price": 1.1030,
                               "observed_at": 1_700_000_250}],
        )
        self.assertEqual(validate(block(**{k: v for k, v in legacy.items()
                                         if k not in ("event_id", "symbol")}),
                                cutoff=1_700_000_900), [])

    def test_classify_wait_states(self):
        plain = block(current_state="WAIT_FOR_CONFIRMATION")
        self.assertEqual(classify_wait(plain), "OBSERVATION_ONLY")
        waiting = block(current_state="ACCEPTED_BREAK_WAIT_RETEST",
                        pending_evidence=["RETEST_NOT_OBSERVED"])
        self.assertEqual(classify_wait(waiting), "SIN_RETEST")
        retest = block(current_state="RETESTING_POI")
        self.assertEqual(classify_wait(retest), "M15_RETEST_OBSERVED")
        missing = block(current_state="WAIT_FOR_CONFIRMATION")
        missing["load"]["load_reason"] = "LOWER_SOURCE_UNAVAILABLE"
        self.assertEqual(classify_wait(missing), "DATOS_AUSENTES")
        incomplete = block(current_state="WAIT_FOR_CONFIRMATION",
                          pending_evidence=["STOP_MISSING"])
        incomplete["load"]["load_reason"] = "M5_M1_LOADED"
        self.assertEqual(classify_wait(incomplete), "EVIDENCIA_INSUFICIENTE")

    def test_describe_is_json_ready_and_complete(self):
        doc = describe()
        self.assertEqual(doc["contract_version"], "1.0")
        self.assertEqual(doc["mode"], MODE)
        self.assertIn("order", doc["forbidden_keys"])
        self.assertEqual(len(doc["sections"]["ict3"]), 5)
        self.assertEqual(set(doc["wait_cases"]), {
            "M15_RETEST_OBSERVED", "OBSERVATION_ONLY", "SIN_RETEST",
            "DATOS_AUSENTES", "EVIDENCIA_INSUFICIENTE",
        })


if __name__ == "__main__":
    unittest.main()