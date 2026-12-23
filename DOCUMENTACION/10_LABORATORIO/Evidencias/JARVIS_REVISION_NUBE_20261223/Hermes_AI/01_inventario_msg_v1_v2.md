# Inventario de memoria: MSG V1 y MSG V2 (Experimento A)

**Fuente:** Auditoría A existente (`ICT4_H4_Auditoria_A.md`, revisión `855263f`) + ejecución de inventario en esta sesión sobre los almacenes locales, en modo lectura.
**Almacenes ledos:** `Memoria/GBPUSD-a201dd998537.sqlite3` (V1) y `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` (V2).
**Regla:** no se repitieron controles cerrados compatibles con la revisión efectiva `2ad1af2` (que solo añade documentalmente la Auditoría A, el plan y el contrato: cero cambios de código).

## 1. MSG V1 — `GBPUSD-a201dd998537.sqlite3`

| Medida | Valor |
|---|---|
| SHA-256 | `00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681` (idéntico al del recibo `contraste_local_testigo_v1.json`) |
| Engine / revisión | `ICT4_MEMORY_V1_LAB_D` / `db0fff9ff2590438ec8bc20373a9353f83d1025d` |
| Eventos | 296.315 (`CANDLE` 98.685; `OBJECT_STATE` 107.985; `OBJECT_CREATED` 47.819; `SWING` 24.770; `SCENARIO` 11.515; `STRUCTURE` 4.894; `GAP` 647) |
| Marcos | M15 226.011 · H1 55.272 · H4 13.439 · D1 1.593 |
| Cobertura de eventos | 2023-12-18T00:15Z → 2026-12-17T18:45Z (145 checkpoints) |
| Objetos creados por tipo | LIQUIDEZ 24.770 · FVG 20.374 · OB 2.675 (por marco: M15 36.513, H1 9.005, H4 2.141, D1 160) |
| Estados SUSTITUIDA | 11.945 |
| Objetos con más de un evento | 51.385 (historial de estados conservado) |
| Niveles con más de un origen | 6.199 precios compartidos por >1 objeto (sin fusión por precio) |

**Parentesco estructural (el hallazgo central de esta pasada):**

- Eventos con `parent_id` no vacío: **36.411**.
- Referencias no resueltas: **0**.
- Enlaces entre marcos distintos: **0** (los 36.411 son de marco propio: D1 53, H1 6.842, H4 1.574, M15 27.942).
- Conclusión: **no existe en este almacén un enlace padre tipado D1→H4, H4→H1 ni H1→M15**. El parentesco es intra-marco (objetos hijos de objetos/swings de la misma temporalidad).

**Lo que sí cruza escalas — contexto, no enlace:** los `SCENARIO` de M15 conservan `parent_context_at_birth` con `D1`, `H1` y `H4` (`last_close`, `fvg_id`, `structure`) en el instante de nacimiento. Ejemplo real: escenario M15 `df92c1115dce847d011e5ff93ad08c5d` (nace 2023-12-19T00:30Z) con contexto H1/H4 `last_close=1702900800` y `structure=UNKNOWN`, padre `5e9ab602933b6d430d0b24fb377776ee`. Es una fotografía del contexto, no una arista persistente ni una identidad compartida.

**Composición OHLC ≠ parentesco:** los `CANDLE` guardan cierre y momentum, no OHLC completo; el OHLC vive en el insumo (regla ya documentada en la Auditoría A). La coincidencia de precios entre temporalidades acredita composición geométrica, no que el grafo guarde la cadena.

## 2. MSG V2 — `MSG_V2_AUTORIDAD_H4.sqlite3` (GBPUSD)

| Medida | Valor |
|---|---|
| Filas `frames` | 12.448 (métodos A/B/C/D × 3.112 cortes) |
| Rango de cortes | 1.704.168.000 → 1.767.211.200 |
| Claves de payload | una sola: `cut`, `dashboard`, `delta` |
| Filas con `nodos` o `enlaces` | **0 de 12.448** |
| Protector (interno/externo) en dashboard | 12.448 de 12.448 |
| Autoridad interna ≠ Indeterminada | 12.380 de 12.448 |

Conclusión: este almacén es una **proyección de dashboard por corte**, no el grafo con nodos y enlaces. No puede servir de inventario de enlaces D1→H4→H1→M15. El grafo con `nodos`/`enlaces` descrito en la Auditoría A (807 nodos, 1.630 enlaces, 61 fractales, 92 interacciones, 7 BOS, 4 CHoCH, 11 eventos de autoridad, 11 referencias desconocidas) corresponde al paquete privado EUR/USD de 234 cortes; Dot lo recuperó en `entradas_aprobadas/MSG_V2_H4.sqlite3` y se verificó con 57/57 PASS (SHA `fc9406ab49071be3…`, §3b). Sigue sin ser un grafo GBP/USD ni contener el testigo H1.

## 3. Testigo H1 de GBP/USD (Dot) — reproducción en V1

Identificador `ec3cdaacfddaeb8e48ab1d6c36669cbc`, nivel 1.27598, BSL, origen 2024-01-02T10:00Z.

