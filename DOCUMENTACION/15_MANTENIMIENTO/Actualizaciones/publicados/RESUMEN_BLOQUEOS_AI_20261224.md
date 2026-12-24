# Resumen agregado saneado — bloqueos reales y dependencias A–I (t_653e398d)

**Fecha/hora:** 2026-12-24 16:45 UTC / 11:45 HPS (UTC-05:00)
**Alcance:** resumen agregado saneado del informe de lectura sobre `t_653e398d` (ICT4 — Objetivo integral del crudo A–I). No es una certificación, no es una orden de ejecución y no sustituye el recibo privado.
**Recibo de origen:** `RECIBO_BLOQUEOS_AI_20261224T1645Z` (MD y JSON privados; no se publican).
**Método:** consulta al SQLite del tablero en modo solo lectura; conteos 73 tareas / 65 enlaces / 164 comentarios / 114 ejecuciones; `PRAGMA integrity_check` = `ok`. No se escribió en el tablero, no se ejecutó ni repitió ningún experimento, no se abrieron reservas y no se tocó producción, MT5, órdenes, credenciales ni Git remoto.

---

## 0. Lectura rápida

- `t_653e398d` está en `triage`, `block_kind=needs_input`, con **6 reincidencias** de bloqueo. No está en `todo`, `ready` ni `done`.
- **11 padres, todos `done`.** Son las 6 de preparación/descomposición (`t_bffafd26`, `t_02485bdb`, `t_c1e61cc5`, `t_e7466d96`, `t_5808ac3e`, `t_bb26754f`) y las 5 de ejecución (`t_5be32004` B–C, `t_b73a35b7` D–E, `t_e5af467e` F, `t_4e981897` G, `t_17aaad9d` H). No queda una dependencia Kanban técnica abierta: el bloqueo real es el criterio de aceptación/verificación, no un padre incompleto.
- **1 hijo, `t_9225aaea`, `todo`, 0 ejecuciones.** Es un artefacto de estado, no una ejecución pendiente: su alcance se ejecutó en `t_ce5a3940` (5/5 manifiestos, 18/4/14, I en abstención, 5/5 controles, idempotente) y su revisión independiente `t_5e8c0ea4` es INCONCLUSO; `t_0e92d0d7` cierra el punto 4 (`PASS_IDEMPOTENTE` 7.116/6.512 s; 4 archivos byte-idénticos) y deja el punto 5 parcial. No se reencola, no se reejecuta y no se invierte su arista.
- **9 bloqueos reales:** B, C, D–E, F, G, H, I, verificación independiente efectiva y certificación/integración (H4, V01–V02/V08, C78).
- **A parcial** (casillas 1 y 19: inventario y testigo, sin cadena completa ni interacción verificable en V2). **Casilla 21 fuera de alcance** por instrucción explícita; no se creó plan, mapa ni grafo paralelo.
- **56/56 es recálculo documental independiente `PASS_DOCUMENTAL` de Argos `t_a3e659e2`/run112** (22/22 lecturas, 6/6 huellas MATCH, 0 FAIL/INCONCLUSO). No es certificación H4 ni `PASS_GLOBAL`. El dictamen `t_e3997fcc` fue `INCONCLUSO_POR_ACCESO` (0/56) por acceso, no por fallo del documento, y quedó superado por el catálogo privado y el recálculo posterior.
- **Arquímedes C** (`t_c618e550`/run108) es **NO ADMIBLE** para una ventana concreta: 24/24 `.tkc` con huella correcta, pero faltan secuencia nativa/manifiesto de inicio-continuidad, autorización escrita de la fuente, cobertura comparable y el ZIP OHLCV autorizado. No recalcularon las 486 ventanas. El primer evento observado no está acreditado como “primero real”.

---

## 1. Los 11 padres Done

