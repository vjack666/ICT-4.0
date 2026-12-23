# Resumen de cierre — 26 casillas · Experimentos A–I

**Tarjeta:** t_bb26754f (integración y cierre) · **Objetivo:** t_653e398d · **Fecha:** 2026-12-22
**Estado de integración:** completada · **Estado de verificación de independencia:** PENDIENTE
**Alcance:** esta nota es un resumen de cierre, **no** una checklist, mapa ni grafo nuevo. La matriz canónica de 26 casillas es `02_matriz_26_casillas.md`; los recibos están en `recibos/` y los comandos en `03_comandos_y_recibos.md`.

## 1. Qué se integró

| Origen | Entrega integrada | Dónde queda |
|---|---|---|
| t_02485bdb | Inventario de linajes MSG V1/V2, clasificación D1→H4 persistida / H4→H1 reconstruible / H1→M15 ausente y verificada; testigo GBP/USD H1 reproducido en V2; origen, reloj, restauración y continuidad | `01_inventario_msg_v1_v2.md`; casillas 1 y 19 |
| t_5808ac3e | Validación causal documentada como PENDIENTE por falta de independencia; G con 10 casos (4 base + 6 espejos) frente a 18 base; sin reejecución | `05_paquete_cego_G.md`; casilla 18; §5 de esta nota |
| t_c1e61cc5 | Especificación oficial de identidad, roles y ciclo de vida; validador 43/43 fixtures y 23/23 checks; V1 con contacto NO_VERIFICABLE | `DOCUMENTACION/10_LABORATORIO/ESPECIFICACION_IDENTIDAD_VIDA_NIVELS.md`; `06_...`; casillas 2–5 (§2b de la matriz) |
| t_e7466d96 | Controles técnicos/procedimiento de D/E/H/I (30/30, 16/16, 17/17, 5/5) y reejecución de la suite previa; límites de alcance de Dot | `recibos/control_*`; §13 de la matriz; casillas 7–9, 10–13, 14–16, 22–26 |

## 2. Estado por bloque

| Bloque | Casillas | Ejecutado con resultado propio | Parcial | No ejecutado | Fuera de alcance |
|---|---|---|---|---|---|
| A · Memoria y linaje | 1, 19 | — | 1, 19 | — | — |
| B · Identidad, rol y evento | 2–5 | 2 (identidad) + validación de especificación (contrato) | 3, 4, 5 (controles B3–B5 y censo B) | — | — |
| C · Primeras visitas | 6, 20 | — | 6, 20 (censo C 13/13 y control de replay 234) | — | — |
| D · Aporte de herramientas | 7–9 | — | 7, 8, 9 (D 30/30 EUR/USD + D-H4 6/6 GBPUSD V2) | — | — |
| E · FVG y Fibonacci | 10–13 | 10–12 clasificación técnica (E 16/16 EUR/USD + E1 5/5 GBPUSD V2); 13 piloto emparejado (9 parejas, INCONCLUSA_POR_TAMANO_PILOTO) | 11 censo de primera visita E2 (594 zonas / 547 evaluables / 47 excluidos) | — | — |
| F · Censo M15→H4 | 17 | Censo operativo 24/24 (no certificación) | — | — | — |
| G · Descubrimiento ciego | 18 | — | — | — | Pendiente por custodio independiente y 18 base |
| H · Autoridad H4 | 14–16 | — | 14, 15, 16 (H 17/17 EUR/USD + H 14/14 GBPUSD V2) | — | — |
| I · Utilidad del contexto | 22–26 | — | 22–26 (I 5/5 sintético + I 4/4 GBPUSD V1; decisión INCONCLUSO <20 pp) | — | — |
| Reserva de alcance | 21 | — | — | — | 21 fuera de alcance por instrucción |

Ninguna casilla se marca aprobada por terminar los bloques anteriores. El censo F es ejecutado como censo de datos, no como certificación H4.

## 3. Recuentos y verificaciones ejecutadas

