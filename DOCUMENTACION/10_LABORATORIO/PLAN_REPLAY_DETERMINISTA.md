# Plan de trabajo · ICT 4.0 · Replay determinista + SIN_EVIDENCIA

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.
**Para ejecutar en laboratorio (motor nube / rama de auditoría).**
**Fuera de alcance:** órdenes, PnL, setup de entrada, optimización, producción, OOS de estrategia.

---

## Contexto obligatorio (no saltar)

- Ya existen capturas ForexClub selladas (EURUSD, GBPUSD, USDJPY) y un motor de laboratorio con:
  - carga de datos
  - BOS/CHoCH causal
  - FVG
  - panorama D1→H4→M15 en lote
- **Objetivo de este plan:** que el panorama se actualice **vela a vela**, se pueda pausar/reanudar/retroceder y reproduzca **el mismo estado** en el mismo punto. Los huecos no se inventan: van a `SIN_EVIDENCIA`.
- **Criterio de cierre:** replay determinista en EURUSD (mínimo) con pruebas de prefijo y hueco; luego repetir en GBPUSD y USDJPY.

---

## Checklist maestro

### 0. Preparación
- [x] Confirmar que se trabaja solo en laboratorio (sin tocar motor de producción).
- [x] Usar las capturas selladas existentes (CSV o `velas.json`); no mezclar otra fuente sin etiquetarla.
- [x] Fijar marcos: D1, H4, H1, M15.
- [x] Fijar reloj: `open_broker_epoch` / `closed_by_broker_epoch` del bróker (no reescribir a UTC histórico inventado).
- [x] Documentar en 5 líneas el alcance: *observación continua, no estrategia*.

### 1. Modelo de estado (congelar antes de codificar)
- [x] Definir estructura de **Zone** (id, frame, direction, top, bottom, origin_epoch, active).
- [x] Definir estructura de **Scenario** (id, zone_id, state, bias_d1, expectancy_h4, last_change_epoch, evidence_epoch, note).
- [x] Estados permitidos: `EN_ESPERA` | `CONFIRMADO` | `INVALIDADO` | `SIN_EVIDENCIA` | `SIN_CONTEXTO`.
- [x] Definir **ChangeEvent** (epoch, frame, what, scenario_id, detail).
- [x] Regla: el estado solo cambia en **cierres** de vela, nunca intradía.
- [x] Regla: zona/escenario conservan el mismo ID mientras sigan vigentes.
- [x] Regla: zonas competidoras = escenarios separados; no pisar el original.

### 2. Motor de avance vela a vela
- [x] Crear cursor de tiempo basado en cierres M15 ordenados.
- [x] En cada cierre M15:
  - [x] Aplicar primero cierres de marcos superiores que coincidan en el tiempo (D1→H4→H1→M15).
  - [x] Actualizar estructura solo con barras ya cerradas.
  - [x] Actualizar escenarios existentes (no recalcular el pasado).
- [x] Si no hay cambio: registrar `SIN_CAMBIO` (o no emitir evento; ser consistente).
- [x] Si hay cambio: emitir `ChangeEvent` con evidencia (epoch + motivo).
- [x] Al iniciar día / reiniciar proceso: **cargar zonas vigentes**, no empezar de cero.

### 3. Huecos → SIN_EVIDENCIA
- [x] Detectar hueco cuando el salto entre cierres M15 > 1 paso de marco (además de fines de semana normales si se parametriza).
- [x] Si un escenario estaba `EN_ESPERA` y el hueco impide saber toque/resolución en orden:
  - [x] pasar a `SIN_EVIDENCIA`
  - [x] no marcar CONFIRMADO ni INVALIDADO por intuición
- [x] El resto de escenarios no afectados siguen.
- [x] Documentar la regla de hueco en una frase copiable.

### 4. Snapshots y determinismo
- [x] Poder serializar el estado completo en cualquier índice/epoch (JSON estable).
- [x] Hash del estado (`state_sha256`) tras cada N pasos o en puntos de control.
- [x] Prueba A — **prefijos:** cortar en t₁ < t₂; el estado en t₁ al procesar solo hasta t₁ debe coincidir con el estado en t₁ al procesar hasta t₂.
- [x] Prueba B — **reanudación:** pausar en t, guardar snapshot, reanudar → mismo estado y mismos eventos siguientes.
- [x] Prueba C — **retroceso:** volver a un snapshot anterior y rehacer → mismos hashes.
- [x] Prueba D — **sin look-ahead:** con/sin velas posteriores al corte, la historia previa no cambia.

### 5. Separar seguimiento vs ficha corta
- [x] Estado completo: zonas, escenarios, historial de cambios (para replay).
- [x] Ficha corta para IA / usuario, solo:
  - qué cambió
  - zona y niveles
  - qué se espera
  - qué invalida
  - vela/epoch de evidencia