| # | ID | Título | Estado / última ejecución | Causa real |
|---|---|---|---|---|
| 1 | `t_5be32004` | B–C: censo de niveles y replay con niveles congelados | done (12:47 UTC) | Run 97: recibo documental C 486/120/366/426/60, abstención del replay C486 y 97/97 PASS documental; B queda `PENDIENTE_ACCEPTACION` (77/77 técnico, no PASS). Causa: entrega acotada; no cierre global. |
| 2 | `t_b73a35b7` | D–E: ablaciones y FVG/Fibonacci sobre las mismas velas | done (13:10 UTC) | Run 103: D/E acotado sobre 1013 (D 419/469; E 594/594; 95/221/278; 27 anclas; E2 594/547/47/9 inconclusa por tamaño), `PASS_VERIFICACION_LEEME`; sin PASS metodológico. Causa: entrega acotada. |
| 3 | `t_e5af467e` | F: censo M15→H4 con fronteras H4 congeladas | done (12:57 UTC) | Run 102: cierre documental F; payload 11.384.796 B con huella en recibo privado; 59.712/11/699/727, 61/61, F3 18/18, censo 32/32; lista 727 no recuperada; histórico `PENDIENTE_TICK_FOTO`. Causa: cierre documental, no PASS de F. |
| 4 | `t_4e981897` | G: brazo ciego con custodio independiente y 18 base | done (13:10 UTC) | Run 104: preparación G 18/4/14, paquete 10/18, `separation_effective=false`, `same_identity_as_custody_owner=true`, sin ejecución ni PASS. Causa: abstención por insumos, no ejecución. |
| 5 | `t_17aaad9d` | H: contrastes focales V01/V02/V08 con candidato nuevo | done (12:51 UTC) | Run 100: búsqueda exhaustiva en V1/V2/234, 0 candidatos con procedencia; abstención con transición conservada; V01–V08 abiertos; sin H4. Causa: ausencia de candidato, no ejecución. |
| 6 | `t_bffafd26` | Freeze ICT4 inputs and establish isolated lab copy | done (22 dic. 17:45 UTC) | Run 39: congelación de revisión, inventario de tiendas, auditoría de proveedor/temporalidad/período/uso y copia aislada con verificación 30/30; verificación independiente de Argos nula (0 ejecuciones/hashes/consultas). Causa: preparación completada; independencia formal nula. |
| 7 | `t_02485bdb` | Complete MSG V1/V2 memory inventory and lineage audit | done (22 dic. 16:36 UTC) | Run 4: inventario V1/V2 y linaje; D1→H4 persistida, H4→H1 reconstruible causalmente, H1→M15 ausente comprobada; testigo H1 reproducido. Causa: entrega documental completa. |
| 8 | `t_c1e61cc5` | Define level identity, roles, and lifecycle rules | done (22 dic. 17:20 UTC) | Run 5: especificación oficial de identidad/roles/ciclo de vida; validador 43/43 fixtures + 23/23 checks (código 0); contacto V1 NO_VERIFICABLE por falta de OHLC intradía. Causa: contrato técnico entregado; histórico no ejecutado. |
| 9 | `t_e7466d96` | Execute replay and measurement experiments A–I | done (22 dic. 17:10 UTC) | Run 6: controles técnicos/procedimiento D/E/H/I (30/30, 16/16, 17/17, 5/5), suite previa reejecutada y límites documentados; sin H4 ni V01–V08. Causa: controles técnicos entregados; histórico no ejecutado. |
| 10 | `t_5808ac3e` | Run causal validation with independent verifier | done (22 dic. 17:26 UTC) | Run 33: validación causal documentada como VERIFICACIÓN PENDIENTE; no hay independencia efectiva (custodio/generador en el mismo perfil; verificador de cierre construyó la regla/redactó resultados; Argos autor de A sin ejecución de B–I). Causa: dependencia de independencia, no ejecución. |
| 11 | `t_bb26754f` | Integrate existing 26-box checklist and close out | done (22 dic. 17:37 UTC) | Run 34: integración en la matriz de 26 casillas, comandos, cierre e independencia; suite 39/39, especificación 43/43+23/23, almacén 234 57/57, replay PASS y hashes 55/55 sin discrepancias; verificación de independencia PENDIENTE. Causa: integración entregada; independencia no resuelta. |

**Nota sobre ejecuciones interrumpidas:** `t_b73a35b7` run 98, `t_e5af467e` run 99 y `t_4e981897` run 101 fueron `rate_limited` (cuota) y fueron reencolados sin contar fallo; sus últimas ejecuciones terminaron `done`. Lo mismo ocurre con runs 38 y 29 de `t_bffafd26`/`t_5808ac3e`. No son causas reales ni fallos del motor.

---

## 2. El hijo artefacto

`t_9225aaea` — “A–I restante: ejecución histórica B–C/D–E/F y pendientes G/H”.