| Verificación | Resultado | Alcance |
|---|---|---|
| `verificar_cierre.py` | 39/39 PASS (24 originales + 15 B3–B5) | Recuentos, testigo, controles A/B, censos B/C/F, replay 234 |
| `verificar_almacen_234.py` | 57/57 PASS | Paquete EUR/USD H4 de 234 cortes |
| `verificar_replay_234.py` | PASS | Continuidad de replay del paquete 234 (234 frames/velas) |
| `censo_b_v1.py` | 27/27 PASS | 81.193 objetos, 9.605 niveles, 60.310 transiciones |
| `censo_c_v1.py` | 13/13 PASS | 23.895 primeras visitas, 14.641 episodios |
| `censo_f_v1.py` | 24/24 PASS | 59.712 cruces, 29.223 episodios, selo de fronteras |
| `control_d_vinculos.py` | 30/30 PASS | Cobertura/ablación en 234 cortes EUR/USD H4; FVG 0/0 |
| `control_e_fvg_v1.py` | 16/16 PASS | 47 FVG, E1 9/16/22, fixtures E1/E2, McNemar máx. 385 |
| `control_h_autoridad.py` | 17/17 PASS | 11 autoridades, 5 episodios, 93 aristas, 0 revisiones focales |
| `control_i_contexto.py` | 5/5 PASS | Emparejamiento y desenlace al 4.º cierre en sintético |
| `control_d_gbp_v2.py` | 6/6 PASS | D-H4 GBPUSD V2: 53.060 nodos / 111.199 enlaces; BOS 342/342, CHoCH 127/127, FVG 7.536/2.376, autoridad 501/340, interacción 4.212/2.091 |
| `control_e_fvg_gbp_v2.py` | 5/5 PASS | E1 GBPUSD V2: 2.376 zonas; 380 dentro, 884 solapada, 1.112 fuera; 0 anclas competidoras; E2 ejecutado como piloto (9 parejas, INCONCLUSA_POR_TAMANO_PILOTO) |
| `control_h_gbp_v2.py` | 14/14 PASS | H GBPUSD V2: 340 grupos (69 nacimientos, 114 extensiones, 157 V08); 69/69 evidencia completa; 157/157 vínculo opuesto; focales |
| `control_i_gbp_v1.py` | 4/4 técnico PASS; decisión INCONCLUSO | I GBPUSD V1: 59.712 cruces, 3.082 parejas (1.245 en 2024 / 1.837 en 2025); réplica diff 2,83 pp, IC95 [1,31; 4,35], McNemar p=0,000333; <20 pp |
| `verificar_especificacion_niveles.py` | 43/43 fixtures + 23/23 checks, código 0 | Contrato de identidad/roles/ciclo de vida sobre V1 |
| `recibos/hashes_entrega.json` | 31/31 sin discrepancias (snapshot inicial) | Integridad de la entrega inicial |
| `recibos/hashes_reanudacion_20261222.json` | 16/16 (reanudación D/E/H/I, snapshot 12:08) | Scripts y recibos de D/E/H/I y los cuatro documentos anteriores |
| `recibos/hashes_cierre_20261222_v2.json` | Snapshot de cierre v2 (70 archivos + 3 almacenes; ver §8) | Integridad de esta entrega actualizada |
| `recibos/hashes_cierre_20261222.json` | Snapshot de cierre previo (55 archivos + 3 almacenes) | Integridad del estado anterior a los controles GBPUSD V2/V1 |

## 4. Dependencias A–I: satisfacción

