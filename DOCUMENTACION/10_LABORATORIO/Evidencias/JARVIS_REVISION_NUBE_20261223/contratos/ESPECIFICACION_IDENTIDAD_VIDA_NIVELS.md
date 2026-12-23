# Especificación de identidad, roles y ciclo de vida de niveles — ICT 4.0

- **Área / responsable:** Laboratorio ICT 4.0 · entrega de Jarvis (orquestación) · revisión pendiente del área que mantiene el modelo de memoria.
- **Estado:** Vigente como contrato de laboratorio y para replay; no modifica el motor, no habilita producción ni órdenes.
- **Actualizado:** 2026-12-22
- **Reemplaza:** no aplica (especificación nueva para la casilla 2–5).
- **Revisión base documental:** `2ad1af2942831d12929157c3c65d4c511c3e26be` · **Almacén V1:** `Memoria/GBPUSD-a201dd998537.sqlite3`, SHA-256 `00493f40973c53150139cb877eac6d0574fec45e223eff324ff0536aa3684681`.
- **Anexos ejecutables:** `10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI/scripts/verificar_especificacion_niveles.py` y `10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI/recibos/verificacion_especificacion_niveles.json`/`.txt` (desde la raíz de ICT 4.0). Este documento es la única copia oficial; el workspace de auditoría conserva un puntero.

## 1. Propósito y alcance

### 1.1 Propósito

Definir cómo se identifica un nivel u POI, cómo se le asignan roles, cómo se representan su disponibilidad y vigencia, cómo se registran los contactos físicos por separado de la sustitución de una referencia y de la pérdida de vigencia, y cómo un replay downstream debe procesarlo de forma determinista y atómica. La especificación es normativa para los consumidores de replay y para las validaciones de las casillas 2–5: un implementador que la siga debe obtener los mismos identificadores, estados y clases de contacto a partir de la misma entrada sellada.

### 1.2 Alcance incluido

- Identidad de objeto, rol, línea y contacto; claves originales y derivadas.
- Disponibilidad (`available_at`, `origin_time`, `source_open`), retraso de publicación, vigencia del rol y ventana de validez.
- Estados, transiciones, terminales, retención y separación entre sustitución, pérdida de vigencia y contacto posterior.
- Taxonomía de contacto (sin contacto, toque, salto, barrido con regreso, ruptura por cierre, igualdad, recobro, orden indeterminado, dato indeterminado) y su procedimiento de decisión.
- Direcciones (UP/DOWN), escalas aplicables, límites, huecos y procesamiento atómico.
- Suite de validación: invariantes sobre V1 y pruebas con fixtures sintéticos, incluidos casos negativos.

### 1.3 Alcance excluido

- Estrategias, señales de entrada, stops, gestión de riesgo, rentabilidad u operaciones.
- Modificar el motor, sus decisiones estructurales D1/H4/H1/M15, la producción o las reservas 2019–2023 y 2026.
- Certificar H4 ni aprobar V01/V02/V08; la especificación no convierte una casilla en aprobada por existir.
- Los experimentos históricos de primeras visitas (C), aporte de herramientas (D), FVG/Fibonacci (E), censo M15→H4 (F) y utilidad de contexto (I): siguen dependiendo de OHLC intradía, fronteras H4 congeladas del plan y demás entradas de su propia casilla. Esta especificación es su contrato de datos, no su resultado.
- El grafo histórico ligero de la casilla 21: fuera de alcance por instrucción; no se crea plan, mapa ni grafo paralelo.

### 1.4 Fuentes y referencias reutilizadas

| Fuente | Uso en esta especificación |
|---|---|
| V1 `GBPUSD-a201dd998537.sqlite3` (296.315 eventos; schema `ict4.memoria/1`; motor `ICT4_MEMORY_V1_LAB_D`; `mode=OBSERVE_ONLY_NO_ORDER`; `entry_authorized=false`; revisión `db0fff9ff2…`) | Evidencia de identidad, roles, estados, disponibilidad y orden |
| `04_MOTOR_TECNICO/Memoria/estado_mercado.py` | Semántica de estados: FVG tocado/mitad/llenado/invalidado; liquidez tomada/barrida/sustituida/sin evidencia; OB invalidado por cierre |
| `10_LABORATORIO/Experimentos/estructura_mitigacion.py` (`RangeTouches`) | Primitiva existente: primer rango OHLC posterior que contiene un nivel; no cuenta un salto como toque |
| `04_MOTOR_TECNICO/FVG/lectura_fvg.py` | Regla de invalidación por cierre del extremo lejano y de no interpretar un hueco como FVG intradía |
| `10_LABORATORIO/Backtesting/exportar_pelicula.py` | Ciclo de vida FVG y separación entre historia y ventana visible |
| `scripts/censo_b_v1.py`, `scripts/controles_b_datos.py`, `recibos/censo_b_v1.*`, `recibos/controles_b_datos.*` | Recuentos y controles de datos ya ejecutados (27/27 y controles B3–B5) |
| `entradas_aprobadas/MSG_V2_H4.sqlite3` (paquete EUR/USD, 234 cortes) | Control de continuidad de replay, no identidad GBP/USD ni testigo H1 |

No se abre ninguna clave ni se modifican los almacenes: todos los accesos son `mode=ro`. No se leen reservas antes de filtrarlas por fecha.

## 2. Principios normativos

| # | Principio | Consecuencia |
|---|---|---|
| P1 | La identidad no es el precio. | El precio es un atributo con tolerancia; nunca es la clave de fusión ni de unicidad. |
| P2 | La procedencia es obligatoria. | Todo identificador, rol y contacto arrastra `source_key`, `object_id` original y, si aplica, `parent_id`. |
| P3 | No hay adelanto de información ni retrodating. | Un evento se aplica en `available_at` (primer cierre observable); nunca en `origin_time` ni antes. |
| P4 | Retención y append-only. | Los estados terminales quedan en el registro; la vista de estado actual los excluye, pero no borra la historia. |
| P5 | Congelar y procesar de forma atómica. | Los niveles se congelan antes de cada ventana; el lote se aplica completo o no se aplica. |
| P6 | Determinismo e indeterminidad explícita. | Mismo input → misma salida; cuando el orden no es probável, se registra indeterminado, no se elige en silencio. |
| P7 | Separar sustitución, pérdida de vigencia y contacto. | Tres fenómenos distintos con evidencias y efectos propios; ninguno se deduce de otro. |
| P8 | Respetar el límite de observación. | Sin OHLC completa, no se afirma «sin contacto» ni «toque»; se usa dato indeterminado. |
| P9 | Reutilizar objetos, consultas y proyecciones existentes. | No se crea un plan, laboratorio, checklist, mapa ni grafo paralelo; se extiende el contrato sobre los almacenes leídos. |
| P10 | No cambiar el motor para esta especificación. | La especificación define consumo y validación; cualquier cambio de motor es una decisión separada y prohibida en esta tarea. |

