# Recibo — D/E regla preapertura corregida (2026-12-22) · Hermes Default · t_499438ee

**Estado:** PASS técnico de la regla corregida sobre la proyección/manifiesto. Habilita una prueba acotada; **no** es validación histórica ni certificación. La ablación histórica D/E completa sigue bloqueada por el paquete congelado de extremos y los casos H4 con referencia; no se ejecuta ni se marca como hecha. No se certifica H4 ni se aceptan V01/V02/V08. E2 no se re-ejecuta.

## 1. Síntoma y causa corregida

- Síntoma: el filtro anterior exigía que el registro del cruce (D) o de la zona (E) existiera antes de abrir; produjo 0/469 y 0/594.
- Causa: el cruce se identifica en el cierre de su vela; exigir su resultado antes de que ocurra es una imposibilidad lógica. La vela de cruce y el evento son el corte causal, no insumo previo. Lo que debe ser previo es la identidad y la disponibilidad real de frontera, protector, tramo y vínculos pertinentes.
- Corrección mínima: clasificar por `at` (corte de creación del nodo), no por `start_time`/`end_time`; excluir empates y posteriores del conjunto previo; identificar el cruce y su resultado en su corte causal. Para E, usar el `cut` del FVG (cierre de la tercera vela) y respetar las velas de origen y la fecha de disponibilidad de cada FVG; no imponer la misma apertura que D.
- Los conteos 0/469 y 0/594 **no se declaran falsos**: se conservan como salida del filtro anterior y se reclasifican como control negativo de ese filtro.

## 2. D — denominadores y prueba

- Eventos BOS/CHOCH: **469** (A 123, B 123, C 113, D 110).
- Pasa la regla corregida (cruce causal + núcleo previo antes): **419/469**.
- Variante estricta con `h4_previous_authority` antes (si está presente): **409/469**.
- Filtro anterior (exigía cruce antes): **0/469** (control negativo del filtro anterior, no resultado histórico).
- Rechazo por núcleo (empate/posterior/no almacenado/falta protector): **50**; causas: `{"h4_target:tie": 50, "h4_leg:tie": 50}`.
- Vela de cruce (corte causal): evento `event_candle` 469/469; antes 0, empate 0, después 0, no almacenado 0. El `event_candle` es el corte causal (CANDLE con `at == at_evento`), no un fallo.

| método | total | pass corregida | pass estricta prev_auth | filtro anterior |
|---|---|---|---|---|
| A | 123 | 107 | 102 | 0 |
| B | 123 | 107 | 102 | 0 |
| C | 113 | 104 | 104 | 0 |
| D | 110 | 101 | 101 | 0 |

Casos trazables (referencias locales; sin precios):

| caso | método | evento | at | apertura | cruce | núcleo | pass D | filtro anterior |
|---|---|---|---|---|---|---|---|---|
| paso | A `GBPUSD:H4:A:bar:1705363200:CANDLE:authority:29` | 1705377600 | 1705363200 | event_candle | ok | sí | no |
| control negativo | A `GBPUSD:H4:A:bar:1704355200:CANDLE:authority:2` | 1704369600 | 1704355200 | event_candle | no: h4_target:tie; h4_leg:tie | no | no |

El caso de paso tiene frontera, tramo y protector antes de la apertura; el cruce queda en el cierre (corte causal). El control negativo tiene objetivo y tramo en empate al abrir, así que la regla corregida lo rechaza por ese empate, no por el cruce posterior. Ese es el punto que separa la regla corregida del filtro anterior.

## 3. E — denominadores y prueba

- Zonas FVG: **594/594**; pass corregida **594/594**.
- Con 3 anclas: 567; con 7 aristas (anclas alternativas): 27.
- Empates: {"h4_zone_candle": 594, "h4_zone_bos": 27}; antes: {"h4_zone_first": 594, "h4_zone_middle": 594, "h4_zone_end": 27, "h4_zone_leg": 27, "h4_zone_start": 27}.
- Después/no almacenado/ambiguo: 0.
- Manifiesto vs proyección: filas 594, aristas 1890, faltantes 0, mismatch 0, at mismatch 0.

E2 sellado (no re-ejecutado): 594 episodios, 547 evaluables, 47 excluidos, 9 parejas; decisión `INCONCLUSA_POR_TAMANO_PILOTO`. Separación de toces: anterior a confirmación 0, empate en birth 86, posterior 497, sin visita 11 (suma 594).

Caso trazable E y controles negativos:

| caso | tipo | id/desenlace | touch | birth | resultado |
|---|---|---|---|---|---|
| trazable | zona FVG | `GBPUSD:H4:A:bar:1704211200:CANDLE:fvg` | — | 1704225600 | PASS |
| control negativo | control_negativo_lado_incerto_empate | `GBPUSD:H4:A:bar:1710878400:CANDLE:fvg` / LADO_INCIERTO | 1710892800 | 1710892800 | REJECT (no evaluable) |
| control negativo | control_negativo_sin_visita | `GBPUSD:H4:A:bar:1738584000:CANDLE:fvg` / SIN_VISITA_BLOQUE | None | 1738598400 | REJECT (no evaluable) |
| sintético | ancla middle posterior | — | — | 1704225600 | REJECT (single={'h4_zone_candle': 'tie', 'h4_zone_first': 'before', 'h4_zone_middle': 'after'}) |

El caso trazable tiene first/middle antes del cut y la vela en empate causal. Los controles reales son un LADO_INCIERTO con toce en empate de birth y un SIN_VISITA_BLOQUE sin toce: ambos quedan excluidos por la regla de medición, no por falta de ancla. El sintético con middle posterior prueba que la regla de anclas rechaza un ancla posterior; no es un dato real.

## 4. Controles sintéticos y comprobaciones

- D sintético con frontera posterior: rechaza (causas: ['h4_target:after']).
- E sintético con middle posterior: rechaza (single={'h4_zone_candle': 'tie', 'h4_zone_first': 'before', 'h4_zone_middle': 'after'}).
- Comprobaciones: replay=OK, manifiesto_e=OK, e2_episodios=OK, d_total_469=OK, d_pass_419=OK, d_old_0=OK, e_total_594=OK, e_pass_594=OK, e2_separation_sum=OK, e2_control_594_547_47_9=OK, e_manifiesto_proyeccion=OK, synthetic_d_rechaza=OK, synthetic_e_rechaza=OK

## 5. Paso concreto para Jarvis y criterio de aceptación

1. Construir `manifiesto_D_E_corregido` a partir de la proyección V2 (SHA `0b26333e…`) y del manifiesto E corregido (SHA `52fac230…`), una fila por evento D o zona E, con: par, fuente, versión, id de registro, `at` de creación, `opening`/`cut` del corte causal, id de frontera/protector/tramo o anclas, y `strictly_before_causal_cut` por relación.
2. Aplicar la regla de este recibo: D cruce CANDLE con `at == at_evento` y núcleo (target/leg/>=1 protector) antes de `opening`; E vela CANDLE con `at == cut` y first/middle antes de `cut`. Empates y posteriores del conjunto previo se excluyen y se reportan aparte.
3. Ejecutar la prueba acotada sobre una muestra congelada (por ejemplo, 50 eventos D y 50 zonas E, con semilla y lista pública), sin abrir reservas ni motor, y reportar denominadores por método y por zona, los casos trazables y los controles negativos.

**Criterio de aceptación:** ≥1 caso trazable por D y por E con todos los campos; 0 empates/posteriores admitidos en el conjunto previo; reproducibilidad con SHA; y los controles negativos (D empate de objetivo/tramo; E toce en empate de birth o sin visita; sintético de ancla posterior) rechazados. Si se cumple, habilita una prueba acotada; no valida el histórico ni certifica H4.

## 6. Límites y escrituras

Solo lectura sobre fuentes locales autorizadas; escrituras solo en `d_e_regla_corregida_20261222/`. No se tocó motor, producción, reservas, MT5, permisos, SOUL ni otras tarjetas. No se re-ejecutó E2 ni se recalcularon desenlaces. No se certifica H4 ni se aceptan V01/V02/V08. G e I permanecen separados.

## 7. Trabajo concurrente y relevo

- Tablero: `t_653e398d` en triage con `current_run_id=None` y sin ejecuciones; `t_b73a35b7` en todo sin ejecuciones (padre en triage); `t_d759e58d`, `t_7973709d` y `t_2c79d598` cerrados. Sin proceso Jarvis activo; los procesos Hermes observados son la CLI/daemon, no ejecuciones de tablero.
- Conclusión: no hay trabajo concurrente ajeno; la única ejecución es este run 59. Un relevo de la prueba acotada a Jarvis (titular original) es seguro por concurrencia. No se ejecuta ni se cambia ninguna otra tarjeta en esta entrega; el objetivo principal permanece en Triage.

Fin del recibo.
