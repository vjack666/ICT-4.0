# Matriz de cierre — 26 casillas · Experimentos A–I

**Encargo:** t_653e398d · **Revisión:** `2ad1af2942831d12929157c3c65d4c511c3e26be` (cambio documental sobre `855263f`) · **Entrega:** `Hermes_AI/`
**Leyenda de resultado:** favorable · negativo · inconcluso · bloqueado · fuera de alcance. **Ninguna casilla se marca aprobada por haber terminado los bloques anteriores.**
**Estados metodológicos:** ejecutado · parcialmente ejecutado · no ejecutado (bloqueado) · no ejecutado (abstención) · fuera de alcance.

## 0. Resumen

| Bloque | Casillas | Ejecutado | Parcial | No ejecutado | Fuera de alcance |
|---|---|---|---|---|---|
| A · Memoria y linaje | 1, 19 | — | 1, 19 | — | — |
| B · Nivel, rol y evento | 2–5 | 2 | 3, 4, 5 | — | — |
| C · Primera visita | 6, 20 | 6, 20 (censo OHLC) | — | — | — |
| D · Aporte de herramientas | 7–9 | — | 7, 8, 9 | — | — |
| E · FVG y Fibonacci | 10–13 | — | 10, 11, 12, 13 | — | — |
| F · Censo M15→H4 | 17 | — | — | 17 | — |
| G · Descubrimiento ciego | 18 | — | — | 18 | — |
| H · Autoridad H4 | 14–16 | — | 14, 15, 16 | — | — |
| I · Utilidad del contexto | 22–26 | — | 22, 23, 24, 25, 26 | — | — |
| Reserva de alcance | 21 | — | — | — | 21 |

**Ejecutado con resultado propio:** casilla 2 (identidad de niveles), el censo de datos B (27/27) para las casillas 2–5 y el **censo C con OHLC de vela** (512 ventanas, 507 con primera visita, 486 empates, 11.226 entradas, 216.429 comprobaciones de verificación sin fallo) para las casillas 6 y 20. **Parcial:** 1 y 19 (inventario de linajes y testigo, sin cerrar la cadena ni la autoridad) y 3, 4 y 5 (controles de datos B3–B5 y censo B, sin la matriz de casos ni la inversión real del motor; el contacto físico queda no verificable por falta de OHLC). **Controles técnicos ejecutados en esta reanudación:** D (30/30), E (16/16), H (17/17) e I (5/5) sobre EUR/USD H4/sintético, más D-H4 6/6, E1 5/5, H 14/14 e I 4/4 sobre GBPUSD V2 (I concluye INCONCLUSO por diferencia <20 pp), sin aceptación histórica; casilla 13 (E2) queda ejecutada como piloto: 2.376 variantes / 594 zonas únicas, 547 evaluables / 47 excluidos, 9 parejas y decisión INCONCLUSA_POR_TAMANO_PILOTO (global +11,11 pp; IC95 −37,59 a 59,81; McNemar exacto p=1,0; 9 << 193 por sentido y periodo). Casillas 10 y 12 tienen E1 5/5 técnico (380 dentro, 884 solapada, 1.112 fuera; 0 anclas competidoras). Casilla 11 tiene episodios E2: 547 evaluables y 47 excluidos con la definición corregida (incluye TRAVESIA_INMEDIATA). La comparación histórica de 10–13 sigue no concluyente por tamaño y por el bloque de diseño/replica con 3 parejas; no se certifica H4. El experimento histórico de las casillas 7–9, 14–16 y 22–26 sigue no ejecutado por las dependencias y límites de §13. El resto no se ejecutó en esta sesión; cada uno lleva una dependencia o abstención concreta, no una aprobación por haber terminado los bloques anteriores. Además, la validación de la especificación de identidad, roles y ciclo de vida (§2b) pasa 43/43 fixtures y 23/23 checks sobre V1: es un contrato técnico para las casillas 2–5, no un resultado histórico ni una certificación.

## 1. A · Memoria y linaje (casillas 1 y 19)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 1 · Grafo completo, sin saltos | Auditoría A (`855263f`): reconstrucción 2.099/2.108 H4 desde M15; 6 consultas H4→H1; 3 cortes truncados 3/3; matrices D1→H4 y H1→M15 | Inventario de linajes en V1 GBPUSD (296.315 eventos) y de proyecciones en V2 (12.448 filas); comprobación de resolución de `parent_id`; comprobación delimitada del almacén de 234 cortes H4 EUR/USD recuperado por Dot (`entradas_aprobadas/MSG_V2_H4.sqlite3`, SHA `fc9406ab49071be3…`): 234/234 filas, 807 nodos, 1.630 enlaces, 11 unknown, 0 unresolved, 0 extremos faltantes, 0 causal errors, sin GBPUSD ni el testigo; 57/57 PASS | 36.411 eventos con padre; 0 no resueltos; **0 enlaces entre marcos distintos**; V2 tiene 0/12.448 filas con `nodos`/`enlaces`; el paquete 234 coincide con el recibo de la Auditoría A (SHA y recuentos) | La cadena completa D1→H4→H1→M15 **no está demostrada**; V1 guarda contexto por snapshot en el nacimiento de escenario, no aristas; el almacén 234 es EUR/USD H4 y no sustituye la cadena GBP/USD | Inventario completo para estos dos almacenes; el grafo de 234 cortes ya está verificado en su propio alcance EUR/USD; la cadena GBP/USD sigue como límite explícita, no como ausencia | `01_inventario_msg_v1_v2.md` §3b; `scripts/verificar_almacen_234.py`; `recibos/verificacion_almacen_234.txt` (57/57); consultas SQLite read-only; SHA V1 `00493f40…`; SHA V2 en `recibos/hashes_arranque.json` | 36.411 enlaces intra-marco (D1 53, H1 6.842, H4 1.574, M15 27.942); 0 inter-marco; 0 indeterminados de resolución. El paquete 234 añade 234 cortes, 807 nodos y 1.630 enlaces H4→H4 con 0 extremos faltantes. Excluido: GBP/USD y el paquete privado de la nube (no local) | **Parcial**: paquete EUR/USD H4 verificado; **inconcluso** para la cadena GBP/USD; **negativo** para «V1 guarda enlaces padre entre temporalidades» | Almacén 234 verificado para EUR/USD; faltan GBP/USD con enlaces y la comprobación con prefijo truncado sobre la revisión efectiva |
| 19 · Testigo H1 GBP/USD (Dot) | Recibo `contraste_local_testigo_v1.json` + velas M15/H1 del almacén V1 | Reproducción de creación y sustitución; búsqueda de interacción posterior; reconstrucción del barrido desde velas; comprobación de la interacción en V2: 12.448 proyecciones GBPUSD, 0 con el ID del testigo, 0 con nodos/enlaces; el nivel 1.27598 aparece en 34 proyecciones H4 sin grafo; el almacén 234 tampoco contiene GBPUSD ni el ID | seq 3610 creación (2024-01-02T13:00Z, padre SWING `770d529a…`, 1.27598, BSL) y seq 3972 `SUSTITUIDA` (2024-01-03T13:00Z); **0 eventos posteriores**; 5 velas M15 del 05-01 17:00–18:00Z y vela H1 seq 4790 con cierre 1.27519 | Alta y sustitución confirmados; barrido posterior **no** registrado en el rol (carencia de V1, no prueba de no contacto); en V2 la interacción queda **sin verificar** (no ausencia), porque no hay eventos/nodos comparable | Testigo reproducible en V1; interacción no verificable en V2 local (sin grafo) | `01_inventario_msg_v1_v2.md` §3 y §3b; recibo y SHA verificados; `scripts/verificar_almacen_234.py` (57/57) | 2 eventos del id; 0 posteriores; 5 velas M15 + 1 vela H1 del intervalo; OHLC del bróker solo en el recibo (V1 no guarda OHLC); 0/12.448 V2 con el id y 0/12.448 con grafo | **Parcial**: testigo y carencia confirmados; interacción en V2 **sin verificar** | V2 con nodos/enlaces o la adaptación de consulta existente, sin fusionar por precio |