- [x] Comparar tamaño: ficha corta ≪ informe completo.
- [x] La ficha corta no obliga a releer OHLC.

### 6. Pruebas por par (orden fijo)
**EURUSD primero**
- [x] Replay completo M15 con snapshots.
- [x] Al menos 1 escenario `CONFIRMADO`.
- [x] Al menos 1 escenario `INVALIDADO`.
- [x] Al menos 1 escenario `SIN_EVIDENCIA` (real o inyectado por corte/hueco de prueba).
- [x] Prefijos + reanudación en verde.

**Luego**
- [x] Repetir en GBPUSD con las mismas reglas (sin retocar lógica “a ojo”).
- [x] Repetir en USDJPY.
- [x] Registrar discrepancias; no parchear por par salvo bug causal demostrado.

### 7. Entregables
- [x] Script/módulo: `replay.py` (avance, pausa, cargar snapshot).
- [x] Script: `auditar_replay.py` (prefijos, hashes, conteo de estados).
- [x] Informe JSON por par: barras procesadas, outcomes, `state_sha256` de control, fallos de causalidad.
- [x] Nota corta (≤20 líneas): reglas de estado + regla de hueco + cómo reproducir.
- [x] Lista explícita de lo **no** hecho (entrada, stop, PnL, OOS estrategia).

### 8. Criterio de “hecho”
- [x] Mismo input → mismo estado en el mismo epoch.
- [x] Pruebas A–D en verde para EURUSD.
- [x] GBPUSD y USDJPY reproducen estados con las mismas reglas.
- [x] Existe al menos un caso documentado de `SIN_EVIDENCIA` por hueco.
- [x] Ficha corta usable sin leer velas.
- [x] Cero referencias a rentabilidad o autorización de entrada.

---

## Orden de ejecución recomendado (para GPT)

1. Congelar modelo de estado (sección 1).
2. Implementar cursor M15 + aplicación de marcos superiores (sección 2).
3. Meter regla de hueco (sección 3).
4. Snapshots + pruebas A–D solo EURUSD (sección 4).
5. Ficha corta (sección 5).
6. Cerrar EURUSD → clonar prueba a GBPUSD y USDJPY (sección 6).
7. Empaquetar entregables (sección 7) y marcar criterio de hecho (sección 8).

---

## Restricciones que GPT no debe violar

1. No definir entrada, stop ni take profit.
2. No calcular PnL, expectancy monetaria ni “edge”.
3. No llamar a esto prueba OOS de estrategia.
4. No rellenar huecos con velas sintéticas presentadas como reales.
5. No cambiar reglas entre pares para “que salga bonito”.
6. No tocar producción ni habilitar órdenes.

---

## Definición de éxito (una frase)

**Podemos avanzar, pausar y reanudar el panorama de cada par vela a vela y recuperar exactamente el mismo estado; si falta evidencia por hueco, el sistema lo dice y no inventa el desenlace.**


## Contrato congelado del cursor

- Cada paso visible es el cierre de una M15 real. Aplica también cierres superiores pendientes hasta ese instante; en coincidencia D1 → H4 → H1 → M15. No muestra cierres posteriores a la última M15.
- Reutiliza las zonas y escenarios de fase 8: el toque H1 es evidencia dentro de EN_ESPERA; SIN_CONTEXTO es la lectura D1 cuando no alcanza evidencia, no un desenlace de la zona.
- El estado completo guarda el motor, el orden de casos activos y el historial hasta el corte. El hash usa JSON canónico; la restauración verifica pareja, captura sellada, reloj, posición e integridad.
- Un salto M15 superior a 900 segundos que interrumpe un caso abierto se marca SIN_EVIDENCIA al primer cierre posterior conocido, sin presumir un calendario; las nuevas zonas y otros pares siguen.
- Alcance: observación continua de laboratorio, sin producción, órdenes, PnL, entradas, stops, OOS ni optimización.


## Reproducir en Eva

Desde la raíz del proyecto, con Python de la carpeta .venv. Usa los almacenes sellados del laboratorio, no nuevas cotizaciones.

```powershell
$base = '10_LABORATORIO/Backtesting/Local/Memoria'
$lab = '10_LABORATORIO/Experimentos/Fase8'
$py = '.\.venv\Scripts\python.exe'
& $py -X utf8 -B "$lab/auditar_replay.py" "$base/EURUSD-d445bf975bbf.sqlite3" "$base/GBPUSD-a201dd998537.sqlite3" "$base/USDJPY-c775da80efe6.sqlite3"
& $py -X utf8 -B "$lab/replay.py" "$base/EURUSD-d445bf975bbf.sqlite3" --index 1234
# Copiar el checkpoint impreso y avanzar una sola vela:
& $py -X utf8 -B "$lab/replay.py" "$base/EURUSD-d445bf975bbf.sqlite3" --resume "$base/Replay_Determinista/<checkpoint>.json" --step
```

