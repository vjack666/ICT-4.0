# Comandos y recibos de reproducción (A–B, controles D/E/H/I y especificación de niveles)

Todo se ejecutó sobre el checkout activo **solo en lectura**; los únicos archivos escritos están en `Hermes_AI/`.

## 1. Revisión y congelamiento

```bash
# clon aislado para inspeccionar la revisión base (no se toca el checkout activo)
git clone https://github.com/vjack666/ICT-4.0.git ~/ict4_base2/ict4b
cd ~/ict4_base2/ict4b
git fetch origin 2ad1af2942831d12929157c3c65d4c511c3e26be
git cat-file -t 2ad1af2942831d12929157c3c65d4c511c3e26be      # -> commit
git diff --stat 855263fdf3825658bff69037cc016b5337dedebb 2ad1af2942831d12929157c3c65d4c511c3e26be -- '*.py' '*.sql' '*.html'
# esperado: salida vacía (solo documental: 3 MD + 8 líneas de bitácora)
```

## 2. Inventario V1 / V2 y prueba de identidad (A y B)

```bash
cd "/c/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local"
python3 - <<'PY'
import sqlite3, os, json, collections
p="Memoria/GBPUSD-a201dd998537.sqlite3"
con=sqlite3.connect(f"file:{os.path.abspath(p)}?mode=ro", uri=True)
cur=con.cursor()
print(cur.execute("select count(*) from events").fetchone())          # 296315
print(cur.execute("select count(*) from checkpoints").fetchone())     # 145
print(cur.execute("select count(*) from events where json_extract(body,'$.parent_id') is not null and json_extract(body,'$.parent_id')<>''").fetchone())
# parentes: resolución y marco
obj={oid:fr for oid,fr in cur.execute("select object_id,frame from events where object_id is not null and object_id<>'' group by object_id")}
tot=unres=cross=0
for fr,pid in cur.execute("select frame,json_extract(body,'$.parent_id') from events where json_extract(body,'$.parent_id') is not null and json_extract(body,'$.parent_id')<>''"):
    tot+=1
    if pid not in obj: unres+=1
    elif obj[pid]!=fr: cross+=1
print(tot, unres, cross)                                             # 36411 0 0
print(cur.execute("select count(*) from events where kind='OBJECT_STATE' and json_extract(body,'$.payload.state')='SUSTITUIDA'").fetchone())
print(cur.execute("select count(*) from (select object_id,count(*) c from events where object_id is not null group by object_id having c>1)").fetchone())
PY
```

Testigo:

```python
OID="ec3cdaacfddaeb8e48ab1d6c36669cbc"
# select seq,available,frame,kind,body from events where body like '%'+OID+'%' order by seq
# -> 3610 (2024-01-02T13:00Z, H1, OBJECT_CREATED, 1.27598, BSL, padre 770d529a…)
# -> 3972 (2024-01-03T13:00Z, H1, OBJECT_STATE, SUSTITUIDA)
# count where body like OID and seq>3972 -> 0
# velas M15 en [1704473400,1704478200] -> 5 ; seq 4790 cierre 1.27519
```

V2:

```python
p="Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3"
con=sqlite3.connect(f"file:{os.path.abspath(p)}?mode=ro", uri=True)
# count frames -> 12448 ; recorrer payloads: nodos=0, enlaces=0, protector=12448, autoridad=12380
```

## 3. Verificación independiente de cierre

```bash
cd "C:\Users\USUARIO\Desktop\ICT 4.0\10_LABORATORIO\Backtesting\Local\Auditoria_A_20261222\Hermes_AI"
python3 scripts/verificar_cierre.py
# esperado: 39/39 PASS y código de salida 0
# 24 comprobaciones originales + 15 de controles de datos B3–B5
```

## 4. Huellas