## 2. B · Identidad y vida de los niveles (casillas 2–5)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 2 · Nivel, rol y evento | V1 GBPUSD (296.315 eventos); Auditoría A (sustitución de referencia activa) | Prueba de identidad: objetos creados por precio, tipos y sustituciones; retención de historial | 24.770 LIQUIDEZ, 20.374 FVG, 2.675 OB creados; **6.199 precios compartidos por >1 objeto**; 11.945 estados SUSTITUIDA; 51.385 objetos con >1 evento de cualquier tipo (incluye SWING/STRUCTURE/SCENARIO) | Los identificadores originales y los roles coexisten; no hay fusión por precio en este almacén | Prueba técnica ejecutada; no es el censo completo de liquidez de las casillas 2–5 | Consultas SQL read-only sobre el almacén V1; recuentos en esta matriz | 24.770+20.374+2.675 objetos; 6.199 niveles multi-origen; 0 fusiones detectadas. Excluido: comprobación por sentido, límites, huecos y orden de procesamiento | **Favorable (técnica)** a la regla «no fusionar por precio» en este almacén; la validación de la especificación (§2b) respalda el contrato, no añade un resultado histórico | Censo por rol y evento (3–5) sobre el mismo inventario |
| 3 · Disponibilidad de cada rol | V1 (`available_at`/`origin_time`/`source_open`) | Control de datos B3: 47.819 creaciones de objetos por escala y rol; 0 con `available_at <= origin_time`; 12 combinaciones frame/rol; mediana de retraso D1 432.000 s, H1 10.800 s, H4 43.200 s, M15 2.700 s | No hay resultado histórico de disponibilidad por caso | Parcialmente ejecutado (control de datos) | `scripts/controles_b_datos.py`; `recibos/controles_b_datos.json`; 39/39 PASS en `verificar_cierre.py` | 47.819 creaciones; 0 sin retraso; 12 celdas frame/rol. Excluido: matriz de casos límite, ambos sentidos y las cuatro escalas con escenarios históricos | Parcial: la distribución de disponibilidad en V1 está medida; no se demostró la disponibilidad por caso ni la vigencia del rol | **Parcial**: control de datos, no el censo histórico | Matriz de casos por rol/escala y límites |
| 4 · Secuencia de contactos | Auditoría A (testigo y sustitución); V1 (estados) | Control de datos B4: 107.985 estados en 47.675 objetos; 0 estados sin creación; 20.172 objetos multi-estado; cadena canónica ACTIVE→TOCADO→MITAD→MITIGADO→INVALIDADO y transiciones de sustitución/rotura; 18.619 objetos con empates de disponibilidad | La secuencia de estados es consistente; los contactos físicos no se han reconstruido por caso | Parcialmente ejecutado (control de estados) | `scripts/controles_b_datos.py`; `recibos/controles_b_datos.json`; 39/39 PASS | 107.985 estados; 47.675 objetos; 20.172 multi-estado; 0 huérfanos. Excluido: secuencia de toque/salto/barrido/ruptura por caso y foto congelada | Parcial: integridad de la máquina de estados; no es secuencia de contactos | **Parcial**: control de estados, no la secuencia de contactos | C (foto y primer contacto) y reglas de contacto |
| 5 · Inversión del orden de procesamiento | Motor V1 existente; V1 (orden de eventos) | Control de datos B5: 18.619 objetos con empates de disponibilidad, 20.179 grupos y 37.499 filas no estrictamente crecientes; el orden observable está definido por `seq`, no por `available_at` | No se ejecutó ninguna inversión; la ambigüedad por empates queda documentada | No ejecutado (prohibido modificar o replicar el motor) | `scripts/controles_b_datos.py`; `recibos/controles_b_datos.json`; 39/39 PASS | 18.619 objetos; 20.179 grupos; 37.499 filas. Excluido: inversión real del motor | No ejecutado: la prohibición de modificar el motor impide la inversión; el control de datos no la sustituye | **No ejecutado (prohibición)**, con control de datos de orden | Ejecución sobre el objeto existente, sin cambios de motor, solo si se autoriza una excepción explícita |

## 3. C · Primeras visitas (casillas 6 y 20)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 6 · Quién se visita primero | Replay continuo y niveles de A/B (no ejecutados); paquete 234 EUR/USD como control | Censo C: 23.895 primeras visitas (15.077 confirmaciones, 8.661 regresos, 157 igualdades; 12.015 UP / 11.880 DOWN; 14.641 episodios; 0 empates) y control de continuidad del paquete 234 (`verificar_replay_234.py`) → PASS. Foto y orden real: no ejecutados | Censo C 13/13 PASS; control 234: 234 frames, 234 velas, 8 huecos de fin de semana, 0 OHLC inconsistentes, máximo 2,8 pips en 4h y 12,1 pips en hueco, 16 saltos >1 pip. 0 fotos de apertura | Sin primera visita acreditada por foto/orden real; el censo es por cierre, no intradía | **Ejecutado como censo operativo**; control de replay ejecutado; foto y orden real no ejecutados | `scripts/censo_c_v1.py`; `recibos/censo_c_v1.json`/`.txt`; `recibos/cruces_f_v1.jsonl`; `scripts/verificar_replay_234.py`; `recibos/replay_234.json` | 23.895 primeras visitas / 14.641 episodios; 0 fotos; control de 234 frames EUR/USD. Excluido: orden intradía, foto previamente heredada y ventanas sin OHLC | **Censo PASS (no certificación)** | M15 OHLC intradía y niveles de B para experimento de primeras visitas; control 234 PASS |
| 20 · Replay continuo y foto de apertura | Auditoría A (replay V1, 3/3 cortes); paquete 234 EUR/USD como control | Censo C de primeras visitas (23.895; 15.077/8.661/157) y control de continuidad del paquete 234 (`verificar_replay_234.py`) → PASS. Foto y replay continuo con OHLC: no ejecutados | Censo C 13/13 PASS; control 234: 234 frames/velas, 8 huecos de fin de semana, 0 OHLC inconsistentes, máximo 2,8 pips en 4h y 12,1 pips en hueco. 0 fotos de apertura | Sin foto de apertura acreditada; el censo es por cierre, no de foto | **Ejecutado como censo operativo**; control de replay ejecutado; foto no ejecutada | `scripts/censo_c_v1.py`; `recibos/censo_c_v1.json`/`.txt`; `scripts/verificar_replay_234.py`; `recibos/replay_234.json` | 23.895 primeras visitas / 14.641 episodios; 0 fotos; control de 234 frames EUR/USD. Excluido: foto previamente heredada y orden de ventanas | **Censo PASS (no certificación)** | OHLC intradía y foto previa para el experimento; control 234 PASS |

## 2b. Validación de la especificación de identidad, roles y ciclo de vida (técnica)

**Documento oficial:** `DOCUMENTACION/10_LABORATORIO/ESPECIFICACION_IDENTIDAD_VIDA_NIVELS.md` (puntero en `06_especificacion_identidad_vida_niveles.md`). **Validador:** `scripts/verificar_especificacion_niveles.py`. **Recibos:** `recibos/verificacion_especificacion_niveles.json`/`.txt`. **Resultado:** 43/43 fixtures PASS y 23/23 checks PASS, código de salida 0, sobre V1 (`00493f40…`). La especificación es el contrato de identidad, roles, disponibilidad y ciclo de vida para las casillas 2–5; no es un resultado histórico ni certifica H4 ni aprueba V01/V02/V08.