- Estado `todo`, 0 ejecuciones, una arista entrante desde `t_653e398d`.
- Naturaleza: **artefacto de estado**, no trabajo ejecutable. Su alcance se ejecutó en `t_ce5a3940` (PASS 5/5 manifiestos, 18/4/14, I en abstención, 5/5 controles, idempotente) y su revisión independiente `t_5e8c0ea4` es INCONCLUSO; `t_0e92d0d7` cierra el punto 4 y deja el punto 5 parcial.
- No se reencola, no se reejecuta y no se invierte la arista. `t_653e398d` permanece como padre para que el despachador no la promueva.

---

## 3. Bloqueos reales por categoría

La siguiente tabla separa lo que es bloqueo real (insumo/evidencia/criterio) de las dependencias ya `done` y del artefacto retenido. La clasificación sigue las categorías del encargo: insumo ausente, insumo inaccesible, insumo no admisible, restricción de cuota, fallo de herramienta o dependencia metodológica.

| Categoría | Tarjeta/entrega | Qué falta (insumo o evidencia concreta) | Clasificación | Evidencia verificada (sin reanalizar 486) | Criterio verificable de salida | Responsable | ¿Resoluble con lo disponible en Eva? |
|---|---|---|---|---|---|---|---|
| **B — Aceptación e histórico** (casillas 2–5) | `t_5be32004` / B | Matriz de aceptación por casilla/escenario con motor autorizado; OHLC intradía y foto; orden intravela; primer contacto real; excepción explícita para la inversión del motor | Insumo ausente + dependencia metodológica | B 77/77 + run_3 4/4 byte-idéntico; 81.193 objetos / 47.819 creaciones / 107.985 estados / 60.310 transiciones / 20.172 multi-estado / 18.619 empates / 20.179 grupos / 37.499 filas no estrictas; `PENDIENTE_ACCEPTACION`, no PASS | Matriz de aceptación por casilla con SHA, conteos y denominadores; 0 escrituras en originales; B no se marca PASS hasta entonces; si no hay insumo, abstención explícita | default (Jarvis) / Argos | **Parcial:** el censo técnico y los controles de datos están hechos; la aceptación/histórico necesita motor autorizado, OHLC/foto y orden. No es solo permiso: faltan insumos. |
| **C — Replay y orden intravela** (casillas 6/20) | `t_5be32004` / C | Ticks crudos o manifiesto de inicio/continuidad por ventana; autorización documental de la fuente; declaración de ausencia de OHLC intradía; foto/orden si se pide orden real | Insumo inaccesible / insumo no admisible | C 486/120/366/426/60; 24/24 `.tkc`; el .tkc mensual tiene 5.821.010 B; ledger 922 ticks/5 precios; el primer evento observado no es “primero real”; Arquímedes NO ADMIBLE para “primero real” | 24/24 `.tkc` + secuencia nativa/manifiesto por ventana + autorización escrita + cobertura comparable + ZIP OHLCV/foto; sin eso, “observado”, no “primero real”; no se sustituye un toque desfavorable | default (Jarvis) + Dot/Rubén (autorización/fuente) | **No:** OHLC M15 no ordena intravela; ticks/secuencia/autorización son externos. La preparación y los recibos sí pueden mantenerse en Eva. |
| **D–E — Histórico y metodología** (casillas 7–13) | `t_b73a35b7` | Vista de laboratorio con enlaces tipados y extremos/tramos; regla de autoridad; autorización M15; ablación/clasificación histórica sobre velas reales; E2 con tamaño adecuado | Insumo no admisible + dependencia metodológica | D 419/469, 191/315; ablación 419/419/419 y 122/297/127/297, 0 discrepancias; E 594 = 95/221/278, 27 anclas; E2 594/547/47/9 inconclusa por tamaño (9 << 193); `PASS_VERIFICACION_LEEME` es reproducción, no metodológica; la proyección tipada existe, pero la copia 234 tiene 0/12.448 con grafo top-level | Ablación/clasificación histórica con identidades/tiempos congelados, extremos sin desenlaces, regla de autoridad y autorización M15; SHA/conteos; E2 intacta y no re-ejecutada; sin PASS de D/E hasta entonces | default (Jarvis) / Argos | **Parcial:** la proyección tipada existe y el paquete 1013 está listo; la copia 234 no tiene grafo y falta autorización M15/extremos. No es resoluble solo con Eva. |
| **F — Histórico M15→H4 y lista de 727** (casilla 17) | `t_e5af467e` | Terna H4 del plan + tick/foto para el histórico; **lista original de 727 fronteras no recuperada** (no 727 eventos); 8 rutas, 3 opciones: respaldo autorizado, recomputación read-only autorizada o aceptar el payload como insumo suficiente | Insumo ausente (lista) + insumo no admisible (tick/foto) | Payload 11.384.796 B (huella en recibo privado, no publicada); 59.712 eventos/11 claves/699 niveles con cruce/727 declarados; 61/61, F3 18/18, censo 32/32; histórico `PENDIENTE_TICK_FOTO`; lista 727 `FALTANTE (no recuperado)`; 699/28 | Terna H4 + tick/foto + lista documentada o respaldo/recomputación autorizada; SHA/conteos; F no es PASS; histórico `PENDIENTE_TICK_FOTO` hasta entonces | default (Jarvis) / Arquímedes (insumo) / Argos | **Parcial:** payload y F3 están disponibles; el histórico y la lista 727 necesitan terna/tick/foto y una autorización de respaldo/recomputación. No son solo permisos. |
| **G — Brazo ciego** (casilla 18) | `t_4e981897` | Custodio independiente con separación efectiva y prueba negativa de acceso; 18 base canónicas (3 por clase y sentido); paquete neutral | Insumo ausente / insumo inaccesible | 18/4/14; paquete 10/18 (4 base + 6 espejos); `PRE_FLIGHT_VERIFIED_NOT_SENT`; `separation_effective=false`; `same_identity_as_custody_owner=true`; `base18_completas=false`; clave no abierta; brazo no enviado | Custodio con identidad/procedencia y separación efectiva + prueba negativa + 18/18 base + paquete neutral; luego brazo cego y control asistido; SHA/hashes; G con seis celdas por tres bases distintas, cuatro existentes validadas, espejos no contados, separación real y prueba negativa de solver, sellado ciego antes de revelar; sin receta ni mapa; sin PASS de G hasta entonces | default (Jarvis) / Argos | **Parcial:** los 14 faltantes de base pueden prepararse y el paquete 10/18 existe; la independencia del custodio no está disponible y no se puede abrir la clave. |
| **H — Autoridad focal V01/V02/V08** (casillas 14–16) | `t_17aaad9d` | Candidato nuevo de desarrollo con procedencia documentada antes del seguimiento; serie point-in-time (procedencia, protección antes del cruce, recuperación local homologada); fixture sintético 1 admisible / 0 falsos positivos | Insumo ausente | 0 candidatos con procedencia; V2 11.024 + 8.146 = 19.170 nodos; 234 173 + 111 = 284; total 19.454; todos `authority=false`; V01–V08 `oberts`; sin barrido masivo | Candidato nuevo con procedencia antes del seguimiento + serie PIT + fixture 1/0; transición conservada; sin H4 ni aceptación de V01–V08 hasta entonces | default (Jarvis) / Arquímedes (insumo) / Argos | **No:** el candidato no existe y la serie PIT no está disponible; un barrido masivo está prohibido. La búsqueda y la transición ya están documentadas. |
| **I — Utilidad del contexto / réplica** (casillas 22–26) | `t_9225aaea` / I1–I2 | Holdout congelado no usado para diseñar; comparación pre-registrada con potencia/precisión; período de réplica no usado para diseñar | Insumo ausente | I1 4/4 técnico; I2 6/6 técnico inconclusa (<20 pp; 3.082 pares, diff 2,83 pp, IC95 [1,31; 4,35]); 2019–2023/2026 reservados; 2024–2025 usados en diseño; no hay réplica sin tocar | Holdout congelado + comparación pre-registrada + cálculo previo de tamaño; I no se acepta como histórico hasta entonces; no se reejecuta I2 | default (Jarvis) / Argos | **No:** las reservas están cerradas y el período de diseño ya se usó; no hay réplica independiente. Se puede preparar diseño/análisis, no la réplica. |
| **Verificación independiente efectiva** | `t_5e8c0ea4` / `t_0e92d0d7` | Verificador que no haya construido la regla ni redactado A–I; lectura de archivos, huellas recalculadas, log run_1/run_2 y registro de escrituras | Dependencia metodológica / identidad | `t_5e8c0ea4` INCONCLUSO (puntos 1, 2, 3 y 6 verificados; 4 no verificable; 5 documentado con negativas no observables); `t_0e92d0d7` punto 4 `PASS_IDEMPOTENTE` (7.116/6.512 s; 4 archivos byte-idénticos) y punto 5 parcial (local OK; sistemas vivos no observables) | Verificador independiente con lectura, huellas, run_1/run_2 y registro de escrituras; recálculo independiente de las 56 comprobaciones; sin PASS global hasta entonces | default (Jarvis) / Argos | **Parcial:** se pueden preparar protocolo, artefactos y huellas; la identidad independiente y los logs de sistemas vivos no están disponibles. |
| **Certificación/integración: H4, V01–V02/V08, C78** | `t_17aaad9d` / `t_653e398d` | Evidencia diferencial y protocolo H4; aceptación V01–V02/V08; unificación autorizada de C78 | Dependencia metodológica / gobernanza | V01–V08 abiertos; sin H4; C78 no unificado; sin barrido masivo; 0 candidatos | Evidencia diferencial + protocolo H4 + aceptación V + unificación autorizada C78; sin certificación/aceptación/unificación hasta entonces | default (Jarvis) / Arquímedes / Dot | **No:** no hay evidencia que sostenga la certificación; el barrido masivo está prohibido y C78 exige unificación autorizada. |

