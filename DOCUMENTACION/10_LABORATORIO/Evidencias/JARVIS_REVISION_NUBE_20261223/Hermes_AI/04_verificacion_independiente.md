# Verificación independiente de cierre

**Ejecución:** `python3 scripts/verificar_cierre.py` → **39/39 PASS**, código de salida 0 (24 comprobaciones originales + 15 de controles de datos B3–B5). La comprobación del almacén de 234 cortes es un script separado: `python3 scripts/verificar_almacen_234.py` → **57/57 PASS**. El control de continuidad de replay del paquete 234 también es separado: `python3 scripts/verificar_replay_234.py` → **PASS**.
**Naturaleza:** recálculo desde los almacenes en `mode=ro`, sin usar los recuentos como entrada y sin construir regla nueva. Falla si cualquier cifra declarada no coincide.

| Verificación | Resultado |
|---|---|
| SHA-256 del V1 vs recibo de Dot | coincidente (`00493f40…684681`) |
| Eventos V1 / checkpoints | 296.315 / 145 |
| Eventos con padre / no resueltos / entre marcos | 36.411 / 0 / 0 |
| SUSTITUIDA / objetos con >1 evento | 11.945 / 51.385 |
| LIQUIDEZ / FVG / OB creados | 24.770 / 20.374 / 2.675 |
| Eventos del testigo / posteriores a la sustitución | [3610, 3972] / 0 |
| Creación 3610 y sustitución 3972 | H1 1.27598 BSL / SUSTITUIDA |
| Velas M15 del barrido / cierre H1 seq 4790 | 5 / 1.27519 |
| Precios con más de un objeto | 6.199 |
| V2 frames / con nodos / con enlaces | 12.448 / 0 / 0 |
| V2 con protector / con autoridad | 12.448 / 12.380 |
| B3 creaciones totales / sin retraso | 47.819 / 0 |
| B3 creaciones LIQUIDEZ por escala (M15/H4/H1/D1) | 18.759 / 1.112 / 4.852 / 47 |
| B4 estados totales / objetos con estado / sin creación | 107.985 / 47.675 / 0 |
| B4 objetos multi-estado / INVALIDADO / SUSTITUIDA | 20.172 / 22.758 / 11.945 |
| B5 objetos con empates / grupos / filas no estrictas | 18.619 / 20.179 / 37.499 |
| Replay 234 frames/velas / huecos fin de semana / OHLC inconsistentes / máximo pips 4h y fin de semana / saltos >1 pip | 234/234 / 8 / 0 / 2,8 y 12,1 / 16 |
| Censo B objetos / solo creación / solo estado / ambos / multi-estado / creaciones / estados | 81.193 / 144 / 0 / 47.675 / 20.172 / 47.819 / 107.985 |
| Censo B niveles: con level / distintos / multi-origen / máximo | 24.770 / 9.605 / 6.199 / 15 |
| Censo B transiciones / creaciones sin retraso / empates / grupos / filas no estrictas | 60.310 / 0 / 18.619 / 20.179 / 37.499 |
| Censo F cruces / confirmaciones / regresos / igualdades / indeterminados | 59.712 / 37.236 / 22.111 / 365 / 0 |
| Censo F cierres con cruces / simultáneos / máximo por vela / episodios | 23.895 / 12.785 / 75 / 29.223 |
| Censo C primeras visitas / confirmaciones / regresos / igualdades / indeterminados | 23.895 / 15.077 / 8.661 / 157 / 0 |
| Censo C episodios / visitas UP / visitas DOWN / empates | 14.641 / 12.015 / 11.880 / 0 |

**Almacén de 234 cortes (script separado):** `verificar_almacen_234.py` recomputa SHA `fc9406ab49071be3…`, 234 filas, 807 nodos por tipo, 1.630 enlaces por relación, 11 unknown, 0 unresolved, 0 extremos faltantes, 0 causal errors, 0 GBPUSD y 0 testigo, y los compara con `msg_h4` del recibo de la Auditoría A: **57/57 PASS** (`recibos/verificacion_almacen_234.txt`).

**Control de replay del paquete 234:** `verificar_replay_234.py` verifica 234 frames/velas, un retraso de 4h o 52h, cortes y huecos admisibles, coherencia OHLC y continuidad open/cierre: **PASS** (`recibos/replay_234.json`). Hay 225 transiciones de 4h y 8 de fin de semana; el máximo es 2,8 pips en 4h y 12,1 pips en un hueco, con 16 saltos >1 pip documentados. Esto es continuidad del paquete EUR/USD, no primeras visitas ni GBP/USD.