| Archivo | SHA-256 |
|---|---|
| `Memoria/GBPUSD-a201dd998537.sqlite3` | `00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681` |
| `Piloto_EURUSD/.../GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` | ver `recibos/hashes_arranque.json` |
| `entradas_aprobadas/MSG_V2_H4.sqlite3` (234 cortes EUR/USD) | `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5` |
| `contraste_local_testigo_v1.json` | recibo de Dot (SHA del SQLite coincidente) |
| `scripts/verificar_almacen_234.py` | ver `recibos/hashes_entrega.json` |
| `scripts/verificar_replay_234.py` | ver `recibos/hashes_entrega.json` |
| `recibos/replay_234.json` | ver `recibos/hashes_entrega.json` |
| `scripts/censo_b_v1.py` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_b_v1.json` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_b_v1.txt` | ver `recibos/hashes_entrega.json` |
| `scripts/censo_f_v1.py` | ver `recibos/hashes_entrega.json` |
| `recibos/fronteras_h4_f_v1.json` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_f_v1.json` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_f_v1.txt` | ver `recibos/hashes_entrega.json` |
| `recibos/cruces_f_v1.jsonl` | ver `recibos/hashes_entrega.json` |
| `scripts/censo_c_v1.py` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_c_v1.json` | ver `recibos/hashes_entrega.json` |
| `recibos/censo_c_v1.txt` | ver `recibos/hashes_entrega.json` |
| `scripts/controles_b_datos.py` | ver `recibos/hashes_entrega.json` |
| `recibos/controles_b_datos.json` | ver `recibos/hashes_entrega.json` |
| `05_paquete_cego_G.md` | ver `recibos/hashes_entrega.json` |
| `recibos/verificacion_pre_flight_G.json` | ver `recibos/hashes_entrega.json` |
| `CONTROL_METODOLOGICO_ENTREGA_FINAL/H4_PAQUETE_NEUTRAL_NO_ENVIADO.zip` | `85422049f8fec8ea321ff180efe317aa6ec26bcbb5f046f525ba0acade43cb85` |

Los tres SQLite se abrieron con `mode=ro` y no se modificaron; no se generaron copias mixtas ni se leyeron fechas reservadas antes de filtrarlas.

## 5. Cortes del visor MSG V2

No se abrió ningún corte del visor en esta sesión: la proyección V2 local no contiene nodos/enlaces (0/12.448), por lo que un corte no aportaría evidencia de linajes. El almacén de 234 cortes se verificó por recuentos, SHA y resolución de extremos, no con cortes del visor. Los cortes descritos en la Auditoría A (EUR/USD, 234) quedan como dependencia metodológica, no como evidencia nueva.

## 6. Almacén de 234: integridad, replay y controles B3–B5 (reanudación)

```bash
cd "C:\Users\USUARIO\Desktop\ICT 4.0\10_LABORATORIO\Backtesting\Local\Auditoria_A_20261222\Hermes_AI"

# Comprobación delimitada del almacén recuperado: compara SHA, 234 filas,
# 807 nodos, 1.630 enlaces, 11 unknown, 0 unresolved, 0 extremos faltantes,
# 0 causal errors, 0 GBPUSD y 0 testigo contra el recibo de la Auditoría A.
python3 scripts/verificar_almacen_234.py
# esperado: 57/57 PASS y código 0
# salida: recibos/verificacion_almacen_234.txt

# Replay de continuidad del paquete 234 (EUR/USD, no primeras visitas ni GBP/USD):
# una vela por frame, retraso 4h/52h, cortes y huecos admisibles, OHLC coherente,
# continuidad open/cierre y saltos >1 pip documentados.
python3 scripts/verificar_replay_234.py
# esperado: PASS y código 0
# salida: recibos/replay_234.json

# Controles de datos B3 (disponibilidad), B4 (estados) y B5 (orden):
# recuentos y orden sobre eventos existentes, sin ejecutar ni modificar el motor.
python3 scripts/controles_b_datos.py
# salida: recibos/controles_b_datos.txt y .json

# Censo de datos B sobre V1: objetos, tipos, lados, niveles, estados,
# transiciones, disponibilidad y empates; contacto físico no verificable.
python3 scripts/censo_b_v1.py
# esperado: 27/27 PASS y código 0
# salida: recibos/censo_b_v1.json y .txt

# Censo operativo F sobre V1: cruces M15 de fronteras H4 SWING, 2024-2025,
# con sello de fronteras antes de los desenlaces.
python3 scripts/censo_f_v1.py
# esperado: 24/24 PASS y código 0
# salida: recibos/fronteras_h4_f_v1.json (selo), recibos/censo_f_v1.json/.txt
#         y recibos/cruces_f_v1.jsonl (59.712 eventos)

# Censo de primeras visitas C sobre los cruces de F: la frontera más cercana
# al cierre anterior por vela M15, con empates de distancia contados aparte.
python3 scripts/censo_c_v1.py
# esperado: 13/13 PASS y código 0
# salida: recibos/censo_c_v1.json y .txt