| Casilla | Qué valida la especificación y el validador | Resultado técnico | Resultado histórico | Estado metodológico | Cobertura, exclusiones e indeterminados |
|---|---|---|---|---|---|
| 2 · Nivel, rol y evento | Identidad por `source_key`/`object_id`; el precio es atributo, no clave de fusión; bindings múltiples por línea; escalas no se transfieren; proyecciones derivadas conservan los originales | 43/43 fixtures y 23/23 checks; coherencia con el censo B (81.193 objetos, 9.605 niveles, 6.199 multi-origen, máximo 15) | Sin resultado histórico nuevo: la prueba de identidad sobre V1 (24.770 LIQUIDEZ / 20.374 FVG / 2.675 OB; 6.199 precios compartidos) es la única ejecutada | Parcial: contrato validado técnicamente; experimento histórico no ejecutado | Excluye comprobación por sentido, límites, huecos y orden con escenarios históricos; la prueba no ejecuta el motor |
| 3 · Disponibilidad de cada rol | `available_at`/`origin_time`/`source_open`, retraso de publicación, vigencia del rol y ventana de validez | Checks de disponibilidad y retraso (47.819 creaciones, 0 sin retraso; medianas D1 432.000 s, H1 10.800 s, H4 43.200 s, M15 2.700 s); fixtures de bindings distintos | No hay resultado histórico de disponibilidad por caso | Parcial: contrato y control de datos; no la disponibilidad por caso | Excluye la matriz de casos por rol/escala con escenarios históricos y límites |
| 4 · Secuencia de contactos | Estados, transiciones, terminales, retención y separación de sustitución / pérdida de vigencia / contacto posterior | Checks de estados y transiciones (107.985 estados, 47.675 objetos, 20.172 multi-estado, 60.310 transiciones; 0 huérfanos); fixtures de contacto post-terminal y de lote atómico | La secuencia de estados es consistente; los contactos físicos no se reconstruyen por caso | Parcial: contrato e integridad de estados; no la secuencia de contactos | Contacto V1 = NO_VERIFICABLE: 0 velas CANDLE con high/low (high/low solo en 23.049 eventos SWING/STRUCTURE/GAP) |
| 5 · Inversión del orden de procesamiento | Determinismo, orden `seq` frente a `available_at`, empates e indeterminación explícita; lote atómico | Checks de orden (18.619 objetos con empates, 20.179 grupos, 37.499 filas no estrictas), fixtures de empate determinista/indeterminado y atomicidad (lote inválido rechazado completo) | No se ejecutó inversión del motor (prohibido modificar o replicar) | Parcial: contrato y control de datos; inversión del motor no ejecutada | Excluye la inversión real del motor y la matriz de casos por escala |

**Límite que viaja con esta validación:** el validador comprueba el contrato contra fixtures y contra recuentos de V1; no ejecuta el motor, no reconstruye contactos físicos y no sustituye el experimento histórico. La independencia de esta comprobación está sujeta a la misma condición de §Cierre: no hay verificador de cierre independiente, por lo que la validación se documenta como técnica y la verificación de cierre queda PENDIENTE.

## 3b. B — Identidad y vida de los niveles (casillas 2–5)

El censo de datos B ya está ejecutado sobre V1 (`scripts/censo_b_v1.py` → **27/27 PASS**; `recibos/censo_b_v1.json`/`.txt`). No ejecuta el motor ni reconstruye contactos físicos: V1 CANDLE guarda close/momentum sin high/low, y los high/low aparecen solo en 23.049 eventos SWING/STRUCTURE/GAP. Por tanto, la taxonomía de contacto (toque, salto, barrido, ruptura, igualdad, recobro) queda **no verificable**, no ejecutada ni bloqueada.

| Casilla | Censo B ejecutado | Resultado técnico | Contacto físico |
|---|---|---|---|
| 2 · Nivel, rol y evento | 81.193 objetos con eventos: 144 solo creación, 0 solo estado, 47.675 ambos, 0 creaciones múltiples, 20.172 multi-estado; 47.819 creaciones y 107.985 estados; 24.770 con level, 9.605 niveles, 6.199 multi-origen, máximo 15 | Identidad y roles coexisten; no hay fusión por precio ni creación múltiple | No verificable: sin OHLC |
| 3 · Disponibilidad de cada rol | 0 creaciones sin retraso; 18.619 objetos con empates; 20.179 grupos; 37.499 filas no estrictas | La disponibilidad se publica después del origen; hay ambigüedad real de empates | No aplica |
| 4 · Secuencia de contactos | 60.310 transiciones: TOCADO→MITAD 20.155, MITAD→MITIGADO 20.097, MITIGADO→INVALIDADO 20.022, MITAD→INVALIDADO 19, TOCADO→INVALIDADO 17 | La máquina de estados es consistente y canónica, con dos saltos documentados | No verificable: sin OHLC |
| 5 · Inversión del orden | Censo B confirma 18.619/20.179/37.499 y que el orden observable es `seq`, no `available_at` | La ambigüedad por empates está medida; la inversión del motor sigue prohibida | No aplica |

Detalle: `recibos/censo_b_v1.json` incluye las tablas por frame/tipo/lado, por frame/estado, por nivel y las transiciones. El censo es un control de datos; no sustituye el experimento histórico de contactos, que falta OHLC.

## 3c. C — Primeras visitas (casillas 6 y 20)

`scripts/censo_c_v1.py` → **13/13 PASS** (`recibos/censo_c_v1.json`/`.txt`). Lee los 59.712 cruces de F (`recibos/cruces_f_v1.jsonl`) y, por cada vela M15 con cruces, elige la frontera más cercana al cierre anterior. Hay 23.895 primeras visitas: 15.077 confirmaciones, 8.661 regresos y 157 igualdades; 12.015 UP y 11.880 DOWN; 14.641 episodios; 0 empates de distancia. El selo de fronteras de F es `acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516`.

| Casilla | Censo C ejecutado | Resultado técnico | Foto/orden real |
|---|---|---|---|
| 6 · Quién se visita primero | 23.895 primeras visitas / 14.641 episodios; 15.077 confirmaciones, 8.661 regresos, 157 igualdades; 12.015 UP / 11.880 DOWN; 0 empates | La primera referencia por cercanía queda medida; no acredita orden intradía | Sin foto ni orden real |
| 20 · Replay continuo y foto de apertura | 23.895 primeras visitas / 14.641 episodios; mismo desenlace que la casilla 6 | Censo C 13/13 PASS; control de replay 234 PASS | 0 fotos; replay continuo con OHLC no ejecutado |

El censo usa cierres M15 y no OHLC intradía: no distingue toque, salto ni barrido intravela, y no sustituye una foto de apertura. La primera visita por cercanía es un censo, no una certificación de autoridad o de secuencia real.

## 3d. C con OHLC de vela — ejecución 22 dic. 2026 (`C-OHLC-20261222-v1`)

**Hallazgo de insumo:** el OHLC intradía existía. El paquete `Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` (`CSV/GBPUSD/M15_OHLCV.csv`) es la misma captura que V1 (`fxc-eaf1ada546c7db20…`, modo `OBSERVE_ONLY_NO_ORDER`): 74.593 M15, 18.650 H1, 4.665 H4 y 777 D1, con cierres idénticos a los `CANDLE` de V1 por `open_broker_epoch` y 0 diferencias. V1 solo guarda `close`/`momentum` en CANDLE; el OHLC está en la exportación de la misma captura. La reserva 2023 y 2026 están en el paquete y no se usaron.

