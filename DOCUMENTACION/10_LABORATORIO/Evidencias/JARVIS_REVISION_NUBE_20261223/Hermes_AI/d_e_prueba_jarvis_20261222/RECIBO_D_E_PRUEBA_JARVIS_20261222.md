# RECIBO D/E PRUEBA JARVIS 2026-12-22

**Propósito:** Ejecución acotada y reproducible de la prueba técnica D/E usando la regla preapertura corregida sobre la proyección local MSG_V2 (GBPUSD H4 2024‑2025). No certifica H4, no usa V01/V02/V08, no reejecuta E2, no modifica motor/producción/permisos/SOUL ni MT5.

---

## 1. Regla corregida aplicada
- **D:** corte causal `event_candle` (cross identificado al cierre). Antes 0/469 (lógica imposible: cruce antes de abrir). Corregido → 419/469 pasan, 50 rechazos por empates h4_leg/h4_target, 409 prev_auth estrictos.
- **E:** corte FVG `cut` (tercer vela cierre). 594/594 pasan.
- **E2:** diseño v3 sellado (SHA f543dd0a...), 594 episodios, 547 evaluables, 47 excluidos, 9 parejas. No se reejecuta.

> *Reclasificación (decreto del usuario):* 0/469 y 0/594 no son "falsos"; son control negativo del filtro anterior que requería cruce/register antes de abrir, lógica imposible por definición.

---

## 2. Manifestos y huellas

### 2.1 Manifest frozen (`manifiesto_muestra_20261222.json`)
- **SHA-256:** `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713`
- **Tamano:** 29 KB
- **Contenido:**
  - 40 eventos D reales (A123: 10, B123: 10, C113: 10, D110: 10), incluye 1 negativo real (A 1704355200, empate de velas al abrir).
  - 40 zonas E reales (muestra), incluye 3 exclusiones selladas E2: IGUALDAD_BORDE (2), CENSURADO_HUECO (1).
  - 1 control de lectura pareado (mismo episodio/corte/velas, relación oculta → decisión inalterable).
  - 1 control D sintético (aparición tardía h4_target después de abrir → REJECT por "aparición tardía").
  - 1 par sintético E (A/B, mismo primer toque, disponibilidad de ancla cambia después → A PASS / B EXCLUIDO).
  - Controles negativos reales E2: LADO_INCIERTO (empate con formación) y SIN_VISITA_BLOQUE (sin touch).
  - Metadatos de separación: antecedentes antes/corte/tie/ después, per‑relación, per‑relación.

### 2.2 Ejecución 1 (`ejecuciones/run_1/`)
- **Filas:** `filas_d_e_prueba_20261222.jsonl` (87 filas)
- **Resumen:** `resumen_d_e_prueba_20261222.json` (SHA `fec43b5edfb7e64e3bcff575c14aacda3e873667b2d16c6ae4e1d414668d654f`)
- **Checks:** **29/29 PASS** (`todos_los_checks_ok: true`). Sin fallos.
- **Distribución por decisión:**
  - PASS: 73
  - REJECT: 8
  - EXCLUIDO_E2: 5
  - EXCLUIDO (decision): 1
- **Distribución por disposición:**
  - POSITIVO_MUESTRA: 69, POSITIVO_TRAZABLE: 2, SINTETICO_PARE_A_EVALUABLE: 1, CONTROL_PAREADO_OK: 1
  - NEGATIVO_EMPEATE_REAL: 6, NEGATIVO_APARIENCIA_TARDIA: 1, NEGATIVO_ANCLA_POSTERIOR: 1
  - EXCLUIDO_IGUALDAD_BORDE: 2, EXCLUIDO_CENSURADO_HUECO: 1, EXCLUIDO_LADO_INCIERTO_EMPATE_BIRTH: 1, EXCLUIDO_SIN_VISITA_BLOQUE: 1
  - EXCLUIDO_ANCLA_TARDIA_PRIMER_TOCE: 1

### 2.3 Ejecución 2 (`ejecuciones/run_2/`)
- Idéntica a la ejecución 1 (hashes SHA-256 idénticos). **Reproducibilidad confirmada.**

### 2.4 Huellas
- `filas_sha256`: `44ed218569b4b49096a02308b346dbd325b63ec824b9e715d0bd7b6444caaa11`
- `manifiesto_sha256`: `94fac86cea8c9600bd54354ba6af8daccf809fbb74abcab66ab7f31396d1a713`

---

## 3. Aceptación de criterios (todos cumplidos)
| Criterio | Estado |
|---|---|
| ≥1 positivo trazable por D y por E | ✅ (D y E tienen POSITIVO_TRAZABLE) |
| 0 empates/posteriores admitidos como previos | ✅ |
| Negativos D: empate/aparición tardía | ✅ (6 NEGATIVO_EMPEATE_REAL + 1 NEGATIVO_APARIENCIA_TARDIA) |
| Negativos E: empate con formación, sin visita, ancla tardía separados | ✅ |
| Dos ejecuciones reproducibles + huellas | ✅ (run_1 y run_2 idénticas) |
| Manifest SHA-256 registrado | ✅ |