## 3. Identidad

### 3.1 Claves, campos y reglas

| Campo | Definición | Regla |
|---|---|---|
| `source_key` | Clave inmutable de la fuente: proveedor, `capture_id`/revisión, símbolo, marco, SHA-256 del conjunto de datos, modo y `order_causal`. | Parte de toda identidad. Dos fuentes distintas nunca se fusionan por precio. |
| `object_id` | Identificador original del motor (32 hex en V1). | Inmutable, único por `source_key`, nunca reutilizado ni renumerado. Es la única clave del ciclo de vida. |
| `parent_id` | Linaje original (SWING, STRUCTURE, SCENARIO u otro). | Se resuelve dentro de `source_key`; en V1, 36.411 referencias, 0 sin resolver y 0 entre marcos. Es una arista de linaje, no una fusión de identidad. |
| `payload.type` | `LIQUIDEZ`, `FVG` u `OB`. | Define la clase de rol y la máquina de estados aplicable. |
| `payload.geometry` | `LINE` (nivel) o `RECTANGLE` (zona). | Define la geometría y los campos de precio (`level` o `high`/`low`/`poi`). |
| `payload.side` / `direction` | `BSL`/`SSL` y `UP`/`DOWN` donde aplica. | Define el lado y la dirección; la simetría de clasificación es de §6.4. |
| `payload.level` / `high` / `low` / `poi` / `quality` | Precio o rango del nivel/zona y metadatos de origen. | Atributos; no cambian el `object_id`. Cualquier cambio se registra como anomalía, no como nuevo objeto. |
| `role descriptor` | Tupla `(type, geometry, side, direction, poi/quality, frame)`. | Describe el rol semántico de un objeto en su marco. Un objeto tiene un descriptor al nacer; no se reetiqueta silenciosamente. |
| `role binding` | `(source_key, object_id, line_id, role, valid_from, valid_to, available_at, origin_time, publication_delay)`. | Contrato de disponibilidad y vigencia de un rol. Una línea puede tener varios bindings con distintas horas de disponibilidad. |
| `line_id` | Clave de agrupación derivada: hash(`source_key`, marco, instrumento, precio redondeado al tick). | Solo para visualización/agregación. No es identidad. El mismo precio en distintas `source_key` produce distintos `line_id`; dentro de una fuente, varios objetos pueden compartir `line_id` (V1: máximo 15 objetos por nivel). |
| `contact_id` | Clave derivada: hash(`source_key`, `object_id`, seq de observación). | Nueva y aditiva; nunca reemplaza el `object_id` original. |
| `derived_from` | Procedencia de una proyección o agregado. | Obligatoria en cualquier identidad derivada; no se usa para reescribir el original. |

Reglas:

- **R1 — El `object_id` es la clave del ciclo de vida.** Los eventos de estado deben referenciar el mismo `object_id`, marco, tipo y nivel/zona de la creación.
- **R2 — El precio no identifica.** Dos objetos con el mismo precio son distintos si difieren en `object_id` o en `source_key`; la coincidencia de precio es una observación agregable, no una fusión.
- **R3 — La fuente siempre está en la clave.** No se compara ni se fusiona nada entre `source_key` distintas sin una tabla de correspondencia explícita y un identificador derivado con procedencia.
- **R4 — `line_id` agrupa, no fusiona.** Una línea puede representar varios roles y varios objetos con distintas horas de disponibilidad. El consumidor debe poder recorrer los bindings y luego los objetos.
- **R5 — Un binding no es un objeto.** La disponibilidad puede diferir por rol: un mismo objeto puede tener publicaciones distintas en marcos o la misma línea puede adquirir roles en otros momentos.
- **R6 — Conservar lo original.** Las salidas conservan `object_id`, `parent_id`, tipo, geometría y precios originales; los identificadores derivados son aditivos.
- **R7 — No reutilizar ni renumerar.** Un objeto terminal no vuelve a ser activo con el mismo ID; una sustitución crea un nuevo objeto o un nuevo binding con procedencia.

### 3.2 Fusiones permitidas y prohibidas

| Caso | ¿Fusión? | Regla |
|---|---|---|
| Mismo `object_id`, misma `source_key` | No es fusión: es el mismo objeto a lo largo del tiempo | Aplicar el ciclo de vida y conservar todos los eventos. |
| Distinto `object_id`, mismo precio, misma `source_key` | Prohibida como identidad | Objetos distintos. Solo una proyección explícita puede crear un agregado nuevo con `derived_from` y no sobrescribe los originales. |
| Distinto `source_key`, mismo precio | Prohibida | Fuentes distintas. Comparación cruzada solo como análisis aparte con tabla de correspondencia; nunca como una identidad. |
| `parent_id` resuelto | No es fusión | Linaje: el hijo conserva su ID y el padre el suyo; la arista se registra. |
| Proyección derivada | Permitida con nuevo ID | `derived_from`, procedencia y versión; el original sigue vigente para replay. |

### 3.3 Evidencia de identidad en V1

| Medición | Valor | Lectura |
|---|---:|---|
| Objetos creados: LIQUIDEZ / FVG / OB | 24.770 / 20.374 / 2.675 | Tipos y roles por objeto. |
| Creaciones de niveles (LIQUIDEZ/FVG/OB) / objetos con eventos de todos los tipos | 47.819 / 81.193 | Una creación por objeto de nivel; 47.675 niveles con creación y estado, 144 solo con creación y 0 solo con estado; los 33.374 objetos restantes son SWING/STRUCTURE/SCENARIO, no niveles. |
| Creaciones múltiples por objeto | 0 | No hay duplicación de identidad. |
| Estados sin creación | 0 | No hay estados huérfanos. |
| Estados con tipo distinto al de creación | 0 | El tipo no cambia bajo el mismo ID. |
| Estados en marco distinto al de creación | 0 | El marco es parte del objeto, no se reetiqueta. |
| Deriva de `level` en LINE o de extremos/POI en RECTANGLE | 0 | El nivel/zona no cambia bajo el mismo ID. |
| Niveles distintos / niveles con >1 objeto / máximo objetos por nivel | 9.605 / 6.199 / 15 | Coincidencia de precio es normal y no implica fusión. |
| Objetos con más de un evento | 51.385 | Historial retenido; 20.172 multi-estado. |
| Objetos LIQUIDEZ/OB con más de un estado | 0 | Sus estados terminales son únicos; FVG sí es multiestado. |

