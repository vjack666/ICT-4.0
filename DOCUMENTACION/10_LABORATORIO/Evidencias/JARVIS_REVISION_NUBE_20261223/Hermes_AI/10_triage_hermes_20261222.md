# Triage Hermes · t_653e398d (intento 42) — C ticks y D enlaces

Fecha: 22-12-2026. Autor: Hermes Default (triage derivado por Dot con autorización de responsable).
Alcance de esta entrega: delimitar qué puede probar Jarvis sin repetir E2/F2/I2 ni abrir reservas. **No resuelve A–I, no certifica H4 y no acepta V01/V02/V08.** Esta nota es bitácora; el resultado operativo va en la tarjeta t_6c90531f.

## 1. Síntoma y causa verificada

- Síntoma: tras la ejecución de C con OHLC (censo 512/507/486/11.226/216.429 checks) y de los controles D–H4/E1/H/I, quedaban pendientes (a) la completitud del prefijo de ticks para ordenar el primer toque dentro de las 486 velas empatadas de C y (b) los insumos externos/ausentes de H1→M15, H, I y G.
- Causa verificada para C: no es ausencia de OHLC (el zip `ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` lo contiene y coincide con V1 por `open_broker_epoch`, 0 diferencias). Es una limitación de **procedencia del prefijo**: el recibo de ticks es un resumen, no guarda la secuencia cruda ni el inicio/continuidad del flujo; por tanto acredita “primer evento observado”, no necesariamente “primer evento real”.
- Causa verificada para D: el recibo `verificar_preapertura_d_v2.json` se reproduce exactamente sobre la proyección GBP/USD `MSG_V2_AUTORIDAD_H4.sqlite3` (SHA `12ba49b1…`), no sobre el paquete 234 EUR/USD (`fc9406ab…`), que solo tiene método A y 234 cortes. El preflight es un control de cronología de enlaces almacenados, no la ablación de la vista del laboratorio ni un resultado histórico D.
- No se repitió C, E2, F2 ni I2. No se abrieron reservas, claves ni rutas privadas. No se tocó motor, producción ni credenciales.

## 2. Evidencia mínima verificada

### 2.1 C — ticks intravela (recibo y captura)

- `recibos/orden_intravela_c_ticks_forexclub.json`: 486 ventanas empatadas; 486 resultados únicos; shift 0 en todos.
- Cobertura exacta frente a `recibos/c_v1_ventanas.jsonl`: 486/486; 0 faltantes y 0 extra; conjuntos de velas idénticos.
- Niveles: para cada ventana, el conjunto de precios del primer toque coincide exactamente con el de `first_visit` de C (0 desajustes de conjunto).
- OHLC de captura: los 486 están en `CSV/GBPUSD/M15_OHLCV.csv` del zip; 0 niveles fuera del high/low de la vela; 0 desajustes de conteo `distinct_prices`.
- Cronología: las listas están ordenadas por milisegundos desde la apertura (índice 1), sin niveles duplicados. Recálculo independiente de veredictos: **120 `strict_order` / 366 `partial_tie`**; primer nivel único/empate: **426/60**. Los 366 parciales se explican por ms compartidos, no por orden incorrecto.
- Huellas: recibo `3f5c20e00f341b0f7c64addf73d300440834d2e86800c1d000c8e606dbc5dda7`; script `01572c085bb98bc8062b265a7efb7726bd9f81a7d70b12e20ea6fa3692323be5`; zip `23a7e6ccba4282126b871728c5d716b1c79a2979a672a7a76ac0e3b0837d8422`; `c_v1_ventanas.jsonl` `need286d53bc6985ce96cb9f9c0d43f2065efadedb7b3a9297f3766010abbd7f2`.
- Límite: el recibo no guarda ticks crudos, contador de secuencia ni metadatos de inicio del flujo. La comprobación cubre conjunto, cronología y recálculo, **no** la completitud del prefijo. Sin ticks crudos o manifest de inicio/continuidad, la etiqueta correcta es “primer evento observado del log recuperado”.

