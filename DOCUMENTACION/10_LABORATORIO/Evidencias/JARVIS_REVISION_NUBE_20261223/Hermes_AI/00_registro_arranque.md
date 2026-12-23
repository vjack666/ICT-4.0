# Registro de arranque — ICT 4.0 · Objetivo integral del crudo (A–I)

**Misión:** t_653e398d · **Perfil:** jarvis · **Espacio:** Eva (local) · **Entrega:** `10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI`
**Fecha/hora de arranque:** 2026-12-22 (hora del host) · **Modo:** ejecución autorizada A–I, sin aprobaciones intermedias.

## 1. Revisión y congelamiento

| Elemento | Valor |
|---|---|
| Revisión base documental | `2ad1af2942831d12929157c3c65d4c511c3e26be` (vjack666/ICT-4.0, "Documenta Auditoria A y contrato de orquestacion del crudo H4", 2026-12-22T14:34:29Z) |
| Padre de esa revisión | `c8280fe1d573469262c74233cb6964fa96ddeb8c` ("Documenta checklist de medicion del crudo ICT4") |
| Revisión citada por la Auditoría A | `855263fdf3825658bff69037cc016b5337dedebb` (main verificada) |
| Dif padre→base | Solo documental: `ICT4_H4_Auditoria_A.md`, `ICT4_H4_Plan_del_crudo.md`, `ICT4_H4_Orquestador_Dot.md` (+8 líneas en `BITACORA_LABORATORIO_ICT4.md`). **Cero cambios en `.py`, `.sql`, `.html` o datos.** |
| Consecuencia | Los controles técnicos cerrados de la Auditoría A son compatibles con la revisión efectiva y se reutilizan sin repetirse. |
| Huella de la entrega | Ver `recibos/hashes_arranque.json` (SHA-256 de los almacenes leidos y de los entregables). |

Comprobación de la revisión: `git fetch origin 2ad1af2…` en clon aislado `$HOME/ict4_base2/ict4b`; `git cat-file -t` devuelve `commit`; `git diff --stat 855263f 2ad1af2 -- '*.py' '*.sql' '*.html'` vacío.

## 2. Organización y escritores

| Función | Responsable | Escritor del componente |
|---|---|---|
| Memoria y linaje (MSG V1/V2, SQLite, identidades, composición, genealogía) | Jarvis (orquestación) + revisión de la Auditoría A | Jarvis, sobre la copia aislada de lectura |
| Replay y medición (primeras visitas, ablaciones, FVG, Fibonacci, M15, contexto) | No asignado a un especialista persistente en esta sesión | — |
| Validación causal (futuros, ambigüedad, denominadores, espejos, réplicas, autoridad) | No asignado a un especialista persistente en esta sesión | — |

El sistema no permitió crear un especialista persistente «ICT4 · Orquestador del crudo» sin alterar perfiles o permisos existentes. Por eso se usan **delegaciones documentadas en el propio registro**, no nuevas automatizaciones ni conectores. La separación custodio de claves / ejecutor ciego del Experimento G **no existe** en esta sesión: no hay custodio con clave independiente. Por tanto el ciego queda **pendiente**, no ejecutado.

**Un solo integrador del checklist:** Jarvis. Nada se escribe en el checkout activo ni en raíces activas; los únicos destinos de escritura son este directorio de entrega y su subdirectorio `scripts/`/`recibos/`.

## 3. Preparación (antes de interpretar precios)