**Ejecución:** `scripts/censo_c_ohlc_v1.py` → 512 ventanas (512 días laborables, 08:00–12:00, 16 velas M15). Resultado en `recibos/c_v1_resultados.json/.txt/.jsonl` y `recibos/c_v1_resultados.md`.

| Casilla | Ejecución C-OHLC | Resultado técnico | Resultado histórico | Estado metodológico |
|---|---|---|---|---|
| 6 · Quién se visita primero | 512 ventanas; 508 con 16 velas; 507 con primera visita de nivel; 486 empates; 11.226 entradas (M15 8.318, H1 2.249, H4 631, D1 28); 386 con salto en apertura; 505 con visita previa | Censo ejecutado con OHLC de vela; 216.429 comprobaciones de verificación, 0 fallos | Censo de visitas en el período autorizado; no certifica autoridad ni secuencia intravela | **Ejecutado como censo**; la secuencia intravela y la foto siguen sin ejecutar |
| 20 · Replay continuo y foto de apertura | Mismo censo; 508 ventanas con cobertura completa; 21.016 registros de zona FVG en la primera vela (M15 15.256, H1 4.116, H4 1.457, D1 187) | Censo ejecutado; la columna de FVG se separa de la de niveles | Sin foto de apertura; replay continuo con OHLC no ejecutado | **Ejecutado como censo**; foto pendiente |

Detalles: 4 ventanas con cobertura insuficiente (2024-08-02, 2024-12-25, 2025-01-01, 2025-12-25); 1 ventana sin contacto de nivel pero con 2 zonas FVG tocadas (2024-08-26); 77.784 asignaciones de nivel congelado y 2.163 niveles dinámicos. El caso 2024-08-26 ilustra la separación requerida: sin nivel tocado y con señal.

**Límite:** es un censo de visitas, no certificación de autoridad ni de orden intravela; el orden dentro de una vela M15 queda indeterminado (por eso 486 empates). No se nombran sesiones y no se certifica H4. La verificación es de recálculo, no independiente de construcción (§Cierre).

## 4. D · Qué aporta cada herramienta (casillas 7–9)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 7 · BOS/CHoCH con referencia, escala y estado previo | Proyección V2 y casos H4 (no locales con grafo) | — | — | — | **No ejecutado** | — | 0 ablaciones | **No ejecutado (dependencia)**: requiere la proyección con enlaces tipados (0/12.448 en el almacén local) y casos H4 con referencia | V2 con enlaces o casos H4 con referencia; ablación sobre las mismas velas |
| 8 · FVG con velas de origen y tramos candidatos | Objetos FVG de V1 (20.374) | — | — | — | **No ejecutado** | — | 0 ablaciones | **No ejecutado (dependencia)**: la conservación existe, pero la ablación y los tramos candidatos requieren la proyección y los casos de D | D y proyección con tramos |
| 9 · Pérdida de apoyos M15→H1/H4 | Auditoría A (deterioro local vs pérdida de origen) | — | — | — | **No ejecutado** | — | 0 casos | **No ejecutado (dependencia)**: exigiría evidencia propia de cada escala; no existe en los almacenes ledos | Evidencia propia por escala y casos de doble apoyo |

## 5. E · FVG y Fibonacci (casillas 10–13)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 10 · Conservar todos los FVG y localizar la zona | V1 FVG 20.374; detector existente; V2 (2.376 nodos FVG / 2.376 variantes / 594 zonas) | E1 5/5 técnico y E2 594 zonas: conservación de todas las variantes, deduplicación por object_id y clasificación por geometría sin Fibonacci para extremos | E1: 2.376 zonas, 0 enlaces faltantes, 0 anclas competidoras, 0 indefinidos. E2: 2.376 variantes / 594 únicas; 95 dentro / 221 solapada / 278 fuera | Conservación y clasificación técnica; no es resultado histórico de reacción ni certifica H4 | Ejecutado como clasificación técnica; E1 5/5 PASS y E2 piloto | `scripts/control_e_fvg_gbp_v2.py`; `recibos/control_e_fvg_gbp_v2.json/.txt`; `scripts/control_e2_fvg_v2.py`; `recibos/e2_resultados.json` | 2.376 variantes / 594 únicas; SOLAPADA 221 conservadas y excluidas del contraste primario; 0 ambiguas no clasificadas | **Clasificación técnica PASS; contraste de 13 en piloto inconcluso por tamaño** | Anclas competidoras y casos ambiguos con procedencia; contraste con tamaño adecuado |
| 11 · Extremos candidatos y primera visita E1/E2 | V2 (2.376 nodos FVG / 2.376 variantes / 594 zonas), OHLC M15 del zip (49.766 filas en el universo 2024-01-02→2025-12-31; 0 errores OHLC; 109 huecos >20 min) | E2 preregistrado v3 y ejecutado: primera vela que intersecta la zona (la apertura fija el lado de aproximación), hasta 4 cierres M15, travesía inmediata incluida | 594 episodios: 408 REACCION, 57 TRAVESIA_INMEDIATA, 42 TRAVESIA, 40 PERMANENCIA, 8 IGUALDAD_BORDE, 27 LADO_INCIERTO, 11 SIN_VISITA_BLOQUE, 1 CENSURADO_HUECO; 547 evaluables y 47 excluidos; 9 pares (6 en 2024, 1 desarrollo, 1 replica, 1 desarrollo) | Censo de primera visita con OHLC de vela; no certifica autoridad H4 ni secuencia intravela | Ejecutado como piloto con pre-registro sellado antes de calcular desenlaces (v3 SHA f543dd0a…); E1 5/5 técnico | `scripts/control_e2_fvg_v2.py`; `recibos/e2_diseno_preregistrado_v3.md`; `recibos/e2_diseno_sello_v3.json`; `recibos/e2_resultados.json/.txt`; `recibos/e2_episodios.jsonl`; `recibos/e2_parejas.jsonl` | 594 zonas / 547 evaluables / 47 excluidos (8 igualdad, 27 lado incierto, 11 sin visita, 1 censura por hueco); 9 pares, 0 duplicados y 0 violaciones de tolerancia; exclusión de SOLAPADA (221) y casos ambiguos | **Piloto ejecutado; decisión INCONCLUSA_POR_TAMANO_PILOTO** | Tamaño 193 por sentido y periodo; contraste histórico con 3 parejas en diseño/replica; no sustituir un primer toce desfavorable |
| 12 · Dentro / solapada / fuera y anclas competidoras | V2 (2.376 nodos FVG / 2.376 variantes / 594 zonas) | E1 5/5 y clasificación E2 por geometría (sin Fibonacci para extremos) | E1: 2.376 zonas, 0 enlaces faltantes, 0 anclas competidoras, 0 indefinidos; 380 dentro / 884 solapada / 1.112 fuera (variantes). E2 únicas: 95 dentro / 221 solapada / 278 fuera; por dirección BULLISH 49/120/147 y BEARISH 46/101/131 | Clasificación técnica de zona completa; no es resultado histórico de reacción | Ejecutado como clasificación técnica; E1 5/5 PASS | `scripts/control_e_fvg_gbp_v2.py`; `recibos/control_e_fvg_gbp_v2.json/.txt`; `scripts/control_e2_fvg_v2.py`; `recibos/e2_resultados.json` | 2.376 variantes / 594 únicas; SOLAPADA 221 conservadas y excluidas del contraste primario; 0 ambiguas no clasificadas | **Clasificación técnica PASS; contraste de 13 en piloto inconcluso por tamaño** | Anclas competidoras y casos ambiguos con procedencia; contraste con tamaño adecuado |
| 13 · Comparación emparejada E2 (piloto) | E2 v3: 594 zonas, 547 evaluables, 47 excluidos; OHLC M15 y V2 | E2 ejecutado: McNemar exacto, emparejamiento por proveedor/par/lado/clase/escala, distancia 1 pip, anchura y amplitud 10% frente al mayor, orden cronológico; 9 parejas | Global: 9 parejas, 3/2/4 (a reacciona/no b, b reacciona/no a, misma), +11,11 pp (IC95 −37,59 a 59,81), p=1,0. Diseño/replica: 3 parejas (desarrollo +100 pp 2/2; replica 0/1). 2024: 6 parejas. Todas las tablas <193 | Comparación emparejada de primer contacto; no es evidencia histórica concluyente | **Piloto ejecutado con pre-registro; decisión INCONCLUSA_POR_TAMANO_PILOTO** | `scripts/control_e2_fvg_v2.py run`; `recibos/e2_resultados.json/.txt`; `recibos/e2_parejas.jsonl`; selo v3 f543dd0a… | 9 pares / 77 sin atributo / 242 sin base; 0 duplicados y 0 violaciones; 2024 y 2025 separados; SOLAPADA fuera; censuras en el denominador excluido y reportadas | **INCONCLUSA_POR_TAMANO_PILOTO** (9 << 193; CI cruza 0) | Tamaño 193 por sentido y periodo; réplica independiente no usada para diseñar; certificación de H4 no aplica |

