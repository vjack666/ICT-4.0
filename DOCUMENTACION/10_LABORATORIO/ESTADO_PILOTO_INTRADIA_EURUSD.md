# Estado de ejecución · Piloto intradía EUR/USD

Inicio de laboratorio: 17 de diciembre de 2026. Fuente de alcance: [plan original del PR #3](PLAN_PILOTO_INTRADIA_EURUSD.md). Este estado es independiente; el documento descargado se conserva byte a byte. No se habilitaron órdenes ni se modificó producción.

| Fase | Estado | Evidencia o siguiente acción |
|---|---|---|
| 0 · Referencia | **Verificada** | Clon limpio del commit público `720dc6e`: 89 pruebas y demostración EUR/USD reproducida. Corrida privada: 74.593 M15, 26 confirmados, 40 invalidados y 33 sin evidencia; mismo hash de estado, tres prefijos reconstruidos, reanudación y retroceso. Todo el histórico usado es de desarrollo, no una muestra nueva. |
| 1 · Reloj y cobertura | **Parcial** | Reloj civil con DST y cuadrícula Londres–NY de 16/20 cierres probados. Las velas preservan las marcas originales del bróker. Hay 166 bordes M15 sin constancia de calendario del servidor; no se etiquetan como cierres de mercado o velas perdidas. Los diagnósticos de seis intervalos de EUR/USD (cuatro sin ticks y dos no disponibles) no acreditan una cinta de cotizaciones ejecutables. Falta constancia fechada de desfase, sesiones del servidor, serie bid/ask ordenada y comisión. |
| 2 · Simulación | **Parcial, solo sintética** | Se validó un simulador puro con cotizaciones inventadas: un candidato por día, entrada posterior al BOS, lados bid/ask, stop, objetivo, cierre horario, costo explícito, ambigüedad y preservación del prefijo. Todavía no hay integración histórica del registro de candidatos e intentos ni una ejecución del piloto. |
| 3–5 · Congelado, muestra inédita y decisión | **No iniciadas** | No firmar una receta ni examinar resultados fuera de muestra antes de resolver los bloqueos. No se abrieron fechas nuevas. |

## Referencias recuperadas y cómo se usaron

- `session_schedule.py.ref` y `test_dst_conversion.py.ref`: conversión independiente por plaza y calendario civil. No reinstalan horarios de ICT 3.0.
- `test_phase_d_lineage.py.ref` y `test_no_lookahead.py.ref`: controles de identidad y causalidad que ya están adaptados en la suite. Se reutilizan, no se ejecutan ni se renombran los originales.
- `freshness.py.ref` y `test_manifest_sha256.py.ref`: criterios de corte, integridad y evidencia de origen. Se aplican a través de los comprobadores existentes de captura y memoria, no importando su lógica heredada de M5/M1 o publicación.
- Herramientas existentes: `auditar_replay.py`, `demo_publica.py`, `certificar_memoria.py`; se reutiliza el motor y la misma captura EUR/USD. Para bid/ask no se fabrican cotizaciones a partir del OHLC ni se convierten los diagnósticos de ticks en una fuente de ejecución.

Los recibos privados están bajo `10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/FASE0_1/` y no se publican. La cifra de 26 confirmaciones es técnica: no representa operaciones ni ganancias.

### Fuente que falta para desbloquear el tramo real

La [API de ticks de MetaQuotes](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) documenta datos bid/ask y su convención de UTC, pero no acredita cómo se sellaron las etiquetas históricas de esta captura ni su cobertura. [El horario de sesiones de MetaQuotes](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade) está indexado por día de la semana, no por fecha histórica. Y la [guía general de Libertex](https://cs.libertex.org/en/articles/17172653-what-is-a-swap-and-how-is-it-charged) sobre el reloj de MT5 no identifica cada tramo de este servidor demo. El siguiente insumo es un recibo fechado del mismo servidor que permita comparar un tramo ya inspeccionado a ambos lados de un cambio de hora, junto con una serie bid/ask y su tarifa acreditada. No se reemplaza por la regla genérica.