- **Histórico autorizado:** GBPUSD MetaTrader5, `OBSERVE_ONLY_NO_ORDER`, captura `fxc-eaf1ada546c7db2051d54950429232caa40a452092c65aac7d83524fa2814619`, desde 2024-01-16T00:00Z hasta el cierre 2026-12-17 (M15 74.593 barras; H1 18.650; H4 4.665; D1 777). Uso: auditoría de memoria e identidad de niveles, lectura.
- **Reloj:** `historical_utc_conversion = NOT_CERTIFIED`, offset observado 7.200 s. **No se denominan Londres ni Nueva York** a ninguna ventana. Las horas se expresan en hora del broker y, cuando aplica, en UTC derivado del broker.
- **Reservas cerradas:** 2019–2023 y 2026, y cualquier conjunto reservado del protocolo. No se abrió ninguna. El snapshot `ForexClub_5Pares_PreReserva_20261218` no se usó para mediciones.
- **Réplica independiente:** no se usó ningún período ya empleado para diseñar un contraste.
- **Almacenes inventariados en lectura** (mode=ro, sin modificar): `Memoria/GBPUSD-a201dd998537.sqlite3` (V1, 296.315 eventos), `Piloto_EURUSD/Bias_D1/Autoridad_H4_Cinco_Pares_20261219/GBPUSD/MSG_V2_AUTORIDAD_H4.sqlite3` (V2, 12.448 proyecciones) y `entradas_aprobadas/MSG_V2_H4.sqlite3` (paquete EUR/USD, 234 cortes, recuperado por Dot). El grafo con nodos/enlaces del informe A es el paquete 234: se verificó con 57/57 PASS y un control de replay PASS; no sustituye el grafo GBP/USD.
- **Copia aislada:** el checkout activo no se editó. La revisión se materializó en clon aislado para inspección; los scripts de medición viven en `Hermes_AI/scripts/`.
- **Límites de recursos:** sin conector de bróker, sin órdenes, sin producción, sin credenciales nuevas, sin modelo de pago. Coste de cómputo: lectura de tres SQLite y recuentos; sin barridos masivos.
- **Huellas antes/después:** los tres SQLite se abrieron en modo lectura; sus SHA-256 se registraron antes y no se escribió en ellos. Ver `recibos/hashes_arranque.json` y `recibos/hashes_entrega.json`.

## 4. Alcance ejecutado y no ejecutado

Ejecutado con resultado: **A** (inventario de linajes en V1 y de proyecciones en V2; integridad del testigo y su cobertura), **B** (prueba técnica de identidad: múltiples orígenes a un mismo precio, sustitución y retención de historial), el **censo operativo F** (59.712 cruces, 24/24 PASS, sin certificación H4) y el **censo de primeras visitas C** (23.895 visitas, 13/13 PASS, sin foto ni orden intradía).

No ejecutado como experimento histórico, con dependencia, prohibición o abstención documentada por casilla: **C (primeras visitas), D, E, G, H, I** (y la reserva 21, fuera de alcance por instrucción). El F quedó ejecutado como censo de datos, no como experimento histórico. Cada una lleva su motivo concreto en la matriz; ninguna se declara cumplida por terminar los bloques anteriores.

## 4b. Reanudación 22 dic. 2026 — ejecución adicional

Dot desbloqueó el objetivo y dejó en `entradas_aprobadas/` el SQLite de los 234 cortes H4 de EUR/USD. Sin repetir el inventario ni la prueba de identidad, se ejecutó:

- **A (acotado):** `scripts/verificar_almacen_234.py` contra el recibo de la Auditoría A → **57/57 PASS**. SHA `fc9406ab49071be3…`; 234 filas, 807 nodos, 1.630 enlaces H4→H4, 11 unknown, 0 unresolved, 0 extremos faltantes, 0 causal errors, 0 GBPUSD y 0 ocurrencias del testigo. Esto acredita el paquete EUR/USD auditado, no la cadena GBP/USD ni la interacción del testigo.
- **C (control):** `scripts/verificar_replay_234.py` → **PASS**. 234 frames/velas, 8 huecos de fin de semana, 0 OHLC inconsistentes, máximo 2,8 pips en 4h y 12,1 pips en hueco, 16 saltos >1 pip. Es continuidad de replay del paquete EUR/USD, no primeras visitas ni GBP/USD.
- **B3–B5 (controles de datos):** `scripts/controles_b_datos.py` → 47.819 creaciones con 0 sin retraso; 107.985 estados en 47.675 objetos con 0 huérfanos y 20.172 multi-estado; 18.619 objetos con empates de disponibilidad y 37.499 filas no estrictamente crecientes. `verificar_cierre.py` ampliado → **39/39 PASS**. No se ejecutó la inversión del motor (prohibido modificar/replicar) ni la matriz de casos por rol/escala.
- **B (censo de datos):** `scripts/censo_b_v1.py` → **27/27 PASS**. 81.193 objetos: 144 solo creación, 0 solo estado, 47.675 ambos, 0 creaciones múltiples; 47.819 creaciones y 107.985 estados; 24.770 con level, 9.605 niveles, 6.199 multi-origen, máximo 15; 60.310 transiciones canónicas. El contacto físico queda **no verificable** porque V1 CANDLE no guarda high/low.
- **F (censo operativo):** `scripts/censo_f_v1.py` → **24/24 PASS**. 750 eventos H4 SWING / 727 niveles; 49.766 velas M15 y 3.113 H4 en 2024-2025; 59.712 cruces M15 (37.236 confirmaciones, 22.111 regresos, 365 igualdades); 23.895 cierres con cruces, 12.785 simultáneos, máximo 75 niveles por vela y 29.223 episodios. Excluye 2023/2026 por reservas; 74 M15 sin frontera y 109 huecos >20 min; 0 indeterminados. Selo SHA `acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516`; sin OHLC, no es certificación H4.
- **C (censo de primeras visitas):** `scripts/censo_c_v1.py` → **13/13 PASS**. 23.895 primeras visitas (15.077 confirmaciones, 8.661 regresos, 157 igualdades; 12.015 UP / 11.880 DOWN; 14.641 episodios; 0 empates), leyendo los 59.712 cruces de F. Sin OHLC, no certificación H4 ni orden intradía.
- **G (preparación):** el paquete neutral de 10 casos (4 base + 6 espejos) pasó el pre-vuelo; no alcanza las 18 base del plan. La ejecución ciega queda pendiente por falta de custodio con independencia efectiva; no se abrió clave ni se ejecutó brazo asistido.

La matriz `02_matriz_26_casillas.md` se actualizó: 1 y 19 parcial con la comprobación acotada y el «sin verificar» en V2; 3, 4 y 5 parcial/no ejecutado con los controles de datos y el censo B (27/27), con contacto físico no verificable por falta de OHLC; F ejecutado como censo operativo 24/24 (no certificación) con selo de fronteras; C ejecutado como censo de primeras visitas 13/13 (23.895 visitas, 14.641 episodios, 0 empates), sin foto ni orden real; D–I sin ejecución acreditada, con un control de replay PASS del paquete 234 para C. No se declaró H4 certificado ni V01/V02/V08 aceptadas.

## 4c. Segunda reanudación — controles ejecutables D/E/H/I (22 dic. 2026)

Tras la reanudación anterior y la nota de Dot, se ejecutaron los controles técnicos/procedimiento que sí eran ejecutables sin permisos adicionales, sin tocar motor, producción, reservas ni gasto. No se repitieron inventarios ni pruebas cerradas. La suite previa se reejecutó para confirmar reproducibilidad: `verificar_cierre.py` 39/39, `verificar_almacen_234.py` 57/57, `verificar_replay_234.py` PASS, `censo_b_v1.py` 27/27, `censo_f_v1.py` 24/24, `censo_c_v1.py` 13/13; salidas en `recibos/reanudacion_20261222/`.

| Control | Script | Resultado | Alcance y límite |
|---|---|---|---|
| D — cobertura/ablación | `scripts/control_d_vinculos.py` | 30/30 PASS | 234 cortes, 807 nodos, 1.630 enlaces; BOS/CHoCH 11/11 con referencia y 0/11 con estado previo; 96 protecciones resueltas y temporales; FVG 0/0; ablación 11/11 BOS/CHoCH por resto del grafo, 21/96 protecciones en lectura + 75/96 por grafo. Acredita ausencia de FVG en EUR/USD H4, no prueba de FVG ni GBP/USD |
| E — FVG/Fibonacci | `scripts/control_e_fvg_v1.py` | 16/16 PASS | serie 234 velas (225×4 h + 8×52 h, 0 OHLC inválidos), 47 FVG (22 UP/25 DOWN), E1 9 dentro/16 solapada/22 fuera, 44 con competidoras, 40 ambiguas, 47 con contacto previo; fixtures E1/E2 OK; McNemar E13 máx. 385 pares por sentido/período. Control técnico EUR/USD H4; E2 histórico M15 no ejecutado; recorrido histórico indeterminado |
| H — autoridad H4 | `scripts/control_h_autoridad.py` | 17/17 PASS | 11 autoridades, 5 episodios, 7 ACTIVE/4 INVALIDATED, 4→4 y 2 extensiones, 93 aristas resueltas sin colgantes ni `known_at` tardío, 0 V08 opuesto, 5 nacimientos sin activa previa, 0 revisiones focales. No acepta V01/V02/V08; GBP/USD no adjudicado |
| I — contexto | `scripts/control_i_contexto.py` | 5/5 PASS | algoritmo/orden de emparejamiento fijados; fixtures 3×3, 2×1, empate de distancia y tolerancia 1 pip; desenlace al 4.º cierre con categorías, igualdad separada, recobro y censura. Histórico no ejecutado (sin OHLC M15 ni pares congelados) |