| Dependencia | Casillas | Estado | Evidencia |
|---|---|---|---|
| A1 inventario de linajes V1/V2 | 2–5, 6, 17, 19 | Satisfacida como inventario técnico | 36.411 padres / 0 sin resolver / 0 entre marcos; V2 0/12.448 con grafo |
| B2 identidad de niveles | 3–5, 6, 17, 22–26 | Parcial: contrato validado 43/43 + 23/23; datos 27/27 | §2b de la matriz; censo B 27/27 |
| B3–B5 disponibilidad/estados/orden | 6, 17, 22–26 | Parcial: controles de datos 39/39 | `controles_b_datos.py`; `verificar_cierre.py` 39/39 |
| C censo de primeras visitas | 17, 22–26 | Ejecutado como censo 13/13 | `censo_c_v1.py`; `recibos/censo_c_v1.*` |
| F censo M15→H4 con fronteras selladas | 6, 22–26 | Ejecutado como censo 24/24 | `censo_f_v1.py`; selo `acfee051…` |
| Proyección V2 con enlaces tipados | 7–9, 10–13 | Parcial: D-H4/E1 leen `frames.payload`/delta (53.060 nodos / 111.199 enlaces; 2.376 zonas FVG), pero 0/12.448 filas con grafo top-level; no es la vista del laboratorio | Inventario V2; D-H4 6/6; E1 5/5 |
| OHLC intradía M15 | 6, 7–13, 14–16, 22–26 | Disponible para C y E2: el zip `Auditoria_OHLCV/...zip` aporta 49.766 M15 en el universo 2024-01-02→2025-12-31, 0 errores OHLC y 109 huecos >20 min. E2 lo usó; I histórico sigue usando cierres V1 (74.593 M15) y 203 censuras por hueco | `recibos/e2_resultados.json`; `recibos/e2_episodios.jsonl`; `control_i_gbp_v1.py` |
| Fronteras H4 congeladas del plan | 17, 14–16 | Selo para el censo; fronteras del plan no congeladas para el experimento histórico | `recibos/fronteras_h4_f_v1.json` |
| Candidato H con procedencia previa | 14–16 | Ausente | 0 testigos; 234 EUR/USD es control de otro instrumento |
| Custodio independiente + 18 base | 18 | Ausente | Paquete 10/18; `PRE_FLIGHT_VERIFIED_NOT_SENT` |
| Réplica/holdout congelado | 22–26 | Ausente | No se fijó período; reservas cerradas |
| Manifiestos de hashes 31/31 y 20/20 reconciliados | Todas | Pendiente | El manifesto de 20/20 no se localiza en el workspace; se registra como insumo pendiente |

## 5. Pendientes y no verificables

- **G:** ejecución ciega pendiente; falta custodio con independencia efectiva y la terna base 18 (el paquete tiene 4 base + 6 espejos; los espejos son controles, no observaciones independientes). No se abrió clave ni se ejecutó brazo asistido.
- **D/E/H/I histórico:** no ejecutado. Depende de la proyección V2 con enlaces, OHLC M15, fronteras H4 del plan, candidato H y pares congelados. Se ejecutaron controles técnicos/procedimiento: D-H4 6/6, E1 5/5, H 14/14 e I 4/4 (decisión INCONCLUSO <20 pp). E2 (casilla 13) sí se ejecutó como piloto con OHLC M15 y V2: 594 zonas / 547 evaluables / 9 parejas y decisión INCONCLUSA_POR_TAMANO_PILOTO; su contraste histórico de diseño/replica tiene solo 3 parejas y sigue por debajo del tamaño 193. Ninguno de estos controles ni el piloto sustituye el experimento ni certifica H4.
- **Contacto físico en V1:** NO_VERIFICABLE (0 velas CANDLE con high/low). No se afirma «sin contacto» ni «toque».
- **V2:** 0/12.448 filas con nodos/enlaces; la interacción del testigo en V2 queda sin verificar (no ausencia).
- **V1:** 0 enlaces entre marcos; la cadena D1→H4→H1→M15 no está demostrada.
- **C/F:** censo por cierre, sin orden intradía ni foto; F2 añade OHLC M15/H4 y separa salto posible (830), barrido intermedio (56.984) y cruce con toque (1.898), con 32/32 PASS y selo de selección `ccf007a8…`; sigue sin tick, foto ni autoridad H4.
- **H:** 234 EUR/USD es control de otro instrumento; no hay candidato nuevo en GBP/USD.
- **Independencia:** sin verificador de cierre independiente; verificación PENDIENTE.
- **Manifestos:** reconciliación 31/31 y 20/20 pendiente; no se localiza el manifesto de 20/20.

## 6. Lo que no se afirma