Lectura: el almacén ya separa identidades y roles; la especificación no debe “limpiar” esa separación. Un consumidor que agrupe por precio destruiría 6.199 niveles multi-origen y el máximo de 15 objetos por nivel.

## 4. Disponibilidad y vigencia

### 4.1 Semántica de tiempos

| Campo | Significado | Regla |
|---|---|---|
| `origin_time` | Origen del evento (apertura de la vela fuente o instante del pivote). | No es disponibilidad. |
| `source_open` | Apertura de la vela del origen, según el reloj del bróker. | No es disponibilidad. |
| `available_at` | Primer cierre por el que el evento es conocible. | Es la disponibilidad y el límite causal: `available_at >= origin_time`. |
| Retraso de publicación | `available_at - origin_time`. | Se registra por marco/rol; no se usa para adelantar el evento. |
| `valid_from` del rol | `available_at` del binding. | El rol no existe antes de ser publicable. |
| `valid_to` del rol | `available_at` del estado terminal o de la sustitución, o fin de ventana. | Al vencer, el rol deja de ser usable; el evento permanece en el registro. |

En V1 no hay creación con `available_at <= origin_time` (0 casos); la mediana de retraso es 432.000 s en D1, 10.800 s en H1, 43.200 s en H4 y 2.700 s en M15. La disponibilidad siempre es posterior al origen; no se modela como simultánea.

### 4.2 Empates de disponibilidad y orden

- Clave de orden: `(available_at, seq)`. `seq` es único (296.315 valores en V1) y, si el manifiesto declara `order_causal=true`, es el orden causal. En V1 el `available_at` es no decreciente con `seq` global (0 decrementos); por objeto, 0 decrementos, 37.499 empates y 22.811 incrementos.
- Si `order_causal=true`: los empates se resuelven por `seq` de forma determinista y no son ambigüedad semántica; se registran los conteos (18.619 objetos con empates, 20.179 grupos) para transparencia.
- Si `order_causal=false`: los empates son `INDETERMINADO_ORDEN`. Se registran ambos órdenes posibles; si implican transiciones distintas, el estado es `AMBIGUO` y no se elige uno.
- Prohibido ordenar por precio, orden de visualización o solo `available_at`. Una inversión del motor (por ejemplo, ordenar por `available_at` sin `seq`) es un experimento distinto y no se ejecuta en esta especificación (casilla 5: prohibida por la regla de no modificar/replicar el motor).

### 4.3 Escalas y escalado

- La escala del rol es fija: un rol M15 no se presenta como rol H4 ni como D1.
- Para cierres simultáneos, el orden de referencia del plan es D1 → H4 → H1 → M15, sin consumir cierres superiores que aún no estaban disponibles.
- La autorización o el descubrimiento en D1/H4 no se transfiere a H1/M15. Un cierre M15 informa del recorrido intradía, no acredita autoridad H4.
- Un enlace entre escalas solo existe con evidencia explícita (`parent_id`, proyección tipada o contrato de proyección); si no la hay, no se infiere. En V1 no hay enlaces entre marcos (0).

## 5. Ciclo de vida

### 5.1 Estados

| Estado | Tipos | Terminal | Significado | Evidencia / efecto |
|---|---|---|---|---|
| `ACTIVE` | Todos | No | Estado de creación; el objeto está vivo en el registro. | `OBJECT_CREATED` con `state=ACTIVE`. |
| `TOCADO` | FVG | No | Primer contacto con la zona. | `OBJECT_STATE`; no invalida. |
| `MITAD` | FVG | No | 50 % del tramo negociado (criterio del motor: `minimum_traded_fill_percent=50`). | `OBJECT_STATE`; sigue vivo. |
| `MITIGADO` | FVG | No | 100 % del tramo negociado (criterio del motor: `minimum_traded_fill_percent=100`). | `OBJECT_STATE`; sigue vivo hasta invalidación. |
| `INVALIDADO` | FVG, OB | Sí | Zona/OB invalidado: FVG por cierre del extremo lejano; OB por cierre fuera del extremo lejano (`basis=CIERRE`). | `OBJECT_STATE`; terminal y absorvente. |
| `TOMADA` | LIQUIDEZ | Sí | Nivel tomado (cruce sin retorno de cierre, según el motor). | `OBJECT_STATE`; terminal. |
| `BARRIDA` | LIQUIDEZ | Sí | Mecha a través del nivel con retorno de cierre (`swept`). | `OBJECT_STATE`; terminal. |
| `SUSTITUIDA` | LIQUIDEZ | Sí | Referencia sustituida por una nueva confirmada; no es contacto. | `OBJECT_STATE`; terminal del objeto antiguo; el nuevo objeto es una creación distinta. |
| `SIN_EVIDENCIA` | LIQUIDEZ | Sí | Pérdida de cobertura/hueco o ausencia de evidencia; no es contacto. | `OBJECT_STATE`; terminal. |
| `ABIERTO_EN_LA_VENTANA` | Derivado | No | Sin estado terminal dentro de la ventana analizada; no es un estado de origen. | Derivado del replay; no se escribe como evento del almacén. |

### 5.2 Tabla de transiciones

**FVG (multistep):**

- Permitidas: `ACTIVE→TOCADO→MITAD→MITIGADO→INVALIDADO`.
- Atajos documentados: `TOCADO→INVALIDADO` (17) y `MITAD→INVALIDADO` (19) cuando el cierre invalida antes de mitad/mitigado. Se conservan como transiciones válidas, no como anomalías.
- Prohibidas: cualquier reversa (`INVALIDADO→MITAD`, `MITIGADO→TOCADO`, etc.), salto no justificado y reapertura del mismo ID.
- Terminal: `INVALIDADO` es absorvente; no hay estado posterior en V1.

**LIQUIDEZ:**