# Verificación de cierre ampliada (24 originales + 15 B3–B5).
python3 scripts/verificar_cierre.py
# esperado: 39/39 PASS
# salida: recibos/verificacion_cierre_39.txt
```

El almacén 234 es EUR/USD H4 y no contiene GBPUSD ni el ID del testigo H1; la comprobación y el replay no sustituyen la cadena D1→H4→H1→M15 en GBP/USD ni las primeras visitas. Los controles B3–B5 no ejecutan el motor: miden disponibilidad, integridad de estados y empates de orden en los eventos existentes. La inversión real del orden queda prohibida por no modificar o replicar el procesamiento.
## 6. Controles ejecutables D/E/H/I (reanudación 22 dic. 2026)

Estos controles no repiten inventarios ni pruebas cerradas. Se ejecutan sobre la copia aislada y leen los almacenes en `mode=ro`. Salidas en `recibos/control_*.json`/`.txt`.

```bash
cd ".../Auditoria_A_20261222/Hermes_AI"

# D — cobertura y ablación de información sobre la proyección de 234 cortes (EUR/USD H4)
python3 scripts/control_d_vinculos.py
# esperado: 30/30 PASS
# recibos: recibos/control_d_vinculos.json/.txt

# E — FVG/Fibonacci: serie de 234 velas, 47 FVG, clasificación E1, fixtures E1/E2 y McNemar E13
python3 scripts/control_e_fvg_v1.py
# esperado: 16/16 PASS
# recibos: recibos/control_e_fvg_v1.json/.txt

# H — autoridad H4: inventario, transiciones, integridad de aristas y cribado V01/V02/V08
python3 scripts/control_h_autoridad.py
# esperado: 17/17 PASS
# recibos: recibos/control_h_autoridad.json/.txt

# I — utilidad del contexto: algoritmo de emparejamiento, fixtures y desenlace al 4.º cierre
python3 scripts/control_i_contexto.py
# esperado: 5/5 PASS
# recibos: recibos/control_i_contexto.json/.txt
```

**Límites que deben viajar con el recibo:**
- D acredita la ausencia de FVG (0/0) en los 234 cortes EUR/USD H4; **no** es prueba de FVG ni se extrapola a GBP/USD.
- E1 es un control técnico del clasificador sobre EUR/USD H4; E2 histórico con M15 real no se ejecuta (sin OHLC M15). El recorrido histórico queda INDETERMINADO si no coinciden instrumento, reloj, fuente y cobertura.
- H es un control de datos EUR/USD; no acepta V01/V02/V08 y no construye revisión focal con control local. GBP/USD queda no adjudicado.
- I es un control de procedimiento sintético; el desenlace histórico no se ejecuta por falta de OHLC M15 y pares congelados.
- G: clave no abierta, sin brazo ciego ni asistido; mismo agente no es custodio y ejecutor.
- Los tres SQLite se leen en `mode=ro`; no se modificaron. Las escrituras solo son en `Hermes_AI/scripts` y `Hermes_AI/recibos`.
## 7. Especificación de identidad, roles y ciclo de vida (22 dic. 2026)

La especificación oficial es `DOCUMENTACION/10_LABORATORIO/ESPECIFICACION_IDENTIDAD_VIDA_NIVELS.md`; `06_especificacion_identidad_vida_niveles.md` es solo un puntero. El validador y sus recibos viven en este workspace.

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# Contrato de identidad, roles, disponibilidad, estados, contacto, orden y atomicidad:
# fixtures sintéticos + invariantes sobre V1 (mode=ro, SHA 00493f40…)
python3 scripts/verificar_especificacion_niveles.py
# esperado: 43/43 fixtures PASS, 23/23 checks PASS, RESULTADO: PASS, código de salida 0
# salidas: recibos/verificacion_especificacion_niveles.json y .txt
```

**Límites que deben viajar con el recibo:** valida el contrato contra fixtures y contra recuentos de V1; **no** ejecuta el motor, **no** reconstruye contactos físicos (V1 CANDLE no guarda high/low: contacto `NO_VERIFICABLE`) y **no** certifica H4 ni aprueba V01/V02/V08. La especificación es el contrato de datos para las casillas 2–5, no el resultado histórico de esas casillas. La independencia de esta comprobación queda sujeta a la condición de cierre: no hay verificador de cierre independiente, por lo que se documenta como validación técnica y la verificación de cierre queda PENDIENTE.

**Huellas de esta entrega:** `recibos/hashes_cierre_20261222_v2.json` (70 archivos + 3 almacenes) para el estado actualizado; el snapshot previo `recibos/hashes_cierre_20261222.json` (55 archivos + 3 almacenes) conserva el estado anterior; el snapshot inicial está en `recibos/hashes_entrega.json` (31/31) y el de la reanudación en `recibos/hashes_reanudacion_20261222.json` (16/16).

## 8. Controles GBPUSD V2/V1 (22 dic. 2026)