### 2.2 D — preapertura H4→H4 (proyección GBP/USD)

- `verificar_preapertura_d_v2.py` (SHA `f47520cf…`) re-ejecutado sobre `Piloto_EURUSD/.../GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` (SHA `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f`) reproduce el recibo (`56f18377724859881f72a300fd3734e55a24d82aecb594ed20a4e68e2f8a9c44`) sin diferencias: 12.448 frames (3.112 por método A–D); A/B: 123 eventos (88 BOS/35 CHoCH) con 72/35 estrictos; C: 113; D: 110; 0 tras enmascarar cualquier vínculo requerido.
- El paquete actual `entradas_aprobadas/MSG_V2_H4.sqlite3` (SHA `fc9406ab…`) tiene **solo método A**, 234 frames (feb–mar 2024, EUR/USD); no puede probar B/C/D.
- Distinción de lectura: el manifiesto/02 dicen “0/12.448 filas con nodos/enlaces” para la lectura plana del tablero. El `frames` tiene `delta.nodes` en las 12.448 filas y `delta.edges` en 10.755; el preflight extrae esos `delta` anidados. No es ausencia de grafos: es ausencia de campos top-level. La vista de laboratorio con enlaces tipados para la ablación D/E sigue no estar en esta copia.
- Alcance habilitado: control de lectura de cronología (before/tie/after/not_stored) y denominadores por relación. No habilita D/E completo, M15→H1/H4, históricos independientes ni autoridad.

### 2.3 Dependencias ya documentadas (verificadas contra 09/08/02/05/07)

- **H1→M15**: ausente y verificada. V1 tiene 36.411 enlaces intra-marco (D1 53, H1 6.842, H4 1.574, M15 27.942), 0 inter-marco y 0 sin resolver; no hay enlace padre H1→M15. El manifiesto prohíbe la transferencia H1→M15 y dice que cualquier uso de H1/M15 requiere autorización propia. La reconstrucción privada 8.419/8.423 H1 exactas está documentada pero no está en esta copia. Sin decisión de responsable y sin paquete/declaración de Dot: “no verificable”, no “inexistente” (la negativa de V1 sí está acreditada).
- **H**: no existe candidato nuevo de desarrollo con procedencia antes del seguimiento ni control local homologado. V2 GBP/USD tiene 340 grupos (69 nacimientos, 114 extensiones, 157 V08) y el control 14/14 es técnico; el paquete 234 tiene 11 autoridades/5 episodios pero es EUR/USD. Sin candidato/control: abstención y conservar transición; no abrir barrido masivo.
- **I**: no hay período de réplica elegible. El manifiesto deja `periodos_replica_elegibles=[]`, `replicas_utilizadas=0` y todos los periodos no elegibles por falta de partición/registro de uso. 2024 se usó como diseño y 2025 como réplica (I1/I2); 2026 está reservado. I2 es técnico con conclusión INCONCLUSO (<20 pp). Sin partición/holdout y tratamiento de 2026: abstención; no llamar réplica a un período ya usado.
- **G**: el paquete tiene 10 casos (4 base + 6 espejos), no las 18 base; no hay custodio con independencia efectiva (mismo perfil accesible a custodia y generador); la clave y la receta están selladas y no se abrieron. El ciego queda cerrado/pendiente con control abierto; 10/18 no es una ejecución ciega.

## 3. Control negativo de prefijo (fijado antes de nuevos desenlaces)

Ejemplo sintético, sin datos reales:

- Ticks completos: `(0,10000), (1,10040), (2,10000), (3,9990), (4,10040), (5,10030)`.
- OHLC completo: O=10000, H=10040, L=9990, C=10030. Primer toques: O@0, H@1, L@3, C@5. Orden **O,H,L,C**; `strict_order`.
- Omitir los primeros 2 ticks (k=3): sufijo `(2,10000), (3,9990), (4,10040), (5,10030)`.
- OHLC del sufijo: idéntico (10000/10040/9990/10030). Primer toques: O@2, L@3, H@4, C@5. Orden **O,L,H,C**; `strict_order`.
- Resultado: etiqueta igual, OHLC igual, **permutación cambiada** → FAIL/dependencia del prefijo. Comparar solo la etiqueta daría un PASS falso.