---

## 4. Contraste 56/56 y Arquímedes C

- **`t_a3e659e2` (Argos, run112):** recálculo documental independiente 56/56 `PASS_DOCUMENTAL`, 0 FAIL/INCONCLUSO; 22 documentos releídos y 6 huellas recalculadas MATCH (4 solo huella y 2 legibles). No hubo reejecución ni escrituras. Es un cierre **documental**, no certificación H4, no aceptación metodológica y no `PASS_GLOBAL`.
- **`t_e3997fcc` (Argos, run107):** `INCONCLUSO_POR_ACCESO`, 0/56 recalculados, porque los documentos no estaban versionados y el terminal no los leyó. Es una limitación de acceso, no un fallo del documento; quedó superado por el catálogo privado (26/26 registros) y el recálculo posterior.
- **`t_c618e550` (Arquímedes, run108):** NO ADMIBLE para “primero real” en una ventana concreta. 24/24 `.tkc` existen con huella coincidente, pero faltan secuencia nativa/manifiesto de inicio-continuidad por ventana, autorización escrita de la fuente, conteo/cobertura comparable y el ZIP OHLCV autorizado. El ledger registra 922 ticks/5 precios y el primer evento observado; no “primero real”. No recalcularon las 486.
- **Diferencia clave:** 56/56 documental de Argos es un recálculo de documentos, no una validación metodológica ni una acreditación de autoridad. Arquímedes C es una clasificación de insumo/evidencia para una ventana, no un defecto del motor. Ninguno de los dos sustituye la verificación independiente efectiva ni la certificación de H4.