## 6. F · Censo M15→H4 (casilla 17)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 17 | Estudio de 135 crudos elegidos por resultado H4 (sesgado); 125 con anticipación M15, 39 recobros | Censo F v1: 59.712 cruces M15 de 727 niveles H4 SWING (750 eventos), 37.236 confirmaciones, 22.111 regresos y 365 igualdades; 23.895 cierres con cruces, 12.785 simultáneos, máximo 75 niveles por vela y 29.223 episodios; selo `acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516`. Censo F v2 con OHLC M15/H4: mismos 59.712 cruces y desenlaces de cierre, 32/32 PASS; recorrido OHLC: BARRIDO_INTERMEDIO 56.984, CRUCE_CON_TOCADO 1.898, SALTOS_POSIBLE 830; selo de selección `ccf007a88c9594c601e88a1547139ab24b3524babea163f715799ca49c399f6d` (fronteras point-in-time 727, selo de fronteras `b5f7676e3001fb9003cb8a5579d7c102a73e5c88fd99c47cde2fe24e37d435b8`). | Censo F v1 24/24 PASS y F v2 32/32 PASS; no es certificación H4 ni experimento histórico | Sin resultado histórico cerrado: F2 añade OHLC M15/H4 y separa salto posible/barrido intermedio/cruce con toque, pero no hay tick ni autoridad | **Ejecutado como censo operativo** (v1 y v2), con alcance y exclusiones documentadas | `scripts/censo_f_v1.py`; `scripts/censo_f_v2_ohlc.py`; `recibos/censo_f_v1.json`/`.txt`; `recibos/censo_f_v2_ohlc.json`/`.txt`; `recibos/fronteras_h4_f_v1.json`; `recibos/fronteras_h4_f_v2_seleccion.json`; `recibos/cruces_f_v2_ohlc.jsonl` | 59.712 eventos / 29.223 episodios; excluidos 2023 y 2026 por reservas, 74 M15 sin frontera disponible y 109 huecos >20 min; 0 indeterminados; OHLC intradía del zip, sin tick; recorrido hipotético, sin separación de contactos reales ni exclusión de fronteras ya consumidas | **Censo F v1/v2 PASS (no certificación)** | OHLC intradía (F2 ya lo usa) y fronteras H4 del plan para el experimento histórico; si se acredita autoridad, alta/low y validación causal |

## 7. G · Descubrimiento ciego (casilla 18)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 18 | 40 sintéticos con vínculo entregado; 36 geométricos; ruta única en 5/6 | Preparación del paquete ciego: 10 casos (4 base + 6 espejos), sintéticos, preflight PASS; ejecución no realizada | Paquete: 10 casos, 4 base + 6 espejos, series sintéticas, preflight `PRE_FLIGHT_VERIFIED_NOT_SENT`; no alcanza las 18 base | Sin ejecución ciega | **No ejecutado (dependencia de custodio y de 18 base)** | `05_paquete_cego_G.md`; `recibos/verificacion_pre_flight_G.json`; paquete `H4_PAQUETE_NEUTRAL_NO_ENVIADO.zip` SHA `85422049f8…` | 0 ciegos ejecutados; 10 preparados (4 base + 6 espejos), de los 18 base requeridos. Excluido: brazo ciego y control asistido | **Abstención / pendiente**: no existe custodio de claves independiente del ejecutor; la separación efectiva no está disponible | Custodio con clave y casos no vistos; 18 base (3 por clase y sentido) + espejos como controles; luego brazo ciego y control asistido |

## 8. H · Nacimiento y relevo de autoridad H4 (casillas 14–16)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 14 · V01 nacimiento alcista | Plan H4, D y G; tres cortes focales sin testigo | — | — | — | **No ejecutado** | — | 0 testigos | **Abstención**: no hay candidato nuevo de desarrollo con procedencia documentada; no se abre barrido masivo | Candidato nuevo admisible + control local alcista |
| 15 · V02 nacimiento bajista | Idem | — | — | — | **No ejecutado** | — | 0 testigos | **Abstención**: igual criterio y sin testigo | Candidato nuevo + control local bajista |
| 16 · V08 relevo | Idem | — | — | — | **No ejecutado** | — | 0 testigos | **Abstención**: no se acredita pérdida de autoridad anterior ni nueva dependencia opuesta | Testigo y control por sentido, con pérdida previa acreditada |

## 9. I · Utilidad del contexto (casillas 22–26)

| Casilla | Evidencia reutilizada | Trabajo ejecutado | Resultado técnico | Resultado histórico | Estado metodológico | Evidencia, comandos y huellas | Cobertura, denominadores, exclusiones e indeterminados | Resultado | Dependencias pendientes |
|---|---|---|---|---|---|---|---|---|---|
| 22 · Geometría sencilla vs +1 atributo estructural | Casos de C y vínculos de D (no ejecutados) | — | — | — | **No ejecutado** | — | 0 parejas | **No ejecutado (dependencia)**: requiere C y D, y un atributo único conocido antes del contacto | C y D congelados; definición del atributo |
| 23 · Emparejamiento por proveedor, par, distancia, lado, horario y clase | — | — | — | — | **No ejecutado** | — | 0 emparejamientos | **No ejecutado (dependencia)**: el algoritmo y el orden de procesamiento se fijan antes del recuento; no se fijaron aún | Algoritmo y orden de procesamiento escritos |
| 24 · Desenlace al cuarto cierre M15 | — | — | — | — | **No ejecutado** | — | 0 desenlaces | **No ejecutado (dependencia)**: depende de las parejas selladas; se excluye la vela del contacto y se registran igualdad y censura por separado | Parejas selladas y ventana completa |
| 25 · Réplica sin reajustes en otro período | — | — | — | — | **No ejecutado** | — | 0 réplicas | **No ejecutado (dependencia)**: no se fijó período de réplica no usado para diseñar; no se abrieron reservas | Período de réplica elegido y congelado |
| 26 · Decisión histórica con potencia y precisión | — | — | — | — | **No ejecutado** | — | 0 tamaños calculados | **No ejecutado (dependencia)**: el tamaño requerido (apartado 5, potencia/precisión) se calcula antes de la cohorte; no se reajustan criterios tras ver resultados | Cálculo previo de tamaño y cohorte definitiva |

## 10. Reserva de alcance (casilla 21)