**Huellas de esta pasada:** los tres almacenes se releyeron en `mode=ro` y conservan sus SHA (V1 `00493f40…`, 234 `fc9406ab…`, V2 `12ba49b1…`). Los recibos nuevos son `recibos/control_d_vinculos.{json,txt}`, `control_e_fvg_v1.{json,txt}`, `control_h_autoridad.{json,txt}` y `control_i_contexto.{json,txt}`, más `recibos/hashes_reanudacion_20261222.json`. No se abrió la clave de G, no se cambió ningún permiso, no se reinició tarea y no se publicó dato.

**Estado:** D/E/H/I tienen control técnico o de procedimiento ejecutado; su experimento histórico sigue no ejecutado por dependencia (proyección con enlaces, OHLC M15, candidato nuevo con procedencia, pares congelados) o por indeterminación de instrumento/reloj/fuente/cobertura. No se declara H4 certificado ni V01/V02/V08 aceptadas.

## 4d. Tercera reanudación — C con OHLC de vela y hallazgo de insumo (22 dic. 2026)

Se encontró que el OHLC intradía **existía**: `Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` es la misma captura que V1 (`fxc-eaf1ada546c7db20…`, `OBSERVE_ONLY_NO_ORDER`). Reconciliación: 74.593 M15, 18.650 H1, 4.665 H4 y 777 D1 con cierres idénticos a los `CANDLE` de V1 por `open_broker_epoch` y **0 diferencias**. V1 solo guarda `close`/`momentum` en CANDLE; el OHLC está en la exportación de la misma captura. 2023 y 2026 están en el paquete y quedaron cerrados por reserva.

Con ese insumo se ejecutó el diseño preregistrado `C-OHLC-20261222-v1` (`recibos/c_v1_diseno_preregistrado.json`, escrito antes de calcular desenlaces): 512 ventanas laborables de 08:00–12:00 con 16 velas M15, niveles SWING+LIQUIDEZ congelados por ventana (estado distinto de SUSTITUIDA), contacto `OHLC_VELA`, primera visita con empate por vela, salto en apertura separado, columna propia de zonas FVG y censura por cobertura.

- **Resultado:** 512 ventanas; 508 con 16 velas (507 con primera visita de nivel + 1 sin contacto de nivel); 4 con cobertura insuficiente; 486 empates; 11.226 entradas de primera visita (M15 8.318, H1 2.249, H4 631, D1 28); 386 con salto en apertura; 505 con visita previa; 508 con contacto FVG y 21.016 registros de zona; 77.784 asignaciones de nivel congelado; 2.163 niveles dinámicos.
- **Verificación:** `scripts/verificar_c_ohlc_v1.py` → **216.429 comprobaciones, 0 fallos** (11.226 niveles y 21.016 zonas re-verificados contra V1 y el OHLC).
- **Límites:** censo de visitas, no certificación de autoridad ni de orden intravela; el orden dentro de una vela M15 queda indeterminado (486 empates). No se nombran sesiones, no se certifica H4 y la verificación no es independiente de construcción (§Cierre).
- **Documentación:** `02_matriz_26_casillas.md` §3d y §0; recibo `recibos/c_v1_resultados.md`.

## 5. Regla de cierre

No se declara H4 certificado ni V01/V02/V08 aceptadas. Se entrega un crudo reproducible con capacidades y limitaciones reales.