**Censo operativo F:** `censo_f_v1.py` → **24/24 PASS** (`recibos/censo_f_v1.json`/`.txt`; selo en `recibos/fronteras_h4_f_v1.json`; 59.712 eventos en `recibos/cruces_f_v1.jsonl`). `censo_f_v2_ohlc.py` → **32/32 PASS** (`recibos/censo_f_v2_ohlc.json`/`.txt`; selo de selección en `recibos/fronteras_h4_f_v2_seleccion.json`; 59.712 eventos en `recibos/cruces_f_v2_ohlc.jsonl`). 750 eventos H4 SWING / 727 niveles; 49.766 M15 y 3.113 H4 en 2024-2025; 59.712 cruces (37.236 confirmaciones, 22.111 regresos, 365 igualdades), 23.895 cierres con cruces, 12.785 simultáneos, máximo 75 por vela y 29.223 episodios. F2 añade OHLC M15/H4: BARRIDO_INTERMEDIO 56.984, CRUCE_CON_TOCADO 1.898, SALTOS_POSIBLE 830; 0 desajustes V1/zip y 0 errores OHLC; selo de selección `ccf007a88c9594c601e88a1547139ab24b3524babea163f715799ca49c399f6d`. Excluye 2023/2026 por reservas; 74 M15 sin frontera y 109 huecos >20 min; 0 indeterminados. Sin tick ni foto y sin exclusión de fronteras ya consumidas: **censo, no certificación**; el recorrido F2 es hipótesis OHLC.

**Censo de primeras visitas C:** `censo_c_v1.py` → **13/13 PASS** (`recibos/censo_c_v1.json`/`.txt`). De los 59.712 cruces de F, 23.895 vela M15 con al menos un cruce; la primera visita por cercanía al cierre anterior da 15.077 confirmaciones, 8.661 regresos y 157 igualdades; 12.015 UP / 11.880 DOWN; 14.641 episodios; 0 empates de distancia. Sin OHLC intradía ni foto: **censo, no certificación**.

**Nota de reproducibilidad:** una primera pasada falló por representación de coma flotante (1.2759800000000001 frente a 1.27598). La comparación se corrigió con redondeo a 6 decimales, no el dato: el valor almacenado es el mismo. Ese detalle queda registrado para que la corrección no parezca un ajuste de resultado.

**Huellas de la entrega:** `recibos/hashes_entrega.json` (MD, scripts, los tres almacenes, el paquete ciego y los controles de replay, censos B/C/F, los 59.712 cruces y B3–B5). Los almacenes no se modificaron y no se generaron copias de trabajo.

**Alcance de la verificación:** cubre los recuentos, el testigo, los controles de datos A/B, los censos de datos B, las primeras visitas C y el censo operativo F, además del control de continuidad de replay del paquete 234 (C). No verifica las primeras visitas por foto/orden intradía ni los experimentos no ejecutados (D–E, G–I), porque no producen resultados que puedan recalcular; su estado documentado es no ejecutado por dependencia, prohibición o abstención, no resultado. El paquete ciego G está preparado pero no ejecutado; no se abrió clave ni se ejecutó brazo asistido.
## Controles adicionales D/E/H/I (reanudación 22 dic. 2026)

| Verificación | Resultado | Qué acredita | Qué no acredita |
|---|---|---|---|
| `control_d_vinculos.py` | 30/30 PASS | cobertura de BOS/CHoCH, protecciones y ausencia de FVG en los 234 cortes EUR/USD H4; ablación de información con recuperación por lectura/resto del grafo | que existan FVG en GBP/USD; que la ablación sea del motor; histórico D |
| `control_e_fvg_v1.py` | 16/16 PASS | serie 234 velas válida, 47 FVG detectados sin Fibonacci, E1 (9/16/22), fixtures E1/E2, McNemar E13 (máx. 385) | que el detector sea el del motor; FVG histórico GBP/USD; E2 con M15 real |
| `control_h_autoridad.py` | 17/17 PASS | 11 autoridades, 5 episodios, 7 ACTIVE/4 INVALIDATED, 93 aristas resueltas, 0 V08 opuesto, 5 nacimientos sin previa activa, 0 revisiones focales | aceptación de V01/V02/V08; histórico GBP/USD; revisión focal con control local |
| `control_i_contexto.py` | 5/5 PASS | algoritmo/orden de emparejamiento fijados y baterías sintéticas; desenlace al 4.º cierre con categorías y censura | utilidad contextual histórica; pares reales; OHLC M15 |
| Re-ejecución de la suite previa | 39/39, 57/57, replay PASS, 27/27, 24/24, 13/13 | reproducibilidad de los recibos existentes sobre los almacenes congelados | nada nuevo sobre D–I histórico |