- En V1: `ACTIVE` en la creación más exactamente uno de `TOMADA`, `BARRIDA`, `SUSTITUIDA` o `SIN_EVIDENCIA`; 0 objetos con más de un estado.
- `SUSTITUIDA` cierra el objeto antiguo y se asocia a una nueva creación (referencia nueva). No es una transición del nuevo objeto ni un contacto sobre el antiguo.
- `SIN_EVIDENCIA` cierra por cobertura/hueco; no implica toque ni ruptura.
- Un objeto sin estado terminal dentro de la ventana se reporta como `ABIERTO_EN_LA_VENTANA`, no como `ACTIVE` eterno ni como contacto.

**OB:**

- `ACTIVE→INVALIDADO` por cierre fuera del extremo lejano (`basis=CIERRE`); 2.641 objetos con ese estado y 34 sin terminal en la ventana.
- No hay estados intermedios de OB en V1.

**Terminales y retención:** todos los estados terminales son absorventes y permanecen en el log. La vista actual excluye terminales; el histórico los conserva. Una zona invalidada sigue siendo un registro, no se borra ni se reutiliza con el mismo ID.

### 5.3 Separación de tres fenómenos

| Fenómeno | Evidencia | Efecto sobre el rol | Qué NO es |
|---|---|---|---|
| **Sustitución de una referencia** | `SUSTITUIDA` sobre el objeto antiguo + creación de una referencia nueva (nuevo `object_id` o nuevo binding), con procedencia. | El antiguo deja de ser la referencia vigente; el nuevo ocupa el rol si el contrato lo dice. | No es un contacto de precio; no implica que el antiguo fuera tocado. |
| **Pérdida de vigencia del rol** | `INVALIDADO` (OB/FVG por cierre) o `SIN_EVIDENCIA` (cobertura/hueco) o expiración explícita. | El rol deja de ser usable; puede haber tenido contactos previos. | No es una sustitución (no hay referencia nueva necesaria) y no es un contacto. |
| **Contacto físico posterior** | Observación de precio (toque, barrido, ruptura, recobro, igualdad) sobre el objeto o la línea después de la sustitución/invalidación. | No cambia el estado antiguo de `SUSTITUIDA`/`INVALIDADO`; se registra con atribución `post_sustitucion`/`post_invalidacion`. Si el almacén lo representa como transición, es una inconsistencia a bandera. | No revive el rol ni convierte la sustitución en toque. |

Reglas adicionales:

- **R8** — Un contacto no es una transición de rol por sí solo; la transición la aplica la tabla de §5.2 con sus condiciones.
- **R9** — Un recobro no reactiva automáticamente el rol: registra `RECOBRO` como evento posterior y exige una referencia/rol nuevo si se quiere continuar.
- **R10** — Un primer toque desfavorable no se sustituye por un toque posterior favorable. El historial conserva el primero; el posterior es un evento distinto.
- **R11** — Una sustitución no es una ruptura ni una igualdad; una invalidación no es una sustitución; un hueco no es un contacto.

### 5.4 Perfil de ciclo de vida observado en V1

| Tipo | Objetos | Con 1 estado | 2 estados | 3 estados | 4 estados | Sin estado | Terminales observados |
|---|---:|---:|---:|---:|---:|---:|---|
| FVG | 20.374 | 96 | 56 | 94 | 20.022 | 106 | `TOCADO` 20.209, `MITAD` 20.155, `MITIGADO` 20.097, `INVALIDADO` 20.117 (incluye 59 primeros) |
| LIQUIDEZ | 24.770 | 0 | 0 | 0 | 0 | 4 | `TOMADA` 6.064, `BARRIDA` 5.976, `SUSTITUIDA` 11.945, `SIN_EVIDENCIA` 781 |
| OB | 2.675 | 0 | 0 | 0 | 0 | 34 | `INVALIDADO` 2.641 |

Transiciones FVG observadas: 60.310 totales — `TOCADO→MITAD` 20.155, `MITAD→MITIGADO` 20.097, `MITIGADO→INVALIDADO` 20.022, `MITAD→INVALIDADO` 19, `TOCADO→INVALIDADO` 17. No hay transiciones de LIQUIDEZ ni OB porque tienen un solo estado. Los 144 objetos solo con creación (106 FVG + 4 LIQUIDEZ + 34 OB) no tienen evento terminal en la ventana; no se interpretan como activos permanentes ni como contacto.

Lectura: FVG es el único tipo con ciclo multistep; LIQUIDEZ y OB usan un estado terminal único. La especificación debe admitir ambos perfiles sin forzar un ciclo común.

## 6. Contacto físico

### 6.1 Modos de observación y límites de prueba

| Modo | Qué contiene | Qué puede afirmar | Qué no puede afirmar |
|---|---|---|---|
| `OHLC_INTRABAR` | OHLC (o más) dentro del intervalo de observación. | Toque, salto, barrido con regreso, ruptura por cierre, igualdad y recobro con la granularidad disponible. | Nada más fino que la granularidad; no inventa precios. |
| `OHLC_VELA` | OHLC de la vela/intervalo, sin intravela. | Lo mismo a resolución de vela; un movimiento dentro de la vela es observable solo como rango/cierre. | No distingue el orden intravela; un toque y un barrido pueden ser compatibles con el mismo OHLC. |
| `CIERRE_SOLO` | Solo cierre (y metadatos). | Igualdad de cierre y ruptura por cierre (cierre cruza y queda del otro lado). | Toque, barrido, salto como path, recobro físico y «sin contacto». |
| `SIN_OHLC` | Sin precio ni cobertura suficiente. | Solo lo que digan metadatos explícitos; normalmente nada de contacto. | Cualquier clasificación de contacto; se usa `INDETERMINADO_DATO`. |

Regla de oro: **sin cobertura OHLC completa no se afirma «sin contacto»**. Un dato que no permite decidir se registra como `INDETERMINADO_DATO`, no como `SIN_CONTACTO`. En V1, las velas `CANDLE` guardan solo `close`/`momentum` (0 velas con high/low); los 23.049 eventos con high/low son bordes de zona FVG, no velas. Por tanto, el contacto físico en V1 es `NO_VERIFICABLE`, no ejecutado ni negativo.

Límites:

- **Intervalo máximo:** una observación por intervalo declarado (M15 900 s, H1 3.600 s, H4 14.400 s, D1 86.400 s) o subvela explícita. Una agregación mayor no puede usarse como si fuera intradía.
- **Hueco máximo:** cualquier hueco no cubierto se marca como `HUECO_NO_CUBERTO`; un hueco estructural (fin de semana, festivo, fallo) no se interpreta como movimiento. Si el hueco cruza el nivel entre cierres y ninguna observación lo cubre, es `SALTO`; si no lo cruza pero pudo contener un toque, es `INDETERMINADO_DATO` para ese tramo.
- **Lookback:** solo la observación inmediata anterior; ninguna ventana móvil ni futuro.
- **Precisión/igualdad:** comparación exacta al tick del instrumento (V1: 6 decimales); sin epsilon mayor que medio tick. La igualdad en high/low es toque en el extremo; la igualdad de cierre es `IGUALDAD`.
- **Roles por línea:** sin límite artificial; se registran todos (V1: máximo 15 objetos por nivel).
- **Contactos por objeto:** sin límite; se registran todos, incluidos los posteriores a sustitución/invalidación con atribución.

### 6.2 Taxonomía de contacto

| Clase | Definición | Evidencia típica | Efecto de rol permitido (según contrato) |
|---|---|---|---|
| `SIN_CONTACTO` | Cobertura OHLC completa y continua; ningún rango contiene el nivel y los cierres no cruzan. | Rango y cierres ambos del otro lado, sin hueco. | Ninguno (rol sigue en su estado vigente). |
| `TOQUE` | Un rango contiene el nivel (estricto o en extremo) y el cierre queda del lado original; no hay extremo opuesto más allá ni cruce. | `l <= nivel <= h`, cierre del mismo lado, sin cruce. | `TOCADO` si el contrato del rol lo define; no invalida. |
| `SALTO` | Discontinuidad (hueco o movimiento cierre-apertura/cierre-cierre) que cruza el nivel y ninguna observación lo cubre. | `prev.c` y `cur.o` (o cierres) de lados distintos, sin rango que contenga el nivel en el intervalo. | No toque; puede ser base para `RUPTURA_POR_CIERRE` si el cierre queda del otro lado, pero se registra aparte. |
| `BARRIDA_CON_REGRESO` | El camino cruza al otro lado y el cierre vuelve al lado original en la misma observación/intervalo. | Extremo opuesto más allá del nivel y cierre del lado original. | `BARRIDA` en LIQUIDEZ (mecá con retorno); en FVG, toque con regreso, no invalidación. |
| `RUPTURA_POR_CIERRE` | El cierre cruza el nivel y queda del otro lado (o invalida el extremo lejano). | `prev.c` y `cur.c` de lados distintos con `cur.c` fuera; o cierre más allá del extremo lejano. | `INVALIDADO` en OB/FVG según regla; en LIQUIDEZ, `TOMADA` si el contrato lo define. Puede incluir un `TOQUE` previo en la misma vela. |
| `IGUALDAD` | Una observación de precio equivale al nivel (cierre o extremo), sin cruce ni barrido primario. | `c == nivel` o `h == nivel` / `l == nivel` según el caso. | Observación de igualdad; puede ser toque en el extremo; no invalida por sí sola. |
| `RECOBRO` | Después de una ruptura, una observación posterior cierra del lado original o dentro de la zona. | Cierre posterior del lado original tras una `RUPTURA_POR_CIERRE`. | No reactiva por sí solo; evento posterior; requiere referencia/rol nuevo para continuar. |
| `INDETERMINADO_ORDEN` | El orden entre eventos no es provable (empate sin `seq` causal). | `available_at` igual y `order_causal=false`. | Sin transición; estado `AMBIGUO` si los órdenes difieren. |
| `INDETERMINADO_DATO` | Falta OHLC, cobertura o hueco que impide decidir. | Modo `CIERRE_SOLO`/`SIN_OHLC`, hueco no cubierto, rango incompleto. | Ninguno; se espera dato o se registra la indeterminación. |

Nota: una misma observación puede acumular varias clases (por ejemplo, `TOQUE` + `IGUALDAD` en el extremo, o `TOQUE` + `RUPTURA_POR_CIERRE` cuando la vela toca y cierra fuera). El campo `primary` es la más específica/decisión; `clases` conserva todas. No se colapsa en una sola etiqueta.

Un hueco `SALTO` y una vela pueden coexistir: si el cierre cruza al otro lado, `SALTO` se conserva como sub-evento y `RUPTURA_POR_CIERRE` es primario; si el cierre vuelve al lado original y la vela contiene el nivel, `SALTO` se conserva y `BARRIDA_CON_REGRESO` puede ser primario; si no hay cruce ni barrido, `SALTO` es primario y no se afirma contacto. En ningún caso un `SALTO` se convierte en `TOQUE`.

Notas de igualdad: la igualdad de cierre (`cur.c == nivel`) es `IGUALDAD` y, si la vela contiene el nivel, se añade `TOQUE`; la igualdad en un extremo (`h == nivel` o `l == nivel`) es `TOQUE` + `IGUALDAD`. La igualdad de cierre no acredita recorrido ni toque intravela; la igualdad de extremo sí acredita contacto en ese extremo a la granularidad disponible.

### 6.3 Procedimiento de decisión

Entradas: `level`, `direction` (UP/DOWN), `prev` y `cur` (con `t`, `o/h/l/c`, `mode`, `gap`), y política (`max_gap`, `precision`, `order_causal`). Salidas: un registro de contacto con `primary`, `clases`, `flags`, `sub_eventos`, `state_effect` y atribución.

