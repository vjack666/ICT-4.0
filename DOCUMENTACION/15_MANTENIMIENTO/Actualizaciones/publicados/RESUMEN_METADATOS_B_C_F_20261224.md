# Resumen agregado de metadatos de evidencia B–C–F (24-dic-2026)

**Tarjeta:** `t_633599bc` · **Origen:** `t_1f568672` (run116) · **Este run:** 118 · **Rol:** default (Hermes, segundo nivel por relevo de Dot) · **Fecha:** 2026-12-24 · **Modelo:** `upstage/solar-mini-4-5:free` (gratuito)

**Alcance:** un único resumen agregado de resultados de metadatos y criterios de B, C y F para el versionador. No reproduce recibos privados, manifiestos, hashes, rutas personales ni datos crudos; no reejecuta experimentos, no abre MT5, reservas, motor ni producción, y no declara PASS científico ni certificación.

**Naturaleza:** documento de síntesis, no una copia de los recibos ni una versión sustitutiva. Los originales privados y sus huellas se conservan localmente y no se publican.

---

## 1. Veredicto

- **B — diseño y fuentes:** los metadatos de diseño quedaron revalidados y las fuentes de niveles, OHLC y orden intravela se comprobaron como existencia y coherencia. Faltan el **recibo point-in-time del proveedor** y el **par foto/tick del mismo instante**; sin ellos B no pasa a aceptación y no se acredita "primero real".
- **C — cobertura vs. secuencia:** la cobertura OHLC está verificada (49.766 velas, 0 huecos >96 h), pero el **manifiesto nativo de inicio/continuidad no consta por acceso**. La etiqueta "primero real" queda **INCONCLUSO**: se afirma "primer evento observado del log recuperado", no "primero real".
- **F — sello vs. lista:** el **payload sellado** se verifica contra su sello (59.712 eventos, 699 niveles con cruce, 727 declarados, 28 sin cruce). La **lista original de 727 no existe como archivo** (ausencia comprobada por construcción del script) y la **terna H4 + tick + foto** es **ausencia declarada**. No hay certificación de H4 ni PASS de F.
- **Global:** sin PASS científico de B, C ni F; sin certificación de H4; sin aceptación de V01/V02/V08 ni unificación C78.

## 2. Conteos y controles

| Marco | Valor |
|---|---|
| Insumos registrados | 13 (más 1 control de proceso: 0 reejecuciones / 0 escrituras) |
| Criterios | 12 |
| Controles verificados/cumplidos | 6 — B1, C2, C4, F1, F4, X1 |
| Criterios no acreditados | 6 — B2, B3, C1, C3, F2, F3 |
| Insumos de existencia comprobada | 8 de 13 |
| Ausencia comprobada | 1 de 13 |
| Ausencia declarada | 1 de 13 |
| No consta por acceso | 2 de 13 |
| Reejecuciones | 0 |
| Escrituras en originales | 0 |
| Publicaciones duplicadas en la rama | 0 (la ruta no existía antes de esta entrega) |

## 3. Insumos (13)