| Casilla | Estado | Motivo |
|---|---|---|
| 21 · Grafo histórico ligero de rupturas/BOS | **Fuera de alcance** | Instrucción explícita: no diseñar ni construirlo, ni siquiera como plan paralelo. No se creó grafo, mapa ni laboratorio alternativo. |

## 11. Controles de datos ejecutados en la reanudación (B3–B5) y almacén de 234 cortes

Esta sección registra lo que sí se ejecutó en la reanudación del 22 dic. 2026, sin repetir inventarios ni pruebas cerradas. No convierte los controles de datos en las casillas completas: cada uno mide una propiedad concreta del almacén existente.

### 11.1 Almacén de 234 cortes H4 (EUR/USD), comprobación delimitada de A

| Elemento | Valor |
|---|---|
| Archivo | `entradas_aprobadas/MSG_V2_H4.sqlite3` (Dot, recuperado del paquete autorizado) |
| SHA-256 | `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5` |
| Recibo de comparación | `ICT4_A_Recibo_y_reproduccion.zip` → `auditoria_A/receipt.json` (`msg_h4.db_hash` igual) |
| Filas / métodos / cortes | 234 / A / 234 únicos, de 1706904000 a 1711641600 (2 feb–28 mar 2024) |
| Nodos | 807: CANDLE 234, H4_READING 32, FRACTAL_CANDIDATE 173, FRACTAL_DISCARDED 111, FRACTAL_CONFIRMED 61, HIERARCHY_LEG 61, H4_INTERACTION 92, BOS 7, H4_AUTHORITY 11, HIERARCHY_PHASE 21, CHOCH 4 |
| Enlaces | 1.630, todos H4→H4; 0 extremos faltantes; 0 unresolved; 11 unknown explícitos (`EXPLICIT_NULL`); 0 causal errors |
| Instrumento / testigo | 0 GBPUSD y 0 ocurrencias del ID `ec3cdaa…`: el paquete no sustituye el grafo GBP/USD ni el testigo H1 |
| Verificación | `python3 scripts/verificar_almacen_234.py` → **57/57 PASS**, código 0; salida en `recibos/verificacion_almacen_234.txt` |

Qué acredita: que el almacén recuperado es el paquete EUR/USD H4 auditado (SHA, recuentos y relaciones) y que sus enlaces internos están resueltos. Qué no acredita: nada sobre GBP/USD, la cadena D1→H4→H1→M15 ni la interacción del testigo H1.

### 11.2 Controles de datos B3–B5 sobre V1 (GBP/USD)

| Control | Ejecución | Resultado | Qué prueba / qué no |
|---|---|---|---|
| B3 Disponibilidad | `scripts/controles_b_datos.py` | 47.819 creaciones; 0 con `available_at <= origin_time`; 12 combinaciones frame/rol; mediana de retraso D1 432.000 s, H1 10.800 s, H4 43.200 s, M15 2.700 s | La creación en V1 siempre se publica después de su origen, con retrasos acordes a la escala. No prueba disponibilidad por caso ni vigencia de rol. |
| B4 Secuencia de estados | mismo control | 107.985 estados; 47.675 objetos; 0 estados sin creación; 20.172 objetos multi-estado; transiciones canónica ACTIVE→TOCADO→MITAD→MITIGADO→INVALIDADO y las de sustitución/rotura; 18.619 objetos con empates | La máquina de estados es internamente consistente y sin huérfanos. No reconstruye contactos físicos ni secuencias por caso. |
| B5 Orden de procesamiento | mismo control | 18.619 objetos con empates, 20.179 grupos, 37.499 filas no estrictamente crecientes; el orden observable es `seq`, no `available_at` | Existe ambigüedad real de disponibilidad; una inversión basada solo en `available_at` sería ambigua. La inversión real del motor no se ejecutó (prohibido modificar/replicar). |

Salida completa: `recibos/controles_b_datos.json` y `.txt`. La verificación de cierre ampliada incluye 15 comprobaciones de esta sección y da **39/39 PASS** (`recibos/verificacion_cierre_39.txt`).

### 11.3 Paquete ciego G preparado (sin ejecución)

El paquete neutral `CONTROL_METODOLOGICO_ENTREGA_FINAL/H4_PAQUETE_NEUTRAL_NO_ENVIADO.zip` (SHA `85422049f8fec8ea321ff180efe317aa6ec26bcbb5f046f525ba0acade43cb85`) pasó la verificación de pre-vuelo: 10 casos (4 base + 6 espejos), series sintéticas distintas, sin solape de prefijos visibles, rúbrica congelada, clave y receta en custodia separada, estado `PRE_FLIGHT_VERIFIED_NOT_SENT`, metodología no aceptada. **No alcanza los 18 base del plan** (3 por clase y sentido): los espejos son controles, no observaciones independientes. La ejecución ciega queda **pendiente** por falta de custodio con independencia efectiva y de la terna base 18; no se abrió clave ni se ejecutó brazo asistido. Detalle en `05_paquete_cego_G.md`.

## 12. Límites de esta entrega

1. Se ejecutaron lecturas de tres almacenes (V1, V2 y el paquete 234), el censo C con OHLC de vela (512 ventanas, niveles congelados por ventana, 216.429 comprobaciones de verificación sin fallo) y la preparación del paquete ciego G (10 casos, preflight PASS). No se ejecutó foto/orden intravela, ablación, censo M15→H4, contraste de autoridad ni la ejecución ciega.
2. El paquete de 234 cortes ahora está local en `entradas_aprobadas` y se verificó para EUR/USD; no sustituye el grafo GBP/USD ni el paquete privado de la nube.
3. El paquete ciego preparado tiene 10 casos (4 base + 6 espejos), no las 18 base del plan; la ejecución ciega queda pendiente por falta de custodio independiente y de la terna base 18.
4. El reloj del broker no está certificado en UTC; no se nombraron sesiones.
5. No se declaró H4 certificado ni V01/V02/V08 aceptadas.
6. Los resultados negativos y las abstenciones se conservan: 0 enlaces inter-marco en V1, 0 filas V2 con grafo, 0 eventos del testigo después de su sustitución, 0 GBPUSD y 0 testigo en el paquete 234, y la carencia de barrido en el historial de roles.
7. La validación de la especificación (43/43 fixtures, 23/23 checks) es técnica y de contrato: no es verificación independiente ni certifica H4 ni aprueba V01/V02/V08.
## 13. Ejecución adicional 22 dic. 2026 — controles ejecutables de D, E, H e I

**Nota de alcance (Dot, 22 dic.).** El control D acredita el tratamiento de la **ausencia** de FVG en los 234 cortes EUR/USD H4 (0 nodos/0 enlaces); no es prueba de FVG ni se extrapola a GBP/USD. Los censos C/F por cierre son válidos en su alcance, pero no sustituyen OHLC de la misma fuente ni acreditan orden intravela. Si no coinciden instrumento, reloj, fuente y cobertura, el recorrido histórico queda **INDETERMINADO**. En G no se usa el mismo agente como custodio y ejecutor y la clave no se abrió. Los controles de esta sección son técnicos o de procedimiento; no aceptan V01/V02/V08 ni convierten un resultado sintético en evidencia histórica.

### 13.1 D — cobertura y ablación de información (`scripts/control_d_vinculos.py`, 30/30 PASS)