```
1. Validar: level > 0; observaciones ordenadas; modo conocido; gap >= 0; precisión/tick.
2. Si prev es None: baseline. Registrar side_inicial y NO emitir clase de contacto.
3. Construir sub-evento de hueco (si gap > 0 o no continuidad):
   a. Si el hueco cruza el nivel entre prev.c y cur.o (o entre cierres) y ninguna
      observación lo cubre -> SALTO (flag HUECO_NO_CUBERTO).
   b. Si no cruza pero pudo contener un toque -> INDETERMINADO_DATO (tramo de hueco).
4. Construir sub-evento de vela/intervalo:
   a. Si mode == SIN_OHLC o falta cobertura -> INDETERMINADO_DATO (salvo igualdad
      o ruptura por cierre si el cierre lo permite; flags sin_ohlc/ruta_indeterminada).
   b. Si mode == CIERRE_SOLO:
      - cur.c == nivel -> IGUALDAD (flag sin_ohlc).
      - prev.c y cur.c de lados distintos y cur.c fuera -> RUPTURA_POR_CIERRE
        (flag sin_ohlc; no acredita toque ni path).
      - resto -> INDETERMINADO_DATO (no se afirma sin contacto ni toque).
   c. Si mode == OHLC (vela o intrabar):
      - Si cur.c == nivel -> IGUALDAD; si además hay cruce/barrido, añadir clases y
        conservar IGUALDAD como flag.
      - Si cruza cierre y cur.c queda del otro lado -> RUPTURA_POR_CIERRE
        (añadir TOQUE si el rango contiene el nivel; añadir IGUALDAD si extremo==nivel).
      - Si antes y después están del mismo lado y el extremo opuesto pasa el nivel
        y el cierre vuelve -> BARRIDA_CON_REGRESO (añadir TOQUE si aplica).
      - Si el rango contiene el nivel y no hay cruce ni barrido -> TOQUE
        (o IGUALDAD si el único contacto es en igualdad/extremo).
      - Si el rango no contiene el nivel y no hay cruce -> SIN_CONTACTO.
      d. Si el hueco es SALTO (sub-evento previo):
         - Si cur.c cruza al otro lado: conservar SALTO como sub-evento y
           RUPTURA_POR_CIERRE como primario; añadir TOQUE/IGUALDAD si la vela
           los muestra. Un SALTO no convierte el cruce en TOQUE.
         - Si el cierre vuelve al lado original y la vela contiene el nivel:
           conservar SALTO y añadir BARRIDA_CON_REGRESO (y TOQUE si aplica);
           BARRIDA_CON_REGRESO puede ser primario.
         - Si no hay cruce ni barrido: SALTO queda primario; no se afirma
           toque ni sin contacto.
5. Combinar hueco y vela: primary = la clase más informativa/decisión; clases = todas;
   sub_eventos = hueco y vela. Una ruptura por cierre con hueco SALTO es primario
   sobre el SALTO; un barrido con regreso y hueco SALTO puede ser primario; si no
   hay clase de vela decisiva, SALTO es primario. Se conservan todas las clases.
6. Atribución: si el objeto ya estaba SUSTITUIDA o INVALIDADO antes de la observación,
   anotar post_sustitucion/post_invalidacion y NO aplicar state_effect al rol antiguo.
   Si el almacén contiene una transición que revive el rol, marcar inconsistencia.
7. Recobro: si la observación anterior fue RUPTURA_POR_CIERRE y el cierre actual vuelve
   al lado original, emitir RECOBRO como evento posterior y conservar la ruptura.
8. Orden: si hay empate sin seq causal -> INDETERMINADO_ORDEN y, si los órdenes difieren,
   estado AMBIGUO; no aplicar una transición elegida.
9. state_effect mediante la tabla de mapeo (§6.4); nunca deducir contacto de un estado
   ni estado de contacto de un estado de rol.
```

Tabla de mapeo contacto → efecto de rol (separado de la clasificación):

| Clase | LIQUIDEZ | FVG | OB |
|---|---|---|---|
| `TOQUE` | `TOCADO` si el contrato lo define; no invalida | `TOCADO` (si es el primer toque) | Sin efecto por toque |
| `BARRIDA_CON_REGRESO` | `BARRIDA` (mecá con retorno) | `TOCADO`/regreso; no invalida | Sin efecto por barrido |
| `RUPTURA_POR_CIERRE` | `TOMADA` si el contrato define tomado; no invalida por sí solo | `INVALIDADO` si cierra fuera del extremo lejano | `INVALIDADO` (cierre fuera del extremo lejano) |
| `IGUALDAD` | Sin cambio (observación) | `TOCADO` si es el primer contacto; no invalida | Sin efecto por igualdad |
| `RECOBRO` | Sin reactivación; evento posterior | Sin reactivación; evento posterior | Sin reactivación; evento posterior |
| `SIN_CONTACTO` | Sin cambio | Sin cambio | Sin cambio |
| `SALTO` | Sin toque; puede precede a `TOMADA`/`INVALIDADO` | Sin toque; puede precede a invalidación | Sin toque; puede precede a invalidación |
| `INDETERMINADO_*` | Sin transición; bandera | Sin transición; bandera | Sin transición; bandera |

### 6.4 Direcciones, escalas, límites y atómico

- **Direcciones:** las reglas se aplican simétricamente a UP/DOWN; `BSL`/`SSL` solo etiquetan el lado. No hay regla asimétrica excepto la definición del extremo lejano según la dirección del objeto.
- **Escalas:** se evalúa en la escala del rol; un cierre M15 no sustituye la autoridad H4. Un enlace entre escalas requiere evidencia explícita.
- **Límites:** intervalo máximo, hueco, lookback, precisión y límites de agregación de §6.1. Los límites se parametrizan por contrato, no se ajustan después de ver desenlaces.
- **Procesamiento atómico:** un lote `(source_key, marco, corte)` se aplica completo o no se aplica; orden causal; commit atómico; checkpoint con hash antes/después; idempotencia por `(object_id, seq)`; un solo escritor por componente; no se aplica un evento parcial ni se reordena para “ver qué pasa”.
- **Replay:** congelar niveles antes de cada ventana (§6.7); conservar historia previa y niveles heredados con procedencia; incluir ventanas sin señal, sin toque, sin niveles elegibles y con cobertura insuficiente; no inventar velas; marcar indeterminados; emitir salidas con IDs y procedencia.

### 6.5 Esquema de registro

| Campo | Contenido |
|---|---|
| `contact_id` | Hash derivado de `source_key` + `object_id` + seq de observación. |
| `source_key`, `object_id`, `role`, `line_id` | Identidad y procedencia. |
| `obs_seq`, `available_at`, `origin_time` | Orden y disponibilidad de la observación. |
| `mode`, `interval_seconds`, `gap_seconds` | Cobertura y hueco. |
| `o/h/l/c`, `prev_close`, `prev_side`, `curr_side` | Precio y lados. |
| `contains_level`, `cross_close`, `opposite_extreme` | Pruebas booleanas. |
| `classes`, `primary`, `flags` | Taxonomía y decisión. |
| `sub_eventos` | Hueco y vela como entradas separadas. |
| `state_effect` | Efecto mapeado (o `NONE`/`INDETERMINATE`). |
| `attribution` | `normal`, `post_sustitucion`, `post_invalidacion`. |
| `indeterminate_reason` | Motivo cuando aplica. |
| `evidence_hash` | Huella del input y de la decisión para reproducción. |

Ejemplo (ilustrativo, sintético): un nivel UP con `prev.c` por debajo, `cur.h` por encima y `cur.c` por encima produce `classes=[TOQUE, RUPTURA_POR_CIERRE]`, `primary=RUPTURA_POR_CIERRE`, `state_effect=INVALIDADO` para OB (o `TOMADA` para LIQUIDEZ según contrato), `attribution=normal`.