- No se certifica H4.
- No se aceptan V01/V02/V08.
- No se declara resultado histórico para D, E, G, H e I. El control I de datos concluye INCONCLUSO por diferencia <20 pp; no es un resultado histórico ni certifica H4.
- No se afirma orden intradía, primer toque, autoridad H4 ni continuidad de la cadena GBP/USD.
- No se nombran sesiones (el reloj del broker no está certificado en UTC).
- No se abre clave, se toca motor, reservas ni producción; no se publica dato.

## 7. Insumos exactos para continuar (sin reajustar criterios)

1. Custodio de claves con independencia efectiva y 18 casos base neutros (3 por clase y sentido) + espejos como controles.
2. Verificador independiente de cierre que no haya construido la regla ni redactado A–I; si no existe, la verificación se queda PENDIENTE.
3. Partición desarrollo/holdout con fechas y hash; fronteras H4 congeladas del plan.
4. OHLC intradía/fotos de apertura para C/D/E/F y pares congelados para I.
5. Candidato H con procedencia documentada antes del seguimiento.
6. Manifiestos/parámetros con huella y reconciliación de los dos manifestos de hashes (31/31 y 20/20).
7. Autorización explícita solo si se requiere excepción para la inversión del orden B5 (prohibida por defecto).

## 8. Entregables y huellas

- `02_matriz_26_casillas.md` — matriz canónica actualizada (§0, §2b, §12, §13, §13.5–13.9).
- `03_comandos_y_recibos.md` — comandos del validador de especificación, controles y límites.
- `04_verificacion_independiente.md` — verificación y estado de independencia.
- `06_especificacion_identidad_vida_niveles.md` — puntero a la especificación oficial.
- `07_cierre_26_casillas.md` — este resumen actualizado.
- `recibos/hashes_cierre_20261222_v2.json` — snapshot de cierre v2 (70 archivos + 3 almacenes; ver §8).
- `recibos/hashes_cierre_20261222_v3.json` — snapshot actualizado (incluye E2, F v2 e I2; ver §8).
- `scripts/generar_hashes_cierre.py` — regenera el manifesto con los almacenes y los archivos de la entrega.
- `recibos/verificacion_especificacion_niveles.json`/`.txt` — 43/43 y 23/23.
- `recibos/control_d_vinculos.*`, `control_e_fvg_v1.*`, `control_h_autoridad.*`, `control_i_contexto.*` — D/E/H/I EUR/USD/sintético.
- `recibos/control_d_gbp_v2.json`/`.txt`, `control_e_fvg_gbp_v2.json`/`.txt`, `control_h_gbp_v2.json`/`.txt`, `control_i_gbp_v1.json`/`.txt` — controles GBPUSD V2/V1.
- `scripts/control_d_gbp_v2.py`, `control_e_fvg_gbp_v2.py`, `control_h_gbp_v2.py`, `control_i_gbp_v1.py` — reproducción de los controles.
- `recibos/hashes_reanudacion_20261222.json` — reanudación D/E/H/I (16/16).
- `recibos/hashes_entrega.json` — snapshot inicial (31/31).
- `recibos/e2_diseno_preregistrado_v3.md` y `recibos/e2_diseno_sello_v3.json` — diseño E2 v3 y sello (SHA f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9).
- `scripts/control_e2_fvg_v2.py` y `recibos/e2_resultados.json/.txt`, `e2_episodios.jsonl`, `e2_parejas.jsonl` — ejecución E2.
- `recibos/verificacion_e2_v2.json/.txt` — verificación técnica E2 (594/594 de recálculo, 9/9 pares, seal, M15 y V2).
- `09_matricial_faltantes_par_periodo.md` — actualización de E2 y de las dependencias que ya no bloquean el censo.
- `scripts/censo_f_v2_ohlc.py` y `recibos/fronteras_h4_f_v2_seleccion.json`, `censo_f_v2_ohlc.json/.txt`, `cruces_f_v2_ohlc.jsonl` — censo F v2 con OHLC M15/H4, fronteras point-in-time y selo de selección antes de desenlaces (32/32 PASS).
- `scripts/control_i_gbp_i2_ohlc.py`, `recibos/control_i_gbp_i2_ohlc.json/.txt`, `recibos/pares_i2_frozen.json` — I2 con OHLC M15, recorrido F2 y pares congelados (6/6 PASS; conclusión INCONCLUSO <20 pp).