| Elemento | Resultado |
|---|---|
| Almacén | `entradas_aprobadas/MSG_V2_H4.sqlite3`, SHA `fc9406ab49071be3…`, 234 cortes, 807 nodos, 1.630 enlaces H4→H4 |
| Nodos por tipo | CANDLE 234, H4_READING 32, FRACTAL_CANDIDATE 173, FRACTAL_DISCARDED 111, FRACTAL_CONFIRMED 61, HIERARCHY_LEG 61, H4_INTERACTION 92, BOS 7, H4_AUTHORITY 11, HIERARCHY_PHASE 21, CHOCH 4 |
| Relaciones informativas | BOS/CHoCH 11/11 con referencia (target/leg); **0/11 con arista de estado previo** (hueco documentado); protecciones 96/96 con extremo y precio y `known_at <= corte`; FVG **0 nodos/0 enlaces** |
| Ablación | BOS/CHoCH: 11/11 sólo recuperables del resto del grafo (la lectura no las lleva). Protecciones: 21/96 en la lectura + 75/96 sólo del grafo. FVG: 0 instancias (no representada) |
| Determinismo | dos pasadas idénticas; sin aristas colgantes; sin GBPUSD ni el testigo H1 |
| Límite | control de representación de la proyección EUR/USD H4; el experimento histórico D sobre GBP/USD sigue no ejecutado (0/12.448 filas V2 con nodos/enlaces y sin casos H4 con referencia local) |

### 13.2 E — FVG y Fibonacci (`scripts/control_e_fvg_v1.py`, 16/16 PASS)

| Elemento | Resultado |
|---|---|
| Serie | 234 velas H4 EUR/USD; huecos 225×4 h y 8×52 h; 0 OHLC inconsistentes; ordenado |
| FVG detectados sin Fibonacci | 47 (22 UP / 25 DOWN) |
| Clasificación E1 | 9 dentro, 16 solapada, 22 fuera, 0 borde-cero, 0 amplitud cero |
| Anclas y contactos | 44 con anclas competidoras, 40 ambiguas por clases distintas, 47 con contacto previo a la formación, 0 sin visita H4 en el bloque |
| Fixtures | E1: fronteras 0,61/1,0, borde-cero, amplitud cero, anclas competidoras. E2: reacción, travesía, travesía inmediata, igualdad, censura por hueco/fin, sin visita. Todas PASS |
| E13 (McNemar exacto) | d=20 pp, potencia 80 %, bilateral 5 %, semiamplitud 10 pp: n por sentido/período 77 (q=0,20) → 385 (q=1,00); máximo **385**; potencia 0,972–0,999 en el tamaño final |
| Alcance | control técnico del clasificador sobre EUR/USD H4. **No es prueba de FVG ni se extrapola a GBP/USD.** E2 histórico con M15 real no ejecutado (sin OHLC M15); recorrido histórico **INDETERMINADO** por falta de coincidencia de instrumento/reloj/fuente/cobertura |

### 13.3 H — nacimiento y relevo de autoridad H4 (`scripts/control_h_autoridad.py`, 17/17 PASS)

| Elemento | Resultado |
|---|---|
| Inventario | 11 nodos H4_AUTHORITY, 5 episodios por (origen, precio, dirección), 7 ACTIVE / 4 INVALIDATED, todas DOWN |
| Transiciones | 4 ACTIVE→INVALIDADO y 2 ACTIVE→ACTIVE (extensiones de mismo sentido); 11 causas estructurales; 3 transiciones y 3 testigos de jerarquía |
| Integridad | 93 aristas de autoridad/jerarquía; 0 extremos inexistentes; 0 `known_at` posterior al corte |
| Cribado V01/V02/V08 | 0 autoridades opuestas a una invalidada (V08); 5 nacimientos por ruptura cerrada sin activa previa en el episodio; 2 extensiones mismo sentido; **0 revisiones focales con control local** |
| Planificación | falsas altas/omisiones: t=1 % → 299 controles; t=5 % → 59 (regla de planificación, no certificación) |
| Alcance | control de datos EUR/USD H4; **V01/V02/V08 no aceptadas** y GBP/USD no adjudicado (instrumento no coincide) |

### 13.4 I — utilidad del contexto (`scripts/control_i_contexto.py`, 5/5 PASS)

| Elemento | Resultado |
|---|---|
| Algoritmo congelado | claves exactas proveedor/par/lado/clase/bloque 60 min; tolerancia 1 pip; emparejamiento libre cronológico; desempate por fecha e ID; sin reutilización; unidad = pareja independiente |
| Fixtures de emparejamiento | 3×3 → 3 parejas; 2×1 → 1 pareja + 1 sin pareja; empate de distancia → E23 y E22 sin pareja; 1,0 pip sí / 1,1 pip no |
| Fixtures de desenlace | más allá, vuelta, exacto (igualdad separada), dentro sin salida, censura por hueco/fin, recobro intermedio como variable distinta |
| Tamaño | referencia al cálculo E13: máximo 385 pares por sentido/período; no se forma cohorte ni se reajustan criterios |
| Alcance | control de procedimiento sintético. Histórico **no ejecutado**: sin OHLC M15 ni pares congelados; réplica de período no fijada; recorrido histórico no disponible |

### 13.5 D-H4 GBPUSD V2 — aporte de relaciones informativas (`control_d_gbp_v2.py`, 6/6 PASS)

| Elemento | Resultado |
|---|---|
| Almacén | `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3`, SHA `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f`, 12.448 frames, 53.060 nodos, 111.199 enlaces, cortes 2024-01-02→2025-12-31 |
| Cobertura combinada (nodos únicos por id) | BOS 342/342 (target/leg/crossing/prev_auth/prev_prot/new_prot/causa); CHoCH 127/127 (con `h4_reference_protection` 127); H4_FVG 7.536 nodos / 2.376 zonas, todas con vela y tramos first/middle en al menos una instantánea; H4_AUTHORITY 501 nodos / 340 objetos, 501/501 con autoridad previa y 501/501 con alguna protección (prev 338, nueva 342); H4_INTERACTION 4.212 nodos / 2.091 objetos; FRACTAL_CONFIRMED 2.870 nodos |
| Ablación | `h4_target`, `h4_leg`, `h4_crossing_candle` y `h4_zone_candle` eliminan la cobertura clave de BOS/CHoCH/interacción/fractal; `h4_previous_authority` y `h4_previous_protection` dejan H4_AUTHORITY en 0; `h4_reference_protection` y `h4_new_protection` dejan 338; `h4_zone_first/middle` dejan 7.492 FVG sin tramos; `h4_zone_previous` deja 0 FVG con zona anterior |
| Comprobaciones | 6/6 PASS: BOS 342/342, CHoCH 127/127, FVG vela 7.536/7.536, FVG anterior o primera 7.536/7.536, FVG tramos 2.376/2.376, autoridad previa 501/501 |
| Alcance | control técnico/procedural sobre la proyección V2 GBPUSD H4. **No** cubre M15→H1 ni H1→M15 (no hay enlaces), no es la vista del laboratorio ni un resultado histórico D; no se ejecutó el motor ni se reajustaron criterios. |

### 13.6 E1 GBPUSD V2 — ubicación de FVG vs 0,61–1 (`control_e_fvg_gbp_v2.py`, 5/5 PASS)

| Elemento | Resultado |
|---|---|
| Almacén | el mismo GBPUSD V2, SHA `12ba49b1…3ea1f`; 12.448 frames, 7.536 nodos FVG, 2.376 zonas únicas |
| Clasificación E1 | DENTRO 380, SOLAPADA 884, FUERA 1.112; 0 borde-cero, 0 amplitud-cero, 0 indefinido; 1.264 alcistas (BULLISH) / 1.112 bajistas (BEARISH) por dirección del payload |
| Anclas | 0 sin first/middle/zone; 2.376/2.376 zonas con tramos en al menos una instantánea; 0 anclas competidoras; 7.612 pares de solape temporal (todas las zonas), que no invalidan la clasificación por zona |
| Comprobaciones | 5/5 PASS: zonas únicas 2.376/2.376, sin first/middle 0/0, amplitud cero 0/0, indefinido 0/0, anclas competidoras 0/0 |
| Alcance | E1 geométrico sobre la proyección H4. **E2 (primera visita con M15) no ejecutado**: no hay OHLC M15; no se sustituye por visita H4 ni velas sintéticas. Resultado histórico de FVG/Fibonacci no ejecutado. |