### 6.6 Orden indeterminado y recobro

- **Orden:** si dos eventos comparten `available_at` y `seq` no es causal, no se puede probar cuál ocurrió primero. Se registran ambos órdenes; si las transiciones resultantes difieren, el estado es `AMBIGUO`; si coinciden, el resultado es determinista pero se conserva la nota de empate.
- **Recobro:** es un evento posterior a una ruptura, no una reversión de la misma observación. La ruptura permanece en el historial; el recobro no borra ni sustituye el primer toque/ruptura. Un recobro no reactiva el rol; requiere nueva referencia/rol.
- **No sustituir:** un toque posterior favorable no reemplaza el primer toque desfavorable; una transición posterior no borra el evento anterior.

### 6.7 Congelación y ventanas de inspección

Para que el replay downstream sea reproducible, cada ventana de inspección se procesa sobre una instantánea congelada de niveles, no sobre el estado mutable del almacén:

1. **Instantánea:** antes de la ventana, copiar para cada nivel/zona: `object_id`, `source_key`, `parent_id`, `payload.type`, geometría (`level`/`high`/`low`/`poi`), descriptor de rol, `line_id`, bindings (`valid_from`, `valid_to`, `available_at`, `origin_time`) y procedencia. La instantánea se identifica con un hash.
2. **Congelación:** la instantánea es de solo lectura durante la ventana; no se reetiqueta, no se recalcula el precio como identidad y no se elimina un nivel por coincidencia de precio.
3. **Heredados:** conservar niveles de ventanas anteriores con su procedencia y vigencia; un nivel expirado o terminal no se usa como vigente, pero se conserva en el registro.
4. **Ventanas obligatorias:** incluir ventanas sin señal, sin toque, sin niveles elegibles y con cobertura insuficiente; no omitirlas ni inventar velas.
5. **Decisión:** clasificar contacto contra la instantánea congelada y las observaciones de la ventana; aplicar §6.3. Si un nivel cambia de vigencia dentro de la ventana, se usa según `valid_from`/`valid_to` y se registra el cruce.
6. **Salida:** emitir la instantánea (hash), los eventos aplicados, las clases/efectos y las razones de indeterminación; el replay debe reproducir el mismo hash con la misma entrada.

## 7. Replay y validación

### 7.1 Algoritmo de replay

1. Cargar manifiesto sellado (revisión, hashes de series y de eventos, `order_causal`, modo).
2. Abrir los almacenes en `mode=ro`; verificar SHA antes/después; no escribir en ellos.
3. Para cada ventana: congelar niveles (§6.7: objeto, rol, `line_id`, `valid_from/to`, procedencia) y conservar heredados.
4. Ordenar eventos causalmente por `(available_at, seq)`; verificar unicidad de `seq` y monotonicidad de `available_at`; si `order_causal=false` y hay empates, aplicar §6.6.
5. Aplicar el lote atómicamente: creaciones, estados, contactos y transiciones; todo o nada; checkpoint y hash.
6. Clasificar contactos con §6.3; mapear efectos con §6.3; atribuir posteriores a sustitución/invalidación.
7. Emitir salidas con IDs originales, derivados, clases, flags y razones de indeterminación.
8. Verificar: recuentos, invariantes, determinismo (ejecución repetida → mismo SHA) y ausencia de adelanto/retroceso.
9. Reportar ventanas sin señal, sin toque, sin niveles elegibles y con cobertura insuficiente; no omitirlas.

### 7.2 Suite de validación

**A. Invariantes sobre V1 (modo lectura).** La suite reejecuta los controles críticos y debe obtener PASS:

| # | Invariante | Esperado |
|---|---|---|
| 1 | Eventos / checkpoints / objetos con eventos (todos los tipos) | 296.315 / 145 / 81.193 |
| 2 | Creaciones / estados / objetos con ambos | 47.819 / 107.985 / 47.675 |
| 3 | Creaciones múltiples / estados sin creación | 0 / 0 |
| 4 | Estados con tipo, marco, nivel o extremos distintos a la creación | 0 |
| 5 | Creaciones con `available_at <= origin_time` | 0 |
| 6 | Transiciones FVG dentro del grafo permitido; atajos documentados | 60.310 / sin prohibidas |
| 7 | LIQUIDEZ/OB con más de un estado | 0 |
| 8 | Estados terminales posteriores a un terminal del mismo objeto | 0 |
| 9 | Tipos de estado por clase (LIQUIDEZ, OB, FVG) | conforme §5.1/§5.4 |
| 10 | Niveles distintos / multi-origen / máximo | 9.605 / 6.199 / 15 |
| 11 | `seq` único; `available_at` no decreciente con `seq` global | 296.315 / 0 |
| 12 | Empates de disponibilidad por objeto / grupos / filas no estrictas | 18.619 / 20.179 / 37.499 |
| 13 | `parent_id`: total / sin resolver / entre marcos | 36.411 / 0 / 0 |
| 14 | Velas CANDLE con high/low | 0 (contacto NO_VERIFICABLE) |
| 15 | Combinaciones marco/rol con creaciones | 12 / 47.819 |

**B. Fixtures sintéticos de contacto.** 43 fixtures, una matriz por clase, dirección, modo y caso límite. La suite verifica `primary`, `clases`, `flags`, `state_effect`, atribución y razones de indeterminación. Incluye una fixture por cada clase de §6.2, ambas direcciones, `OHLC_VELA` y `CIERRE_SOLO`, y los casos de §6.3 (hueco que cruza, hueco que no cruza, igualdad de cierre, igualdad en extremo, barrido con regreso, ruptura, recobro, empate sin seq causal, contacto post-sustitución, contacto post-invalidación, dato indeterminado).