---

## 5. A y casilla 21

- **A — parcial.** Casillas 1 y 19: inventario y testigo, sin cadena completa ni interacción verificable en V2. No hay casilla aprobada por terminar bloques anteriores.
- **Casilla 21 — fuera de alcance** por instrucción explícita. No se creó plan, mapa ni grafo paralelo. No se abren reservas 2019–2023/2026.

---

## 6. Qué no se publica y límites

- No se publican los originales privados del informe (MD/JSON), el catálogo privado, los recibos, los planes/checklist originales ni los datos crudos asociados.
- No se publican precios, timestamps de casos, huellas completas de datos, rutas personales ni registros reconstructibles. Este documento usa conteos agregados y estados; las huellas, si se mencionan, quedan en el recibo privado.
- No hay certificación H4, `PASS_GLOBAL`, aceptación de V01–V02/V08 ni unificación C78. No se reanalizaron las 486 ventanas. No se abrieron reservas 2019–2023/2026. No se tocó producción, MT5, órdenes, credenciales ni Git remoto. No se creó tarjeta de ejecución ni se duplicó `t_87f68a72`.
- Este documento es una lista de bloqueos y dependencias verificada, no una certificación ni una orden de ejecución.

---

## 7. Recibo y reanudación

**Recibo:** `RECIBO_BLOQUEOS_AI_20261224T1645Z` — método SQLite solo lectura, conteos 73/65/164/114, sin escrituras ni ejecuciones. Los hechos verificados están en el resumen y en el recibo privado; el SHA-256 de este resumen se registra en el manifiesto de publicación.