Estos controles no repiten los cerrados y no son el experimento histórico. D/E/H leen la proyección V2 GBPUSD H4 (`MSG_V2_AUTORIDAD_H4.sqlite3`, SHA `12ba49b1…3ea1f`) en `mode=ro`; I lee los cierres M15 de V1 (`GBPUSD-a201dd998537.sqlite3`, SHA `00493f40…684681`) y el jsonl de cruces. Todas las escrituras son en `Hermes_AI/scripts` y `Hermes_AI/recibos`.

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# D-H4 — aporte de relaciones informativas en la proyección V2 GBPUSD H4
python3 scripts/control_d_gbp_v2.py
# esperado: 6/6 PASS; recibos/control_d_gbp_v2.json/.txt

# E1 — ubicación de zonas FVG H4 vs 0,61–1 (E2 ejecutado como piloto con M15)
python3 scripts/control_e_fvg_gbp_v2.py
# esperado: 5/5 PASS; recibos/control_e_fvg_gbp_v2.json/.txt

# H — nacimientos/extensiones/V08 y revisión focal V01/V02/V08
python3 scripts/control_h_gbp_v2.py
# esperado: 14/14 PASS; recibos/control_h_gbp_v2.json/.txt

# I — utilidad del contexto sobre V1: cuarto cierre, emparejamiento y réplica 2025
python3 scripts/control_i_gbp_v1.py
# esperado: 4/4 técnico PASS; decisión INCONCLUSO (diferencia <20 pp)
# recibos/control_i_gbp_v1.json/.txt
```

## 9. C con OHLC de vela (22 dic. 2026)

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# Censo C con OHLC de vela: 512 ventanas, niveles congelados por ventana, empate por vela.
python3 scripts/censo_c_ohlc_v1.py
# salida: recibos/c_v1_resultados.json/.txt/.jsonl y recibos/c_v1_resultados.md

# Verificación independiente de recálculo contra el OHLC y V1 (mode=ro).
python3 scripts/verificar_c_ohlc_v1.py
# esperado: 216429 checks, 0 fails, código 0
```

**Insumo:** `Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` → `CSV/GBPUSD/M15_OHLCV.csv`, misma captura que V1 (`fxc-eaf1ada546c7db20…`), reconciliada 1:1 (0 diferencias de cierre). V1 solo guarda `close`/`momentum` en CANDLE. 2023 y 2026 quedaron fuera por reserva.

**Límites:** censo de visitas, no certificación de autoridad ni de orden intravela; el orden dentro de una vela M15 queda indeterminado (486 empates). No se nombran sesiones y no se certifica H4.
**Límites que deben viajar con el recibo:**
- D-H4 y E1 son controles sobre la proyección V2 (dashboard + delta), no sobre la vista del laboratorio ni sobre un grafo top-level (0/12.448 filas con nodos/enlaces). No cubren M15→H1 ni H1→M15.
- E1 es geometría E1; E2 (primera visita con M15) se ejecutó como piloto con el OHLC M15 y un diseño v3 sellado antes de calcular desenlaces (594 zonas / 547 evaluables / 9 parejas, INCONCLUSA_POR_TAMANO_PILOTO); no es una conclusión histórica y no se sustituye por velas sintéticas.
- H es una revisión focal puntual; no certifica H4 ni acepta V01/V02/V08. No abre barrido masivo ni sustituye un candidato nuevo con procedencia documentada.
- I es un control de datos sobre cierres V1, no OHLC intradía. El criterio 20 pp / 80 % / 5 % bilateral es propuesto, no validado; la réplica 2025 (1.837 parejas) da diff 2,83 pp, IC95 [1,31; 4,35] y McNemar p=0,000333, por lo que la decisión es INCONCLUSO por magnitud, no favorable.
- No se certifica H4, no se aceptan V01/V02/V08 y no se declara resultado histórico para D/E/H/I. La independencia de la verificación sigue PENDIENTE.

## 10. E2 — primera visita de FVG H4 con OHLC M15 (22 dic. 2026, piloto)

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# 1. Sellado del diseno v3 antes de calcular desenlaces.
python3 scripts/control_e2_fvg_v2.py prereg
# esperado: diseno E2-V2-M15-20261222-v3, sha f543dd0a..., coincide True

# 2. Ejecucion: V2 read-only + OHLCV M15, dedup por object_id, E1, primer toce,
# 4 cierres, emparejamiento y McNemar exacto.
python3 scripts/control_e2_fvg_v2.py run
# salida: recibos/e2_resultados.json/.txt, e2_episodios.jsonl, e2_parejas.jsonl