**Alcance de la verificación:** cubre los recuentos, el testigo, los controles de datos A/B, los censos de datos B, las primeras visitas C y el censo operativo F, además del control de continuidad de replay del paquete 234 (C). No verifica primeras visitas por foto/orden intradía ni los experimentos no ejecutados (D–E, G–I), porque no producen resultados que puedan recalcular; su estado documentado es no ejecutado por dependencia, prohibición o abstención, no resultado. El paquete ciego G está preparado pero no ejecutado; no se abrió clave ni se ejecutó brazo asistido.
## Cierre — resumen de 26 casillas y estado de independencia (22 dic. 2026)

El resumen de cierre está en `07_cierre_26_casillas.md`. Es un resumen, **no** una checklist, mapa ni grafo nuevo: la matriz canónica sigue siendo `02_matriz_26_casillas.md`.

**Integración administrativa: completada.** Se incorporan a las casillas 2–5 la validación de la especificación de identidad/roles/ciclo de vida (43/43 fixtures, 23/23 checks) y a los bloques D/E/H/I los controles técnicos/procedimiento (30/30, 16/16, 17/17, 5/5), junto con la suite previa reejecutada (39/39, 57/57, replay PASS). Se registran los pendientes y los indeterminados; no se crea checklist, mapa ni grafo paralelo.

**Verificación de independencia: PENDIENTE.** No existe un verificador de cierre independiente de la regla ni de los resultados:
- `t_bb26754f` está asignado a jarvis, que construyó/implementó la regla operativa y redactó los resultados de A–I.
- argos produjo parte del resultado integrado (A) y no ejecutó B–I.
- el custodio y el generador de G están en el mismo perfil, sin separación efectiva.

Por tanto no se certifica H4 ni se aceptan V01/V02/V08, y la verificación de cierre se marca **PENDIENTE**. La reejecución de `verificar_cierre.py` (39/39) es un recálculo administrativo sobre almacenes congelados, no una verificación independiente de cierre. La especificación (43/43, 23/23) también se documenta como validación técnica, no como verificación independiente.

## Controles GBPUSD V2/V1 (22 dic. 2026)

| Verificación | Resultado | Qué acredita | Qué no acredita |
|---|---|---|---|
| `control_d_gbp_v2.py` | 6/6 PASS | D-H4 GBPUSD V2: 53.060 nodos / 111.199 enlaces; BOS 342/342, CHoCH 127/127, FVG 7.536 nodos/2.376 zonas, autoridad 501/340, interacción 4.212/2.091; ablación de información | grafo top-level (0/12.448 filas con nodos/enlaces), M15→H1, H1→M15, histórico D |
| `control_e_fvg_gbp_v2.py` | 5/5 PASS | E1 GBPUSD V2: 2.376 zonas; 380 dentro, 884 solapada, 1.112 fuera; 0 anclas competidoras; primera/middle/zone sin ausencia | E2 histórico concluyente; tamaño 193; H4 |
| `verificar_e2_v2.py` | 25/25 PASS, 0 fallo | E2 v3: sello, V2 2.376/594/0, M15 49.766/0/109, 594/594 de recálculo, 9/9 de pares y tabla global 3/2/4, decisión INCONCLUSA_POR_TAMANO_PILOTO | verificación independiente (pendiente) y conclusión histórica |
| `control_h_gbp_v2.py` | 14/14 PASS | H GBPUSD V2: 340 grupos (69 nacimientos 35 UP/34 DOWN, 114 extensiones, 157 V08); 69/69 evidencia completa; 157/157 vínculo opuesto; focales V01/V02/V08 | certificación H4 ni aceptación de V01/V02/V08; barrido masivo; candidato nuevo con procedencia |
| `control_i_gbp_v1.py` / `control_i_gbp_i2_ohlc.py` | 4/4 técnico PASS (I1) + 6/6 técnico PASS (I2); decisión INCONCLUSO (<20 pp) | I GBPUSD: 59.712 cruces, 3.082 parejas (1.245 en 2024 / 1.837 en 2025); réplica diff 2,83 pp, IC95 [1,31; 4,35], McNemar p=0,000333; I2 añade recorrido OHLC 56.984/1.898/830 y selo de pares `55c88c23a42cb33982e1f9152e089fd52261f52ddcb9236309a5b4c0793dbd4e` | resultado histórico, OHLC intradía ni certificación H4 |
| Re-ejecución de la suite previa | 39/39; 43/43 + 23/23 | reproducibilidad de los recibos y de la especificación sobre los almacenes congelados | nada nuevo sobre D–I histórico |

**Alcance de esta verificación:** los controles GBPUSD V2/V1 y la verificación técnica de E2 (25/25) los ejecutó jarvis como recálculo técnico/procedimiento sobre almacenes de solo lectura; no hay verificador independiente. No sustituyen el experimento histórico ni certifican H4 ni V01/V02/V08. La reejecución de `verificar_cierre.py` (39/39) y de `verificar_especificacion_niveles.py` (43/43 + 23/23) es administrativa sobre almacenes congelados. La verificación independiente de E2 sigue PENDIENTE.