| Familia | Fixtures | Qué verifica |
|---|---:|---|
| Contacto básico (toque, barrido, ruptura, sin contacto) | 10 | Clases primarias y secundarias, efecto y ambas direcciones. |
| Igualdad (cierre/extremo, UP/DOWN) | 5 | `IGUALDAD` de cierre vs. extremo, con y sin `TOQUE`; efecto. |
| Huecos (`SALTO`, barrido con regreso, indeterminado) | 7 | `SALTO` con cierre al otro lado (con/sin toque), `SALTO` con cierre al lado original y barrido, hueco que no cruza; ambos sentidos. |
| Cierre solo | 2 | Ruptura por cierre y abstención `INDETERMINADO_DATO` sin afirmar sin contacto. |
| Recobro | 2 | Recobro sin retoque y con retoque/barrido; no reactiva. |
| Post-sustitución/invalidación/terminal | 3 | Contacto posterior no revive el rol ni aplica efecto; atribución. |
| Orden determinista/indeterminado | 2 | Empate sin seq causal vs. con seq causal. |
| Identidad/no fusión/proyección | 5 | Precio igual no fusiona; proyección con nuevo ID y originales intactos; sustitución/invalidación sin contacto. |
| Línea multi-binding / escalas / atomicidad | 6 | Una línea con varios roles y disponibilidades; M15 vs H4 sin transferencia; enlace entre escalas sin evidencia; lote atómico rechazado; commit idempotente; seq duplicada rechazada. |
| Determinismo del clasificador | 1 | Misma entrada → mismo SHA. |
| **Total** | **43** | — |

**C. Casos negativos.** Precio igual no fusiona fuentes u objetos; sustitución no genera contacto; invalidación no genera contacto; `CIERRE_SOLO` no afirma «sin contacto»; un hueco no afirma «sin contacto»; un orden sin causal no se resuelve en silencio; un recobro no reactiva; un toque posterior no sustituye el primero.

**D. Determinismo y aceptación.** Misma entrada → mismo SHA de salida; dos ejecuciones iguales. El resultado actual es 43/43 fixtures PASS y 23/23 checks PASS (código 0). Todo check en PASS o `INDETERMINADO` explícito; un FAIL bloquea el uso downstream. `INDETERMINADO_DATO` es un resultado válido, no un PASS de contacto. Sin OHLC, el contacto se reporta `NO_VERIFICABLE`, no como ejecutado.

**E. Comando y salida.** `python3 scripts/verificar_especificacion_niveles.py` → código 0 solo si todos los checks pasan; escribe `recibos/verificacion_especificacion_niveles.json`/`.txt` con el detalle, los conteos V1, los resultados de 43 fixtures y las huellas. La suite no modifica el motor ni los almacenes.

**F. Cobertura adicional de identidad, escalas y atomicidad.** Las familias de contacto no sustituyen las pruebas de ciclo de vida y lotes:
- `line_multiple_bindings`: una misma `line_id` con dos bindings de rol, objetos distintos y `available_at` distintos; el consumidor debe recorrer bindings y luego objetos, no tratar la línea como un solo rol.
- `scale_no_transfer` / `scale_link_requires_evidence`: el mismo precio en M15 y H4 produce `line_id` distintos y no fusión; un enlace entre escalas sin `parent_id`/proyección explícita se rechaza.
- `atomic_batch_rejected`: un lote con una transición prohibida (FVG MITIGADO→TOCADO) no modifica el estado.
- `atomic_batch_commit_idempotent`: el lote válido se aplica una vez y repetirlo no cambia el estado.
- `atomic_duplicate_seq`: una `seq` duplicada en el lote rechaza el lote completo.

La implementación de referencia usa `apply_batch`, que copia el estado y solo committea al recorrer todos los eventos; cualquier `ValueError` (transición prohibida, creación duplicada, seq duplicada) aborta sin mutar. Esto cubre la regla P5 (congelar y procesar de forma atómica) y §6.4/§7.1 sin implementar un motor de trading.

### 7.3 Límites de la evidencia

- La suite valida la especificación sobre metadatos V1 y fixtures sintéticos. No reconstruye contacto físico en V1 (sin OHLC) ni sustituye el experimento histórico de C/D/E/F.
- La especificación no certifica H4, no aprueba V01/V02/V08 y no habilita operaciones.
- Para un resultado histórico de contacto se requieren OHLC intradía con cobertura declarada, fronteras H4 congeladas del plan (donde aplique) y el protocolo de la casilla; la especificación solo fija cómo se registrará y validará ese resultado.
- Los resultados negativos y las abstenciones se conservan: 0 enlaces inter-marco en V1, 0 velas con high/low, 0 estados huérfanos, 0 creaciones múltiples.

## 8. Versiones y pendientes

- **v1.0 (2026-12-22):** primera especificación; alineada al perfil V1 y al código de laboratorio existente.
- **v1.1 (2026-12-22):** se explicita la combinación `SALTO`/ruptura/barrido (§6.2–§6.3), la distinción igualdad de cierre vs. extremo, las familias de fixtures de línea multi-binding, escalas y atomicidad (43 fixtures), y la verificación atómica `apply_batch`; 23/23 checks PASS.
- Pendientes: revisión del área de memoria; fixtures OHLC intradía reales; pruebas de rendimiento sobre el log completo; registro formal del esquema de bindings/`line_id` en el catálogo de fuentes; revisión independiente del consumidor de replay.
- Compatibilidad: campos aditivos; los identificadores originales no se renumeran; los consumidores deben ignorar campos desconocidos y no reinterpretar precio como identidad.

## 9. Anexos

### A. Comando

```bash
cd "/c/Users/USUARIO/Desktop/ICT 4.0/10_LABORATORIO/Backtesting/Local/Auditoria_A_20261222/Hermes_AI"
python3 scripts/verificar_especificacion_niveles.py
# esperado: todos los checks PASS o INDETERMINADO explícito, código 0
# salida: recibos/verificacion_especificacion_niveles.json / .txt
```

### B. Mapa de estados (español / inglés)

`ACTIVE` active · `TOCADO` touched · `MITAD` half · `MITIGADO` mitigated · `INVALIDADO` invalidated · `TOMADA` taken · `BARRIDA` swept · `SUSTITUIDA` substituted · `SIN_EVIDENCIA` no evidence · `ABIERTO_EN_LA_VENTANA` open at window end (derivado).

### C. Pseudocódigo completo

Ver §6.3; la implementación de referencia es `scripts/verificar_especificacion_niveles.py`, que no modifica el motor.

### D. Conteos V1 usados

296.315 eventos; 145 checkpoints; 81.193 objetos con eventos; 47.819 creaciones; 107.985 estados; 47.675 objetos con creación y estado; 144 solo creación; 0 solo estado; 20.172 multi-estado; 51.385 con >1 evento; 24.770 LIQUIDEZ / 20.374 FVG / 2.675 OB; 9.605 niveles; 6.199 multi-origen; máximo 15; 60.310 transiciones FVG; 18.619 objetos con empates / 20.179 grupos / 37.499 filas no estrictas; 36.411 `parent_id` / 0 sin resolver / 0 entre marcos; 0 velas con high/low.