# 3. Verificacion tecnica: seal, V2 2376/594/0, M15 49766/0/109, 594/594
# de recalculo, 9/9 de pares, tabla global 3/2/4, decision.
python3 scripts/verificar_e2_v2.py
# esperado: 25/25 PASS, 0 fallo, codigo 0
```

**Resultado:** 2.376 variantes / 594 zonas únicas; 95 DENTRO / 221 SOLAPADA / 278 FUERA; 594 episodios (408 REACCION, 57 TRAVESIA_INMEDIATA, 42 TRAVESIA, 40 PERMANENCIA, 8 IGUALDAD_BORDE, 27 LADO_INCIERTO, 11 SIN_VISITA_BLOQUE, 1 CENSURADO_HUECO); 547 evaluables / 47 excluidos; 9 parejas; global 3/2/4, +11,11 pp, IC95 −37,59 a 59,81, McNemar p=1,0; INCONCLUSA_POR_TAMANO_PILOTO.

**Hashes:** diseno v3 SHA-256 `f543dd0a…` (17.243 bytes), sello `recibos/e2_diseno_sello_v3.json`; V2 `12ba49b1…`; OHLCV zip `23a7e6cc…`.

**Límites:** piloto; métodos no independientes; SOLAPADA excluida; no certifica H4; no acepta V01/V02/V08; verificación independiente PENDIENTE.

## 11. F v2 — censo M15→H4 con OHLC y fronteras point-in-time (22 dic. 2026, casilla 17)

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# 1. Censo F v2: fronteras H4 SWING point-in-time por available_at, 59.712 cruces
# M15, desenlace en el cierre H4 y recorrido con OHLC M15/H4 del zip.
python3 scripts/censo_f_v2_ohlc.py
# salida: recibos/fronteras_h4_f_v2_seleccion.json (selo antes de desenlaces),
# recibos/censo_f_v2_ohlc.json/.txt y recibos/cruces_f_v2_ohlc.jsonl
```

**Resultado:** 59.712 cruces (37.236 CONFIRMACION, 22.111 REGRESO, 365 IGUALDAD, 0 INDETERMINADO); 23.895 cierres con cruces, 12.785 simultáneos, máximo 75 niveles/vela, 35.817 eventos extra, 29.223 episodios; 25.870 M15 sin cruce y 74 sin frontera. Recorrido OHLC: BARRIDO_INTERMEDIO 56.984, CRUCE_CON_TOCADO 1.898, SALTOS_POSIBLE 830. 32/32 PASS y 0 fallo; selo de selección `ccf007a88c9594c601e88a1547139ab24b3524babea163f715799ca49c399f6d`; fronteras 750 eventos / 727 niveles, selo de fronteras `b5f7676e3001fb9003cb8a5579d7c102a73e5c88fd99c47cde2fe24e37d435b8`.

**Hashes:** V1 `00493f40…`; zip `23a7e6cc…`; selo de selección `ccf007a8…`; selo de fronteras `b5f7676e…`.

**Límites:** censo operativo, no certificación H4; OHLC del zip, sin tick ni foto; SWING H4 no es la terna del plan; no se excluyen fronteras ya consumidas; verificación independiente PENDIENTE.

## 12. I2 — utilidad del contexto con OHLC M15 y pares congelados (22 dic. 2026, casilla 24)

```bash
cd "C:/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"

# 1. I2: 59.712 cruces F1 + recorrido F2, desenlace al cuarto cierre y
# selo de pares antes del recálculo.
python3 scripts/control_i_gbp_i2_ohlc.py
# salida: recibos/control_i_gbp_i2_ohlc.json/.txt y recibos/pares_i2_frozen.json
```

**Resultado:** 59.712 cruces, 3.082 pares (1.245 en 2024 / 1.837 en 2025), 52.497 sin pareja; desenlaces I1 203/4.492/387/34.367/20.263; réplica 2025 diff 2,8307 pp, IC95 [1,3068; 4,3546], 204 discordantes (128/76), McNemar p=0,000333; recorrido F2 56.984/1.898/830 (59.712/59.712). 6/6 PASS y 0 fallo; selo de pares `55c88c23a42cb33982e1f9152e089fd52261f52ddcb9236309a5b4c0793dbd4e`; decisión INCONCLUSO (<20 pp).

**Hashes:** V1 `00493f40…`; F1 `22dd8e81…`; F2 `6d350a93…`; selo de pares `55c88c23…`.

**Límites:** mismo diseño de I1, no una réplica nueva sin tocar; OHLC no tick; par congelado no explica el desenlace; 2024/2025; no certifica H4; verificación independiente PENDIENTE.
