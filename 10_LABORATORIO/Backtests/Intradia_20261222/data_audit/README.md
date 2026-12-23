# Data audit — EUR/USD M15 intraday pilot (2026-12-22)

**Scope.** Offline research only. `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.
No orders, demo, credentials, production, execution, P&L or gap fills.
This folder contains summaries, hashes and non-sensitive code — no market data,
receipts or private logs.

**Main input.** `fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e` (EURUSD, ForexClub-MT5 Demo Server,
source revision `b01f82ffe7a88887d7ed07e5580c5fac66e316f6`), file SHA-256
`04144f36e13faa362563dcdb49a0ec1277307047149d6f63cad0eb1c30a7f552`, 12,885,154 bytes.
M15: **74,593 bars**, 0
duplicate open epochs, monotonic=True,
gap groups=166, missing slots=30,602.
H1=18,650; H4=4,665;
D1=777.

## What was checked

- Metadata and hashes: every frame `row_sha256` matches SHA-256 of compact JSON
  rows; file SHA-256 is recorded. `capture_id` is not the file hash.
- Coverage: open-epoch grid, duplicates, monotonicity, expected/missing slots,
  gap groups, per-frame counts for all 9 snapshots.
- Time labels: 166/74,593 M15 rows have `closed_by_broker_epoch` equal to the
  next bar's open across a closure, not open+900. The other 74,427 are exact.
- Gaps: 166 groups, 30,602 missing slots. Classification: 156 with Saturday,
  9 intraday (including 3 single-day 24h holiday closures), 1 cross-day without
  Saturday. 148 x 48h weekends, 6 x 49h DST weekends, 2 x 73h extended holidays,
  3 x 24h single-day holidays, 1 x 26h cross-year, and 6 short intraday holes
  (7h, 30min, four 15min). No gap was filled.
- Cross-pair: 160 exact M15 gap boundaries shared by EURUSD/GBPUSD/USDJPY;
  3 EURUSD-only 15-min holes and 1 2025-04-18 hole shared only with USDJPY.
- Integrity: 0 OHLC failures; H1/H4/D1 are exact M15 resamples
  (18,650/18,650; 4,665/4,665; 777/777, 0 mismatches).
- Precision: 13,389 M15 price values carry 16-digit float repr artifacts, but
  0 differ from `round(x,5)` by more than 1e-12. Three valid zero-range bars.
- Bid/ask: **absent** in all 9 snapshots (only OHLC + two epochs).
- Commission: **absent**; 7 USD/lot is a lab assumption; 4 USD/lot was observed
  for other round trips in 2025-2026, not for the 9 Oct 2026 tramo.
- Clock: `historical_utc_conversion=NOT_CERTIFIED`; +7200s observed at the
  2026-12-17 capture, consistent with the tick epoch/cutoff but not extrapolated.

## Feasibility

**F5 minimum (30 resolved trades, 6+ distinct months, zero decision-changing
uncertainty): NOT FEASIBLE / BLOCKED.**
Documented technical counts: 26 confirmed / 40 invalidated / 33 no evidence over
three years (99 cases); 12-month audit 29 births, 10 confirmed, 7 invalidated,
12 no evidence. At ~10 confirmed per 12 months, six months imply about 5, far
below 30; at 26 per three years, about 4.3. The 08:00-11:00 New York filter can
only reduce the count. Zero uncertainty is impossible without certified UTC,
server calendar, sequential bid/ask and applicable commission.

**Chronological holdout / walk-forward: BLOCKED.**
The full 3-year file is inspected development, so a chronological split is
in-sample/leaky. The lower-bound file `fxc-203fafa9fc2c097ab1810899938b099bd7e3c34f4e36c9a182243604314aa725` is capped at 9,999 M15
bars (2026-07-24 to 2026-12-17, ~4.8 months / 6 distinct calendar months) and
overlaps the main file; it is not independent or certified. The 12/32/100-row
snapshots are development slices. No prospective block exists.

## Blockers and what is needed

1. **UTC histórico** — need a dated receipt from the same demo server/symbol with
   an independent UTC reference before/after each relevant transition, or a
   prospective clock log; fixed tzdata; no extrapolation of +2h.
2. **Calendario histórico** — need a dated server session/holiday/exception
   calendar, or tick evidence per closure; do not fill or infer closes.
3. **Bid/ask** — need ordered bid/ask ticks with timestamps/coverage for the same
   server/symbol/capture, including through stops/targets/time exits; no synthetic
   quotes or OHLC-derived execution prices.
4. **Comisión** — need a dated fee schedule/account receipt for the same demo
   account/symbol/period, including swap/financing; or a prospective receipt.
   Zero requires a justified receipt.
5. **Muestra cega / prospective block** — need a pre-registered 12-month historical
   block with zero overlap, or a prospective block starting after signing; sealed
   hashes, no peeking, fixed recipe, separate context/boundaries.
6. **Caveats** — 166 extended close labels; capture_id is not the file hash; a
   signed capture manifest is still needed for chain-of-custody.

## Reproduce

```bash
cd <repo>
"C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe" -X utf8 -m unittest -v   10_LABORATORIO/Backtests/Intradia_20261222/data_audit/tooling/test_audit_lib.py
"C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe" -X utf8   10_LABORATORIO/Backtests/Intradia_20261222/data_audit/tooling/run_audit.py   --root "C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local"   --out "10_LABORATORIO/Backtests/Intradia_20261222/data_audit"
```

Tests: 14 passed (DST winter/summer/transitions, ambiguous/nonexistent local
times, gap classification, exact/mismatch resample, precision artifacts, civil
grid, provider identity). The audit generator is deterministic except
`generated_at_utc`.

## Files

- `audit.json` — machine-readable checks, findings, feasibility, blockers, provenance.
- `coverage.csv` — 36 snapshot/frame coverage rows.
- `gaps.csv` — 166 main EURUSD M15 closure rows (no fills).
- `source_hashes.txt` — SHA-256 for snapshots, .ref sources, tooling and outputs.
- `README.md` — this file.
- `tooling/audit_lib.py`, `tooling/run_audit.py`, `tooling/test_audit_lib.py`,
  `tooling/PROVENANCE.md` — adapted .ref code, generator and tests.

## Verdict

**Blocked** for executable/OOS use and F5. The data is structurally coherent and
the gap inventory is reproducible, but historical UTC, server calendar,
sequential bid/ask and applicable commission are not certified. No eligible blind
block or prospective sample exists. Do not use this capture as OOS or as a
rentability estimate.