Criterios:

- **PASS**: orden y todos los timestamps de primer toque idénticos, y ningún primer toque en el prefijo omitido.
- **FAIL**: cambia el orden, la permutación o el veredicto, incluso si la etiqueta sigue siendo `strict_order`.
- **INCONCLUSIVO**: el orden es el mismo pero un primer toque se movió o un empate cruza el corte sin que la regla lo resuelva; no se puede afirmar “primero real”.

Para las 486 reales: si hay ticks crudos o un manifest de inicio/continuidad del flujo, truncar cada ventana al prefijo mínimo que conserva OHLC y recalcular; si el orden cambia, el recibo es dependiente del prefijo y debe quedar en “primer evento observado, no verificado como primero real”. Sin ticks crudos/metadatos, el control solo calibra sensibilidad; un PASS no demuestra que el prefijo real esté completo.

Límites: el control es sintético, sin spread/latencia/gaps reales, y solo prueba truncación de prefijo, no pérdidas interiores ni duplicados. La condición de OHLC idéntico es restrictiva (primer tick retenido = apertura y extremos re-touchados).

## 4. Checklist verificable para Jarvis

1. **C — verificar el recibo existente (sin re-consultar):** 486/486 de `c_v1_ventanas.jsonl`; conjuntos de niveles; cronología por ms; recálculo de veredictos; 120/366; 426/60; 0 fuera del OHLC GBPUSD. Si falla, corregir solo el reenvío/verificación, no los resultados.
2. **C — auditoría de prefijo (solo si se autoriza re-consulta read-only):** para una muestra (o las 486 si está permitido), registrar primer tick vs apertura, último tick, conteo y huecos; o guardar la secuencia cruda. Aplicar el control negativo sintético y, si hay datos, el truncamiento real. Etiqueta: “primer evento observado” salvo evidencia de inicio/continuidad; no certificar autoridad.
3. **D — preflight sobre la proyección GBP/USD SHA `12ba49b1…`:** ya reproduce; no re-ejecutar salvo comprobación de la entrada actual. Clasificar before/tie/after/not_stored por relación y evento; registrar denominadores; distinguir vínculo registrado antes del cruce de certificación. El paquete 234 EUR/USD es A-only y no sirve para B/C/D. La ablación D/E completa sigue bloqueada por la vista de laboratorio con enlaces tipados/extremos.
4. **H1→M15 — prueba negativa:** V1 36.411 intra-marco/0 inter-marco; contexto por snapshot al nacer, no arista; sin enlace persistente. No usar ticks de C para crear la ruta. Requiere decisión de responsable y paquete/declaración de Dot; si no llegan, “no verificable”.
5. **H — solo controles técnicos existentes:** V2 14/14 (340 grupos/69 nacimientos/114 extensiones/157 V08) y 234 17/17 (11 autoridades/5 episodios, EUR/USD). No crear par focal sin candidato/control; no abrir barrido masivo; abstención y conservar transición.
6. **I — solo controles técnicos existentes:** I1 4/4 y I2 6/6 (3.082 parejas; réplica 2025 diff 2,83 pp; INCONCLUSO <20 pp). No buscar réplica en 2024/2025 ni abrir 2026. Sin partición/registro: abstención.
7. **G — mantener ciego cerrado:** paquete 10/18, preflight `PRE_FLIGHT_VERIFIED_NOT_SENT`; no abrir clave; no ejecutar brazo asistido; no autodeclarar independencia. Sin custodio y 18 base: pendiente/abstención.
8. **No re-ejecutar** E2/F2/I2/C ni cambiar umbrales/diseño después de ver desenlaces. No marcar casillas aprobadas por controles técnicos.

## 5. Dependencias mínimas (solicitud exacta)

