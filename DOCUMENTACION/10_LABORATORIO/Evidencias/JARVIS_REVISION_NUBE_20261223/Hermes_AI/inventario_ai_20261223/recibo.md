# Recibo — Inventario y controles sinteticos sobre manifiestos congelados

- **Tarea:** `t_ce5a3940` (relevo sobre `t_edef2cb4`, diseno `t_d32861c8`)
- **Perfil / modelo:** `jarvis` / `nous/upstage/solar-mini-4-5:free` (gratuito)
- **Version / idempotencia:** `ict4-inventario-ai-20261223-v1` / `ict4-inventario-ai-20261223-v1`
- **Fecha del encargo:** 2026-12-23
- **Alcance:** inventario/ledger + 5 controles sinteticos aislados. No ejecuta B-C, D-E, F historico, G ni H como experimento.
- **Escritura:** exclusivamente `Hermes_AI/inventario_ai_20261223/`. Ningun manifiesto sellado fue modificado.

## 1. Comandos de reproduccion

```bash
python inventario_ai.py \
  --root "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222" \
  --out  "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI/inventario_ai_20261223"
```

Dos ejecuciones consecutivas deben producir los cuatro archivos byte-identicos (ver seccion 6).

## 2. Cinco manifiestos: SHA-256

| ID | Ruta | SHA esperado | SHA calculado | Bytes | Estado |
|---|---|---|---|---|---|
| M1 | `08_manifiesto_entradas_frozen.json` | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` | `2104f11a37e025592e8e80052a6d9c8e4dfa063cec69c9d5b2a857277a14e1d2` | 12725 | ACEPTADO |
| M2 | `d_e_prueba_jarvis_20261222/manifiesto_muestra_20261222.json` | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713` | 29407 | ACEPTADO |
| M3 | `12_matriz_b_c_f_20261222/fronteras_f_piloto_20261222/MANIFIESTO_LISTA_F_20261222.json` | `948b223cef5f236df8ab35a3ab99d5679c48a505ba3ba1ccb7bc862620e41573` | `948b223cef5f236df8ab35a3ab99d5679c48a505ba3ba1ccb7bc862620e41573` | 553 | ACEPTADO |
| M4 | `ae_d_e_20261222/ae_extremos_manifiesto_20261222_corrigido.json` | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149` | 20208 | ACEPTADO |
| M5 | `G_H_I_ejecucion_20261222/I_registro_uso_cohortes.json` | `bcd948b6058c93c8791a9e5a7c25e7cb8a4032017d8a71e3c0b1b68621a4dd7b` | `bcd948b6058c93c8791a9e5a7c25e7cb8a4032017d8a71e3c0b1b68621a4dd7b` | 2703 | ACEPTADO |

Resultado: **5/5 manifiestos con SHA coincidente**. Divergencias de reconciliacion: **0**.

## 3. Reconciliacion por (par, periodo, experimento)

| ID | Par | Periodo | Experimento | Entradas verificadas | Coherencia interna | Divergencias |
|---|---|---|---|---|---|---|
| M1 | multi (GBP/USD y EUR/USD) | 2023-12-18T00:15Z→2026-12-17T18:45Z (V1); 2024-02-02→2024-03-28 (234); reservas 2019-2023/2026 cerradas | copia aislada e inventario de entradas congeladas | 1 OK / 2 no verificables | 6/6 PASS | ninguna |
| M2 | GBP/USD | 2024-02-02→2024-03-28 (proyeccion V2) | prueba tecnica acotada D/E (no ablacion historica) | 6 OK / 0 no verificables | 7/7 PASS | ninguna |
| M3 | GBP/USD | 218 casos sellados del piloto F (19-dic-2026 16:43); marcas previas a evaluar | lista congelada de fronteras F piloto (289 fronteras) | 1 OK / 0 no verificables | 4/4 PASS | ninguna |
| M4 | GBP/USD | 2024-02-02→2024-03-28 (proyeccion V2); cohorte E2 sellada | correccion de identidad/extremos D/E y recuento pareado con E2 | 6 OK / 0 no verificables | 9/9 PASS | ninguna |
| M5 | GBP/USD y EUR/USD | 2012-2018, 2024, 2025, 2019-2023 y 2026 (registro de uso por cohorte) | registro de uso de cohortes para I (abstencion historica) | 0 OK / 3 no verificables | 3/3 PASS | ninguna |

Detalle de entradas y chequeos (sin corregir nada):

### M1 — `08_manifiesto_entradas_frozen.json`

| Entrada | SHA declarada | SHA calculada | Filas decl./calc. | Estado |
|---|---|---|---|---|
| `Memoria/GBPUSD-a201dd998537.sqlite3` | `00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681` | `—` | — / — | NO_VERIFICABLE_EN_COPIA |
| `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` | `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f` | `—` | — / — | NO_VERIFICABLE_EN_COPIA |
| `Hermes_AI/entradas_aprobadas/MSG_V2_H4.sqlite3` | `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5` | `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5` | — / — | OK |

| Chequeo | Esperado | Calculado | Resultado |
|---|---|---|---|
| C1.1 tres entradas de datos y ninguna otra fuente | `3` | `3` | PASS |
| C1.2 otras_fuentes_de_datos vacio | `0` | `0` | PASS |
| C1.3 periodos de replica elegibles = 0 | `0` | `0` | PASS |
| C1.4 periodos usados como replica = 0 | `0` | `0` | PASS |
| C1.5 periodos analizados en esta copia = 0 | `0` | `0` | PASS |
| C1.6 reservas cerradas y no abiertas (3) | `3` | `3` | PASS |

Insumos no verificables en esta copia: `Memoria/GBPUSD-a201dd998537.sqlite3`, `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3`.

### M2 — `d_e_prueba_jarvis_20261222/manifiesto_muestra_20261222.json`

| Entrada | SHA declarada | SHA calculada | Filas decl./calc. | Estado |
|---|---|---|---|---|
| `recibos/e2_diseno_preregistrado_v3.md` | `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9` | `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9` | — / — | OK |
| `recibos/e2_episodios.jsonl` | `79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8` | `79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8` | 594 / 594 | OK |
| `recibos/e2_parejas.jsonl` | `88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f` | `88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f` | 9 / 9 | OK |
| `recibos/e2_resultados.json` | `dba8685c2ffa4379622a8521f33417a055c56f5056a09e73c27aa8bb8b001061` | `dba8685c2ffa4379622a8521f33417a055c56f5056a09e73c27aa8bb8b001061` | — / — | OK |
| `ae_d_e_20261222/ae_zonas_20261222_corrigido.jsonl` | `52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838` | `52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838` | 594 / 594 | OK |
| `d_vista_20261222/datos/MSG_V2_REPLAY_GBPUSD_H4.json` | `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f` | `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f` | — / — | OK |

| Chequeo | Esperado | Calculado | Resultado |
|---|---|---|---|
| C2.1 suma por metodo de D = pass_d | `419` | `419` | PASS |
| C2.2 total_eventos D = pass_d + rechazo_nucleo | `469` | `469` | PASS |
| C2.3 antes + empates = aristas 1.890 | `1890` | `1890` | PASS |
| C2.4 antes = 1.269 y empates = 621 | `(1269, 621)` | `(1269, 621)` | PASS |
| C2.5 pass_e = zonas = 594 | `594` | `594` | PASS |
| C2.6 episodios_total = evaluables + excluidos | `594` | `594` | PASS |
| C2.7 separation total = 594 (anterior + empate + posterior + sin visita) | `594` | `594` | PASS |

### M3 — `12_matriz_b_c_f_20261222/fronteras_f_piloto_20261222/MANIFIESTO_LISTA_F_20261222.json`

| Entrada | SHA declarada | SHA calculada | Filas decl./calc. | Estado |
|---|---|---|---|---|
| `lista_fronteras_congealada_20261222.json` | `3536bdaf94e13ced414a924e5894c034d5df5b0c6b9863b57b6b6157e571947a` | `3536bdaf94e13ced414a924e5894c034d5df5b0c6b9863b57b6b6157e571947a` | 289 / 289 | OK |

| Chequeo | Esperado | Calculado | Resultado |
|---|---|---|---|
| C3.1 lista congelada presente y parseable | `True` | `True` | PASS |
| C3.2 counts.filas = len(fronteras) = 289 | `289` | `289` | PASS |
| C3.3 sin fronteras duplicadas por (par, frontera) | `0` | `0` | PASS |
| C3.4 por_escala suma 102+96+91 = 289 | `289` | `289` | PASS |

### M4 — `ae_d_e_20261222/ae_extremos_manifiesto_20261222_corrigido.json`

| Entrada | SHA declarada | SHA calculada | Filas decl./calc. | Estado |
|---|---|---|---|---|
| `ae_d_e_20261222\ae_zonas_20261222.jsonl` | `0debe18920e8030ff4357e6a80ea135d56eef7b74c00d6af310516742bd1bea6` | `0debe18920e8030ff4357e6a80ea135d56eef7b74c00d6af310516742bd1bea6` | 1884 / 1884 | OK |
| `d_vista_20261222/datos/MSG_V2_REPLAY_GBPUSD_H4.json` | `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f` | `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f` | 12448 / — | OK |
| `recibos/e2_episodios.jsonl` | `79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8` | `79dc1ec986d0b5cc803b88a78032fe92e665d4e7f5cbdc44fcfc03d87f124fe8` | 594 / 594 | OK |
| `recibos/e2_parejas.jsonl` | `88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f` | `88f27d395b318cb57e7d3df92fb55247345fc6c64bdcb0d70b1341989e26da3f` | 9 / 9 | OK |
| `recibos/e2_resultados.json` | `dba8685c2ffa4379622a8521f33417a055c56f5056a09e73c27aa8bb8b001061` | `dba8685c2ffa4379622a8521f33417a055c56f5056a09e73c27aa8bb8b001061` | — / — | OK |
| `recibos/e2_diseno_preregistrado_v3.md` | `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9` | `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9` | — / — | OK |

| Chequeo | Esperado | Calculado | Resultado |
|---|---|---|---|
| C4.1 filas_originales - duplicados_descartados = filas_corregidas | `594` | `594` | PASS |
| C4.2 ids_base_distintos = filas_corregidas = 594 | `594` | `594` | PASS |
| C4.3 aristas_totales = before + tie + after + no_almacenado | `1890` | `1890` | PASS |
| C4.4 before = 1.269, tie = 621, after = 0, no_almacenado = 0 | `{'before': 1269, 'tie': 621, 'after': 0, 'no_almacenado': 0}` | `{'before': 1269, 'tie': 621, 'after': 0, 'no_almacenado': 0}` | PASS |
| C4.5 manifiesto vs E2: 594 zonas, 0 faltantes, 0 extras | `(594, 0, 0)` | `(594, 0, 0)` | PASS |
| C4.6 suma de e2_desenlaces = 594 | `594` | `594` | PASS |
| C4.7 suma de e2_excluidos_por_desenlace = 47 | `47` | `47` | PASS |
| C4.8 replay frames declarados = 12.448 y total real = 12.448 | `12448` | `12448` | PASS |
| C4.9 replay nodos/enlaces = 53.060 / 111.199 | `(53060, 111199)` | `(53060, 111199)` | PASS |

### M5 — `G_H_I_ejecucion_20261222/I_registro_uso_cohortes.json`

| Entrada | SHA declarada | SHA calculada | Filas decl./calc. | Estado |
|---|---|---|---|---|
| `i2_ohlc` | `197e3ed34db3aae3921100649b1edb8c85daafe92cdea4e47908d9aef1bfe415` | `—` | — / — | SIN_RUTA_ADJUNTA |
| `i1` | `0ecf9c8873f172bc5c7f6bc61f92e430c9253ffc7a2796661e96e98483a2e0ed` | `—` | — / — | SIN_RUTA_ADJUNTA |
| `fronteras` | `113e5dfbc646c95f647c769c7298d2be8db700979003a84523b711e68c4bb7c1` | `—` | — / — | SIN_RUTA_ADJUNTA |

| Chequeo | Esperado | Calculado | Resultado |
|---|---|---|---|
| C5.1 result = ABSTENCION_SIN_BLOQUE_ELEGIBLE | `ABSTENCION_SIN_BLOQUE_ELEGIBLE` | `ABSTENCION_SIN_BLOQUE_ELEGIBLE` | PASS |
| C5.2 bloque_no_usado_y_autorizado = false | `False` | `False` | PASS |
| C5.3 cinco cohortes registradas | `5` | `5` | PASS |

Insumos no verificables en esta copia: `i2_ohlc`, `i1`, `fronteras`.

## 4. Ledger de inventario

### 4.1 G — 18 escenarios base

- Plan: 18 base = 3 clases x 3 slots x 2 sentidos.
- Clasificacion: **4 existen / 14 no existen**; 18/18 clasificados; `base18_completas = false`.
- Generador: 4 pares base; `missing_for_18 = 14`; resultado `BLOCKED_NO_14_BASE: the existing synthetic generator yields only 4 (stratum,direction) base pairs; the other 14 required pairs are not produced without new scenarios/taxonomy.`.
- Custodio: `separation_effective = false`, `same_identity_as_custody_owner = true`, `key_opened = false`, `blind_arm_sent = false`; resultado `SEPARATION_NOT_EFFECTIVE`.
- Paquete de 10: 4 base + 6 espejos, `PRE_FLIGHT_VERIFIED_NOT_SENT`. El paquete y la clave no estan en esta copia; la clave no se abrio y no se ejecuto brazo cego.

| ID | Clase | Slot | Sentido | Estado | Estrato / par | Casos |
|---|---|---|---|---|---|---|
| G01 | identificable | 1 | UP | EXISTE | salto_recupera\|UP | 1340 |
| G02 | identificable | 1 | DOWN | EXISTE | salto_recupera\|DOWN | 2338 |
| G03 | identificable | 2 | UP | EXISTE | salto_sigue_comprometido\|UP | 1340 |
| G04 | identificable | 2 | DOWN | EXISTE | salto_sigue_comprometido\|DOWN | 2338 |
| G05 | identificable | 3 | UP | NO_EXISTE | — | — |
| G06 | identificable | 3 | DOWN | NO_EXISTE | — | — |
| G07 | negativa | 1 | UP | NO_EXISTE | — | — |
| G08 | negativa | 1 | DOWN | NO_EXISTE | — | — |
| G09 | negativa | 2 | UP | NO_EXISTE | — | — |
| G10 | negativa | 2 | DOWN | NO_EXISTE | — | — |
| G11 | negativa | 3 | UP | NO_EXISTE | — | — |
| G12 | negativa | 3 | DOWN | NO_EXISTE | — | — |
| G13 | ambigua | 1 | UP | NO_EXISTE | — | — |
| G14 | ambigua | 1 | DOWN | NO_EXISTE | — | — |
| G15 | ambigua | 2 | UP | NO_EXISTE | — | — |
| G16 | ambigua | 2 | DOWN | NO_EXISTE | — | — |
| G17 | ambigua | 3 | UP | NO_EXISTE | — | — |
| G18 | ambigua | 3 | DOWN | NO_EXISTE | — | — |

### 4.2 I — abstencion historica

- Resultado: **ABSTENCION_SIN_BLOQUE_ELEGIBLE**; `bloque_no_usado_y_autorizado = false`.
- Motivo: No hay bloque autorizado y no usado para réplica: 2024 y 2025 ya se usaron en diseño/desarrollo; 2019-2023 y 2026 están reservados; 2012-2018 solo para anclas.
- Accion: No se congela selección ni se calcula techo/tamaño por sentido porque no hay bloque elegible. Abstención histórica; conservar transición.

| Periodo | Instrumento | Uso | Estado | Uso en I |
|---|---|---|---|---|
| 2012-2018 | ForexClub H4 cinco pares | Ampliación del contraste de anclas | Autorizado para anclas; no réplica | Ninguno |
| 2024 | GBP/USD y EUR/USD | Contexto inicial y calibración; diseño E2; universo C desde 2024-01-16 | Usado en diseño/calibración | Diseño, no réplica |
| 2025 | GBP/USD y EUR/USD | Desarrollo y replay causal; réplica I2 (diff 2,83 pp); controles | Usado en desarrollo/replay | Desarrollo/replay, no réplica limpia |
| 2019-2023 | Paquete OHLCV / snapshot D1 | Reserva cerrada | Reservado | Ninguno; excluido antes de precios |
| 2026 | Paquete OHLCV | Reserva cerrada | Reservado | Ninguno; no se abrió |

Insumos registrados (sin ruta adjunta): `i2_ohlc` sha `197e3ed34db3aae3921100649b1edb8c85daafe92cdea4e47908d9aef1bfe415` selo `55c88c23…` — 6/6 técnico; decisión INCONCLUSO <20 pp; `i1` sha `0ecf9c8873f172bc5c7f6bc61f92e430c9253ffc7a2796661e96e98483a2e0ed` — 4/4 técnico; 3.082 parejas; réplica 2025 diff 2,83 pp; IC95 [1,31; 4,35]; `fronteras` sha `113e5dfbc646c95f647c769c7298d2be8db700979003a84523b711e68c4bb7c1` selo `acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516` — .

## 5. Controles sinteticos

| ID | Control | Esperado | Obtenido | Ejecutado | Coincide |
|---|---|---|---|---|---|
| A | freeze + run OK | PASS | PASS | true | true |
| B | hash alterado REJECT | REJECT | REJECT | false | true |
| C | replica con 2025 REJECT | REJECT | REJECT | false | true |
| D | sin custodio ABSTENCIA | ABSTENCIA | ABSTENCIA | false | true |
| E | ventana duplicada ABORT | ABORT | ABORT | false | true |

Resumen: 5 controles, 5 con el resultado esperado, 1 PASS, 2 REJECT, 1 ABSTENCIA, 1 ABORT y **0 falsos positivos**.

Detalle de chequeos:

**A — freeze + run OK** (PASS): el manifiesto congelado coincide y la ejecucion sobre el payload produce el resultado esperado
- [OK] SHA del manifiesto = SHA del payload
- [OK] bytes del manifiesto = bytes del payload
- [OK] run deterministico sobre el payload congelado

**B — hash alterado REJECT** (REJECT): el payload fue modificado tras el congelamiento; el run aborta por integridad sin ejecutarse
- [OK] SHA del payload ya no coincide con el manifiesto
- [OK] el run NO se ejecuta ante REJECT de integridad

**C — replica con 2025 REJECT** (REJECT): 2025 ya se uso en desarrollo/replay; no es un bloque limpio y no puede usarse como replica
- [OK] 2025 esta registrado y no es elegible para replica
- [OK] motivo trazable al registro de uso (2025 usado en desarrollo/replay)

**D — sin custodio ABSTENCIA** (ABSTENCIA): sin independencia efectiva no se ejecuta brazo cego; la respuesta valida es abstencion
- [OK] separacion efectiva = false
- [OK] mismo identidad que el custodio = true
- [OK] la clave no se abrio
- [OK] el brazo ciego no se envio

**E — ventana duplicada ABORT** (ABORT): ventana solapada/duplicada en la solicitud de replica: aborta antes de ejecutar
- [OK] la solicitud contiene dos ventanas con el mismo rango
- [OK] el aborto ocurre antes de ejecutar

## 6. Idempotencia y verificacion de SHA

| Archivo | SHA-256 |
|---|---|
| `inventario.json` | `5952fd4f9caba805f37f3ed2e2ef23ec5a192a785fc28d42c716cfcdd8ff06af` |
| `controles_sinteticos.json` | `406c580eecd332bb4c55945358a4fc841b44e6526a41060698d345d6c5e0c446` |
| `recibo.md` | se autentica en `verificacion_sha256.json` (no se incluye su propio hash aqui) |

Generador: `inventario_ai.py` SHA-256 `21e3fb67d9e3f60d3aa71fe09a1e3f033cc3fbc4a48c68c94f9ced801d2d8a37` (workspace Kanban `t_ce5a3940`); no forma parte de los cuatro entregables.

Los cuatro archivos se regeneran byte-identicos en dos ejecuciones consecutivas; el hash de `verificacion_sha256.json` no se incluye en si mismo.

## 7. Resultado global y limitaciones

- **Resultado global: PASS**
- Verificacion: 5/5 SHA coincidentes, 0 divergencias, 4/14 G existen/no existen, I = `ABSTENCION_SIN_BLOQUE_ELEGIBLE`, 5/5 controles con resultado esperado, 0 falsos positivos.
- Cero re-ejecucion de C, E2, F v2 ni I2; cero escritura sobre manifiestos sellados; cero cambios en motor, D1, H4 operativo, produccion, reservas, MT5, claves, ordenes, permisos ni Git remoto.
- No se abrieron 2019-2023/2026; no se uso 2024-2025 como replica; no se certifico H4; no se aceptaron V01/V02/V08; no se abrio la clave de G.
- Dos insumos del M1 (Memoria/GBPUSD...sqlite3 y Piloto_EURUSD/.../MSG_V2_AUTORIDAD_H4.sqlite3) no estan entregados en esta copia: se registran como NO_VERIFICABLE_EN_COPIA, no como divergencia de SHA.
- El M5 no adjunta rutas: sus tres insumos quedan SIN_RUTA_ADJUNTA.
- La copia no enumera las 14 celdas que faltan del plan G; el mapeo estrato-slot es inferido y declarado como tal.
- El paquete G de 10 casos y la clave no estan en esta copia; la clave no se abrio.

---
Recibo generado por `jarvis` con `nous/upstage/solar-mini-4-5:free`. Version `ict4-inventario-ai-20261223-v1`. Idempotencia `ict4-inventario-ai-20261223-v1`.
