# Robustez y auditoría de la prueba de 15.000 barras

**Modo:** `RESEARCH_ONLY_NO_ORDER` · `entry_authorized=false` · sin órdenes ni demo.
**Fecha:** 2026-12-22.
**Alcance:** la prueba de 15.000 barras del harness de skills y el protocolo Fase 8; no valida la nueva estrategia intradía.

## Qué se ejecutó

- Entrada: `10_LABORATORIO/Externos/Skills/reports/trades_variants.csv` (1.181 operaciones; 351 referencia, 283 swing 10, 547 swing 2) y `skill_vs_ict4_20261221.json`.
- Snapshot: `.../03_DATOS_MERCADO/Snapshots/Local/fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json`, 15.000 M15, SHA-256 `04144f36e13faa362563dcdb49a0ec1277307047149d6f63cad0eb1c30a7f552`.
- Bootstrap semanal: 10.000 réplicas, seed 4001, semanas NY completas (Mon-Sun), estadístico suma R / operaciones, CI 95% percentil.
- Costos: comisión 0/7/14 USD por lot round trip, slippage 0,1/0,2/0,5 pip por lado, spread 0/0,5/1 pip por lado (27 escenarios). El CSV de 15k ya está neto de 7 USD y 0,1 pip/lado; la sensibilidad parte de ahí y no duplica costos.
- Folds: 48 configuraciones (swing 2/5/10, ATR 1/1,5/2, RR 1/1,5/2/3, max 100 barras, coste 0,7 pip + 0,1 slippage).
- Placebo/random: 100 réplicas de señal aleatoria (la corrida de 500 no terminó en la ventana disponible); leakage por checkpoints; una posición/uno intento; múltiples pruebas (Bonferroni/Holm).
- Tests de referencias adaptadas: **26/26 OK** (24 de `.ref` + 2 de regresión de costos).

## Resultados

### Auditoría del 15k

`audit_existing.json`: **BLOCKED_FOR_F5**.

- PASS: conteos CSV/reporte, recálculo de métricas, razones, duplicados, nulos, consistencia PnL, metadatos vs snapshot, supuestos de ejecución documentados.
- FAIL: `protocol_compliance` por ser desarrollo y no OOS, sin filtro de sesión 08:00-11:00 NY, sin máximo un intento/día, la referencia reducida no es Fase 8 completo, el motor `smc` no es la receta congelada, y faltan bid/ask/calendario/comisión certificados.
- WARN: 34 huecos M15 > 15 min (192 barras en los ejemplos); no se rellenan.
- El 15k es una prueba de humo del harness, no OOS ni la receta Fase 8.

### Bootstrap semanal (10.000, seed 4001)

| Variante | Operaciones cubiertas | Media R observada | CI 95% | Incluye 0 |
|---|---:|---:|---|---|
| `skill_tuned_swing_2` | 521 | +0,1847 | +0,0861 a +0,2853 | No |
| `skill_default_swing_10` | 274 | -0,9240 | -0,9998 a -0,8449 | No |
| `ict4_reference_window_2_fvg` | 339 | -0,1546 | -0,3020 a +0,0003 | Sí (borde) |

El swing 2 es positivo y su CI excluye 0, pero fue seleccionado/ajustado en el mismo desarrollo; no es confirmatorio. El swing 10 pierde con precisión alta; la referencia incluye 0 en el borde.

### Costos

Escenario base 7 USD / 0,1 slippage / 0 spread: **-201,16 R totales**, media -0,1703, PF 0,779, win 31,16%, DD 264,12 R. Todas las combinaciones probadas quedan negativas:

| Comisión | Slippage | Spread | Total R | Media R |
|---:|---:|---:|---:|---:|
| 0 | 0,1 | 0 | -89,78 | -0,0760 |
| 7 | 0,1 | 0 | -201,16 | -0,1703 |
| 14 | 0,1 | 0 | -312,55 | -0,2646 |
| 7 | 0,1 | 0,5 | -360,28 | -0,3051 |
| 7 | 0,1 | 1,0 | -519,40 | -0,4398 |