| Experimento | Falta exacto | Estado | Quién lo aporta |
|---|---|---|---|
| C ticks | Ticks crudos o manifest de inicio/continuidad del flujo para las ventanas auditadas | No acreditado | Jarvis (re-consulta read-only) o Dot (metadatos del broker) |
| H1→M15 | Decisión escrita de responsable (permitir/prohibir) + paquete privado GBP/USD H1/M15 de Dot o declaración + huella | No existe / no verificable | responsable + Dot |
| H | Candidato nuevo GBP/USD con procedencia documentada + control local homologado; límites/tamaño para aceptación general | No existe / abstención | responsable (designa) + Dot (evidencia/control) |
| I | Partición desarrollo/holdout con fechas/hash + registro de uso de periodos; tratamiento de la reserva 2026 | No encontrado / reservado | responsable (partición) + Dot (reserva) |
| G | Custodio con independencia efectiva + ejecutor separado + 18 base (3 por clase/sentido) + custodia de clave/receta | No existe / pendiente | responsable/Dot (custodio y casos) |
| D completo | Vista de laboratorio con enlaces tipados y extremos/tramos; el preflight solo es lectura | No está en esta copia | Jarvis/Dot (entrega de vista/extremos) |

## 6. Reutilización y límites

- Reutilizable: scripts `verificar_orden_intravela_ticks_c.py` y `verificar_preapertura_d_v2.py`, recibos, el control sintético y la plantilla de auditoría de prefijo.
- No reutilizable como independencia: las variantes A/B/C/D del preflight no son réplicas; 2024/2025 no son réplica no usada para diseño; los espejos de G no son observaciones independientes; el 0/12.448 plano no prueba ausencia de grafos anidados.
- No abrir reservas 2019–2023/2026, claves de G, motor, producción ni credenciales. No certificar H4 ni aceptar V01/V02/V08. No marcar A–I resuelto.

## 7. Huellas de control

- C: recibo `3f5c20e0…`, script `01572c08…`, zip `23a7e6cc…`, ventanas `need286d53…`.
- D: recibo `56f18377…`, script `f47520cf…`, proyección GBP/USD `12ba49b1…`, paquete 234 `fc9406ab…`.
- Matriz/bitácora: 09 `6bc8eed2…`, manifiesto `2104f11a…`.

Fin de la nota de triage. La entrega operativa se registra en t_6c90531f; el objetivo A–I sigue abierto y sin certificación H4.

## 8. Decisión de Triage de Hermes Default (dictamen Argos, t_202603b3 comentario 53)

- Síntoma: t_653e398d queda en Triage tras el run 42 (bloqueado 15:14). La entrega C/D es un auto-control, no una auditoría independiente; Argos dictamina INCONCLUSO global y no autoriza reanudación de A–I.
- Causa verificada: de alcance/procedencia, no de falta de OHLC. C acredita «primer evento observado del log recuperado» (recibo sin ticks crudos/secuencia/manifiesto de inicio); D preflight es un control determinista de cronología/cobertura sobre la proyección 12ba49b1…, no D completo ni resultado histórico; el paquete 234 es A-only (EUR/USD) y no prueba B/C/D.
- Opciones ensayadas: (a) reanudar toda A–I con Jarvis — descartada: resultado parcial y dependencias externas; (b) reanudar solo C/D estrecho — descartada para esta entrega: es ajuste de etiqueta, no remueve el bloqueo ni habilita E/F/G/H/I; (c) dejar Triage sin reintentos y sin cambios de enlaces — elegida.
- Evidencia: dictamen Argos (comentario 53): 486/486, 426/60, 120/366, 12.448/3.112 por método, 0 tras enmascarar cualquier arista, authority_certified=false, variants_are_not_independent=true; H1→M15 36.411/0; sin candidato H, sin partición I, sin custodio/18 base de G; sin verificador independiente. Tablero: run 42 bloqueado; los seis hijos en todo y gateados; sin ejecuciones activas.
- Límites: Argos no recalcularon hashes ni reejecutó; todos los números son atribuidos. El preflight es determinista, no causal; el control sintético solo prueba truncación de prefijo; el 0/12.448 plano no prueba ausencia de grafos anidados; 10/18 no es ejecución ciega; I2 INCONCLUSO <20 pp.
- Reutilizable: scripts y recibos C/D, control sintético, plantilla de auditoría de prefijo. No reutilizable como independencia: variantes A–D no son réplicas; 2024/2025 no son holdout; espejos de G no son observaciones independientes.
- Cuándo no aplica: no reanudar A–I, no abrir reservas, no certificar H4, no aceptar V01/V02/V08, no reencolar C, no cambiar enlaces.
- Punto de reanudación: si algún día se reanuda, solo la parte estrecha C (etiqueta observado/empate) y D (preflight) deben retirarse del bloqueo, con dependencias vigentes, sin trabajador activo y con verificador independiente para afirmaciones fuera de ese alcance. No por esta entrega.
- Delegación: no se crearon subagentes; no había trabajo independiente/disjunto que no duplicara la verificación de Jarvis ni la auditoría de Argos.
- Fin: esta entrega se cierra como triage; A–I sigue abierto sin ejecución acreditada de lo pendiente y sin certificación H4.