### 13.7 H GBPUSD V2 — nacimientos, extensiones y V08 (`control_h_gbp_v2.py`, 14/14 PASS)

| Elemento | Resultado |
|---|---|
| Almacén | el mismo GBPUSD V2, SHA `12ba49b1…3ea1f`; 501 nodos H4_AUTHORITY / 340 objetos únicos / 340 grupos |
| Clasificación por grupo | 69 nacimientos V01/V02 (35 UP / 34 DOWN), 114 extensiones de control, 157 V08, 0 otros |
| Nacimientos | 69/69 con target/leg/crossing/new protection/structural cause antes del cruce; 35 UP / 34 DOWN |
| V08 | 157/157 con autoridad anterior, protección previa y vínculo opuesto target/leg; 127 INVALIDATED + 30 SUSPENDED como último nodo |
| Extensiones (control) | 114/114 con estructura previa y motivo `FRESH_SAME_DIRECTION_EXTENSION`; 0 que serían nacimiento |
| Revisión focal | V01 DOWN testigo authority:30 (2024-01-12, 1.2785, evidencia completa) / control authority:155 (extensión, 2024-03-12, 1.28236); V01 UP testigo authority:31 (2024-01-17, 1.25965) / control authority:108 (extensión, 2024-02-16, 1.25506); V08 DOWN testigo authority:13 (2024-01-04, 1.27296) y V08 UP testigo authority:34 (2024-01-03, 1.26163), ambos con vínculo opuesto |
| Comprobaciones | 14/14 PASS (grupos, nacimientos UP/DOWN, extensiones, V08, evidencia, vínculo opuesto, focales) |
| Alcance | revisión focal puntual de la proyección V2. **No certifica H4 ni acepta V01/V02/V08**; no abre barrido masivo ni sustituye el experimento histórico. |

### 13.8 I GBPUSD V1 — utilidad del contexto (`control_i_gbp_v1.py`, 4/4 técnico PASS; decisión INCONCLUSO)

| Elemento | Resultado |
|---|---|
| Entrada | V1 SHA `00493f40…684681`; 59.712 cruces (`cruces_f_v1.jsonl`), 74.593 velas M15, 9.605 niveles SWING, 6.199 niveles multi-origen |
| Desenlaces al 4.º cierre | `mas_alla` 34.367, `vuelta` 20.263, `dentro_sin_salida` 4.492, `exacto` 387, `censurado_hueco` 203; 0 censurados por fin en el recuento |
| Emparejamiento | 3.082 parejas: 1.245 en diseño 2024 y 1.837 en réplica 2025; 52.497 episodios sin pareja |
| Atributo único | antigüedad del nivel >30 días desde su origen SWING (conocida antes del contacto); 10.529 cruces con nivel de ≤30 días y 49.183 con nivel >30 días; no se usó origen múltiple porque en este sample todos los crudos caen en niveles multi-origen |
| Réplica 2025 | diferencia 2,83 pp; IC95 [1,31; 4,35] pp; McNemar exacto p=0,000333; 204 discordantes (128 a_no_b / 76 b_no_a) |
| Decisión | **INCONCLUSO (diferencia <20 pp)** con el criterio propuesto (20 pp, 80 %, bilateral 5 %); la asociación es pequeña y replicable, no un efecto del tamaño esperado. No certifica H4 ni un efecto histórico; los criterios son propuestos, no validados. |
| Alcance | control de datos sobre cierres V1, no OHLC intradía; el cuarto cierre queda censurado por hueco/fin. Réplica 2025 sin reajuste; no se abrieron reservas. |

### 13.9 Actualización de las casillas por controles GBPUSD V2

| Casilla | Control ejecutado | Resultado técnico | Resultado histórico | Estado metodológico |
|---|---|---|---|---|
| 7 · BOS/CHoCH | D-H4 6/6 | 342/342 y 127/127 con referencia, escala, estado previo y ablación | no ejecutado | Parcial: control técnico; histórico no ejecutado |
| 8 · FVG y tramos | D-H4 6/6 + E1 5/5 | 7.536 nodos / 2.376 zonas; 380 dentro, 884 solapada, 1.112 fuera | no ejecutado | Parcial: control técnico; histórico no ejecutado |
| 9 · Pérdida M15→H1/H4 | no aplica (no hay enlaces M15→H1/H1→M15) | 0 enlaces de esa transición | no ejecutado | No ejecutado (dependencia de datos) |
| 10 · Conservar FVG | E1 5/5 | 2.376 zonas, 0 perdidas | no ejecutado | Parcial: control técnico; histórico no ejecutado |
| 11 · Extremos y E1/E2 | E1 5/5; E2 no ejecutado | extremos first/zone sin Fibonacci; E2 bloqueado por M15 | no ejecutado | Parcial: E1 técnico; E2 no ejecutado |
| 12 · Dentro/solapada/fuera | E1 5/5 | 380/884/1.112; 0 ambiguas por ancla | no ejecutado | Parcial: control técnico; histórico no ejecutado |
| 13 · Comparación E2 | no ejecutado | 0 pares E2 | no ejecutado | No ejecutado (dependencia de M15) |
| 14 · V01 alcista | H 14/14 | 35 nacimientos UP con evidencia completa; testigo/control focal | no ejecutado | Parcial: control técnico; V01 no aceptada |
| 15 · V02 bajista | H 14/14 | 34 nacimientos DOWN con evidencia completa; testigo/control focal | no ejecutado | Parcial: control técnico; V02 no aceptada |
| 16 · V08 relevo | H 14/14 | 157 V08 con pérdida previa y vínculo opuesto; testigos DOWN/UP | no ejecutado | Parcial: control técnico; V08 no aceptada |
| 22 · Geometría vs +1 atributo | I 4/4 técnico + I2 6/6 | 3.082 parejas; réplica 2025 diff 2,83 pp, IC95 [1,31; 4,35]; recorrido 56.984/1.898/830 | inconcluso por magnitud <20 pp | Parcial: control/extendido; conclusión histórica inconclusa |
| 23 · Emparejamiento | I 4/4 técnico + I2 6/6 | 1.245 parejas 2024 / 1.837 en 2025; 52.497 sin pareja; selo de pares `55c88c23…` | ejecutado como control/extendido | Parcial: control/extendido; emparejamiento congelado |
| 24 · Cuarto cierre M15 | I 4/4 técnico + I2 6/6 con OHLC y pares congelados | 59.712 desenlaces; 203 censurados por hueco; 3.082 pares (1.245 en 2024 / 1.837 en 2025); recorrido 56.984/1.898/830 | ejecutado como control/extendido | Parcial: I1 + I2 con OHLC y pares congelados; conclusión INCONCLUSO <20 pp; réplica sin tocar para diseño sigue pendiente |
| 25 · Réplica 2025 | I 4/4 técnico | réplica 1.837 parejas, sin reajuste | inconcluso por magnitud | Parcial: réplica ejecutada; conclusión histórica inconclusa |
| 26 · Decisión con potencia/precisión | I 4/4 técnico | 1.837 ≥ 385; diff 2,83 pp <20 pp | inconcluso | Parcial: decisión con criterio propuesto; no validado |

Las casillas 17 y 18 siguen sin ejecución acreditada: F es censo 24/24 (no experimento histórico) y G queda en abstención/pendiente por falta de custodio independiente y de las 18 base. Ninguna casilla se marca aprobada por estos controles.