La comisión y el spread empeoran el resultado; incluso con comisión 0 el total es negativo. Este resultado es de la prueba de 15k, no de la muestra intradía.

### Folds

- 48 configuraciones; 11 con media R positiva.
- Mejor fold: swing 2 / ATR 2,0 / RR 1,5 → +0,3030 R, +138,48 R.
- Config congelada: swing 2 / ATR 1,5 / RR 2,0 → +0,1944 R, +106,32 R.
- Swing 10: -0,9189 R; referencia reducida: -0,1351 R.
- La mejor fold es el máximo de 48 estimaciones ruidosas; no es tuning ni selección. El grid es exploratorio y sufre selección múltiple.

### Múltiples pruebas

- 52 pruebas usadas (3 variantes + 48 folds, deduplicadas en la lógica del harness).
- Bonferroni α = 0,0009615.
- Holm ajustado: swing 10 = 0,000000; swing 2 = 0,005576; referencia = 0,077356.
- p nominal swing 2 = 0,002788; swing 10 = 0; referencia = 0,077356.
- El swing 2 no sobrevive a Bonferroni; su significancia es nominal/Holm y está contaminada por el ajuste previo. La referencia no es significativa. No hay confirmación.

### Una posición / un intento

`one_position_one_attempt.json`: **FAIL_PROTOCOL_DEVIATION**.

- Una posición: OK (0 solapamientos en todas las variantes).
- Un intento por día: falla; máximo 5-6 operaciones/día y 85-152 días con más de una; 83-87% de las operaciones fuera de 08:00-11:00 NY; 4-15 operaciones de fin de semana.
- El harness de 15k no implementa las reglas congeladas; es una desviación de protocolo, no un resultado de rentabilidad.

### Placebo / leakage

**Placebo (100 réplicas, seed 4001):** `placebo/placebo.json`.

- `skill_tuned_swing_2`: observada +0,1944 R; nula -0,1207 (IC -0,2439 a -0,0282); p bilateral 0,1188; p unilateral positivo 0,0099. El promedio está por encima de la nula, pero el p bilateral no es significativo a 5% y el ajuste previo sigue presente.
- `skill_default_swing_10`: observada -0,9189; nula -0,1132; p bilateral 0,0099 (peor que la nula); sin ventaja.
- `ict4_reference_window_2_fvg`: observada -0,1351; nula -0,1260; p bilateral 0,4752; sin diferencia.
- Shuffle de orden: la DD observada del swing 2 es 20,79 R frente a p95 nula 27,42 R; el PF observado es idéntico al p95 (1,3056). No hay evidencia de una estructura temporal de ganancia; el PF es una propiedad marginal de los R.
- El placebo no cure selección, datos ni ejecución; es un control de señal aleatoria.

**Leakage:** `leakage/leakage.json`, verdict **FAIL_WITH_GAPS** (no es un PASS limpio).

- Prefijo: 15 diferencias entre regeneración completa y troncada (6 swing 2, 9 swing 10), con diferencias aisladas en barras como 996/2998/5996 y 1984/2977; el ATR no tiene errores (PASS). Estas diferencias deben diagnosticarse antes de usar el 15k como evidencia; pueden ser ventana caliente/rolling, no necesariamente lookahead, pero el harness no las distingue.
- Reconstrucción de operaciones: 349 errores (191 swing 2, 100 referencia, 58 swing 10): 184 PnL/R y 165 stop/target. Hay 0 solapamientos. El fallo no es de una sola barra; afecta la reconstrucción estricta.
- ATR: PASS, 0 errores.
- Huecos: 34 > 15 min; 48 operaciones cruzan al menos un hueco. El veredicto es FAIL_WITH_GAPS porque las operaciones que cruzan huecos no tienen evidencia cerrada en el snapshot; no se rellenan.
- Los labels UTC son broker epochs; `historical_utc_conversion=NOT_CERTIFIED`.

Conclusión: el 15k no es una base limpia para F5. El harness detecta problemas; no los borra.

## Lecciones y límites