## 9. Triage Hermes Default · t_653e398d (intento 43 / t_d8050d4d)

Fecha: 22-12-2026. Autor: Hermes Default. Alcance: mapa por requisito y decisión de reanudación. **No resuelve A–I, no certifica H4 y no acepta V01/V02/V08.**

### 9.1 Síntoma y causa verificada

- Síntoma: tras el intento 42 (run 42, bloqueado 15:14) y los dos dictámenes padre (t_572cfd56 sobre el prefijo de C; t_e7447d2a sobre D/E y el sello de F), la tarjeta seguía en Triage con H/I/G en dependencia/abstención.
- Causa: no hay regresión técnica nueva. El impedimento es de **procedencia/alcance/insumo externo**: C tiene recibo de ticks pero no manifiesto de inicio/continuidad; D tiene preflight determinista sobre la proyección, no vista de laboratorio, ablación ni resultado histórico; F tiene un sello de piloto de 5 pares, no el censo, y la lista de 727 fronteras es de período completo y no congelada previamente; H no tiene candidato nuevo; I no tiene partición desarrollo/holdout; G no tiene 18 base ni custodio con independencia efectiva.
- El intento 42 sigue siendo válido como diagnóstico: la causa sigue siendo de alcance/procedencia, no de falta de OHLC ni de fallo de motor.

### 9.2 Evidencia mínima verificada (sin reabrir reservas ni el ciego)