| Insumo | Objeto | Origen (categoría) | Cobertura agregada | Acredita | No acredita | Estado | Faltante / remedio |
|---|---|---|---|---|---|---|---|
| B-DISENO | Diseño `C-OHLC-20261222-v1`, 2026-12-22 | Laboratorio local, pre-registrado antes de leer desenlaces | 512 ventanas planificadas / 508 válidas / 507 con primera visita / 486 con empate | Regla de congelación, identidad de nivel, instante de disponibilidad y vínculo OHLC por `open_broker_epoch` (0 diferencias en 74.593 cierres M15) | Aceptación de B, primero real, orden intradía como orden real, foto, autoridad H4 | EXISTE COMPROBADO | — |
| B-FUENTE-NIVELES | Memoria V1 de niveles GBPUSD | Almacén local, lectura exclusiva | 296.315 eventos / 81.193 objetos / 47.819 creaciones / 107.985 estados / 20.172 multi-estado / 18.619 empates / 20.179 grupos; 145 checkpoints | Unidad y eventos de niveles | Cobertura de ticks ni orden intravela | EXISTE COMPROBADO | — |
| B-OHLC | OHLCV M15 de 3 pares | Archivo local, `OBSERVE_ONLY_NO_ORDER` | 74.593 cierres M15 (H1 18.650, H4 4.665, D1 777), 0 diferencias | Vínculo temporal niveles–velas | Orden intradía ni autoridad | EXISTE COMPROBADO | Persistir OHLC intradía |
| B-ORDEN | Orden intravela con ticks BID (sonda y 486) | ForexClub MT5 demo GBPUSD BID 2024–2025 | 486 ventanas empatadas; sonda 922 ticks / 5 precios; 120 strict / 366 partial | Orden observado en la sonda y en las 486 | Continuidad de inicio ni primero real | EXISTE COMPROBADO | Par tick/foto del mismo instante o declaración de ausencia |
| B-FOTOS | Foto / par tick+foto de B | No localizable | — | — | — | NO CONSTA POR ACCESO | Entrega autorizada o declaración explícita de ausencia |
| C-VENTANAS | Metadatos por ventana (`c_v1_ventanas.jsonl`, 512 filas) | Salida de pipeline propio, no manifiesto de fuente | 512/512 registradas; ventana inicial 16/16 velas, 6 primeros niveles, 77 congelados, 7 dinámicos | Cobertura de velas y localización de la ventana | Inicio/continuidad nativa, secuencia, BID | EXISTE COMPROBADO | Manifiesto nativo |
| C-ORDEN | Orden intravela con ticks BID | ForexClub MT5 demo GBPUSD BID 2024–2025 | 486 empatadas; 120 strict / 366 partial; 426 primeros niveles / 60 empates (426+60=486) | Orden observado en la sonda y en las 486 | Continuidad de inicio ni primero real | EXISTE COMPROBADO | Secuencia nativa / manifiesto de inicio-continuidad |
| C-COBERTURA | Cobertura OHLC M15 y tolerancia 96 h | Local, lectura exclusiva | 49.766 velas; 0 duplicadas, 0 desordenadas, 0 OHLC inválidas; 0 huecos >96 h; máximo 49 h 15 min | Coherencia interna de la serie OHLC | Exhaustividad de ticks ni prueba de completitud | EXISTE COMPROBADO | — |
| C-MANIFIESTO-NATIVO | Manifiesto nativo de inicio/continuidad/cobertura por ventana | Proveedor de datos; no consta en la superficie autorizada | — | — | — | NO CONSTA POR ACCESO | Extracto mínimo autorizado (o muestra auditable con la regla) + clave de vela y regla de empates; si no, cierre con etiqueta degradada |
| C-NO-EXTRAER | Lectura de una ventana para las 486 | Decisión de método | Una ventana (la inicial del cohorte) | Que una ventana no admite "primero real" sin secuencia/manifiesto | Lectura para las 486 | CUMPLIDO | — |
| F-PAYLOAD | Payload sellado recuperado (`F-CIERRE-20261224-v1`, 2026-12-24) | Proyección ex post con re-serialización canónica, no copia de backup | 59.712 eventos / 11 claves por evento / 699 niveles con cruce / 727 declarados / 28 sin cruce | Autenticidad contra el sello | Copia original, lista completa, orden intradía, contemporaneidad | EXISTE COMPROBADO | — |
| F-LISTA-727 | Lista original de 727 niveles H4 SWING | Interna del sello; nunca persistida por el script | 727 declarados / 699 con cruce / 28 sin cruce; el piloto (218 casos / 289 filas) no es la lista | Nada sobre la lista completa | Lista completa ni reproducción de la huella | AUSENCIA COMPROBADA | Respaldo autorizado o recomputación read-only del estadio 1 con serialización documentada → recalcular la huella → comparar → Argos audita |
| F-TERNA | Terna H4 + tick + foto autorizada para el histórico | No localizable | — | — | — | AUSENCIA DECLARADA | Autorización de tick/foto o declaración explícita de ausencia; no reconstruir ni certificar |