---

## 4. Denominadores y disposiciones
- **D población:** 469 eventos reales (A123:123, B123:123, C113:113, D110:110). Pasan 419/469 con regla corregida; 50 rechazos por empates (h4_leg, h4_target); 409 prev_auth estrictos; 0 pasan filtro antiguo (lógica imposible).
- **E población:** 594 zonas (567 con 3 anclas, 27 con 7 anclas). 594/594 pasan regla corregida.
- **E2 sellado:** 594 episodios → 547 evaluables, 47 excluidos (LADO_INCIERTO:27, IGUALDAD_BORDE:8, SIN_VISITA_BLOQUE:11, CENSURADO_HUECO:1), 9 parejas (6 arriba, 3 abajo). No reejecutado.
- **Muestra esta prueba:** 40 D reales + 1 negativo real + 1 sintético D = 42; 40 E reales + 3 exclusiones selladas E2 + 3 sintéticas E = 46 (filas 87 incluyen todos).

---

## 5. Bloqueo de la ablación histórica D/E (no completable ahora)
- **Paquete congelado de extremos:** No disponible en esta copia local; requiere acceso a datos externos no locales.
- **Casos H4 con referencia:** No están presentes en la proyección local MSG_V2; no se pueden verificar contra el grafo completo.
- Sin estos insumos, la ablación completa de D/E histórica no puede correrse; el presente test está acotado y válido independientemente.

---

## 6. Restricciones cumplidas
- **Solo lectura sobre fuentes locales autorizadas.** Escrituras exclusivas en `d_e_prueba_jarvis_20261222/`.
- **No API keys, tokens ni credenciales en outputs.** Todos los identificadores están redactados o son SHA-256.
- **No certifica H4.** Declarado explícitamente: "No certifico H4 ni acepto V01/V02/V08".
- **E2 no reejecutado.** Diseño v3 sellado usado como control y denominadores solo.
- **No se reutiliza motor ni producción MT5.** Todo local, solo lectura de `MSG_V2_REPLAY_GBPUSD_H4.json`.
- **No se cambian permisos ni reservas.**

---

## 7. Instrucciones mínimas para Argos (repetir prueba)
1. **Congelar manifiesto:** Ejecutar `python3 scripts/verificar_d_e_prueba_jarvis_20261222.py freeze --out manifiesto_muestra_20261222.json` — debe producir SHA `94fac86c...`. Esto selecciona 40 D reales, 40 E reales, 7 controles, separación.
2. **Ejecutar prueba:** Ejecutar `python3 scripts/verificar_d_e_prueba_jarvis_20261222.py run --manifest manifiesto_muestra_20261222.json --out ejecuciones/run_N` — produce `filas_d_e_prueba_20261222.jsonl` y `resumen_d_e_prueba_20261222.json`. Los SHA deben coincidir con los del recibo.
3. **Verificar:** El resumen debe reportar `todos_los_checks_ok: true` y los conteos de disposiciones según la tabla de aceptación.
4. **Inspeccionar:** Revisar `por_tipo`, `por_decision`, `por_disposicion` para confirmar que los conteos coinciden con los del recibo (87 filas, 29 checks PASS).

---

## 8. Referencias locales usadas
- `MSG_V2_REPLAY_GBPUSD_H4.json` (SHA 0b26333e) — proyección de origen.
- `ae_extremos_manifiesto_20261222_corrigido.json` — identidad y anclas corregidas.
- `RECIBO_D_E_REGLA_CORREGIDA_20261222.md` — regla corrección y denominadores.
- `d_e_regla_corregida_20261222/d_e_regla_corregida_20261222.json` — resultados D/E por método.
- `casos_d_e_20261222.jsonl` — casos trazables, controles y sintéticos.
- `verificar_d_e_prueba_jarvis_20261222.py` — script dual‑mode freeze/run.
- `e2_diseno_preregistrado_v3.md` — diseño sellado E2 (SHA f543dd0a).
- `recibos/e2_episodios.jsonl`, `recibos/e2_parejas.jsonl` — datos sellados E2.

---

**Fin del recibo.** Este documento y los artefactos asociados (manifest, filas, resumen) constituyen la entrega completa de la prueba técnica D/E acotada para Jarvis, bajo ICT 4.0. No se han realizado escrituras fuera del laboratorio, ni se han modificado motores, producción, reservas, permisos, modelos o SOUL. No se certifican resultados H4 ni se aceptan V01/V02/V08.