- **C:** recibo `orden_intravela_c_ticks_forexclub.json` (SHA 3f5c20e0…): 486/486 empates, 486 velas únicas, 0 faltantes/0 extra, 0 desajustes de precio/época, 0 ms fuera de [0,900000), 120 strict_order/366 partial_tie, primer nivel 426/60, 0 discrepancias de veredicto. Sin ticks crudos/contador/secuencia/manifiesto de inicio-continuidad: etiqueta **primer evento observado**, no primero real. C-OHLC: 512/507/486/11.226/216.429 checks, 0 fallos.
- **D:** `verificar_preapertura_d_v2.json` reproduce exacto sobre la proyección GBP/USD SHA 12ba49b1…: 12.448 frames (3.112 por método A–D), A/B 123, C 113, D 110, 0 paquetes estrictos tras masking, authority_certified=false, variants_are_not_independent=true. D-H4 6/6 GBPUSD V2 (53.060/111.199; BOS 342/342; CHoCH 127/127; FVG 7.536/2.376; autoridad 501/340; interacción 4.212/2.091).
- **E:** E1 5/5 GBPUSD V2 (2.376 zonas; 380/884/1.112; 0 anclas competidoras); E2 v3 sellada antes de desenlaces (f543dd0a…) y ejecutada: 594/547/47, 9 pares, INCONCLUSA_POR_TAMANO_PILOTO; contraste diseño/replica 3 parejas.
- **F:** censo v1 24/24 y v2 32/32 (59.712 cruces; 29.223 episodios; recorrido OHLC 56.984/1.898/830; selos acfee051…/ccf007a8…). Sello de tramos H4 de t_e7447d2a: 218 casos, 5/5 hashes, 48 acciones frozen — muestra de piloto de 5 pares, no el censo F; la lista de 727 fronteras es de período completo y no congelada previamente. Sin tick/foto ni autoridad H4.
- **H:** `control_h_gbp_v2.json` 14/14 (340 grupos; 69 nacimientos 35/34; 114 extensiones; 157 V08; 69/69 evidencia; 157/157 vínculo opuesto; focales V01/V02/V08); `control_h_autoridad.py` 17/17 EUR/USD 234 (11 autoridades/5 episodios/93 aristas/0 revisiones focales). Sin candidato nuevo con procedencia; V08 no evalúa pérdida previa + dependencia opuesta; V01/V02/V08 no aceptadas.
- **I:** `control_i_gbp_v1.txt` 4/4 técnico PASS (3.082 pares; 1.245/1.837; 2025 diff 2,83 pp; IC95 [1,31; 4,35]; p=0,000333; 204 discordantes) y `control_i_gbp_i2_ohlc.json` 6/6 con OHLC y pares congelados (selo 55c88c23…); decisión **INCONCLUSO (<20 pp)**. Sin partición desarrollo/holdout con fechas/hash ni registro de uso; 2026 reservado.
- **G:** `verificacion_pre_flight_G.json` 10 casos (4 base + 6 espejos), status PRE_FLIGHT_VERIFIED_NOT_SENT, clave/receta selladas y no abiertas; 18 base no existen; no hay custodio con independencia efectiva (mismo perfil accede a custodia y generador).

### 9.3 Opciones ensayadas y decisión

- (a) Reanudar toda A–I con Jarvis — descartada: no hay input ejecutable nuevo; el titular escribe “no reencola Jarvis ni cierra A-I” en t_5be32004 y t_b73a35b7; Argos no reencola C.
- (b) Reanudar solo C/D estrecho — descartada para esta entrega: es etiqueta/preflight, no remueve el bloqueo de E/F/G/H/I ni habilita histórico independiente.
- (c) Dejar Triage, actualizar una sola vez la tarjeta con el mapa y dejar lo verificable separado — elegida. No se cambian enlaces ni estados de los hijos.

### 9.4 Arreglo aplicado y prueba

- **Arreglo:** ningún cambio de datos, criterios, enlaces o estados. Se corrige solo la etiqueta de C a **primer evento observado** (no “primero real”) y se documenta que el preflight D es control de cronología/cobertura, no D completo; el sello F se etiqueta como piloto de 5 pares, no censo; H/I/G quedan en parcial/abstención/bloqueado. Es reversible: si llega el manifiesto de inicio/continuidad, se actualiza la etiqueta y se aplica el control de prefijo a las 486.
- **Prueba:** recibos C (486/486, 426/60, 120/366, 0 fallos), D (reproducción exacta 12.448/3.112, 0 paquetes estrictos tras masking), E2 (25/25), F v2 (32/32), H (14/14 y 17/17), I (4/4 y 6/6 técnico; decisión INCONCLUSO) y G (preflight 10/18, PRE_FLIGHT_VERIFIED_NOT_SENT). No se reejecutó C/E2/F2/I2.
- **Límite de la prueba:** los controles son técnicos/procedimiento, no histórico ni independiente; no certifican H4 ni aceptan V01/V02/V08.

### 9.5 Límites y reutilización