## 9. Ejecución E2 22 dic. 2026 (piloto, casilla 13)

**Diseno y sello.** `E2-V2-M15-20261222-v3`, sellado antes de calcular desenlaces: SHA-256 `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9`, 17.243 bytes, estado `SEALED_ANTES_DE_EJECUCION_DEFINITIVA` (`recibos/e2_diseno_sello_v3.json`). La v1 (lado de aproximación por la direccion del impulso) y la v2 (bloque de 60 min en la clave de emparejamiento) se descartaron en seco; no se reportan como resultados. La v3 define el lado por la apertura de la primera vela que intersecta la zona y el emparejamiento sin bloque de 60 min, con las demás reglas del plan.

**Entradas.** V2 `MSG_V2_AUTORIDAD_H4.sqlite3`, SHA `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f`, 12.448 frames / 53.060 nodos / 111.199 enlaces; OHLCV zip `ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip`, SHA `23a7e6ccba428212…`; M15 del universo 2024-01-02T01:00Z→2025-12-31T23:45Z: 49.766 filas, 0 errores OHLC, 109 huecos >20 min. Reservas 2023/2026 no usadas.

**Inventario.** 2.376 nodos FVG / 2.376 variantes de método / 594 zonas únicas; 0 inconsistencias; 95 DENTRO / 221 SOLAPADA / 278 FUERA; por formación 2024: 298, desarrollo: 106, replica: 190.

**Episodios y desenlaces.** 594 episodios: 408 REACCION, 57 TRAVESIA_INMEDIATA, 42 TRAVESIA, 40 PERMANENCIA, 8 IGUALDAD_BORDE, 27 LADO_INCIERTO, 11 SIN_VISITA_BLOQUE, 1 CENSURADO_HUECO. 547 evaluables / 47 excluidos. El recálculo independiente de primera vela y desenlace coincide 594/594.

**Emparejamiento y tablas.** 9 parejas (6 en 2024, 1 desarrollo, 1 replica, 1 desarrollo); 77 sin atributo, 242 sin base; 0 duplicados y 0 violaciones de tolerancia. Global: 3/2/4, +11,11 pp, IC95 −37,59 a 59,81, McNemar exacto p=1,0. Diseño/replica: 3 parejas (desarrollo +100 pp 2/2; replica 0/1). 2024: 6 parejas. Todas las tablas <193 por sentido y periodo.

**Decisión.** INCONCLUSA_POR_TAMANO_PILOTO. La hipótesis de 20 pp no es testable con 9 parejas; el IC global cruza 0. No se reajustan umbrales ni se cambia el diseno posterior.

**Verificacion.** Técnica: seal, V2 2.376/594/0, M15 49.766/0/109, 594/594 de recálculo, 9/9 de pares y tabla global, 0 fallos (`recibos/verificacion_e2_v2.json`). Independiente: PENDIENTE; no hay verificador que no haya construido la regla ni redactado el resultado.

**Limitaciones.** Piloto; los métodos A/B/C/D no son observaciones independientes; SOLAPADA 221 excluida; censuras y casos ambiguos reportados; no certifica H4; no acepta V01/V02/V08; no nombra sesiones; no toca reservas, motor ni producción.

## 10. Ejecución F v2 22 dic. 2026 (censo, casilla 17)

**Diseno y sello.** `censo_f_v2_ohlc.py` lee V1 M15/H4 CANDLE y el zip OHLCV; las fronteras H4 SWING se insertan point-in-time por `available_at` (750 eventos / 727 niveles). Selo de fronteras `b5f7676e3001fb9003cb8a5579d7c102a73e5c88fd99c47cde2fe24e37d435b8`; selo de selección `ccf007a88c9594c601e88a1547139ab24b3524babea163f715799ca49c399f6d` escrito antes de calcular desenlaces (`recibos/fronteras_h4_f_v2_seleccion.json`), con re-cálculo del SHA para verificar estabilidad.