1. **El 15k no es OOS**: es la cola de una captura de desarrollo; no se puede usar como muestra futura.
2. **Fase 8 completo no está probado**: la referencia del 15k es reducida (M15 pivot/FVG), no D1/H4/H1/M15.
3. **Costos**: el modelo de 15k incluye 7 USD + 0,1 pip/lado; la sensibilidad es incremental. Faltan tarifa real y bid/ask.
4. **Folds**: 48 configuraciones y 11 positivas; el máximo es sesgado; no se ajustó nada para la decisión.
5. **Bootstrap**: semanas completas, pero las semanas parciales al inicio/fin se excluyen; 26-30 operaciones caen en semanas parciales. No es una muestra prospectiva.
6. **Datos**: 166 grupos de hueco, 30.602 slots faltantes; 34 huecos > 15 min; no se rellenan. UTC histórico no certificado.
7. **Múltiples pruebas**: 52 pruebas; Bonferroni/Holm no corrigen el problema de datos/ejecución; el swing 2 no sobrevive a Bonferroni.
8. **Placebo/leakage**: el placebo de 100 réplicas no muestra ventaja robusta (p bilateral 0,1188 para swing 2); el leakage es FAIL_WITH_GAPS por 15 diferencias de prefijo, 349 errores de reconstrucción y 48 operaciones que cruzan huecos. No es una base limpia para F5.

## Archivos

- `robustness.py` — harness reutilizable (audit, bootstrap, cost, folds, placebo, leakage, one-attempt, multiple-testing).
- `PROVENANCE.md` — procedencia de `.ref`, adaptaciones y hashes.
- `tests/test_adapted_refs.py` — 24 pruebas de detectores/lineaje/lookahead.
- `results_existing_15k/audit_existing.json`
- `results_existing_15k/bootstrap/bootstrap.json` y `bootstrap_replicas_*.csv`
- `results_existing_15k/cost/cost_sensitivity.csv` y `.json`
- `results_existing_15k/folds/folds.csv` y `.json`
- `results_existing_15k/one_position_one_attempt/one_position_one_attempt.json`
- `results_existing_15k/multiple_testing/multiple_testing.json`
- `results_existing_15k/placebo/placebo.json` y `placebo_replicas.csv` (100 réplicas)
- `results_existing_15k/leakage/leakage.json` (FAIL_WITH_GAPS)

## Reproducir

```bash
cd 10_LABORATORIO/Backtests/Intradia_20261222
PY="C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe"

# Auditoría
$PY robustness/robustness.py audit \
  --report "../../Externos/Skills/reports/skill_vs_ict4_20261221.json" \
  --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --snapshot "C:/Users/USUARIO/Desktop/ICT 4.0/03_DATOS_MERCADO/Snapshots/Local/fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json" \
  --bars 15000 --out robustness/results_existing_15k

# Bootstrap y costos
$PY robustness/robustness.py bootstrap \
  --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --snapshot ".../velas.json" --bars 15000 \
  --out robustness/results_existing_15k --replicas 10000 --seed 4001
$PY robustness/robustness.py cost \
  --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --snapshot ".../velas.json" --bars 15000 \
  --out robustness/results_existing_15k --replicas 10000 --seed 4001

# Folds, placebo, leakage, una posición y múltiples pruebas
$PY robustness/robustness.py folds --snapshot ".../velas.json" --bars 15000 \
  --tool "../../Externos/Skills/tools/run_skill_backtest.py" \
  --out robustness/results_existing_15k
$PY robustness/robustness.py placebo --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --snapshot ".../velas.json" --bars 15000 \
  --out robustness/results_existing_15k
$PY robustness/robustness.py leakage --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --snapshot ".../velas.json" --bars 15000 \
  --out robustness/results_existing_15k
$PY robustness/robustness.py one-attempt --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --out robustness/results_existing_15k
$PY robustness/robustness.py multiple-testing --trades "../../Externos/Skills/reports/trades_variants.csv" \
  --out robustness/results_existing_15k

# Tests
$PY -m unittest discover -s robustness/tests -v
```

Nota: `all` ejecuta todo en secuencia y puede superar varios minutos; para reproducir una parte usa el comando correspondiente. El nuevo estudio intradía debe reejecutarse con sus propios `--trades`, `--snapshot` y `--report`; este harness no reutiliza el 15k como OOS.