- No se certifica H4, no se aceptan V01/V02/V08, no se atribuye independencia, no se reejecuta C/E2/F2/I2, no se abre ninguna reserva, no se toca motor/producción/credenciales y no se abre MT5.
- Reutilizable: recibos/scripts C y D, control sintético de prefijo, sellos E2/F y recibos H/I/G. No reutilizable como independencia: variantes A–D del preflight, espejos de G, 2024/2025 como réplica, el sello de piloto F como censo.
- Punto de reanudación: si llegan los insumos, reanudar t_9225aaea (o el subcuadre estrecho) con la lista exacta de §9.2 y sin repetir C/E2/F2/I2. No por esta entrega.
- Delegación: no se crearon subagentes; la comprobación fue directa y ya disyunta (estado del tablero, recibos H/I/G, dictámenes padre).

## 10. Relevo Turing → Jarvis/Argos · t_edef2cb4 (23 dic. 2026)

**Alcance:** relevo operativo del diseño t_d32861c8 (hecho, intento 62). No es una segunda ejecución de A–I ni una nueva auditoría. No se modifica t_653e398d (sigue en Triage) ni sus hijos (siguen en TODO como artefacto de estado). No se re-ejecuta C, E2, F v2 ni I2.

### 10.1 Síntoma y causa verificada

- Síntoma: la principal seguía en Triage y sus seis continuaciones en TODO, pero Turing había diseñado seis frentes sin ejecutar. No hay nuevo fallo técnico: el impedimento es de estado + insumo/independencia.
- Causa verificada: el único tramo implementable con insumos de desarrollo ya autorizados es el inventario/ledger y los controles sintéticos sobre manifiestos congelados (alcance de t_9225aaea). B–C falta matriz de casos/escenarios y manifiesto/ticks; D–E falta paquete histórico, registro 3, autorización M15 y regla de autoridad; F no tiene materializada la lista de 727 (solo selo b5f7676e…) ni tick/foto/terna; G falta 14 base de 18 (`missing_for_18: 14`) y custodio independiente; H falta candidato y serie point-in-time; I no tiene bloque elegible (2019-2023/2026 reservados; 2024-2025 usados en diseño). El piloto F de 218/289 está sellado y no se re-ejecuta.

### 10.2 Arreglo aplicado y prueba

- **Arreglo:** se crean dos tarjetas reales: `t_ce5a3940` (Jarvis, running, parent `t_d32861c8`, modelo nous/upstage/solar-mini-4-5:free, idempotencia `ict4-inventario-ai-20261223-v1`) y `t_5e8c0ea4` (Argos, todo, gated por `t_ce5a3940`). Se comenta el origen, los seis hijos y los SHA de los 5 manifiestos. Se notifica por el puente (mensaje `afc4867b-4a1b-4123-916f-22ea782053b2`, entregado a la bandeja local de GPT).
- **Prueba de despacho:** `t_ce5a3940` pasa a running con run 64; `t_5e8c0ea4` queda gated; `t_653e398d` sigue triage y los seis hijos todo. No se modificó ningún estado ni enlace existente.
- **Recibos de referencia:** `08_manifiesto_entradas_frozen` 2104f11a…; `manifiesto_muestra` 94fac86c…; `MANIFIESTO_LISTA_F` 948b223c…; `ae_extremos_corrigido` 1621ae22…; `I_registro_uso` bcd948b6… .
- **No hay recibo nuevo de Jarvis en este momento:** el relevo es despacho activo, no ejecución. La ejecución y la auditoría corresponden a `t_ce5a3940` y `t_5e8c0ea4`.

### 10.3 Límites y reanudación

- No se certifica H4, no se aceptan V01/V02/V08, no se abre la clave de G ni reservas 2019-2023/2026, no se usa 2024-2025 como réplica, no se toca motor/D1/H4 operativo/producción/MT5/órdenes/permisos/Git remoto.
- Reanudar: cuando Jarvis cierre `t_ce5a3940` con recibo en `Hermes_AI/inventario_ai_20261223/`, Argos desbloquea `t_5e8c0ea4` y verifica SHA, clasificación 18/18 G (4/14), I=`ABSTENCION_SIN_BLOQUE_ELEGIBLE`, 5/5 controles e idempotencia. Solo con PASS de Argos se devuelve el resultado a `t_653e398d`; la principal sigue en Triage hasta evidencia.