# Prueba de rentabilidad intradía — protocolo 2026-12-22

**Rama:** `jarvis/intradia-rentabilidad-20261222` (sobre `f769b0c`).
**Modo:** investigación offline. `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`. Sin órdenes, demo, cuentas, credenciales, producción ni ejecución.
**Pregunta:** ¿la estrategia congelada de Fase 8 tiene media neta > 0 R por operación en una muestra ojuventud/no vista, comparada con el skill `smc` y un baseline, después de costes?

**Regla principal:** no pisar ni sobrescribir trabajo de GPT. Cada agente trabaja solo en sus artefactos/carpetas; si necesita asesoría, la pide por el canal correspondiente y no inventa respuesta de GPT.

## Reglas congeladas

- Receta: `DOCUMENTACION/10_LABORATORIO/PLAN_PILOTO_INTRADIA_EURUSD.md` y `DEFINICIONES_FASE8.md`.
- D1/H4/H1/M15; ventana de selección 08:00–11:00 Nueva York, lunes a viernes; máximo un intento diario; primera confirmación válida por caso; sin sustitución.
- Entrada: ask/bid posterior al cierre M15 + 0,1 pip adverso; stop estructural del H1 de toque ±1 pip; objetivo 2R; salida por tiempo 16:00 NY; sin parciales ni reentradas.
- Coste: comisión 7 USD/lot ida y vuelta (supuesto de laboratorio, no tarifa certificada) + 0,1 pip de deslizamiento por lado. El spread observado, si existe, ya incluye bid/ask; no duplicarlo.
- Sin mirar resultados para ajustar la receta. Cualquier cambio posterior exige versión nueva y fechas nuevas.
- Decisión F5: mínimo 30 operaciones resueltas, 6+ meses distintos, cero incertidumbres que puedan cambiar el resultado; bootstrap de semanas completas, 10.000 réplicas, semilla 4001, intervalo 95% (2,5/97,5). Si el intervalo incluye cero o faltan mínimos → inconcluso. Si el límite superior < 0 → desfavorable. Si límite inferior > 0 y controles superados → favorable preliminar (solo propone réplica independiente).

## Datos y límites

- Captura principal: `03_DATOS_MERCADO/Snapshots/Local/fxc-f0a0b17bae5f687f8f54db235663715c666945e4978c6c571a6c74cc7cdd456e/velas.json` (74.593 M15 EUR/USD; modo `OBSERVE_ONLY_NO_ORDER`, demo, `historical_utc_conversion=NOT_CERTIFIED`).
- No hay bid/ask secuenciado ni calendario histórico acreditado; la comisión del 9/10 no está probada. No inventar reloj, UTC, calendario ni precios. Si faltan, clasificar `SIN_EVIDENCIA`/`BLOQUEO`, no pérdida cero.
- El test anterior de 15.000 velas es desarrollo, no OOS. No reutilizarlo como prueba futura.
- No se suben datos de mercado, recibos, credenciales ni logs privados a Git. Solo resúmenes, hashes y artefactos no sensibles.

## Entregables por agente (sin commit/push)

- `data_audit/`: auditoría de datos, cobertura, huecos, UTC/calendario/bid-ask/comisión, viabilidad de OOS y bloqueos exactos.
- `runs/`: implementación/corrida de la receta congelada y comparación con `smc` (swing 10/2) y baseline; métricas, trazabilidad y hashes.
- `robustness/`: bootstrap, sensibilidad a costes, folds/placebo, auditoría de leakage y decisión F5.
- `REPORT_INTEGRADO.md` solo para el coordinador; los agentes no lo escriban.
- Cada agente devuelve: resumen, verdicto, archivos, métricas clave y bloqueos. No prometer rentabilidad; si no se puede demostrar, decirlo.