**Entradas.** V1 `GBPUSD-a201dd998537.sqlite3`; OHLCV zip `ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip`. Universo 2024-2025: 49.766 velas M15 y 3.113 H4; 0 desajustes V1/zip y 0 errores OHLC; 109 huecos >20 min; reservas 2023/2026 no usadas.

**Resultado.** 59.712 cruces: 37.236 CONFIRMACION, 22.111 REGRESO, 365 IGUALDAD, 0 INDETERMINADO. 23.895 cierres con cruces, 12.785 simultáneos, máximo 75 niveles por vela y 35.817 eventos extra; 29.223 episodios con suma 59.712; 25.870 M15 sin cruce y 74 sin frontera disponible.

**Recorrido OHLC.** BARRIDO_INTERMEDIO 56.984, CRUCE_CON_TOCADO 1.898, SALTOS_POSIBLE 830. Por desenlace: confirmación 35.787 / 928 / 521; regreso 20.954 / 852 / 305; igualdad 243 / 118 / 4. El OHLC es del zip, no tick: las clases son hipótesis de recorrido, no prueba de tick.

**Verificacion.** 32/32 PASS y 0 fallo, incluye la base F1, el selo de selección recalculado, la alineación V1/zip, las clases de recorrido y la estabilidad del selo (`recibos/censo_f_v2_ohlc.json`/`.txt`; 59.712 filas en `cruces_f_v2_ohlc.jsonl`).

**Limitaciones.** Censo operativo, no certificación H4; sin tick ni foto; SWING H4 no es la terna H4 del plan; no se excluyen fronteras ya consumidas; no se ajusta el diseño; no toca reservas, motor ni producción.

## 12. Ejecución I2 22 dic. 2026 (control/extendido, casilla 24)

**Diseno y sello.** `control_i_gbp_i2_ohlc.py` usa los 59.712 cruces F1 y el recorrido F2. El par de I1 (antigüedad del nivel >30 días; 2024 diseño / 2025 réplica) se sella en `recibos/pares_i2_frozen.json` con SHA-256 `55c88c23a42cb33982e1f9152e089fd52261f52ddcb9236309a5b4c0793dbd4e` antes del recálculo; el recálculo lo re-verifica. Añade la clase de recorrido F2 por cruce.

**Entradas.** V1 `GBPUSD-a201dd998537.sqlite3`, SHA `00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681`; F1 `cruces_f_v1.jsonl`; F2 `cruces_f_v2_ohlc.jsonl`. 59.712 cruces, 3.082 pares (1.245 en 2024 / 1.837 en 2025), 52.497 sin pareja; 74.593 velas M15 en V1, 9.605 niveles SWING, 6.199 multi-origen.

**Resultado.** Desenlaces I1: 203 censurados por hueco, 4.492 dentro_sin_salida, 387 exacto, 34.367 mas_alla, 20.263 vuelta. Réplica 2025: 1.837 pares, diferencia 2,8307 pp, IC95 [1,3068; 4,3546], 204 discordantes (128/76), McNemar p=0,000333; diseño 2024: 1.245 pares. Recorrido F2: BARRIDO_INTERMEDIO 56.984, CRUCE_CON_TOCADO 1.898, SALTOS_POSIBLE 830 (59.712/59.712 cobertura). La conclusión histórica sigue **INCONCLUSO (<20 pp)**; la I2 no es una réplica nueva sin tocar para diseñar.

**Verificacion.** 6/6 PASS y 0 fallo: cruces 59.712, recorrido F2 59.712, coherencia 59.712, réplica 1.837/385, diseño 1.245/385 y selo de pares recalculado (`recibos/control_i_gbp_i2_ohlc.json`/`.txt`). Técnico PASS; independiente PENDIENTE.

**Limitaciones.** Mismo diseño de I1, no una réplica nueva sin tocar; OHLC del zip, no tick; el par congelado no explica el desenlace; 2024/2025 sin reajuste; no certifica H4; no toca reservas, motor ni producción.