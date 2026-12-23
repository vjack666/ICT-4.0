# Fase 8 — ejecución y lectura de la prueba

**Modo:** `OBSERVE_ONLY_NO_ORDER` · `entry_authorized=false` · sin órdenes ni demo.
**Certificación:** `NOT_CERTIFIED`.
**Fecha:** 2026-12-22.

## Qué se ejecutó

- Captura: `03_DATOS_MERCADO/Snapshots/Local/fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json`.
- SHA-256: `04144f36e13faa362563dcdb49a0ec1277307047149d6f63cad0eb1c30a7f552`.
- Frames: D1 777, H4 4.665, H1 18.650, M15 74.593. Rango aproximado: 2023-12-17 → 2026-12-17 (etiquetas del bróker; UTC no certificado).
- Offset broker asumido: +2 h. No hay bid/ask secuenciado, volumen, calendario certificado ni tarifa de comisión acreditada.
- Modos:
  - `fase8_strict_60s`: exige primera cotización posterior al cierre M15 dentro de 60 s. Con datos M15 no hay ticks → 0 entradas.
  - `fase8_approx_next_m15_open`: entrada en el open de la siguiente vela M15 (puede ser hasta 15 min después). No es la ejecución estricta.
- Comparación: Fase 8 (strict/approx), `smc` swing 10, `smc` swing 2 y placebo aleatorio por dirección, con costes 7 USD/lot round trip + 0,1 pip por lado + 0,5 pip de spread asumido.
- Corrida completa: `python run_backtest.py --capture ... --offset-hours 2.0 --reps 10000`. La carpeta `quick/` conserva la corrida previa de 1.000 réplicas.

## Resultados (corrida completa, 10.000 réplicas bootstrap)

| Estrategia | Seleccionados | Resueltos | Ambiguos | Suma neto R | Media R | Win rate | PF | Max DD R | F5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Fase 8 strict 60 s | 2 | 0 | 0 | 0,000 | 0,000 | — | — | 0,00 | INCONCLUSO: faltan mínimos |
| Fase 8 approx next M15 open | 2 | 2 | 0 | +2,516 | +1,258 | 100% | ∞ | 0,00 | INCONCLUSO: n=2, 2 meses |
| SMC swing 10 | 124 | 122 | 0 | -97,952 | -0,803 | 12,3% | 0,061 | 96,82 | INCONCLUSO: incertidumbres |
| SMC swing 2 | 617 | 612 | 12 | +12,055 | +0,0197 | 44,1% | 1,034 | 23,54 | INCONCLUSO: incertidumbres |
| Placebo aleatorio | 124 | 102 | 9 | -46,296 | -0,454 | 29,4% | 0,486 | 52,51 | INCONCLUSO: incertidumbres |

Lectura:

- **La receta congelada Fase 8 no se puede evaluar como rentable.** La estricta no tiene entradas por falta de cotizaciones a 60 s; la aproximada solo produce 2 operaciones resueltas, con +2,516 R totales, insuficiente para F5 y no representativa.
- **SMC swing 2** tiene el mejor resultado bruto (+12,055 R, media +0,0197 R, PF 1,034), pero 12 ambiguos y 17 incertidumbres que pueden cambiar el resultado; F5 lo deja en INCONCLUSO. No es evidencia de ventaja.
- **SMC swing 10** y el placebo pierden; el placebo es negativo (-46,296 R). SMC swing 2 no demuebla al placebo en una muestra no certificada.
- No hay una variante que alcance el criterio F5 (30 operaciones resueltas, 6+ meses, cero incertidumbres que cambien el resultado). Por tanto, **no se demuestra que la estrategia sea más rentable para intradía** con estos datos.

## Bloqueos

- `BID_ASK_SECUENCIADO_AUSENTE`: se asume bid=OHLC y ask=bid+0,5 pip; no es cotización real.
- `UTC_HISTORICO_NO_CERTIFICADO`: offset fijo de 2 h; no se acredita conversión histórica.
- `CALENDARIO_SERVIDOR_NO_CERTIFICADO`: los días incompletos no se rellenan ni se clasifican como festivo.
- `COMISION_TARIFA_NO_ACCREDIDA`: 7 USD/lot es supuesto de laboratorio.
- `COTIZACION_A_60S_NO_DISPONIBLE_EN_DATOS_M15`: el modo estricto queda en 0 entradas.

Los huecos no se rellenan; no se clasifican como pérdida cero. Los resultados son de desarrollo, no OOS certificado ni muestra futura.

## Reproducir y verificar

```bat
cd runs
..\..\..\..\ICT 4.0\.venv\Scripts\python.exe run_backtest.py ^
  --capture "C:\Users\USUARIO\Desktop\ICT 4.0\03_DATOS_MERCADO\Snapshots\Local\fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e\velas.json" ^
  --offset-hours 2.0 --reps 10000
```

Pruebas de referencias adaptadas: 17/17 OK (`python -m unittest discover -s tests -v`).
Hashes: `sha256sum -c hashes.sha256` para los artefactos comiteables; `hashes_privados.sha256` para las salidas privadas.

## Salidas y privacidad

- Comiteables: código, `metrics.json`, `manifest.json`, este README y hashes de artefatos comiteables.
- Privadas (no en Git): `trades_*.csv` (contienen precios de entrada/salida), `quick/` y `__pycache__`. El `manifest.json` las lista como salidas locales; no se suben datos de mercado ni recibos al repositorio.
- No se modificaron los `.ref` originales; las adaptaciones están en `refs_adapted/` y `tools_ref/` con procedencia/hash.