Control de proceso: **F-REEJECUCION** — sin reejecución ni escrituras en originales: **VERIFICADO** (0 reejecuciones, 0 escrituras; F v2 y piloto sellados no se repiten).

## 4. Criterios (12)

| ID | Criterio | Estado | Evidencia mínima |
|---|---|---|---|
| B1 | Metadatos de diseño de B revalidados | VERIFICADO | Lectura local; 0 escrituras; recibos coherentes |
| B2 | Recibo PIT del proveedor de B | NO VERIFICADO | No consta por acceso |
| B3 | Foto / par tick+foto de B | NO VERIFICADO | No consta |
| C1 | Manifiesto nativo de inicio/continuidad por ventana de C | NO CONSTA POR ACCESO | Puente: 0 series de ticks, recursos y prompts vacíos |
| C2 | Cobertura OHLC sin huecos >96 h | VERIFICADO | 49.766 velas; máximo 49 h 15 min; estado "auditado_no_prueba_completitud" |
| C3 | Etiqueta "primero real" de C | NO ACREDITABLE | INCONCLUSO (Argos); etiqueta degradada |
| C4 | No extrapolar una ventana a las 486 | CUMPLIDO | Una ventana NO ADMIBLE; las 486 no recalculadas |
| F1 | Payload sellado de F = huella | VERIFICADO | SHA exacto y conteos coherentes (59.712 / 699 / 727 / 28) |
| F2 | Lista de 727 recuperada | NO (ausencia comprobada) | Construcción del script: 750 eventos → 727 niveles, sólo la huella se escribió |
| F3 | Terna H4 + tick + foto autorizada | NO (ausencia declarada) | H4 presente en el payload; sin ticks ni foto de F |
| F4 | Sin reejecución ni escrituras en originales | VERIFICADO | 0 escrituras, 0 reejecuciones |
| X1 | Manifiesto de publicación sin datos crudos, hashes crudos ni rutas personales | VERIFICADO | Este documento saneado |

## 5. Detalle por bloque y motivo exacto

**B.** El diseño quedó fijado antes de leer desenlaces y las cuentas observadas se reproducen sobre V1 + OHLC reconciliados por `open_broker_epoch`; el orden intravela observado es consistente con la sonda de ticks. Lo que no acredita: aceptación de B, "primero real", orden intravela como orden real de la secuencia completa, autoridad H4 ni PASS global. Faltante exacto: recibo PIT del proveedor + autorización escrita + foto/tick del mismo instante (o declaración de ausencia).

**C.** El manifiesto nativo de inicio/continuidad no consta en la superficie autorizada (no se afirma inexistencia). La cobertura OHLC se auditó como serie coherente, no como exhaustividad de ticks; la ausencia de huecos >96 h no prueba completitud de ticks. El orden intravela es evidencia de orden observado, no de continuidad de inicio. Una ventana no admite lectura para las 486 y no se recalcularon. Verdicto: **INCONCLUSO** para "primero real"; etiqueta correcta "primer evento observado del log recuperado".

**F.** El payload se recuperó por proyección ex post con re-serialización canónica y cuaja contra el sello; es reconstrucción ex post, no copia contemporánea. La lista de 727 nunca se escribió como archivo (el script la construye en memoria y sólo publica su huella), así que su ausencia se sigue de la construcción y de un barrido documentado; no es una lectura "no disponible". La terna H4 + tick + foto no aparece: H4 está en el payload, pero no hay ticks crudos para F ni foto autorizada del histórico. Se acepta el payload como insumo suficiente para F3 (decisión de 24-dic) con `pass_f=false` y `certificacion_h4=false`; no se reejecuta F v2, el piloto ni el censo, y no se crea selección nueva.