`--epoch` selecciona un cierre exacto que exista. `--index` permite retroceder aun al restaurar una posición posterior. El índice empieza en 0. Las fichas, informes y checkpoints quedan en `10_LABORATORIO/Backtesting/Local/Memoria/Replay_Determinista`, excluidos de Git. Los resultados conservan la hora del bróker; no certifican un calendario histórico.

### Reglas en corto
1. La vela visible es M15 cerrada; nunca se adelantará el diario, H4 o H1.
2. Una zona H4 conserva su identidad, límites y origen; las zonas competidoras no se sustituyen.
3. Un toque observado por el rango de una vela H1 cerrada se guarda dentro de la espera; una M15 posterior puede resolver el caso.
4. Un hueco solapado deja el caso en **SIN_EVIDENCIA** en el primer cierre observable, no como confirmado ni invalidado.
5. Cada checkpoint conserva las zonas, los casos abiertos y los cambios previos. La ficha resume la última novedad sin abrir el OHLC.
6. No se implementan entradas, stops, PnL, OOS ni producción. El visor de laboratorio consume el cursor sin cambiar estas reglas.

## Evidencia de aceptación

La comprobación compara un historial completo con recortes reconstruidos desde sus propias velas, y dos reanudaciones y dos retrocesos recomputados por par. También coteja el siguiente paso después de abrir en otro proceso un checkpoint guardado. Los huecos se registran como saltos observados en el reloj del bróker, sin atribuir su causa; una vela que el archivo libera con retraso no puede por sí sola resolver el caso durante ese tramo.

**Estado: 100% del alcance de laboratorio.** 88 pruebas del proyecto en verde.

| Par | M15 cerradas | Confirmado | Invalidado | Sin evidencia | Hash final (inicio) |
|---|---:|---:|---:|---:|---|
| EURUSD | 74,593 | 26 | 40 | 33 | `0c6c9f962d02` |
| GBPUSD | 74,593 | 24 | 41 | 40 | `4f3512e65908` |
| USDJPY | 74,578 | 30 | 40 | 35 | `154702d0cbad` |

Se reconstruyeron nueve prefijos con velas recortadas. Se compararon seis reanudaciones completas y seis retrocesos recomputados.
Prueba de CLI con procesos separados: pausa EURUSD en 10000, avance a 10001 y retroceso a 10000; ambos puntos recuperaron el mismo hash.
Los tres informes y la comprobación de reanudaciones quedan en la carpeta privada indicada arriba. No se publicaron datos.

El visor consume este cursor. Para abrir casos auditados y compartir resultados sin distribuir las velas, ver la [guía pública del replay](REPRODUCIR_BACKTEST_PUBLICO.md).

## Proyección visual del cursor · módulos L1–L6

El visor local recibe `ict4.cursor_visual/1`: captura, huellas, corte, contextos D1/H4/H1/M15, objetos y razones observadas. Los objetos proceden de lotes ya aceptados por el motor y pasan por el reductor de memoria existente. La página limita el número de velas **que dibuja**, no la historia que usa el cursor. Los cortes se expresan en la hora original del bróker; los huecos de causa no acreditada no se rellenan ni certifican.

En PowerShell, desde la raíz del proyecto, sobre el intervalo de desarrollo ya conocido:

```powershell
$lab = '10_LABORATORIO/Backtesting/Local/Memoria'
.\.venv\Scripts\python.exe -B -X utf8 10_LABORATORIO/Experimentos/Fase8/visor.py `
  "$lab/Fase8/EURUSD-43cab5677e950026-informe-visor-determinista.json" `
  --cursor-store "$lab/EURUSD-d445bf975bbf.sqlite3" --desde-indice 21000 --cierres 96
```

Sin `--desde-indice` se muestran los tres casos auditados. El HTML se crea en la carpeta privada `Memoria/Fase8`; incluye datos del tramo, por lo que no se publica. La película hospedada no se cambia con ese comando.

- **L1/L4:** hash del cursor, corte común y cuatro marcos; prefijo idéntico al abrir una ventana aislada, hueco y retroceso probados.
- **L2:** rótulo de reloj original y clasificación de hueco en el visor; UTC y calendario histórico siguen sin acreditar.
- **L3–L6:** geometría y narrativa del corte conectadas; comprobaron Chromium en EUR/USD, GBP/USD y USD/JPY con confirmado, invalidado y sin evidencia, y ventana por índice en EUR/USD. Las comprobaciones visuales son de laboratorio, no certificación del Site.
- **L7–L9:** se reprodujeron los recibos de ejecución exploratoria y métricas sintéticas. No se autorizan operaciones ni se abre OOS; la evidencia económica real y la revisión independiente final siguen pendientes.