**Punto de reanudación:**
- Si llega la secuencia nativa/manifiesto de inicio-continuidad más autorización documental escrita, reanudar el recálculo científico de C 486 con el prefijo mínimo y actualizar la etiqueta a “primero real” solo si el prefijo lo acredita.
- Si llega candidato nuevo con procedencia, serie PIT y fixture 1/0, reanudar H; si llega holdout congelado y comparación pre-registrada, reanudar I.
- Si llega verificador independiente con lectura, huellas, run_1/run_2 y registro de escrituras, reanudar la verificación efectiva y el recálculo independiente de las 56 comprobaciones.
- Si no llega nada, la abstención y este resumen cierran la entrega documental; B, D/E, F, G y la certificación/integración siguen pendientes por insumo o criterio, no por reintento.

---

## 8. Ampliación Atenea (incluida en este lote)

**Origen:** nueva entrega explícitamente solicitada por Rubén a las 12:39 Ecuador. Dot creó y verificó un agente GPT Atenea privado, bajo demanda, sin conectores ni automatizaciones nuevas. Se agrega al mismo lote: no se abre worktree ni publicador adicional. El perfil ampliado se versiona en `DOCUMENTACION/01_AGENTES/Investigador/PERFIL_ATENEA.md`, conservando el rol Investigador existente y los documentos originales, sin carpeta duplicada.

**Cierre 13:01 Ecuador:** investigación de nueve bloqueos con literatura y documentación de referencia. Se agrega un resumen agregado de propuestas y fuentes públicas; no es ejecución, validación propia ni aprobación H4. Los nueve bloqueos son B, C, D–E, F, G, H, I, verificación independiente efectiva y certificación/integración.

**Mandato:** investigación teórica y práctica de deficiencias; búsqueda de fuentes primarias y literatura; hipótesis rivales falsables; diseño experimental causal con corte temporal; muestra/denominadores/potencia/criterios pre-registrados; alternativas y recomendación accionable. Atenea entrega ficha con fuente, versión, fecha, ID, hipótesis, datos permitidos, prueba, criterios, refutación, limitaciones, recursos y responsables. No programa ni valida su propio trabajo, no repite experimentos ni inventa datos; conserva memoria de resultados negativos.

**Propuestas por bloqueo (diseño, no ejecución):**
- B/C: contrato de evidencia point-in-time y orden verificable.
- D/E: ablaciones y utilidad incremental; no causalidad automática.
- F: recuperar original o reconstrucción etiquetada.
- G: revisar elegibilidad por celda de bases existentes y separación efectiva con dummy inocuo antes de crear material; respuesta ciega sellada ANTES de cotejo; seis celdas por tres bases distintas, cuatro existentes validadas, espejos no contados, separación real y prueba negativa de solver; sin receta ni mapa.
- H: candidato previo y control; CUSUM auxiliar, no autoridad.
- I: holdout no usado ni reservado o recopilación prospectiva.
- Independencia: roles y superficies verificados.
- Certificación por evidencia, no por Done.

**Roles:** Director prioriza; Turing diseña algoritmo; Hermes coordina a Eva; Jarvis implementa; Arquímedes insumos; Atlas custodia; Argos audita; Orion asesor externo y CEO estratégico. Orion es referencia externa, no autorización; su ID/URL no se publica.

**Fuentes públicas de referencia:** Cochrane Handbook for Systematic Reviews of Interventions, capítulo 8; NIST SP 800-53 Rev. 5, AC-5 (Separation of Duties) y AC-6 (Least Privilege); Hernán y Robins 2016, Causal Inference: What If; Page E.S. (1954), Continuous inspection schemes, Biometrika 41(1/2):100–115; TimeSeriesSplit (validación temporal de scikit-learn); COS preregistro (registro/prefiltro de diseño; confirmar versión y alcance antes de aplicar).

**Restricciones:** H4 sin certificar; no producción, motor, órdenes, MT5, reservas, claves, data cruda ni ampliación de permisos/gasto. Solo resumen agregado saneado; no publicar URL/ID privado del agente, instrucciones privadas, caso/mapeo ciego, precios ni historia reconstructible. Mantener la rama documental existente y confirmar el commit remoto. No lanzar tareas G ni alterar estado; no otro publicador por esta nota. Si el lote ya no puede incluirlo, dejar manifestación de pendiente explícita para seguimiento sin duplicar.