## 6. Límites y no-afirmaciones

- No se certifica H4 y no hay PASS de B, C ni F; no hay aceptación de V01/V02/V08 ni unificación C78.
- No se afirma inexistencia de lo "NO CONSTA POR ACCESO"; sólo se afirma ausencia comprobada la lista de 727 (por construcción del script).
- La ausencia de huecos >96 h no prueba exhaustividad de ticks ni completitud de la serie.
- El OHLC intradía no ordena actualizaciones intravela; sólo valida offset y high/low de la vela.
- El reloj histórico del bróker no está verificado; no se fijan sesiones; BID es declarado en la fuente, no verificación lado por lado.
- Graphify es un índice: su índice no es alcanzable desde HEAD ni ancestro y su memoria no prueba el árbol actual ni una ejecución. Engram sólo devolvió contexto genérico de ICT 4.0, sin entrada específica de B/C/F.
- No se recalculan las 486, no se re-ejecuta B run3 ni F v2, no se abre MT5 ni se descarga de proveedor, no se abren reservas y no se tocan órdenes, credenciales, motor, producción ni Git remoto.
- Esta publicación no es certificación científica ni de aceptación; no sustituye los recibos privados.

## 7. Verificación y publicación

- **Verificación:** conteos y estados contrastados entre el manifiesto local de publicación, el recibo estructurado y el recibo de metadatos; coinciden en 13 insumos, 12 criterios, 6 verificados/cumplidos, 6 no acreditados, 0 reejecuciones y 0 escrituras. La verificación es documental y de sólo lectura sobre los insumos; no modificó originales ni reejecutó nada.
- **Rama:** `docs/plan-y-traspaso-ia` (rama documental existente), sin ramas nuevas ni worktrees.
- **Base:** `5567161ec0bdbd0fe446f1fdcdb1b76ccf09105f`, verificada en remoto antes de escribir.
- **Documento del lote:** este resumen, el único entregable publicado. No se modifican índices, ni otros documentos, ni artefactos de trabajo G.
- **Publicación no es certificación:** no certifica B, C, F ni H4.
- **Recibo idempotente:** el SHA-256 del documento, el commit y la ruta comprobable se registran en la tarjeta y en el recibo local de publicación; no se incluyen aquí para evitar auto-referencia. Antes de reejecutar la publicación se comprueba si la ruta ya existe en remoto; si existe y coincide, no se duplica.
- **Datos no publicados:** manifiestos privados, recibos estructurados, hashes completos o truncados, rutas personales, precios/ticks reales, registros reconstructibles, reservas, secretos, credenciales, recetas o paquetes G, y conversaciones.

## 8. Punto de reanudación

Si Dot autoriza, cada faltante se cierra con su fuente y su criterio, sin reejecutar lo ya cerrado:

1. **B:** recibo PIT del proveedor + autorización escrita + foto/tick del mismo instante → revalidar identidad, regla, versión, instante y vínculo.
2. **C:** extracto mínimo autorizado (ticks o manifiesto de inicio/continuidad) + clave de vela y regla de empates → ascender a "primero real" sólo con control negativo sobre la ventana real; si no, mantener etiqueta degradada.
3. **F:** respaldo autorizado o recomputación read-only del estadio 1 → recalcular la huella y auditar la reconciliación con Argos.

Nada de esto autoriza reejecutar F v2/piloto/censo, reabrir reservas ni recalcular las 486.

## 9. No repetición e integridad

No se recalculan las 486; no se repite la abstención previa; no se invoca el replay; no se re-ejecuta el censo B ni F v2/piloto; no se abre MT5; no se descarga de proveedor; no se abren reservas; no se tocan órdenes, credenciales, motor, producción, worktrees ni ramas nuevas. 0 escrituras en originales. La única escritura es este documento de entrega. Los SHA de los insumos no se publican y no se recalculan aquí.