| Secuencia | Hora disponible (UTC) | Marco | Tipo | Contenido |
|---|---|---|---|---|
| 3610 | 2024-01-02T13:00Z | H1 | OBJECT_CREATED | nivel 1.27598, padre `770d529aa8c6778643169f032e3c47f6` (SWING), estado ACTIVE |
| 3972 | 2024-01-03T13:00Z | H1 | OBJECT_STATE | `SUSTITUIDA` |
| — | — | — | — | **0 eventos posteriores para ese id** |

- El barrido posterior no está en el historial de roles: solo existen creación y sustitución. Eso es una carencia de la V1 (sigue vigilando una referencia pendiente por lado), no una prueba de que el precio no lo tocara.
- El barrido se reconstruye desde velas: 5 velas M15 del 2024-01-05 17:00–18:00Z con cierres 1.27015 / 1.27597 / 1.27580 / 1.27671 / 1.27519; la vela H1 de ese intervalo (seq 4790) cierra en 1.27519 con momentum UP 0.2362947 (coincide con el recibo). El OHLC del recibo (abierto 1.27068, máximo 1.27709, mínimo 1.27068, cierre 1.27519) es del bróker y no se almacena como OHLC en V1.
- La interacción se buscó acotadamente en V2 y en el paquete 234: V2 tiene 12.448 proyecciones GBPUSD, 0 con el ID del testigo, 0 con nodos/enlaces y 34 con el nivel 1.27598 en proyecciones H4 sin grafo; el paquete 234 tiene 0 GBPUSD y 0 ocurrencias del ID. Por tanto la interacción en V2 queda **sin verificar**, no ausente. La ausencia comprobada es la del historial de roles de la V1, con su límite explícito.

## 3b. Almacén de 234 cortes H4 (EUR/USD) recuperado por Dot — comprobación delimitada

| Elemento | Valor |
|---|---|
| Archivo | `entradas_aprobadas/MSG_V2_H4.sqlite3` |
| SHA-256 | `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5` |
| Recibo de comparación | `ICT4_A_Recibo_y_reproduccion.zip` → `auditoria_A/receipt.json` (`msg_h4.db_hash` igual) |
| Filas / métodos / cortes | 234 / A / 234 únicos, 1706904000–1711641600 (2 feb–28 mar 2024) |
| Nodos | 807: CANDLE 234, H4_READING 32, FRACTAL_CANDIDATE 173, FRACTAL_DISCARDED 111, FRACTAL_CONFIRMED 61, HIERARCHY_LEG 61, H4_INTERACTION 92, BOS 7, H4_AUTHORITY 11, HIERARCHY_PHASE 21, CHOCH 4 |
| Enlaces | 1.630, todos H4→H4; 0 extremos faltantes; 0 unresolved; 11 unknown explícitos (`EXPLICIT_NULL`); 0 causal errors |
| Instrumento / testigo | 0 GBPUSD y 0 ocurrencias del ID `ec3cdaa…` |
| Verificación | `python3 scripts/verificar_almacen_234.py` → 57/57 PASS, código 0; `recibos/verificacion_almacen_234.txt` |

Qué acredita: que el almacén recuperado es el paquete EUR/USD H4 auditado (SHA, recuentos y relaciones) y que sus enlaces internos están resueltos. Qué no acredita: nada sobre GBP/USD, la cadena D1→H4→H1→M15 ni la interacción del testigo H1. No se sustituyó el paquete privado de la nube por una proyección de dashboard: se usó el almacén recuperado en modo lectura, únicamente para la comprobación delimitada de A.

## 4. Clasificación por transición

| Transición | Persistida | Reconstruible causalmente | Ausente comprobada | No verificable |
|---|---|---|---|---|
| D1→H4 | Contexto en escenarios (snapshot D1 en `parent_context_at_birth`) | Composición de OHLC por posiciones nominales (según Auditoría A: 350/351 exactas en el paquete privado) | Enlace padre tipado entre marcos: 0 en este almacén | Corpus conjunto D1+H4 persistido: no local |
| H4→H1 | Contexto en escenarios | Composición 2.099/2.108 velas H4 desde M15 (Auditoría A) | Enlace padre tipado: 0 en este almacén | Persistencia del enlace H1 por vela/impulso: no local |
| H1→M15 | Contexto H1 al nacer escenario M15 (presente) | Composición 8.419/8.423 H1 exactas (Auditoría A) | Enlace persistente H1→M15: 0 en este almacén | Identidad y composición explícita por vela: no local |

**Límite de cobertura:** la Auditoría A cubre el paquete privado EUR/USD (234 cortes) y la reconstrucción GBP/USD desde velas; el inventario de linajes de esta sesión usa el almacén V1 GBP/USD completo (2023-12-18→2026-12-17) y la proyección V2 GBPUSD. No se mezclan rubros: los recuentos de V1 no acreditan el paquete de 234 cortes y viceversa.

**Decisión:** la cadena completa D1→H4→H1→M15 **no queda demostrada**; queda demostrada la ausencia de enlaces padre entre marcos en V1 y la conservación de contexto por snapshot en el nacimiento de escenarios. Las casillas 1 y 19 siguen en evidencia parcial, no en aceptación plena.