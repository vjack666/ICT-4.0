---
name: ict-market-geometry
description: Use for ICT 4.0 chart, dashboard or replay changes involving BOS, CHoCH, FVG, market objects, or parity between the motor, historical test and UI. Not for authorizing trades or inventing strategy rules.
---

# ICT Market Geometry

Read [Contrato visual](../../CONTRATO_VISUAL_GRAFICOS.md) for the active shapes and [contract boundary](../../DISEÑO_DATOS_Y_BACKTEST.md) before onboarding a new data consumer.

- Search the project and authoritative documentation first. Reuse the pinned chart library and the sealed OHLC contract; do not add dependencies simply to get a new shape.
- The motor produces information; the chart only draws it. Bind a picture to capture ID, pair, timeframe, cutoff, row checksum, origin and first knowable close. Never draw a backdated event during replay.
- BOS/CHoCH are horizontal levels (different stroke). FVG is a rectangle with two exact prices and a lifetime. Replacing a CHoCH reference is not a new detection. Do not render long/short arrows for these concepts.
- For other objects, assign point, line, zone, event or time interval from their own contract. Do not activate planned objects or infer an entry from a geometry choice.
- Trace all active views and generated files before declaring closure. Test before appearance, on confirmation, while active and on invalidation or replacement. Check a real browser and repeat the same sealed input through backtest and the local viewer.
