# ICT 4.0 — Desarrollo estructural H4

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

**20-dic-2026 · H4 sin certificar.** Consulta el [dictamen de síntesis del ciclo](#auditoría-acumulativa-del-ciclo-de-autoridad-h4). La [ampliación retrospectiva del contraste](#resultado-con-forexclub-h4-20122018) no mostró ventaja del ancla común para la extensión. Los dos casos devolvieron la frontera con el protector intacto. Consulta el [resultado nocturno](#resultado-nocturno-dos-hechos-que-deben-quedar-separados), los [dos recorridos](#dos-recorridos-de-forexclub-en-2025) y la [criterios aprobados para la comparación pendiente](#continuación-del-contraste-de-autoridad-h4).

**Antecedente técnico (19-dic-2026).** H4 listo para una sola auditoría externa. Resultado interno por fase: 4 (8/8), 5 (5/5), 6 (5/5), 7 (5/5), 8 (3/3), 9 (3/3), 10 preparación (4/4). Los listados generales describen el alcance; los controles numerados y sus recibos registran el cumplimiento verificado. La aprobación externa sigue pendiente. D1, producción y reservas no se tocaron.

**Dirección técnica de la fábrica | 19 de diciembre de 2026**

🟢 **Decisión técnica: podemos comenzar el desarrollo de H4 sin esperar la certificación definitiva de D1.**

H4 tendrá su propia estructura, memoria, fractales, niveles de protección y capacidad de interpretar el mercado. Recibirá información de D1 como contexto, pero no dependerá de ella para reconocer su propia estructura.

No vamos a construir otro sistema. Vamos a ampliar lo que ya tenemos.

---

## 1. Auditoría inicial de continuidad

He consultado Engram, el checklist HSI existente y la revisión actual de GitHub `main`.

### Estado recuperado

| Componente | Estado |
|---|---|
| GitHub `main` | `ed5f242` |
| Última regresión documentada | 254 pruebas superadas |
| Candidato D1 | Conservado sin modificaciones |
| Aceptación independiente D1 | Pendiente |
| Investigación de ascenso estructural D1 | Cerrada experimentalmente, no certificada |
| Laboratorio causal | Existente |
| Replay multitemporal | Existente |
| MSG V2 | Existente |
| Memoria estructural jerárquica | Existente |
| Reserva 2019–2023 | Cerrada |
| Reserva 2026 | Cerrada |
| Producción | No autorizada |

**Fuentes consultadas:**

- [GitHub — revisión actual de main](https://github.com/vjack666/ICT-4.0/commit/ed5f242fe2e91b9e5dd745d50e82e580f8e0e7e0)
- [Checklist HSI existente](https://github.com/vjack666/ICT-4.0/blob/main/DOCUMENTACION/10_LABORATORIO/MINI_CHECKLIST_HSI_BOS_CHOCH.md)
- Engram: `ICT 4.0 | Bias diario D1 y fractales | ICT4-D1-FRACTAL-01`.

La revisión más reciente incorpora evidencia geométrica neutral para la evaluación independiente de D1. No cambia su candidato.

**Limitación de esta auditoría:** todavía no he inspeccionado directamente el índice completo de Graphify, la bitácora íntegra ni todos los archivos fuente de H4. Por tanto, la auditoría de reutilización es preliminar y debe completarse antes de implementar.

---

## 2. Descubrimiento importante: H4 no comienza desde cero

El checklist existente contiene resultados históricos específicos de H4 que podemos aprovechar.

| Evidencia existente | H4 |
|---|---:|
| Cierres estudiados durante 2025 | 1.554 |
| Cierres con corredor estructural previamente conocido | 504 |
| BOS internos detectados por HSI-03 | 2 |
| CHoCH internos detectados por HSI-03 | 0 |
| Cierres con dirección interna contraria a la principal | 4 |
| Prefijos causales reconstruidos | 16 |
| Cortes verificados en el replay HSI-05 | 21 |
| Cruces al cierre examinados por HSI-02 | 91 |
| Saltos de apertura examinados | 1 |
| Casos de evidencia insuficiente | 4 |

Estos resultados corresponden a experimentos diferentes y no deben sumarse como si fueran una sola prueba.

### ¿Qué nos dicen?

Que ya tenemos una primera versión de la lectura estructural de H4, pero todavía debemos investigar si su interpretación jerárquica es correcta.

Encontrar solamente dos BOS internos y ningún CHoCH interno durante el periodo estudiado merece una auditoría específica.

No significa automáticamente que el detector esté equivocado. Puede deberse a restricciones en la admisión de fractales, al corredor estructural, a la selección de niveles o a la metodología empleada.

Lo importante es que **ya sabemos dónde comenzar a investigar**.

---

# 3. Arquitectura que debemos conservar

```text
                  D1
         Contexto superior
         Candidato conservado
                  │
                  ▼
┌──────────────────────────────────────┐
│                  H4                  │
│                                      │
│   Fractales dinámicos                │
│            │                         │
│            ▼                         │
│   Evidencia geométrica              │
│            │                         │
│      ┌─────┴─────┐                   │
│      ▼           ▼                   │
│  Estructura   Estructura             │
│   externa      interna               │
│      │           │                   │
│      └─────┬─────┘                   │
│            ▼                         │
│   Autoridad de niveles               │
│   BOS / CHoCH                        │
│   Bias / Momentum                    │
│   Protección                         │
│            │                         │
│            ▼                         │
│       FVG / POI                      │
└────────────┬─────────────────────────┘
             │
             ▼
          MSG V2
      Historia estructural
             │
       ┌─────┴─────┐
       ▼           ▼
     Replay       H1
     existente    Contexto estructural
```

MSG V2 será la memoria compartida de la arquitectura existente, no un grafo independiente para H4.

Graphify seguirá cumpliendo una función diferente: ayudarnos a entender el código, sus dependencias y la organización técnica del proyecto.

| Tecnología | Responsabilidad |
|---|---|
| Engram | Memoria de decisiones e investigaciones |
| Bitácora | Registro cronológico del trabajo |
| Graphify | Relaciones entre componentes del proyecto |
| MSG V2 | Historia estructural del mercado |
| GitHub | Fuente de verdad del desarrollo |
| Replay | Reconstrucción histórica causal |
| Checklists | Control de implementación y aceptación |

---

# 4. Inventario de componentes reutilizables

Los siguientes archivos están identificados en la documentación existente. Su reutilización definitiva requiere inspeccionar su código vigente y sus dependencias.

| Componente existente | Decisión preliminar | Aplicación en H4 |
|---|---|---|
| `estado_mercado.py` | 🟢 Reutilizar y adaptar | Restauración de estados y cronología |
| `evidencia_cruce_hsi.py` | 🟢 Reutilizar | Diferenciar mecha, cuerpo, cruce y salto |
| `memoria_jerarquica_hsi.py` | 🟡 Adaptar | Estructura interna y externa |
| `estructura_mitigacion.py` | 🟡 Adaptar | Vigencia, interacción y protección |
| `contrastar_fractales_sin_corredor_hsi.py` | 🟡 Reutilizar experimentalmente | Investigar restricciones de detección |
| Metodología causal C2 | 🟢 Conservar | Control comparativo |
| MSG V2 | 🟢 Ampliar | Identidad y relaciones estructurales H4 |
| `replay_paridad_hsi05.py` | 🟢 Reutilizar | Reconstrucción histórica |
| `probar_replay_hsi05.py` | 🟢 Ampliar | Pruebas de paridad H4 |
| `revision_ciega_hsi04.py` | 🟡 Adaptar | Revisión independiente H4 |
| `preparar_aceptacion_d1.py` | 🟡 Reutilizar utilidades neutrales | Preparación de evidencia causal |
| Visor existente | 🟢 Ampliar | Representación de fractales, BOS, CHoCH y FVG |
| Checklist HSI/SLA | 🟢 Extender | Seguimiento de H4 |

### Archivos de referencia

- [Motor técnico — estado de mercado](https://github.com/vjack666/ICT-4.0/blob/main/04_MOTOR_TECNICO/Memoria/estado_mercado.py)
- [Laboratorio de experimentos existente](https://github.com/vjack666/ICT-4.0/tree/main/10_LABORATORIO/Experimentos)
- [Pruebas unitarias existentes](https://github.com/vjack666/ICT-4.0/tree/main/11_CALIDAD_AUDITORIA/Pruebas_Unitarias)

No considero necesario volver a importar los motores antiguos de ICT2, ICT3 o Enterprise. La auditoría HSI-01 ya documentó problemas de causalidad en varios de esos componentes y dejó referencias aprovechables dentro de ICT4.

---

# 5. Qué podemos desarrollar sin certificar D1

| Capacidad | ¿Podemos comenzar? | Dependencia |
|---|---|---|
| Fractales dinámicos H4 | 🟢 Sí | OHLC H4 |
| Evidencia de rupturas | 🟢 Sí | Niveles H4 conocidos |
| Estructura interna H4 | 🟢 Sí | Fractales H4 |
| Estructura externa H4 | 🟢 Sí | Autoridad estructural H4 |
| BOS y CHoCH | 🟢 Sí | Jerarquía H4 |
| Bias H4 | 🟢 Sí | Estado estructural propio |
| Momentum H4 | 🟢 Sí | Secuencia de movimientos H4 |
| Niveles de protección | 🟢 Sí | Autoridad H4 |
| Memoria MSG V2 | 🟢 Sí | Eventos causales |
| FVG H4 | 🟢 Sí | Velas cerradas H4 |
| POI estructurales | 🟢 Sí | Estructura y zonas H4 |
| Replay H4 | 🟢 Sí | Datos y memoria |
| Recepción del contexto D1 | 🟡 Provisional | Candidato D1 actual |
| Transmisión estructural a H1 | 🟢 Sí | Contrato de salida H4 |
| Certificación integral D1–H4 | 🔴 No todavía | Aceptación de ambos marcos |
| Producción | 🔒 Prohibida | Fuera del alcance |

**La certificación pendiente de D1 no debe convertirse en un bloqueo artificial para H4.**

---

# 6. Plan de trabajo detallado por fases

Propongo incorporar estas fases al checklist existente, no crear un segundo plan maestro. La numeración siguiente es únicamente organizativa hasta comprobar los identificadores vigentes.

## Fase 0 — Auditoría y conservación del baseline

**Objetivo:** saber exactamente qué tenemos antes de tocar el código.

- [x] Consultar GitHub `main`.
- [x] Recuperar contexto de Engram.
- [x] Consultar checklist HSI existente.
- [x] Revisar las entradas de la bitácora relativas a H4 y al baseline D1.
- [x] Consultar Graphify de ICT4.
- [x] Inspeccionar las implementaciones actuales de H4.
- [x] Identificar funciones reutilizables y dependencias.
- [x] Registrar hashes del candidato D1.
- [x] Ejecutar la regresión inicial.
- [x] Verificar el cierre de las reservas.
- [x] Incorporar las tareas H4 al checklist existente.

**Criterio de aceptación:** inventario verificable por archivo, función, revisión y prueba; candidato D1 protegido contra modificaciones accidentales.

---

### Evidencia de Fase 0 — Eva, 19 de diciembre de 2026

- Baseline local y GitHub: `ed5f242fe2e91b9e5dd745d50e82e580f8e0e7e0`. Los componentes D1 permanecen byte a byte como en el baseline: `fractal_estructural.py` (`bf467484`), `grafo_estructural_msg.py` (`d6c3da49`), `bias_d1_grafo.py` (`41c9ad45`, objetos Git).
- Revisados la bitácora y el checklist para los antecedentes H4. Se consultó Graphify: su reporte corresponde a `7c470c5c`, así que sirve como mapa previo, no como prueba del estado vigente.
- Inventario comprobado directamente: `fractal_estructural.detect/run_frame` (variantes y cadencia); `estado_mercado.py` y `memoria_jerarquica_hsi.py` (recuperación de estados); `evidencia_cruce_hsi.py` y `estructura_mitigacion.py` (cruce y vigencia); `replay_paridad_hsi05.projection` (cortes) y `proyectar_msg_v2.py` (proyección, hoy con auditoría D1 y almacenamiento por método/corte). Mantener explícita la diferencia entre reutilizable y ya integrado.
- Para Fase 1 se abrió únicamente el grafo EUR/USD 2024–2025 del laboratorio, en solo lectura y con SHA-256 verificado. Las consultas excluyeron las reservas. No se cambió D1, no se activó H4 ni se hicieron órdenes.

## Fase 1 — Fractales dinámicos H4

**Objetivo:** que H4 reconozca movimientos estructurales y no solamente velas individuales.

El sistema debe identificar cuándo nace un extremo, cuándo puede confirmarlo y qué relación tiene con el movimiento anterior.

- [x] Recuperar el detector de fractales existente.
- [x] Verificar la escala H4 calculada con el contexto permitido.
- [x] Evaluar las variantes existentes de ventanas y desplazamiento.
- [x] Identificar máximos y mínimos confirmados.
- [ ] Separar fractales candidatos de confirmados.
- [x] Registrar origen y momento de conocimiento.
- [ ] Resolver extremos iguales y fractales contenidos.
- [ ] Evaluar movimientos de expansión y retroceso.
- [x] Conservar identidad estable de cada fractal.
- [x] Verificar causalidad mediante prefijos.

### Pruebas necesarias

| Prueba | Resultado esperado |
|---|---|
| Añadir velas futuras | No modifica estados históricos |
| Fractal todavía sin confirmar | No se utiliza como nivel conocido |
| Mercado alcista sintético | Identificación coherente de extremos |
| Mercado bajista simétrico | Comportamiento equivalente |
| Máximos iguales | Resolución determinista |
| Datos insuficientes | Abstención justificada |

**Dependencia:** fase 0.

**Aceptación:** fractales reproducibles, causales y sin parámetros ajustados únicamente para producir más señales.

---

### Evidencia de Fase 1 — EUR/USD, sin modificar el detector

Escala logarítmica congelada: `0.0017141543419168042`, recalculada exclusivamente sobre **1.558 cierres H4 de 2024** y cotejada con el recibo original. Se observaron **1.554 cierres de 2025**. Para cada variante se reconstruyeron 25 prefijos y se compararon los extremos y rupturas disponibles en el corte: **100/100** coincidieron. El origen precede a la confirmación y las identidades no se duplicaron. El caso sintético recíproco con extremos iguales fue simétrico en las cuatro variantes; ni la serie plana ni una sola vela produjeron extremos.

| Variante | Máximos confirmados | Mínimos confirmados | Movimientos | Candidatos externos por escala |
| --- | ---: | ---: | ---: | ---: |
| A: ventanas / referencia | 179 | 180 | 288 | 281 |
| B: ventanas / fin de semana hipotético | 210 | 205 | 404 | 395 |
| C: desplazamiento fijo | 210 | 208 | 416 | 416 |
| D: desplazamiento adaptativo | 155 | 153 | 306 | 306 |

**Hallazgo:** la clasificación por magnitud marca todos los movimientos C y D como candidatos externos. No basta para decir que gobiernan la estructura ni para resolver qué fractales están contenidos. Mantener los candidatos separados de la autoridad y no elegir variante por frecuencia. Falta fijar y probar una regla de contención y distinguir expansión de retroceso por evidencia propia; no se marca cerrada la fase. Recibo local: `RECIBO_H4_FASE_1.json`.

## Fase 2 — Estructura interna y externa

**Objetivo:** que H4 pueda comprender simultáneamente movimientos de diferente importancia.

Ejemplo: H4 puede conservar una estructura externa alcista mientras desarrolla una estructura interna bajista durante un retroceso.

| Propiedad | Externa | Interna |
|---|---|---|
| Dirección | Alcista | Bajista |
| Función | Movimiento principal | Retroceso o movimiento subordinado |
| Protección | Propia | Propia |
| Autoridad | Principal H4 | Subordinada H4 |
| Cambio de dirección | Requiere evidencia externa | Puede cambiar independientemente |

### Checklist

- [ ] Recuperar la memoria jerárquica HSI.
- [ ] Auditar los 504 cierres con corredor conocido.
- [ ] Investigar la baja cantidad de BOS internos detectados.
- [ ] Separar detección geométrica de asignación de autoridad.
- [ ] Evaluar detección interna sin dependencia circular del corredor.
- [ ] Identificar relaciones entre fractales internos y externos.
- [ ] Registrar niveles internos sin padre confirmado.
- [ ] Definir suspensión, reemplazo e invalidación.
- [ ] Impedir que una ruptura interna cambie automáticamente la externa.
- [ ] Conservar casos ambiguos como indeterminados.

**Dependencia:** fase 1.

**Aceptación:** ambas estructuras pueden coexistir, incluso con direcciones opuestas, sin perder su identidad ni confundir sus niveles.

---

## Fase 3 — Autoridad estructural, BOS y CHoCH

**Objetivo:** determinar qué nivel se rompió y por qué esa ruptura tiene importancia estructural.

No todo máximo superado es un BOS. No todo mínimo roto es un CHoCH.

### Checklist numerado (base J6: `2fdb548`)

- [x] **A01 · Base (J6):** confirmar main, Engram, Graphify, contratos, 260 pruebas y mantenimiento de 16/16 + 6/6.
- [x] **A02 · Auditoría (A01):** reproducir el embudo de corredor y documentar qué se reutiliza, adapta o descarta.
- [x] **A03 · Autoridad (A02):** separar referencia geométrica, adquisición, conservación, suspensión, invalidación, transferencia e incertidumbre.
- [x] **A04 · Interacción (A03):** HSI-02, toque, mecha, cuerpo, cierre, salto, recuce y ruptura local, con controles espejo.
- [x] **A05 · Clasificación (A04):** BOS/CHoCH interno y externo con autoridad de alcance conocido al abrir; CHoCH no confirma giro.
- [x] **A06 · Integración (A05):** registrar referencias tipadas inmutables; verificar motor, grafo, SQLite, replay y navegador.
- [x] **A07 · Replay (A06):** 2024 contexto y 2025 desarrollo EUR/USD H4 en A/B/C/D; contrastar desacuerdos y prefijos sin seleccionar por cantidad.
- [x] **A08 · Regresión (A07):** mantener D1 idéntico, reproducir desde Git y publicar solo código y evidencia agregada.
- [x] **A09 · Puerta (A08):** Espía reprodujo el núcleo y Grok verificó paridad del visor con Chrome. Aceptación técnica sintética, no histórica.

**Reglas previas a la implementación:** reutilizar HSI-02 para geometría,
los fractales confirmados y su linaje H4 para proponer referencias, y el replay,
SQLite y el visor existentes. No heredar el corredor D1 ni bajar umbrales.
Para adquirir autoridad se necesita un cierre continuo que supere un objetivo
conocido al abrir y un protector confirmado del mismo tramo. Una ruptura local,
mecha, toque o salto no adquieren autoridad. La transferencia requiere alcance,
dirección y evidencia nueva; queda prohibido el ascenso automático de interno
a externo. Sin vencimiento por edad. Reservas cerradas y sin producción.

### Pruebas obligatorias

| Situación | Comportamiento esperado |
|---|---|
| Mecha supera el nivel | Evidencia de interacción, no BOS automático |
| Cierre igual al nivel | No confirma ruptura |
| Ruptura interna | No cambia automáticamente el sesgo externo |
| Ruptura de protector externo | Evalúa transición estructural |
| Salto de apertura | Evento diferenciado |
| Nivel todavía desconocido | No puede acreditar BOS |
| Cruce repetido | No duplica el mismo evento estructural |

**Dependencia:** fases 1 y 2.

**Aceptación:** cada BOS o CHoCH debe poder justificarse mediante el nivel, su autoridad, la vela que lo rompe y la información disponible en ese momento.

### Fase 3 H4 — autoridad estructural experimental lista para revisión

**Continuidad.** Baseline `2fdb548`, 260 pruebas, ciclos aceptados 16/16 y
6/6 conservados. Consultados Engram, Graphify, bitácora y contratos. No se
modificó el motor D1; 518 cortes comparados con la base (259 por método)
dan la misma lectura D1. El flujo H4 de jerarquía sin la opción nueva conserva
exactamente sus 12.448 fotogramas y sus rupturas de referencia.

**Reutilización y cuellos de botella.** HSI-02 (`classify`) conserva la
geometría de vela; se añade `authority_h4` en la memoria existente como
consumidor de `trajectory` y `hierarchy_h4`. MSG V2 conserva el proyector,
el visor y SQLite; el visor no calcula señales. No se usa `eligible_breaks`
ni la expansión J6 como veredicto de autoridad: una expansión geométrica puede
ocurrir con salto de precio aun cuando las velas sean consecutivas. Un control
espejo lo reprodujo y el nuevo clasificador rechazó su acreditación.
El embudo HSI anterior se reprodujo: 1.554 cortes, 504 con corredor al abrir,
457 cierres dentro, 445 continuos dentro y 22 con dos pivotes de cada lado;
faltó corredor en 724 sin dirección principal y 326 con techo anterior al padre.
Resultado legado intacto: 2 BOS internos y 0 CHoCH. La variante nueva requiere
linaje H4, no que D1 ni el corredor legado autoricen cada tramo; no reduce umbrales.

**Contrato aplicado.** Confirmación y elegibilidad desde la apertura; ni
una mecha, ni un toque, ni un salto, ni un cruce local otorgan autoridad.
Una ruptura continua a favor de un tramo confirmado puede adquirir autoridad
interna o externa por separado. El protector es el otro extremo confirmado;
su ruptura es CHoCH y advertencia, nunca un giro confirmado. Un salto que
compromete al protector o una discontinuidad no verificada suspende en vez de
inventar un CHoCH. Retomar requiere estructura nueva, no revivir el mismo nivel.
La transferencia conserva alcance y dirección, exige objetivo más allá del
anterior y un cierre nuevo, y abandona el contexto interno anterior si se
reemplazó la referencia externa. No hay ascenso automático ni caducidad temporal.
Cada interacción deja geometría, rol y motivo; los eventos de autoridad apuntan
a la vela, el tramo, el nivel roto, el protector anterior y el nuevo si aplica.
BOS/CHoCH se dibujan como segmentos horizontales; protección vigente aparte.

**Comparación EUR/USD H4 en desarrollo** (2024 como contexto; 1.554 cierres de
2025 por variante; no hay selección por frecuencia ni calibración retrospectiva):

| Variante | BOS int. | CHoCH int. | BOS ext. | CHoCH ext. | Cruces locales | Cortes sin BOS/CHoCH | Transferencias int./ext. |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 15 | 5 | 28 | 8 | 92 | 1.499 | 5/18 |
| B | 15 | 5 | 28 | 8 | 92 | 1.499 | 5/18 |
| C | 10 | 2 | 31 | 13 | 110 | 1.499 | 3/18 |
| D | 9 | 4 | 36 | 13 | 95 | 1.493 | 2/23 |

A/B coincide. A/C discrepa en 76 cortes: 33 exclusivos de A, 33 de C,
7 de clase/alcance y 3 de nivel. A/D: 82 (32 exclusivos de A, 38 de D,
10 de clase/alcance y 2 de nivel). C/D: 24 (8 exclusivos de C, 14 de D,
2 de clase/alcance). No se detectó desacuerdo de dirección conservando
la misma clase en los cortes de intersección. C/D no prueba superioridad.
Hubo 2/2/4/2 cierres en conflicto que el motor no acreditó, y 28/28/13/12
cruces repetidos. Un control de desarrollo más estricto descartó reutilizar
como protector un objetivo ya roto en el mismo ámbito; C perdió un BOS interno.
Ninguna variante queda elegida.

**Verificación local.** 265 pruebas. 116 reconstrucciones de prefijos desde
OHLC (29 por variante, no 6.216 reejecuciones independientes), 12.448 cortes
proyectados y recuperados íntegramente al reabrir SQLite, sin referencias
sin resolver y con niveles de ruptura confirmados a la apertura. En Chromium,
44 cortes sintéticos (88 visitas), incluidos 68 controles de protección vigente
y 104 de extremos de segmentos, en ambos sentidos. Sin datos privados publicados.

```sh
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_LOCAL --authority --chrome EJECUTABLE_CHROMIUM
python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --authority FUENTE_SELLADA_2024_2025 SALIDA_PRIVADA_NUEVA
```

Recibo agregado local SHA-256
`21f681274e01aa0834cb2ce4e782b7216dbf4acfed8fc69795d91f45456a4cad`;
recibo de navegador SHA-256
`413057db433fcbdd1731209e21a9bcab9953f20de464fd47f42048ee382a0498`.
El revisor debe reproducir la prueba sintética, más un caso propio de salto
o de conflicto padre/hijo, y devolver salida, versión, hash y límites.
**Puerta A09 abierta**; ni la reproducción técnica ni la aceptación
metodológica histórica se han declarado. No se inicia bias ni momentum.
`OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`, reservas cerradas.


---

## Fase 4 — Bias, momentum y protección H4

**Objetivo:** convertir los eventos estructurales en una lectura persistente del mercado.

Quiero que H4 pueda responder en cualquier momento:

> Mi estructura externa es alcista. Actualmente desarrollo un retroceso interno bajista. Mi protector externo continúa vigente y todavía no existe evidencia suficiente para confirmar un cambio de dirección principal.

### Checklist

- [ ] Separar sesgo externo de interno.
- [ ] Separar momentum de sesgo.
- [ ] Registrar expansión y retroceso.
- [ ] Registrar transición estructural.
- [ ] Mantener niveles de protección.
- [ ] Registrar reemplazos de protectores.
- [ ] Identificar estados sin dirección suficiente.
- [ ] Conservar el último estado válido.
- [ ] Gestionar discontinuidades históricas.
- [ ] Justificar cada cambio de estado.
- [ ] Reconstruir la secuencia completa de cambios.

**Dependencia:** fase 3.

**Aceptación:** ningún cambio de bias puede aparecer sin una causa estructural identificable.

No se establecerá como objetivo conseguir un porcentaje mínimo de días alcistas o bajistas. Eso podría incentivar ajustes artificiales.

### Controles internos numerados (Fase 4)

- [x] B01 — Reproducir la regresión de A09 y registrar base, fuente sellada y reutilización.
- [x] B02 — Proyectar por carril autoridad, protector, dirección vigente y dirección recordada independiente. Probar alcista y bajista.
- [x] B03 — Derivar momentum estructural de expansión acreditada y fractales internos confirmados con ascendencia vigente, no de una media fija de velas. Un cambio geométrico no convierte el bias.
- [x] B04 — Separar retroceso, expansión, conflicto, neutralidad e indeterminación; definir neutralidad por evidencia, no como relleno cuando falten evidencias.
- [x] B05 — Persistir bias mientras conserve protección; CHoCH y discontinuidad detienen la acreditación, sin dar señal contraria. Probar reemplazo, suspensión, e inicio de autoridad por un BOS nuevo, nunca por simple regreso del precio.
- [x] B06 — Registrar el estado y sus causas como eventos tipados en MSG V2; reconstruir exactamente cada corte desde SQLite y comprobar que el overlay no cambie fases 1–3 ni D1.
- [x] B07 — Comparar A/B/C/D para EUR/USD usando 2024 de contexto y 2025 de desarrollo: prefijos OHLC recalculados, casos espejo, recuentos sin seleccionar variantes. Guardar recibos y hashes.
- [x] B08 — Verificación interna separada, regresión acumulada y publicación de evidencia reproducible. Las dudas metodológicas pasan a la auditoría consolidada; no se marca aceptación externa.

### Cadena continua de H4 (decisión del propietario, 19-dic-2026)

Desde A09 (base `d7cba2ac30d5b9ea54e7a5b1d1a301062b6f90b9`), cada fase 4–9 que pase sus controles internos entrega su salida a la siguiente sin esperar un dictamen externo. Cada fase conserva pruebas unitarias, integración, regresión, reconstrucción por prefijos, paridad y resultados de verificación interna del Espía. La Fase 10 reúne un solo paquete de revisión independiente. Las casillas de aceptación externa aplazadas se mantienen pendientes; ningún dictamen ni validación histórica se declara por anticipado. Sin consultas intermedias a Grok, sin cambios D1, sin abrir reservas, sin datos privados en GitHub y sin producción ni órdenes.

Reutilización preliminar: `authority_h4` de Fase 3 como fuente de acreditación y protección, `hierarchy_h4` como fuente de hechos geométricos, replay y resolución tipada MSG V2 como medios de reconstrucción. No se reutiliza el momentum de tres velas de `estado_mercado.py`: responde al precio reciente, no a un cambio de autoridad o una relación jerárquica. Graphify auditado en la revisión de código `36c54f1`; los commits posteriores al código son documentales.

### Fase 4 — Cierre técnico interno (19-dic-2026)

Candidato de código `9719c2fa84ec81912a14bf0584f41a5eb9a38200`; base A09 `d7cba2ac30d5b9ea54e7a5b1d1a301062b6f90b9`. **B01–B08: 8/8 internos. Aceptación metodológica independiente pendiente**, acumulada para Fase 10.

- Regresión base: 265/265. Regresión acumulada: 270/270. Los 12.448 cuadros de Fase 3 se conservaron al separar la nueva lectura. No se cambiaron el árbol operativo ni los flujos D1; `H4_READING` es explícitamente optativo.
- EUR/USD H4: 1.558 cortes de contexto 2024 y 1.554 de desarrollo 2025 por variante; 116 prefijos recreados desde OHLC (29 por variante), 12.448 cortes recuperados tras reapertura SQLite; cero referencias no resueltas. Chrome: 44 cortes sintéticos entre ambos sentidos, 88 visitas hacia delante/atrás y 704 comprobaciones de texto del tablero.
- Verificación interna del Espía: encontró y se corrigieron dos defectos. Un reemplazo externo nuevo no hereda el estado geométrico cerrado de su antecesor; un regreso dentro del objetivo extingue la expansión anterior sin retirar el sesgo ni reactivarse por otro cruce de precio sin BOS acreditado. Contrapruebas en alcista y bajista. La prueba espejo del estado no implica invariancia matemática de los detectores C/D a una reflexión aditiva del precio.
- La autoridad activa acredita sesgo; una suspensión lo deja indeterminado; CHoCH invalida el protector y lleva a transición, no a reversión acreditada. Impulsos opuestos se muestran como retroceso solo con anidamiento confirmado; conflicto y momentum desconocido son salidas válidas. Neutral es un tramo confirmado sin dirección acreditada, no un relleno para huecos.
- Duda metodológica abierta: alta frecuencia de autoridad vigente sin fase/momentum concluyentes. No ampliar cobertura ni elegir A/B/C/D por recuento. El Espía también detectó un fallo en el resolver ante una referencia de autoridad anterior pero existente; el replay generado no contiene ese caso, y **la prueba adversarial es obligatoria en Fase 5**.
- Recibo histórico SHA-256 `63ad95af9c67a1885d1ce9606cb167482f902400c2496ee89915a22bd635ccbf`; navegador `77e20007dc3eb7590f0bc1754269fc332b072116a2c37f36c223d62ba310dd33`. Graphify offline: 1631 nodos y 5034 enlaces en el JSON, SHA-256 `88452a717f4f1dd38537b8de05870ba36f6f1ff62b72949b22ac490a290497ac`, incluyendo `reading_h4`. No se publicaron velas ni recibos privados.

| Variante | Alcista | Bajista | Transición | Indeterminado | Momentum indeterminado |
| --- | ---: | ---: | ---: | ---: | ---: |
| A | 924 | 103 | 499 | 28 | 1113 |
| B | 924 | 103 | 499 | 28 | 1113 |
| C | 635 | 371 | 548 | 0 | 1156 |
| D | 567 | 517 | 470 | 0 | 1225 |

Reproducción en laboratorio, con destinos nuevos fuera de Git:

```sh
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --reading RECIBO_FASE3_DIR FUENTE_SELLADA_2024_2025 SALIDA_PRIVADA_NUEVA
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_NAVEGADOR --reading
```

Reservas cerradas; sin GitHub Actions, despliegue ni órdenes. Se habilita solo la Fase 5 en laboratorio.

---

## Fase 5 — Integración de H4 en MSG V2

**Objetivo:** que H4 recuerde su historia estructural completa.

MSG V2 debe permitirnos recuperar no solamente el último estado, sino también cómo llegamos hasta él.

```text
Fractal confirmado
       │
       ├── pertenece a → estructura interna
       │
       ├── protege → movimiento H4
       │
       ├── relacionado con → BOS
       │
       ├── origina → nuevo estado
       │
       └── reemplazado por → otro protector
```

### Checklist

- [ ] Inspeccionar el esquema MSG V2 vigente.
- [ ] Reutilizar los identificadores existentes.
- [ ] Registrar eventos H4.
- [ ] Registrar objetos estructurales H4.
- [ ] Vincular eventos con velas.
- [ ] Vincular fractales con estructuras.
- [ ] Registrar relaciones de autoridad.
- [ ] Registrar relaciones padre-hijo.
- [ ] Registrar suspensiones y reemplazos.
- [ ] Registrar invalidaciones.
- [ ] Incorporar referencias al contexto D1.
- [ ] Verificar integridad referencial.
- [ ] Verificar ausencia de referencias futuras.
- [ ] Reconstruir estados desde el grafo.
- [ ] Extender el inspector visual existente.

**Dependencia:** fases 1–4. El esquema y las pruebas de integridad pueden adelantarse desde la fase 0.

**Aceptación:** reconstrucción determinista de cualquier estado H4 del periodo autorizado, sin depender de información posterior al corte.

### Controles internos de integración (Fase 5)

- [x] G01 — Auditar esquema, visor y almacén existentes; conservar identificadores de Fases 1–4.
- [x] G02 — Validar referencias de lectura a autoridad vigente, protector y lectura anterior. Rechazar referencias válidas pero obsoletas, así como un sesgo alterado, sin cambiar la evidencia aceptada.
- [x] G03 — Reconstruir la lectura usando únicamente los eventos inmutables recuperados de SQLite; comprobar equivalencia contra el tablero y el motor, incluso hacia atrás.
- [x] G04 — En el mismo visor, mostrar los enlaces de causa, autoridad interna/externa, fase y protección. El navegador muestra el resultado; no deduce estructura.
- [x] G05 — Control interno del Espía, regresión, reconstrucción por prefijos, verificación histórica y visual con recibos reproducibles. La referencia multitemporal D1 se registra como dependencia de Fase 7; se conserva su metodología y nunca se inventa ese enlace. Aceptación externa diferida.

### Fase 5 — Cierre técnico interno de MSG V2 (19-dic-2026)

**G01–G05 verificados internamente.** Base de Fase 4 `36dba1a505b74cf71224b27ba3df4cfdf36b68aa`; código `fcc5bbc2de2c9a006a1e97b7feb6ee08215cb997`. Se reutilizan visor, esquema y SQLite, sin alterar los 12.448 cuadros históricos de Fase 4: mismo SHA-256 de la base `20ed13922a6a5a24ab619e999f3626ee93f50790c09d611dd0e37264b370a86e`. Se reconstruyó la lectura desde nodos y enlaces sin confiar en el tablero; 116 prefijos OHLC recalculados. El navegador dibujó los dos sentidos: 44 cortes, 88 visitas, 704 comprobaciones de tablero y 28 comprobaciones del inspector (vela causal o lectura previa).

272/272 regresiones. Verificación interna del Espía: 30 cortes sintéticos en dos sentidos; encontró y confirmó correcciones para referencias con tipo no válido, momentum o fase inválida, conflicto inconsistente y lectura ausente al iniciar o cambiar autoridad. Se rechaza apuntar a un protector desactualizado o falsear la dirección acreditada. La paridad valida datos, no la exactitud metodológica del momentum. La conexión real a D1 queda en su fase existente (7); no se inventó un enlace ni se cambió D1.

Recibos histórico `63ad95af9c67a1885d1ce9606cb167482f902400c2496ee89915a22bd635ccbf` y Chrome `165962be3dbf343056f2d244d3d6029ea21dc24ad3f29710d8eac99a4d18d66d`. Graphify offline de código: 1639 nodos, 5058 enlaces en JSON, SHA-256 `5e34384a016d63cc19e885579319c1095e0270be3c9d8a7c73378fa22f70b902`. Reproducción con los comandos `--reading` de Fase 4 en directorios nuevos. Sigue Fase 6. La aceptación independiente sigue diferida al paquete final. Reservas cerradas. Sin producción, órdenes ni publicación de datos privados.

---

## Fase 6 — FVG y zonas de interés estructural

**Objetivo:** identificar zonas H4 y entender su relación con la estructura.

Un FVG no debe aparecer únicamente porque tres velas forman un desequilibrio. Primero se registra su geometría y después se determina qué relevancia estructural tiene.

| Información | Registro esperado |
|---|---|
| Precio superior | Límite de la zona |
| Precio inferior | Límite de la zona |
| Temporalidad | H4 |
| Nacimiento | Vela de confirmación |
| Dirección | Alcista o bajista |
| Movimiento asociado | Identidad del impulso |
| BOS relacionado | Si existe evidencia |
| Alcance | Interno, externo o indeterminado |
| Estado | Vigente, mitigado, invalidado |
| Historia | Interacciones cronológicas |

### Checklist

- [ ] Auditar detector FVG existente.
- [ ] Reutilizar geometría causal.
- [ ] Vincular FVG con fractales.
- [ ] Vincular FVG con impulsos.
- [ ] Vincular FVG con BOS cuando corresponda.
- [ ] Diferenciar zonas internas y externas.
- [ ] Registrar mitigaciones.
- [ ] Registrar invalidaciones.
- [ ] Conservar zonas históricas en MSG V2.
- [ ] Dibujar rectángulos con límites de precio.
- [ ] Verificar representación en replay.

**Dependencia:** fases 3 y 5.

**Aceptación:** cada zona tiene identidad, geometría, vigencia e historia reproducible. No se convierte automáticamente en una oportunidad operativa.

### Controles internos de zonas (Fase 6)

- [x] Z01 — Reusar `lectura_fvg.fvg_events` y el renderizador `ICTGeometry`; no crear otro detector ni otra forma. Solo tres velas consecutivas cerradas.
- [x] Z02 — Identidad inmutable y dos límites exactos. Enlazar la vela inicial, intermedia y de confirmación. Relevancia estructural y elegibilidad de POI separadas: vincular a BOS compatible con evidencia directa en el mismo cierre, a su movimiento y pivotes cuando estén acreditados, o dejar alcance indeterminado explícitamente.
- [x] Z03 — Ciclo incremental de toque, mitad, mitigación, invalidación y discontinuidad no resuelta. No deducir un recorrido intravela sobre un salto. Casos espejo y exactitud en toques de borde.
- [x] Z04 — MSG V2 y replay preservan la geometría, la historia y los rectángulos desde el cierre de nacimiento; verificación en navegador y almacenamiento.
- [x] Z05 — Comparación A/B/C/D en el mismo periodo autorizado, prefijos, regresión y contrapruebas internas. Sin señales operativas; dictamen externo diferido.

### Fase 6 — Cierre técnico interno de FVG/POI (19-dic-2026)

**Z01–Z05 verificados internamente.** Base `06337c5d04060dd96ab1105f8a90eb6991077cf1`; código `83d64d0acc924ef1f2cbeb727c1e6c52875a392e`. Se conservan el detector de tres velas y la geometría rectangular del proyecto; la capa H4 no interpreta un salto de precio como desequilibrio continuo ni declara ejecución de una orden. Se registran nacimiento, toque, mitad, mitigación, invalidación y suspensión, sin alterar las rupturas, jerarquías o protección existentes. La condición de POI candidato requiere alcance acreditado por un BOS compatible en el mismo cierre, con tramo y pivotes identificables; sin evidencia el alcance queda indeterminado. No hay requisito de forzar vínculos.

276 regresiones, 116 prefijos de OHLC y 12.448 cortes privados recuperados desde SQLite. Chrome: 44 cortes sintéticos de dos sentidos, 88 visitas, 80 visitas con rectángulos positivos, sin zona antes del nacimiento. Verificación interna del Espía: 48 prefijos espejo, recuperación tras tres duraciones de interrupción, cierres previos de duración variable y controles con precio o vínculo al BOS manipulado. Detectó y se corrigieron el salto puro de precio con hora continua y la pérdida de referencia estructural conservando falso POI.

| Variante | Nace sin alcance probado | Interno | Externo |
| --- | ---: | ---: | ---: |
| A | 298 | 4 | 7 |
| B | 298 | 4 | 7 |
| C | 302 | 1 | 6 |
| D | 300 | 1 | 8 |

Recibos histórico `edf39f968b722d7f98c3496832d746f174a5dd942be9dc37fc8c58d2f4a74d3e` y Chrome `76e51dca8df287db6d4171623384ba10208052f0fa20513705adc9414fa8874c`; Graphify offline `9ab8f7f7ebcf517a1d1ebdda08e3061422ef081449d12eab80dcba4337d25045`. Reproducción: `replay_fractal_h4.py --zones FASE3_DIR FUENTE_SELLADA SALIDA_NUEVA` y `MSG_V2/autoprueba_paridad_h4.py SALIDA_NAVEGADOR --zones`. Sin datos privados publicados. Las zonas son observaciones, no señales de entrada. Se abre solo Fase 7; D1 y las reservas siguen intactos.

---

## Fase 7 — Comunicación D1 → H4

**Objetivo:** recibir contexto superior sin contaminar la estructura propia.

H4 debe manejar tres conceptos diferentes:

| Concepto | Ejemplo |
|---|---|
| Contexto D1 | Alcista |
| Estructura externa H4 | Bajista |
| Relación multitemporal | Contraria al contexto superior |

Los tres pueden ser correctos simultáneamente.

### Checklist

- [ ] Recuperar el contrato multitemporal existente.
- [ ] Consumir únicamente estados D1 disponibles al corte.
- [ ] Registrar versión del candidato D1.
- [ ] Identificar el contexto como provisional.
- [ ] Separar dirección D1 de dirección H4.
- [ ] Registrar alineación y oposición.
- [ ] Gestionar D1 indeterminado.
- [ ] Gestionar ausencia de contexto D1.
- [ ] Verificar que D1 no modifica los fractales H4.
- [ ] Verificar que D1 no modifica los BOS H4.
- [ ] Comparar H4 con y sin contexto D1.

**Dependencia:** contrato D1 existente y fases 4–5.

**Aceptación:** eliminar o cambiar el contexto D1 en una prueba controlada no debe alterar la estructura geométrica ni los eventos propios de H4.

La interpretación de alineación multitemporal sí podrá cambiar.

### Controles internos del contexto superior (Fase 7)

- [x] C01 — Consumir la memoria D1 C2 ya sellada, por símbolo, identidad, método, disponibilidad y fuente. Sin recalcular ni modificar D1; todos los valores se rotulan provisionales.
- [x] C02 — Elegir independientemente el D1 conocido al abrir H4 y el conocido al cerrar. Al cierre simultáneo, el D1 nuevo solamente pertenece al enlace de cierre. Si falta evidencia, conservar nulos y estado distinto de neutral.
- [x] C03 — Adjuntar al MSG V2 del mismo H4 una referencia con procedencia y lectura de alineación/oposición. No copiar toda la gráfica ni confundir la anotación D1 con la autoridad H4.
- [x] C04 — Comparar H4 con y sin contexto y con contexto modificado en pruebas sintéticas. Deben preservarse fractales, rupturas, niveles, zonas y lecturas H4. Validar prefijos, replay, SQLite, navegador y regresión.
- [x] C05 — Verificación interna, evidencia versionada y dudas pendientes. No resolver ni certificar la jerarquía de D1 en esta fase.

### Fase 7 — Cierre técnico interno de D1 → H4 (19-dic-2026)

**C01–C05 verificados internamente.** Base `f3281e236c4e60d6be00a3932b0972b257cbdba6`. Código `68d69c086bdedf39a125ba23b94de6d0adc1aa26`. Se adjunta únicamente la memoria D1 C2 sellada, por referencia original, método y SHA-256 de origen; no se recalcula D1 ni se le atribuye autoridad sobre H4. La salida D1 se rotula provisional: momentum ausente se conserva nulo, y el blanco en el conocimiento no significa neutral. En 518 cierres simultáneos por variante, el D1 nuevo se conoce al cierre de H4, no en su apertura.

280 regresiones; 116 prefijos recreados, los 12.448 cuadros de H4 idénticos con/sin contexto fuera de la anotación. La versión reforzada volvió a proyectarlos y coincidió exactamente con SQLite. Chrome: 44 cortes sintéticos y 968 campos visuales comparados. Espía interno: 528 comparaciones positivas y 14 controles inválidos rechazados por dirección; se detectaron y corrigieron omisión de contexto D1 conocido, inconsistencia bajo un mismo ID, declaración de procedencia inválida y fuentes futuras, entre otros defectos.

| Variante | Alineado | Opuesto | D1 indeterminado | H4 indeterminado |
| --- | ---: | ---: | ---: | ---: |
| A | 346 | 74 | 1020 | 114 |
| B | 346 | 74 | 1020 | 114 |
| C | 337 | 55 | 1020 | 142 |
| D | 328 | 55 | 1020 | 151 |

Recibos histórico `69e728b3db6f1da7e293a7ea917843a19ade914f81585a05e15246b35e2f04b2`, paridad del refuerzo `95885debc3d61bbd22a14a278bbc8c35b31d87230c12abce3a4feaa5ef33f5f4`, navegador `4350f28d97e51b0eca0a4166e3a86d76a5b500ff0e15f51f05a50e9e4453dbaf`. Graphify offline `a571a4b308e4701b7fec15b3a443fcdb92be93f3cf9fb754dd3fa1fe15c9c92c`. Reproducción con `replay_fractal_h4.py --context-d1 FASE3_DIR FUENTE_SELLADA SALIDA` y `MSG_V2/autoprueba_paridad_h4.py SALIDA --context-d1`. D1 no certificado, reservas cerradas, sin órdenes, despliegue ni publicación privada. Se habilita Fase 8.

---

## Fase 8 — Replay estructural H4

**Objetivo:** viajar a cualquier cierre H4 y recuperar exactamente lo que el sistema sabía entonces.

### Checklist

- [ ] Ampliar el replay existente.
- [ ] Cargar contexto inicial autorizado.
- [ ] Avanzar vela por vela.
- [ ] Mostrar fractales conocidos.
- [ ] Mostrar BOS y CHoCH como líneas.
- [ ] Mostrar FVG como rectángulos.
- [ ] Mostrar protectores internos y externos.
- [ ] Mostrar bias y momentum separados.
- [ ] Mostrar contexto D1 disponible.
- [ ] Consultar historia MSG V2.
- [ ] Verificar paridad motor–grafo–visor.
- [ ] Verificar reproducción por prefijos.
- [ ] Verificar navegación hacia atrás.
- [ ] Impedir aparición anticipada de eventos.

**Dependencia:** fases 1–7.

**Aceptación:** el estado obtenido mediante replay, reconstrucción del grafo y procesamiento del prefijo debe coincidir.

### Controles internos del replay consolidado (Fase 8)

- [x] R01 — Mantener una sola proyección MSG V2. Probar recuperación causal desde el origen y reabrir SQLite en las cuatro variantes autorizadas sin recalcular el pasado ni alterar D1.
- [x] R02 — Verificar en Chromium real cambio de variante, avance/retroceso y cortes compartidos con fixtures A/B/C/D; inspeccionar marcadores, rupturas, niveles, FVG y tablero por separado.
- [x] R03 — Comprobar ausencia de evidencia futura, paridad de proyección con SQLite y estado correcto tras reinicio y navegación inversa. Publicar comandos y recibos; verificación interna separada y aceptación externa diferida.

### Fase 8 — Cierre técnico interno del replay consolidado (19-dic-2026)

**R01–R03 verificados internamente.** Base `4b4702c57381e0b3b78138cc3295080209199fef`, código `3e5ee241d506d24bf4d457bb4fa5de5585345e69`. Ningún modelo ni dato se modificó. Se reutilizan 12.448 cortes reabiertos desde SQLite y 116 reconstrucciones desde prefijos OHLC del mismo artefacto sellado de Fase 7. Chromium real admitió el archivo histórico privado de 89,801,809 bytes con el mismo flujo de carga del visor, y verificó 16 cortes representativos (inicio, contexto, desarrollo y final en A/B/C/D) mediante grafo y tablero. El límite anterior de 50 MB impedía abrirlo; el selector local admite hasta 128 MB. El servidor de prueba solo escucha en loopback, no expone archivos; su transporte de prueba no cambia el CSP del visor entregado.

En sintético: 352 visitas con cambios de variante hacia adelante/atrás en ambos sentidos, además de las 88 visitas focales del método C. Paridad de nodos, aristas, marcadores, protecciones, zonas, segmentos y tablero; reinicio y rechazo de nodos futuros. No se cambia a una variante si todavía no posee un corte conocido. Verificación interna del Espía por ejecución de los manejadores reales en Node: tres cambios válidos/causales, una variante sin cortes, y umbral de archivo en tres límites; no es un dictamen externo. Regresión: 280 pruebas locales.

Recibos privados `b809e56a6f8b37c3562487d5217d54daf37e9c66042ef25f8c171b19ef1701da` y sintético `e14907b26d5f92932b0c83a6672fab73fb27f097950405ddcf45621b0597475d`. Graphify offline `8fe4185ab8b59fd698f7e8069d01760c1ca39c6d6759fe35d9ea577729445ad1`. Comandos del mismo guion `MSG_V2/autoprueba_paridad_h4.py SALIDA --complete` y `MSG_V2/autoprueba_paridad_h4.py SALIDA_LOCAL --private-smoke REPLAY_SELLADO_DIR`. La inspección visual histórica es muestral; no certifica la interpretación del mercado. Se habilita Fase 9. Reservas cerradas, sin órdenes ni producción.

---

## Fase 9 — Entrega estructural H4 → H1

**Objetivo:** preparar el siguiente eslabón de la fábrica sin comenzar todavía el desarrollo estructural de H1.

H4 entregará información sobre el mercado, no instrucciones de compra o venta.

| Información transmitida | Contenido |
|---|---|
| Bias externo | Dirección principal H4 |
| Bias interno | Dirección subordinada |
| Momentum | Estado del movimiento |
| Protección | Niveles activos |
| Objetivos estructurales | Extremos conocidos |
| FVG y POI | Zonas y vigencia |
| Contexto D1 | Referencia provisional |
| MSG V2 | Identidades y relaciones |
| Corte temporal | Momento de disponibilidad |
| Estado de validación | Experimental o aceptado |

### Checklist

- [ ] Adaptar el contrato de salida existente.
- [ ] Incluir identidad y temporalidad de cada objeto.
- [ ] Incluir estado de validación.
- [ ] Incluir contexto D1 separado.
- [ ] Incluir relaciones estructurales.
- [ ] Impedir referencias futuras.
- [ ] Verificar consumo mediante pruebas aisladas.
- [ ] No modificar el detector estructural H1.

**Dependencia:** fases 4–8.

**Aceptación:** H1 puede recibir el estado H4 sin confundirlo con su propia estructura.

### Controles internos de entrega H4 a H1 (Fase 9)

- [x] H01 — Extender el contrato existente de proyección con una entrega únicamente informativa de H4, identificada por símbolo, variante, corte H1, tipo de consulta y versión experimental.
- [x] H02 — Recuperar el último cierre H4 disponible desde MSG V2; incluir sesgo, estructura interna, momentum, protección, objetivos, zonas vigentes, contexto D1 provisional e identidades de evidencia. Sin deducir un sesgo H1 ni órdenes.
- [x] H03 — Verificar nulos y referencias causales antes/al/después de un cierre H4, cortes H1 históricos autorizados, recomputación de prefijos, paridad con replay y regresión. Verificación interna; aceptación independiente diferida.

### Fase 9 — Cierre técnico interno de la entrega H4 → H1 (19-dic-2026)

**H01–H03 verificados internamente.** Base `7d638fbfd4fb325ea88e74454fe054bb2e3c3781`, código `d10fde8f728cce9780ec6ae9bfb5a0d58bde0cd5`. H1 recibe únicamente la foto más reciente de H4 a su momento de consulta, sin modificar el detector de H1. El contrato indica símbolo, variante, fuente, corte, consulta de apertura/cierre, sesgo y momentum H4, protección, objetivos, POI vigentes y D1 provisional. El contexto todavía no conocido permanece nulo. Sin ejecución de órdenes.

Se probaron 12.428 consultas H1 de desarrollo 2025 (apertura y cierre de 6.214 velas H1) por variante: 49.712 devoluciones totales, 84 reconstrucciones de prefijo; tiempos y objetos coinciden con SQLite. Verificación interna del Espía: 704 consultas sintéticas, control de zona inválida retirada al cierre, símbolo y variante ajenos rechazados, y defecto de lista H4 desordenada corregido y reproducido en ambos sentidos. 282 regresiones acumuladas. No se modifica la estrategia ni se infiere un sesgo H1.

Recibo SHA-256 `8b8a3518c38a3d1735c5da20ba26258f4b1d609e3bc2f29f5df6d61645511739`; Graphify offline `3b8de7f9963d047078f80eed527804cfd87e96e2de187b981e78feff108975f0`. Reproducción: `replay_fractal_h4.py --handoff REPLAY_SELLADO_DIR FUENTE_SELLADA_2024_2025 SALIDA_LOCAL_NUEVA`. Se prepara el paquete único de Fase 10, sin contactar al revisor. Reservas y producción intactas.

---

## Fase 10 — Auditoría independiente y cierre del candidato H4

**Objetivo:** demostrar que H4 interpreta correctamente la estructura, no solamente que el código funciona.

### Checklist

- [ ] Ejecutar regresión completa.
- [ ] Verificar que D1 permanece intacto.
- [ ] Preparar fichas ciegas H4.
- [ ] Separar respuestas del motor de evidencia OHLC.
- [ ] Incluir casos alcistas y bajistas.
- [ ] Incluir estructuras internas contrarias.
- [ ] Incluir cambios de protección.
- [ ] Incluir BOS y CHoCH ambiguos.
- [ ] Incluir casos sin dirección.
- [ ] Obtener revisión independiente elegible.
- [ ] Contrastar desacuerdos.
- [ ] Documentar resultados negativos.
- [ ] Congelar candidato cuando cumpla los criterios.
- [ ] Actualizar Engram, bitácora y Graphify.
- [ ] Actualizar el checklist maestro.
- [ ] Mantener reservas cerradas.

**Aceptación:** la paridad técnica, la causalidad y la interpretación estructural deben evaluarse por separado.

Superar todas las pruebas unitarias no equivale automáticamente a conseguir una lectura correcta del mercado.

---

# 7. Protocolo de datos

Mantendremos la metodología acumulada de D1.

| Periodo | Utilización |
|---|---|
| 2019–2023 | 🔒 Reserva cerrada |
| 2012–2018 | ForexClub H4 de cinco pares, sólo ampliación del contraste de anclas; autorizado por Rubén el 20-dic-2026, 08:51 Ecuador |
| 2024 | Contexto inicial y calibración autorizada |
| 2025 | Desarrollo y replay causal |
| 2026 | 🔒 Reserva cerrada |

Propongo comenzar con EUR/USD, utilizando el mismo contexto histórico del piloto existente. Después podremos contrastar la metodología H4 con los cinco pares históricos ya descargados, exclusivamente dentro de las particiones autorizadas.

No se necesita volver a descargar todo el histórico ni crear otro almacén de velas.

---

# 8. Panel de seguimiento

Este panel representa el estado inicial del nuevo alcance H4. No significa que los componentes existentes estén sin desarrollar; significa que todavía no han sido aceptados específicamente bajo los criterios de este plan.

| Fase | Estado | Dependencia |
|---|---|---|
| 0. Auditoría | 🟡 En curso | Ninguna |
| 1. Fractales dinámicos | ⚪ Pendiente | F0 |
| 2. Jerarquía estructural | ⚪ Pendiente | F1 |
| 3. BOS y CHoCH | ⚪ Pendiente | F1–F2 |
| 4. Bias y momentum | ⚪ Pendiente | F3 |
| 5. MSG V2 | 🟡 Base reutilizable | F1–F4 |
| 6. FVG y POI | 🟡 Base reutilizable | F3–F5 |
| 7. Contexto D1 | ⚪ Pendiente | F4–F5 |
| 8. Replay | 🟡 Base reutilizable | F1–F7 |
| 9. Entrega a H1 | ⚪ Pendiente | F4–F8 |
| 10. Aceptación independiente | ⚪ Pendiente | Todas |

---

# 9. Reglas de dirección técnica

Durante este desarrollo mantendremos las siguientes condiciones:

| Regla | Aplicación |
|---|---|
| Continuidad acumulativa | Obligatoria |
| Reutilización antes de creación | Obligatoria |
| GitHub `main` | Fuente de verdad |
| Nuevo laboratorio | No |
| Nuevo motor | No |
| Nuevo grafo | No |
| Nuevo plan maestro | No |
| Modificar criterios D1 | No |
| Abrir reservas | No |
| GitHub Actions | No |
| Producción | No |
| Órdenes | No |
| Investigación y replay | Permitidos |
| Ajustes para aumentar artificialmente señales | No |

---

## 10. Mi primera prioridad como director técnico

🎯 **Investigar por qué H4 solamente detectó dos BOS internos y ningún CHoCH interno en el experimento HSI-03.**

Antes de mejorar el detector, necesitamos saber dónde se pierde la información:

```text
Velas H4
   ↓
Fractales candidatos
   ↓
Fractales confirmados
   ↓
Fractales admitidos
   ↓
Niveles con autoridad
   ↓
Interacciones con niveles
   ↓
Rupturas geométricas
   ↓
BOS / CHoCH estructurales
```

Auditaremos ese recorrido para determinar si el problema está en la geometría, la selección de fractales, el corredor, la autoridad o la clasificación final.

No repetiremos la investigación D1. Aprovecharemos sus herramientas y sus lecciones para estudiar específicamente H4.

**Estado de esta entrega:** plan técnico preparado y auditoría documental inicial realizada. No he modificado GitHub, ejecutado pruebas nuevas, actualizado los checklists originales ni abierto las reservas. Queda pendiente completar la inspección directa de Graphify, la bitácora y el código antes de comenzar la implementación.

Nuestro objetivo final no es que H4 produzca muchas señales. Es que **H4 comprenda su propia estructura, recuerde su historia y pueda explicar cada cambio que detecta**, preparando una base fiable para el futuro desarrollo de H1.

## H4 — Fase 2: jerarquía, contención, expansión y retroceso

Alcance exclusivo de laboratorio EUR/USD H4: 2024 contexto, 2025 desarrollo; A/B/C/D por separado, sin recalibración a resultados. No se concede autoridad ni sesgo por geometría. Reservas, D1 y producción intactos.

- [x] J1. Main y regresión basal; cotejar Engram, bitácora, Graphify y dependencias vigentes; conservar el ciclo 16/16.
- [x] J2. Reproducir HSI-03 con 1.554 cierres; contabilizar admisión de pivotes y todos los primeros motivos de descarte por cierre hasta BOS/CHoCH, más pruebas contrafactuales no certificadas.
- [x] J3. Probar contención causal con extremos confirmados, referencia padre conocida al abrir, inclusión estricta y linaje inmutable. Distinguir contacto, expansión por cierre, retroceso contenido, invalidación y ausencia de evidencia. Sin ascenso por tamaño ni por ruptura interna.
- [x] J4. Integrar los hechos al MSG V2 existente con referencias tipadas, vista y archivo de replay; conservar BOS/CHoCH como líneas y FVG como áreas.
- [x] J5. Comparar A/B/C/D: conteos, motivos de abstención, potencial de autoridad, desacuerdos y referencias no resueltas. Verificar que el estado en cada prefijo coincida, no se modifique el pasado y no se exponga información futura. Conservar regresión D1.
- [ ] J6. Revisión técnica independiente de relaciones y casos límite. No autocompletar la casilla; mantener pendiente de dictamen.


**Límites heredados.** Graphify anterior a este paquete estaba anclado en `7c470c5c`; el índice se refrescó offline con código rastreado de `9df3d4b` antes de implementar (174 fuentes, 2.964 nodos, 7.727 aristas). D5 anterior fue revisión separada de 14 pruebas focales y dos contrapruebas, no reproducción independiente de los 6.216 prefijos históricos. Los 16/16 siguen limitados al ciclo de vida; la jerarquía D1 sigue pendiente y no es una entrada para esta regla H4. El antiguo recibo de Chromium H4 no verificaba el cambio de modo: el script inició ambos casos en histórico. Las nuevas pruebas cambian explícitamente a activo y de vuelta al histórico, con recibos diferenciados; esto corrige cobertura, no un defecto demostrado del motor.
### Resultado técnico de laboratorio: EUR/USD H4, 19 de diciembre de 2026

**HSI-03 reproducido:** 1.554 cierres → 504 con corredor conocido → 457 con cierre dentro → 445 continuos dentro → 182 con al menos un extremo confirmado por lado → 22 con dos por lado → 2 BOS y 0 CHoCH. Los 22 describen un requisito para inicializar dirección, no un denominador universal para BOS de continuación. El inventario de geometría micro tuvo 598 confirmaciones en 2025; por el momento de procesamiento a la apertura, la admisión tuvo su propio denominador (597 consumidos): 274 admitidos, 274 sin padre previo y 49 de origen anterior al padre. Antes de clasificar se observaron 92 salidas de la cola por capacidad y 96 cambios del padre al cierre; son recuentos no excluyentes. El HSI-03 previo no registraba nacimientos provisionales y no se les imputó una cifra. La tabla de candidatos abajo proviene del ciclo A/B/C/D, no de ese embudo anterior.

- **Disponibilidad del corredor, por cierre:** `CAP_PREDATES_PARENT` 326, `CORRIDOR_AVAILABLE` 504, `PRINCIPAL_NO_DIRECTION` 724.
- **Primer motivo terminal por cierre (suman 1.554):** `ACTIVE_ANCHOR_OUTSIDE` 1, `ACTIVE_SCOPE_SUSPENDED_OUTSIDE_OR_NO_CORRIDOR` 1, `BOS_EVENT` 2, `CLOSE_OUTSIDE_CORRIDOR` 46, `INTERACTION_INSUFFICIENT` 1, `INTERACTION_NO_INTERACTION` 10, `INTERACTION_NO_NEW_CROSS` 7, `INTERACTION_WICK_CROSS` 1, `MISSING_OPPOSITE_OR_SAME_SIDE_CONFIRMED_IN_RANGE` 269, `NEED_TWO_CONFIRMED_PER_SIDE` 164, `NO_CORRIDOR` 1050, `PAIR_DOES_NOT_DEFINE_DIRECTION` 2.
- **Hipótesis descartada como criterio de selección:** bajar o subir la escala interna no elimina el cuello de botella del corredor. Controles congelados sin escoger por cantidad: ratio 0,375 → 627 confirmaciones, 3 BOS/0 CHoCH; ratio 0,625 → 560 confirmaciones, 2 BOS/0 CHoCH. Ambos conservan 504 corredores.
- **Regla provisional a auditar:** emparejar dos extremos opuestos confirmados; un padre debe haberse conocido antes del origen del tramo hijo y contenerlo estrictamente por precio. Ante varios padres elegibles, primero profundidad y luego menor amplitud/fecha/ID para la relación geométrica, no para autoridad. Sentido opuesto dentro del padre = retroceso; mismo sentido = interno. El límite tocado no equivale a contención estricta. Expansión requiere cruzar por cierre un objetivo previo en continuidad; un salto no cuenta. Un posterior extremo confirmado en el mismo sentido puede anotar un posible reemplazo, no otorgarlo. Invalidación o reapertura comprometida corta la referencia sin reescribir el historial. La pausa sin evidencia se registra como tal. No se infiere sesgo.

| Variante | Candidatos | Confirmados | Clasificados | Sin clasificar | Internos | Retrocesos | Expansiones | Posibles reemplazos externos | Profundidad máxima |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 1085 | 359 | 150 | 209 | 35 | 37 | 40 | 37 | 3 |
| B | 1085 | 359 | 150 | 209 | 35 | 37 | 40 | 37 | 3 |
| C | 1823 | 414 | 183 | 231 | 42 | 41 | 46 | 44 | 2 |
| D | 1751 | 386 | 168 | 218 | 34 | 34 | 45 | 43 | 2 |

Desacuerdos de tipo de hechos emitidos por corte: `A/B` 0, `A/C` 721, `A/D` 702, `B/C` 721, `B/D` 702, `C/D` 148. No equivalen a un error, ni el número de relaciones a calidad estructural. Cada variante registró abstenciones por motivo (incluidos toque, padre posterior al origen, solapamiento no demostrado o extremo contrario ausente tras invalidación). Cero referencias técnicas sin resolver, cero autoridad concedida y 6.216 prefijos H4 reconstruidos sin diferencias. Se reabrió SQLite y coincidieron los 12.448 cortes completos. Ciclo H4 de Fase 1 idéntico en sus 12.448 cortes; HSI D1 idéntico en sus 518 cierres, sin modificar su metodología. Regresión: 259 pruebas. Chromium: 17 comprobaciones por modo H4 y 25 D1; histórico y activo ejercitados por separado, sin dar autoridad a un candidato. Sin modificación de segmentos BOS/CHoCH ni de la geometría FVG.

Reproducción: `python -B -X utf8 10_LABORATORIO/Experimentos/replay_fractal_h4.py --hierarchy GRAFO_DESARROLLO_SELLADO DIRECTORIO_LOCAL_NUEVO`. Recibo privado SHA-256 `9ab68617fecd92452bc0407da7ac9796df595732d0621440cbe2f62e2a07860b`. Sin velas privadas en GitHub. **J6 pendiente de una revisión independiente específica de esta jerarquía.** No se eligió variante ni se inició otro objetivo. Reservas 2019–2023 y 2026 selladas; sin órdenes ni producción.

### J6 — Dictamen del Espía y corrección de MSG V2

El ChatGPT temporal sin personalización confirmó la huella SHA-256
`f2d92aeb3eedc6d424b8437c204a4dbc288db0f5c37f61d9db4c035c08942a76` del
paquete público de `6209018`: 22 pruebas aprobadas y siete prefijos sintéticos
idénticos. Su caso J6-F01 mostró que un evento con origen alterado conservaba
una arista padre: el proyector cotejaba la apertura de la vela de emisión,
no el inicio del tramo. El productor nominal no generó ese enlace incorrecto.

Corrección local: MSG V2 coteja la identidad y el origen con el pivote final
y la disponibilidad del padre con el origen del pivote inicial. Conserva la
apertura de la vela para las fases y valida el testigo de expansión por separado.
La regresión cubre ambas direcciones, origen alterado y padre tardío.
Pasaron **260 pruebas locales** y los **12.448 fotogramas** de proyección
2024–2025 (A/B/C/D, 3.112 por variante) coincidieron exactamente con el replay
previo; esta última es una comprobación local, no un nuevo dictamen independiente.
No se cambió D1, el detector H4 ni la política de autoridad.

**J6 sigue abierta**: falta verificar la corrección en una revisión separada
y demostrar allí el flujo detector–grafo–replay con OHLC sintético consistente,
reapertura real de SQLite y paridad del visor. El Espía no ejecutó esos controles
ni los 6.216 prefijos históricos en su entorno. Reservas cerradas; sin órdenes
ni activación.

### J6 — Segunda ejecución del Espía

Sobre `648fd40442c9114a3a01d2d76df38596669955b2`, verificó el SHA-256
`c57c09ebce5aaf7d1f0821f8d806a8cba713bcdd78011814b995d9c50218a21c`
del paquete público, ejecutó 23/23 pruebas focales y reprodujo J6-F01 en
ambas direcciones: dos aristas legítimas conservadas y cuatro incorrectas
rechazadas con motivo explícito. **J6-F01 cerrado.**

En dos series de 22 velas OHLC sintéticas, método C, escala 0,015, ejecutó
el detector y la proyección sin inyectar pivotes. Por dirección: 9 fractales
confirmados, 2 referencias externas, 1 interno anidado, 1 retroceso,
3 invalidaciones, 104 nodos, 196 aristas y cero referencias sin resolver.
Usó `persist_frames` y, tras cerrar y reabrir archivos SQLite reales,
`reconstruct` coincidió exactamente en 44/44 cortes. No probó un reinicio
completo de la aplicación. La serie no generó expansiones ni rupturas
confirmadas; no se extrapola esa cobertura.

**J6 permanece abierta:** el Espía no ejecutó la paridad del visor en Chromium.
Siguiente comprobación: empaquetar recursos públicos del visor existente y
contrastar en Chromium los nodos, aristas y tiempos visibles con los mismos
cortes sintéticos almacenados, sin exponer velas privadas ni abrir reservas.

### J6 — Paridad del visor: pase local, ejecución separada bloqueada

En Eva, Chrome ejecutó la prueba reproducible:
```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py DIRECTORIO_LOCAL_NUEVO
```
Dos series sintéticas reflejadas, 22 cortes por dirección, construidas con el
detector H4 real. Los 44 cortes se recuperaron de SQLite y se recorrieron al
avanzar y retroceder (88 visitas). Coincidieron los nodos y aristas causales,
600 comprobaciones de marcador por ID, tiempo y precio, y 64 comprobaciones
de flechas SVG, incluidas 16 de parentesco; son observaciones de ambos
recorridos, no elementos únicos. También pasó el cambio histórico/activo sin
atribuir protección a una referencia geométrica. Regresión local: 260 pruebas.

El Espía verificó el paquete `2950a1f88993364fa316d3cf62801fee40c1526810969cc75d06282058dc394d`
y el guion `a5ef46d67caa55dd00d8a1c6a565718320840d3100aad61f024796c12fc156b2`.
Su Chromium 144 en Debian abortó al iniciar (zygote, error 2); no abrió el
visor ni emitió recibo. No encontró otro navegador compatible preinstalado.
Es un bloqueo del entorno externo, no una discrepancia funcional. **J6
sigue abierta** hasta reproducir la prueba en un navegador funcional operado
por el revisor separado. J6-F01 sigue cerrado. No se usaron datos reales ni
se modificaron el visor, D1 o producción.

### J6 — Cierre de la revisión técnica sintética

Grok, en un chat privado nuevo, descargó el commit público
`90f013187193eedf42b86f6231a56bc520951f6f`, obtuvo el SHA-256 del guion
`a5ef46d67caa55dd00d8a1c6a565718320840d3100aad61f024796c12fc156b2`
y reportó código de salida 0 en Google Chrome 148.0.7778.167:

```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py /tmp/ict4-j6-grok --chrome /usr/bin/google-chrome
```

El JSON devuelto coincidió con Eva salvo el nombre del ejecutable.
Semilla 2: en UP y DOWN, por separado, 22 cortes recuperados desde SQLite,
44 visitas al recorrer ambos sentidos, 300 comprobaciones de marcadores,
32 de flechas SVG, incluidas 8 flechas padre. El visor compilado coincidió
por SHA-256 `e6ce5e4806e85b85fe697d75d5cfde3e0485ab7f046652e4e8e534f15794126f`.
No se comunicaron conteos de Eva ni datos privados al revisor. Se observó
la ejecución de comandos y el recibo en el chat; no se verificó de forma
separada el aislamiento de la memoria de Grok. Es reproducción técnica
externa, no adjudicación ciega histórica.

**J6 cerrada (6/6 de este paquete de jerarquía provisional H4).** Complementa
el rechazo de J6-F01, las dos suites separadas y la recuperación SQLite del
Espía. No certifica metodología histórica, no otorga autoridad productiva,
no aprueba D1 y no abre reservas. Sin órdenes ni cambios productivos.

### A09 — Primer dictamen separado: núcleo conforme, visor pendiente

Espía, en ChatGPT temporal sin personalización, verificó en Python 3.13.5
la huella del ZIP público `270716516a79bd59093625a4c6005cb31c64a4be87128715f19d5062a7394cbf`
y la revisión declarada `36c54f114b82c8e96ab28b4f919e61891f4a99a4`.
Reprodujo las **14/14 pruebas focales**, ejecutó **8 casos propios** (cuatro
variantes con reflejo alcista/bajista) y obtuvo **16/16 prefijos exactos**,
sin referencias pendientes en la proyección tipada.

El cierre continuo acreditó la ruptura; el salto de apertura no emitió BOS
ni protección en el mismo cierre. Un objetivo confirmado al cierre no se usó
para esa vela, pero pudo usarse desde la apertura de la siguiente. La pérdida
simultánea de los dos protectores emitió CHoCH interno y externo con invalidación,
sin confirmar giro ni otorgar protección contraria. Los pivotes de estos casos
se inyectaron como eventos confirmados: no es una reproducción independiente
del detector con velas históricas. El caso adicional de transferencia entre
dos autoridades activas no se ensayó en este dictamen.

**Dictamen del Espía: aceptación técnica con reserva.** Su Chromium falló
al iniciar hasta agotar el tiempo (segundo intento código 124; error EGL y bus
no disponible); no llegó a ejecutar la prueba del visor. Esa limitación no
demuestra fallo del visor. **A09 sigue pendiente de reproducción del visor
por separado**, no de volver a ejecutar las 14 pruebas del núcleo.
Sin cambios al motor, D1 o producción; reservas cerradas.

Evidencia original conservada en Eva:
- `a09_fixture.py` · SHA-256 `7d442109832d1c1b782ac83d25bb6d70922d20b14590f33e2f5cd9d47dd853db`.
- `a09_results.txt` · SHA-256 `4f033992756b4d89b7d9702f1aea54fde354ec7ef2cbe91f65710c9eb8a73dac`.

### A09 — Cierre de aceptación técnica sintética

Grok, en un chat privado nuevo, reprodujo solo la prueba pendiente del visor
sobre `36c54f114b82c8e96ab28b4f919e61891f4a99a4`. Verificamos que su
huella del guion coincide con Git:
`ab2048cc146f973e530bf90b17d88cbae4fd5b4c4cc51b95d4dc78c772471404`.
Reportó Chrome 148.0.7778.167 y código de salida 0 al ejecutar:

```sh
python -B 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py /tmp/ict4-a09-grok --authority --chrome /usr/bin/google-chrome
```

Todos los campos de su recibo coinciden con Eva, salvo el nombre del
ejecutable. Fixture C, semilla 3: 22 cortes SQLite por dirección
(44 distintos, 88 visitas hacia adelante/atrás), 332 marcadores,
4 comprobaciones de parentesco, 20 de flechas SVG, 34 de protección vigente
y 52 de segmentos de ruptura por dirección. SHA-256 común del visor:
`2782582ef1920606e0ca738123414cc69dbe271da264e7f027204c4405d4603d`.
El JSON transcrito de Grok quedó en Eva, SHA-256 `3dab9be14b6313299fafbf0342768aaa0cf4c17eb8243a42b4ce9fe38a418822`.
No se le dieron los resultados de Eva. El modo privado se verificó en la
interfaz, pero la memoria del revisor no se verificó aparte; esto es
reproducción técnica, no adjudicación ciega histórica.

**A09 cerrada: Fase 3 con 9/9 checks técnicos de laboratorio.** La reproducción
del visor complementa los 8 casos propios, 16 prefijos y 14 pruebas del Espía,
no sustituye esas verificaciones ni certifica visualmente A/B/D. No se declara
aceptación histórica ni se elige variante. No se inicia Fase 4 en este cierre,
ni se abren reservas, modifica D1, toca producción o ejecutan órdenes.


### Controles de preparación del dictamen único (Fase 10)

- [x] Q01 — Congelar el candidato técnico: revisión, huellas por fuente, periodos permitidos, metodología y criterios de aceptación. Dejar A/B/C/D separadas.
- [x] Q02 — Entregar paquete neutral con casos sintéticos reproducibles, plantilla de dictamen y manifiesto SHA-256. Sin veredictos, claves, datos privados ni horizontes posteriores al corte.
- [x] Q03 — Asentar en el paquete técnico separado los comandos, recibos y alcance verificable de fractales, jerarquía, autoridad, sesgo/momentum, FVG, contexto D1, entrega H1 y replay. Distinguir paridad técnica de aceptación histórica.
- [x] Q04 — Registrar diferencias metodológicas y controles pendientes. Detener ejecución autónoma al dejar el paquete listo; no contactar revisores ni marcar aprobación externa.


### Fase 10 — Paquete consolidado listo; puerta independiente abierta (19-dic-2026)

**Q01–Q04 completados exclusivamente como preparación interna.** H4 Fases 4–9 cerradas técnicamente; 282 pruebas acumuladas. Candidato congelado para revisión: bbb9992435117ebf4ee298c90db27107058e5d8c; árbol: dee252d70c5c90aa321d4cd6af6ed7d5e0c81cb0. No se congela una metodología aprobada ni se selecciona A/B/C/D.

Paquete privado ICT4_H4_AUDITORIA_CONSOLIDADA.zip, SHA-256 e2eac4daa227b34081b62ae32c13b0723b951a6860d3357f04fb41d55f9eae7b, con instrucciones, versión, hashes por fuente, recibos agregados, comandos y alcance de verificación. Contiene el ZIP interno PAQUETE_CIEGO_ENTREGAR_PRIMERO.zip, SHA-256 c8d5a09108293afc67f911a9e97cc047e172510652f329a5541a9dc2ef521621: 12 fichas sintéticas, velas hasta cada corte, gráficas sin anotaciones, rúbrica y plantilla. La clave de comparación queda en Eva en archivo separado; no se entrega al revisor. No se publica ningún ZIP, vela, respuesta o archivo privado en GitHub.

Siguiente acción fuera de ejecución autónoma: un revisor no expuesto recibe **solo** el ZIP ciego y devuelve el dictamen bloqueado. Solo después puede contrastar paquete técnico y desacuerdos. La prueba sintética no certifica metodología histórica ni D1. OBSERVE_ONLY_NO_ORDER, entry_authorized=false. Reservas 2019–2023 y 2026 cerradas. Sin consultas a Grok, GitHub Actions, órdenes o producción.

- [ ] Aceptación consolidada independiente del candidato H4. **Dictamen recibido y conciliado; la aceptación metodológica sigue pendiente.**

### Fase 10 · Conciliación del dictamen ciego H4 (19-dic-2026)

**Resultado: INSUFFICIENT INDEPENDENT EVIDENCE.** Paridad técnica reproducida
en sintético; la jerarquía y la metodología histórica no quedan certificadas.
Base de trabajo: `b217b5254dcc1417a3facece65a3d491b1a6c0ac`; candidato intacto:
`bbb9992435117ebf4ee298c90db27107058e5d8c`. Revisor: ChatGPT temporal (Espía),
con declaración de uso exclusivo del ZIP; no equivale a dictamen humano ni a
verificación de independencia histórica.

- [x] Original preservado, sin edición: SHA-256 `b7c04d07160fd8a60a0961e878fee3218870f175d601946f7824fe42ed646b4f`.
  Manifiesto `afa5327f8b35a2f7bcd428e8fce0f538027f8e96b1fd268a4a4a82c61aa7a472`;
  4/4 hashes, 12 IDs únicos, 12/12 fichas con todos los campos de plantilla presentes. No hay vocabulario
  cerrado para fase ni esquema interno de listas/objetos: se conserva la semántica original.
- [x] Auditoría OHLC antes de abrir la clave: 210 velas, 32/32 pivotes citados
  reproducidos, 14/14 eventos (12 rupturas geométricas y 2 recruces), 12/12
  secuencias de momentum y 98/98 FVG geométricos con los tiempos declarados
  de contacto e invalidación según la regla del revisor. Los dos protectores del
  revisor tienen pivote confirmado al cierre de adquisición, no antes, y siguen
  sin violación por cierre hasta el corte; eso no acredita por sí solo su alcance.
- [x] Siete alertas de supuestos BOS/CHoCH: 0/7 figuran como tales en el JSON
  original. En cada par indicado el cierre queda del lado incorrecto para la
  dirección propuesta. Por ejemplo, 90,00 no rompe 89,75 a la baja; ese mismo
  cierre sí cruzó 92,75 y ese es el nivel citado en la ruptura original.
  Procedencia de las siete atribuciones no demostrada, no registrar como fallos del revisor ni del motor.
- [x] Clave abierta tras validar el dictamen; SHA-256
  `ff37c6fe5ed1f08006dfbbb66fb4d6a059b27fc84a3ae076b0b83895ef8a7e2c`.
  48/48 salidas reproducidas desde el replay congelado y SQLite (lectura,
  eventos del corte y entrega H4→H1 ya existente), 840/840 prefijos frescos;
  16 eventos BOS de C/D con nivel conocido al abrir y cierre del lado correcto.
  Sin CHoCH en estas cuatro salidas para estas fichas; no inferir cobertura general.
- [x] Sin cambios de motor. Regresión local: 282/282. Matriz privada reproducible
  SHA-256 `4cd108c35563aca938d35b125c40b8163a1139a0cffc064b3f4051c16a62a0ee`.
  Incluye juicio original, velas exactas de cada evento, disponibilidad, IDs y
  enlaces de MSG V2, historial de autoridad y FVG y categoría por campo.
- [ ] Aceptación metodológica independiente: fijar escala, alcance interno/externo
  y vocabulario de fases antes de contrastar nuevos casos de desarrollo. Hace
  falta evidencia independiente capaz de resolver los dos sesgos opuestos y
  distinguir el contacto de una invalidación durante reaperturas. Nueva revisión
  solo con autorización; no se abre reserva ni se inicia H1.

| Comparación al corte | A | B | C | D |
| --- | ---: | ---: | ---: | ---: |
| Sesgo externo (etiqueta normalizada) / 12 | 6 | 6 | 10 | 10 |
| Dirección interna / 12 | 2 | 2 | 2 | 2 |
| Momentum / 12 | 0 | 0 | 2 | 2 |
| Protección externa: precio o ausencia / 12 | 10 | 10 | 6 | 6 |
| Cruces con mismo caso, nivel y cierre, de 14 citados | 0 | 0 | 4 | 4 |
| Nacimiento y límites FVG / 98 | 98 | 98 | 98 | 98 |
| Primer contacto e invalidación exactos / 98 | 82 | 82 | 82 | 82 |

Estos números no miden precisión: el acuerdo puede ser abstención compartida;
las fases en texto libre no se puntuaron. El revisor agrupa mesetas con un
vecino contiguo a cada lado; A/B exigen ventana 2+2 y descartan empates: 42
descartes por igualdad y cero confirmaciones por variante en estas fichas.
C/D confirman por desplazamiento: 80/74 pivotes. La distinta amplitud relativa
y las reglas de confirmación cambian qué nivel representa el movimiento.
En HX-CCCEC696C y HX-2BD7CC0A5, el revisor conserva la dirección inicial por
protección intacta, pero C/D acreditan la primera autoridad opuesta tras un
cierre posterior; no es un CHoCH que invalide un protector externo anterior
del propio motor, ni prueba que una lectura tenga razón. El momentum por
variación de tres cierres no es el momentum estructural. C no replica la
etiqueta de momentum de su espejo en las fichas de compresión; una reflexión
aritmética cambia los retornos porcentuales. No certifica simetría metodológica.
Los 12 pares de contacto e invalidación en una misma vela se reducen a
invalidación en el estado del motor, sin inferir trayectoria intravela.
Los otros cuatro contactos/invalidaciones discrepantes se concentran en
las dos fichas de reapertura de 12 horas: tolerado no equivale a evidencia
de continuidad. Los huecos de 97 horas quedan sin resolver en ambas políticas.
Los 82 acuerdos por variante incluyen zonas sin contacto ni invalidación.

Reproducción desde el laboratorio, con dependencias locales habituales, usando
solo el directorio privado que conserva los tres archivos originales:

```powershell
python -B -X utf8 10_LABORATORIO/Experimentos/reconciliar_dictamen_h4.py DIR_PRIVADO --comparar --salida MATRIZ.json
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
```

Graphify actualizado sin LLM, sobre el código de `2a01a1489f041b637fe67696cbcb0841a603b985`:
3.083 nodos y 7.892 enlaces; SHA-256 del grafo
`759a7897f7b103d806aff5acec6544bd259585d466010e8c4bdee67694682518`.
Resumen de la conciliación guardado en Engram; sin compartir el dictamen ni la clave.

Solo OBSERVE_ONLY_NO_ORDER, entry_authorized=false. Sin modificar D1, contactar
Grok, publicar OHLC privado, ejecutar órdenes, activar producción ni abrir 2019–2023 o 2026.

### Autoridad fractal H4 · Hipótesis y controles registrados antes del replay (19-dic-2026)

Responsable: Dot. Base documental `f146a186b47a4bb307b3277fe5f32e91e3d8f337`. Motor congelado intacto. Usar H4 de EURUSD, GBPUSD, USDJPY, AUDUSD y EURGBP, con 2024 de contexto y 2025 de desarrollo en el eje del bróker. El importador materializa solo ese intervalo; los valores OHLC fuera de él no se interpretan ni se incorporan. No abrir paquetes reservados.

1. **AD1 · Linaje causal:** una asignación o sustitución externa necesita un BOS externo continuo y una referencia conocida antes de abrir la vela; buscar como contraejemplo cualquier autoridad sin causa, nivel tardío o protector comprometido. Auditar perder, suspender y recuperar autoridad por separado. Umbral técnico: cero infracciones.
2. **AD2 · Ascenso verificable:** buscar un fractal usado como protección interna antes de asumir protección externa. Exigir mismo pivote por identidad, BOS externo propio y objetivo acreditado distinto de la ruptura interna. Una coincidencia de precio o un lead/lag de cruces no prueba promoción. Informar el denominador y casos negativos, incluido BOS interno sin ascenso inmediato.
3. **AD3 · Autoridad en desacuerdo:** agrupar cierres consecutivos por pareja y direcciones de A/B/C/D. Reconstruir el linaje y enumerar todos los cambios de protector/estado en cada episodio, no atribuir autoridad a amplitud ni momentum. No elegir variante por cobertura. Comprobar simetría factual con transformación recíproca de OHLC y consignar diferencias de los métodos, sin exigir igualdad de precios.
4. **AD4 · FVG:** comprobar si las 16 diferencias ya auditadas se reproducen sin introducir autoridad, separando contacto, profundidad, cierre distal y continuidad. Rechazar la hipótesis de causa por jerarquía si las transiciones de zona resultan idénticas sin BOS asociados.
5. **AD5 · Controles de entrega:** validar hashes y cobertura, reconstruir episodios desde MSG V2, cotejar prefijos reconstruidos, persistencia SQLite y representación en visor existente; preservar 282 pruebas. Publicar solo datos agregados y comandos; genealogías detalladas y velas quedan privadas. Si hay ambigüedad no se fuerza dirección, no se modifica D1 ni se abre H1.

### Autoridad fractal H4 · Resultado y auditoría Q01–Q40 (19-dic-2026)

**Dictamen: no hay criterio validado de desempate ni certificación histórica.** Las decisiones de cada variante se reprodujeron causalmente y se detectó un defecto de orden en A/B al confirmar dos extremos en una misma vela. Se preservó el motor congelado; la inversión de orden se usó como contraprueba, no como arreglo.

Base documental `f146a186b47a4bb307b3277fe5f32e91e3d8f337`; prerregistro `b9371c7`; auditor de laboratorio `db579605ef2e2f51db2636f4ee3224717c25625e`. Motor H4 congelado para revisión `bbb9992435117ebf4ee298c90db27107058e5d8c`. 2024 contexto, 2025 desarrollo. El eje del bróker no certifica UTC real. A/B son el mismo camino fijo observable para este experimento; no son dos evidencias independientes.

#### Comparación histórica por par

| Par | H4 2024 | H4 2025 | Cierres únicos opuestos | A/C opuestos (episodios) | A/D opuestos (episodios) | C/D opuestos (episodios) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| AUDUSD | 1558 | 1554 | 356 | 347 (10) | 280 (11) | 2 (1) |
| EURGBP | 1558 | 1554 | 242 | 236 (12) | 160 (8) | 70 (4) |
| EURUSD | 1558 | 1554 | 279 | 222 (7) | 279 (8) | 39 (1) |
| GBPUSD | 1558 | 1554 | 141 | 107 (10) | 111 (11) | 30 (3) |
| USDJPY | 1558 | 1554 | 509 | 325 (12) | 267 (10) | 256 (5) |

Total: **15560 velas físicas** (7790 contexto y 7770 desarrollo), 31080 decisiones de desarrollo; 1527 cierres únicos con sesgos acreditados opuestos. Un mismo cierre puede contar en varios cruces de variantes, pero solo una vez en la columna de cierres únicos. Cambio contra UNKNOWN o TRANSITION se conserva separado; no se interpreta como desacuerdo alcista/bajista.

| Comparación | Cierres diferentes | Episodios diferentes | Cierres opuestos | Episodios opuestos |
| --- | ---: | ---: | ---: | ---: |
| A/B | 0 | 0 | 0 | 0 |
| A/C | 4867 | 171 | 1237 | 51 |
| A/D | 4933 | 172 | 1097 | 48 |
| B/C | 4867 | 171 | 1237 | 51 |
| B/D | 4933 | 172 | 1097 | 48 |
| C/D | 1439 | 46 | 397 | 14 |

Las genealogías privadas enlazan cada episodio opuesto con los IDs de ambos protectores, sus pivotes de origen y confirmación, piernas y padres, cruce exacto, causa de acreditación y cambios/suspensiones/invalidaciones. Cada comparación de cierres consulta el historial disponible al corte. No se publican precios, velas privadas ni las películas.

#### Cómo se gana, pierde y conserva autoridad

- **Adquisición y continuidad:** 268 adquisiciones externas y 336 sustituciones (604 asignaciones activas), 252 invalidaciones y 14 suspensiones. 138 nuevas autoridades opuestas (tras 129 invalidaciones y 9 suspensiones); sin traspaso opuesto con protector anterior todavía activo. La sustitución de igual dirección exige un objetivo exterior más avanzado y protector de la nueva pierna sin comprometerse.
- **Ascenso interno:** 4 asignaciones externas por variante (dos casos distintos, en EURUSD y AUDUSD, repetidos por A/B) usan exactamente un protector acreditado internamente antes. 4 satisfacen también sustitución de autoridad activa y objetivo distinto. Ninguno de los 161 BOS internos basta por sí solo para cambiar simultáneamente de escala (0 casos). No se infiere promoción por precio parecido, tamaño de movimiento o número de cruces.
- **Separación de señales:** cero sesgos direccionales sin protector; 1551 cortes-variante con momentum opuesto al sesgo acreditado. El momentum describe el movimiento; un cruce local, una mecha o un salto no acreditan una nueva dirección externa.

#### Simetría: defecto reproducible, candidato intacto

| Variante | Sesgos espejo coincidentes | Protectores espejo coincidentes | Base por variante |
| --- | ---: | ---: | ---: |
| A | 7395 | 7215 | 7770 |
| B | 7395 | 7215 | 7770 |
| C | 7770 | 7770 | 7770 |
| D | 7770 | 7770 | 7770 |

Se invirtió el precio como 1/precio y se intercambiaron máximos y mínimos con el mismo reloj. La escala logarítmica conserva su sentido bajo reciprocidad. En A/B, confirmar máximo y mínimo en el mismo corte no garantiza equivalencia: la jerarquía consume uno primero y modifica el contexto que recibe el otro. En el contrafactual se invirtió **solo** el orden de las confirmaciones simultáneas, no se cambió ningún pivote, OHLC, cierre, umbral, regla de cruces ni datos de entrada.

| Par | Confirmaciones simultáneas | Diferencias de eventos de lectura en 2025: orden fijo | Tras contraprueba | Primer desacuerdo jerárquico (eje bróker) |
| --- | ---: | ---: | ---: | --- |
| AUDUSD | 21 | 61 | 0 | 2024-01-19 00:00 |
| EURGBP | 18 | 22 | 0 | 2024-01-24 20:00 |
| EURUSD | 21 | 14 | 0 | 2024-03-01 04:00 |
| GBPUSD | 17 | 11 | 0 | 2024-04-12 04:00 |
| USDJPY | 15 | 0 | 0 | 2024-01-31 04:00 |

El agregado de diferencias de **eventos de lectura** del contrafactual va de 108 a 0; no es el mismo denominador que los estados repetidos vela a vela. Un resultado coincidente en C/D no valida la metodología. Corrección propuesta para un ensayo posterior: evaluar confirmaciones simultáneas desde un único estado previo e impedir que el orden UP→DOWN decida la autoridad; si compiten y falta evidencia, conservar indeterminado. Añadir controles de vela exterior y simetría causal y compararlo contra este candidato intacto.

#### FVG: las 16 diferencias no vienen del fractal con autoridad

- **12** contactos geométricos con cierre distal en la misma vela: el revisor anota dos hechos y el estado del motor solo anota INVALIDATED. Coinciden la hora y los límites.
- **2** toques de reapertura sin cierre distal: el motor espera un contacto continuo posterior.
- **2** cruces distales en reapertura: el motor suspende y exige continuidad para la invalidación posterior. Los cuatro casos de reapertura son dos pares espejo con hueco de 12 horas. El hueco tolerado preserva contexto, no demuestra el camino recorrido por el precio.
- Las 16 divergencias conservan alcance UNKNOWN; 24/24 controles sintéticos internos sin cambio de trayectoria al cambiar el alcance. En los cinco pares, 1442 nacimientos de 2025 y todas sus trayectorias (dirección, límites, tiempos, estados y motivo) son idénticos entre A/B/C/D. La etiqueta de alcance/POI sí puede cambiar: A/B/C/D asocian 46/46/30/32 zonas a alcance estructural. Eso no autoriza entrada.

#### Evidencia, reproducción y publicación

- **P:** [prerregistro de hipótesis](https://github.com/vjack666/ICT-4.0/blob/b9371c7/DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md).
- **A:** [auditor reutilizando replay y MSG V2](https://github.com/vjack666/ICT-4.0/blob/db579605ef2e2f51db2636f4ee3224717c25625e/10_LABORATORIO/Experimentos/auditar_autoridad_h4.py).
- **M:** `RESUMEN_CINCO_PARES_H4.json` SHA-256 `fb5fb129f0003f6b7a88cd54e7d54299f9784514f7f3b0a6db5495c5bf957e95`; manifiesto de fuente `1e1eeb046167479ed7d2d0ee0a89025343c79bdc9bfd183833a216665a08652b`. Los hashes por par y el comando quedan abajo, no se publican las velas.
- **C:** `CONTRASTE_AUTORIDAD_FVG_PRIVADO.json` SHA-256 `b0ce68c17b5148c9a59e083130a367b3000ca39bf4078da07e405d4ed63d1439`. Parte del mismo replay SQLite; incluye la intervención aislada sobre el orden y las referencias de ascensos.
- **E:** cinco `MSG_V2_AUTORIDAD_H4.sqlite3` y cinco `EPISODIOS_H4_PRIVADOS.json`; 62240 cortes reconstruidos al reabrir SQLite y 260 prefijos reproducidos; 1078 rupturas verificadas.
- **B:** [visor y prueba existentes](../../10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py), 80 comprobaciones de navegador histórico (5 pares) y 88 visitas sintéticas, además de comprobaciones de protectores, segmentos y flechas. Navegador histórico muestral.
- **T:** [regresión local](../../11_CALIDAD_AUDITORIA/ejecutar_pruebas.py): 282/282 PASS. Diff sin cambios al motor D1/H4, al visor ni a producción.
- **G:** Graphify local, índice de código `db579605ef2e2f51db2636f4ee3224717c25625e`, SHA-256 `0bb9d91b208e079bc11f063f9f20c600ddc95c4a871198dd7c07a3c59777308b`.
- **D:** este plan, [checklist existente](MINI_CHECKLIST_HSI_BOS_CHOCH.md) y [bitácora](BITACORA_LABORATORIO_ICT4.md) en la revisión de entrega de GitHub main; resumen complementario en Engram.


| Par | SHA-256 de la fuente H4 | SHA-256 del SQLite privado |
| --- | --- | --- |
| AUDUSD | `be0cfaaf2d596621e64d93d7fc4fd0376fa3afdacba7e5b5fd4e3beecefd2148` | `43c409d1948d18cadc62b6efabc7567afc8336ccfce0d5889073a5fbef3a2ea9` |
| EURGBP | `76da6a7ac1e46847879c3885e5c9d5e041caebbb0c0911597fb7c635963a1e8f` | `23ef1c41a3d9890c6c70084fc1a0244ec46b9ecad48974db30ac5e171250a04a` |
| EURUSD | `dceb58fc71286f99b692c64df68ba0e99b0328fb9ca682e19bd93a8032924149` | `6655b6934810f1cad3513f5918eeb47e0b7d21618d7f5b89349ff050ff25f510` |
| GBPUSD | `0979230b1b97cf7dc461ff14c436145ee4d549e6f08b65e71dbd2141a6ff09ef` | `12ba49b16bb34a812b31b70cd2387e0b2114b798e171847b7b0b1e8f08d3ea1f` |
| USDJPY | `7d552f09b9aac3badfb43990a858443027840230d1ea15bdfc3c5428c8b212b8` | `22cbe1112a5ef333b7976a9561fd3a2b89bf81b8021e0edc1e54ea337bcb103b` |

Comandos (rutas absolutas autorizadas en Eva, entorno Python del laboratorio):

```powershell
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_autoridad_h4.py DATOS_H4_PRE_RESERVA MATRIZ_CIEGA_PRIVADA SALIDA_NUEVA --browser
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_autoridad_h4.py DATOS_H4_PRE_RESERVA MATRIZ_CIEGA_PRIVADA SALIDA_NUEVA --verificar-sqlite
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py RECIBO_CHROME_NUEVO --private-smoke SALIDA_NUEVA/EURUSD
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py RECIBO_SINTETICO_NUEVO --complete
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
```

#### Auditoría de cumplimiento: 40 respuestas individuales

Las referencias **P/A/M/C/E/B/T/G/D** identifican arriba el archivo, revisión y evidencia verificable. Los resultados con información insuficiente quedan explícitamente abiertos.

| ID | Estado | Respuesta y resultados | Evidencia, limitación o acción |
| --- | --- | --- | --- |
| Q01 | YES | Exhaustivo dentro del alcance: 1527 cierres únicos con sesgos acreditados opuestos, entre 7770 cierres de desarrollo. La tabla separa oposición de diferencias contra abstención. | M · Tabla por par; no extrapolar fuera de 2025. |
| Q02 | YES | Se localizaron los fractales que sostienen cada lectura emitida: protector y objetivo exactos por ID en cada episodio, con asignaciones inicial, final e intermedias. | E · Identidad del motor, no prueba de cuál de los dos debe gobernar. |
| Q03 | YES | Reconstruidos el origen, confirmación, contención, jerarquía, cruces y el linaje de autoridad; cada nodo consultado está en el historial hasta el cierre de su episodio. | E · SQLite privado y exportación por pares; ni los precios ni los archivos se publican. |
| Q04 | YES | 1078 BOS/CHoCH pasan los controles de cierre y nivel previo. 336 sustituciones externas exigen superar el objetivo anterior; una primera adquisición usa una referencia geométrica, no una autoridad externa preexistente. | M/E · Se separaron los tipos; no se contó un BOS interno como externo. |
| Q05 | PARTIAL | 4 coincidencias de identidad interna previa (2 casos distintos en A/B) → protección externa; 4 además sustituyen autoridad externa activa con objetivo externo distinto. 0 ascensos inmediatos entre 161 BOS internos. | C/E · Casos de existencia bajo estas reglas, no ley universal de promoción. |
| Q06 | YES | 268 adquisiciones, 336 reemplazos, 252 invalidaciones y 14 suspensiones externas. 138 cambios opuestos: 129 después de invalidación y 9 después de suspensión. | E · El motor no transfiere a la dirección contraria mientras el protector previo sigue activo; no se confunde recuperar lectura con reactivar un protector retirado. |
| Q07 | YES | El motor exige linaje, nivel confirmado y conocido, cruce continuo y protección coherente. La amplitud cambia la detección en C/D, no confiere autoridad. | A/E · Alcance del contrato y falsaciones observadas; no garantiza interpretación de mercado. |
| Q08 | YES | Separados estados de lectura; 1551 cortes-variante mantienen autoridad con momentum contrario. | M · Un CHoCH es pérdida o aviso, no confirmación de giro. |
| Q09 | YES | Las 16 trayectorias sintéticas fueron comparadas y se cotejaron 1442 nacimientos históricos en los cinco pares. | C · Los historiales sintéticos son los mismos en A/B/C/D. |
| Q10 | YES | 12: contacto e invalidación en la misma vela. 2: primer toque diferido hasta vela continua. 2: suspensión por cierre de reapertura más allá del borde distal; invalidación posterior. | C · Causas separadas de la etiqueta de autoridad. |
| Q11 | YES | Son diferencias de registro o política de continuidad, no un defecto de autoridad demostrado. Cambiar solo el alcance en 24 controles no movió el ciclo. | C · No inferir contacto intravela ni rellenar huecos. |
| Q12 | YES | AD1–AD5 declaran pruebas que pueden refutarlas y sus condiciones de no aceptación. | P · Hipótesis antes de ejecutar el contraste. |
| Q13 | YES | Registro previo a la simulación histórica en la revisión b9371c7; sin modificar el motor. | P · Solo se inspeccionaron metadatos de entrada antes de congelar. |
| Q14 | YES | Cinco pares, cuatro variantes y 31080 decisiones de desarrollo; reutilizados replay y MSG V2. | A/M · La comparación mide el laboratorio, no generalización con reserva. |
| Q15 | YES | 7790 velas de contexto 2024 y 7770 de 2025 por par agregado; ningún OHLC fuera del intervalo se materializó o interpretó. | A/M · Del archivo pre-reserva se filtra solo por la primera columna; fecha en eje del bróker. |
| Q16 | YES | Rechazados ascenso automático por BOS interno, explicación de FVG por alcance y simetría plena de A/B. Sin ajuste para subir cobertura. | P/C · Controles negativos y prueba de orden conservados. |
| Q17 | YES | Se reproduce ausencia de dirección sin protector y de giro automático tras CHoCH; los ciclos FVG no cambian al cambiar variante. El efecto de orden se aísla en 4 pares con divergencia de eventos de lectura. | M/C · La existencia de reglas comunes no implica igual sesgo. |
| Q18 | YES | Segmentos de protección por identidad y dirección en cierres consecutivos; máximo observado 430 velas. Se censan 870 cambios de estado/protección. | M/E · Se cuentan velas del replay, no tiempo continuo de mercado. |
| Q19 | PARTIAL | Sesgo espejo A/B/C/D: 7395/7395/7770/7770 sobre 7770 por variante. Invertir el orden simultáneo cambia el contrafactual de A; faltan corrección del candidato y certificación. | C · La inversión es prueba, no una regla para desplegar. |
| Q20 | YES | 260 prefijos reconstruidos, 62240 cortes SQLite, 1078 cruces validados por evidencia conocida antes de abrir la vela y cero infracciones detectadas. | A/M · Exhaustivo para cruces de este conjunto y muestral para reconstrucción fresca. |
| Q21 | YES | Paridad exacta con SQLite en 62240 cortes; 80 comprobaciones de navegador histórico y 88 visitas sintéticas para marcadores y relaciones. | B/E · Prueba visual histórica muestral, no se revisaron todos los píxeles. |
| Q22 | YES | 282 pruebas acumuladas PASS. El candidato congelado no se editó; solo se añadió el auditor de laboratorio y documentación. | T/A · Pruebas locales, sin GitHub Actions. |
| Q23 | YES | Sin archivos del motor D1 ni parámetros D1 modificados con respecto a la base; regresión acumulada incluye los controles D1. | T · No se volvieron a leer históricos reservados de D1. |
| Q24 | NO | Podemos explicar qué fractal eligió cada variante y por qué. No hay una regla validada de desempate entre variantes que sostienen sesgos opuestos. | E/C · No forzar consolidación de resultados. |
| Q25 | PARTIAL | La variante se abstiene si no hay protector acreditado, la evidencia llegó tarde, hay conflicto estructural o discontinuidad no resuelta. El consenso entre variantes no tiene regla certificada. | A/E · Mantener oposición como indeterminada para una lectura común. |
| Q26 | NO | No se designó variante superior. La mejor simetría observada no prueba mejor validez estructural. | M/C · Falta rúbrica de jerarquía independiente. |
| Q27 | YES | Los motores usan escalas y genealogías distintas. En muestras discordantes pueden sostener protectores causalmente válidos sin que el precio pruebe cuál representa el nivel de orden mayor. | M/E · El defecto de orden en A/B agrava parte de la diferencia, no explica necesariamente toda la discrepancia. |
| Q28 | PARTIAL | Cada decisión emitida queda enlazada con datos y reglas reproducibles. No puede justificar una preferencia universal entre las metodologías discordantes. | E/C · No certificar interpretación histórica. |
| Q29 | YES | Plan de desarrollo H4 actualizado con hipótesis, resultados y este cuestionario. | D · Sección de autoridad del plan existente. |
| Q30 | YES | El checklist HSI/H4 distingue ejecución, simetría abierta y certificación pendiente. | D · No se marca completado el criterio independiente. |
| Q31 | YES | Bitácora incluye base, prueba de orden, FVG, conclusión y alcance. | D · Sin duplicar plan maestro. |
| Q32 | YES | Resumen de resultados y rechazos guardado en Engram Cloud. | D · No se archivaron velas ni genealogías privadas en Engram. |
| Q33 | YES | Índice Graphify offline de código actualizado: 3105 nodos, 7984 enlaces. | G · Recibo fechado vinculado al commit de código. |
| Q34 | YES | El plan, checklist y bitácora se publicaron en main; implementación, comprobaciones y base enlazadas. Publicación verificada por SHA remoto contra Eva. | D · Este documento pertenece al commit final de entrega. |
| Q35 | YES | Los paquetes 2019–2023 y 2026 siguen sellados. El filtrado no incorpora OHLC de años excluidos. | A · No hay evaluación OOS. |
| Q36 | YES | No se contactó a Grok ni se pidió una nueva revisión externa. | D · El contraste FVG auxiliar fue interno. |
| Q37 | YES | Se reutilizaron laboratorio, detector, memoria, MSG V2 y visor. Se añadieron una herramienta de auditoría y evidencia en la carpeta privada existente. | A/D · Sin motores ni planes paralelos. |
| Q38 | YES | No se editó ni se activó producción; los cambios Git son exclusivamente de laboratorio y documentación. | T · Revisión de diff entre f146a18 y la entrega. |
| Q39 | YES | No se ejecutaron órdenes. OBSERVE_ONLY_NO_ORDER; entry_authorized=false. | A/M · No se cargó MT5 para la prueba. |
| Q40 | YES | No se inició H1. El alcance termina con el dictamen de autoridad H4. | D · Se respeta la puerta metodológica. |

#### Dictamen ejecutivo y seis preguntas finales

**40 preguntas: YES 34/40; PARTIAL 4/40; NO 2/40; BLOCKED 0/40. Cumplimiento verificado: 85.0%.** Esto no mide porcentaje certificado del motor.

Pruebas y datos: 282 acumuladas; 24 controles FVG internos; 15560 velas físicas; 31080 decisiones de desarrollo; 260 prefijos reconstruidos; 62240 cortes SQLite y 80 comprobaciones históricas en el navegador.

1. **¿Cuál fractal debe mandar si se contradicen?** No está establecido como regla general. Se conoce el protector exacto y el linaje que sostiene cada lectura.
2. **¿Puede el motor decir por qué eligió ese fractal?** Sí, para su propia decisión: nivel, vela de ruptura, protección vigente, linaje y disponibilidad. No demuestra que su lectura sea la correcta al compararla con otra.
3. **¿Se reproduce en los cinco pares?** Sí como procedimiento causal de desarrollo. La simetría y la corrección metodológica son preguntas distintas.
4. **¿Qué falta para certificar H4 históricamente?** Resolver el orden de confirmaciones simultáneas sin depender de arbitraje por dirección, congelar una rúbrica para distinguir jerarquías rivales, validar de forma independiente con datos autorizados y reservar una comprobación ciega posterior. No se amplió la autorización ni se abrieron reservas.
5. **¿Está listo para H1?** No. Se detuvo antes de H1.
6. **¿Qué sostiene la recomendación?** Linajes completos, verificación de cruces y de prefijos, el contrafactual que aísla el defecto de orden, la comparación espejo y las divergencias de FVG reducidas a evidencia de contacto y continuidad. El defecto se confirmó; no se corrigió el candidato congelado.

**Hipótesis:** AD1 respaldada dentro de la muestra; AD2 compatible solo con adquisiciones causalmente documentadas (rechazado ascenso automático); AD3 identifica discordancia y dependencia de orden (rechazada simetría plena de A/B y no resuelto desempate); AD4 rechaza la autoridad como causa de las 16 divergencias; AD5 pasa técnicamente con alcance muestral del navegador. Sin Grok, sin producción, sin órdenes, sin GitHub Actions, sin modificar D1 y sin acceder a reservas.

## H4: procesamiento simultáneo y autoridad multiescala (E01–E10)

Base `f3d49be`; candidato congelado `bbb9992`. Laboratorio únicamente. A/B no son votos independientes. Corpus permitido: 2024 contexto, 2025 desarrollo, cinco pares. D1, H1, producción y particiones reservadas quedan fuera.

- [x] E01. Reproducir los 92 cierres simultáneos documentados; evaluar propuestas sobre la misma geometría previa, registrar conflictos sin prioridad direccional y comparar permutaciones y prefijos exactos en MSG V2.
- [x] E02. Persistencia: refutar si un protector activo cambia sin ruptura, suspensión o sustitución respaldada.
- [x] E03. Contención: distinguir momentum interno opuesto de pérdida o cambio externo confirmado.
- [x] E04. Promoción: exigir ruptura externa causal con objetivo acreditado distinto; refutar si un BOS interno, un salto o el mero tamaño concede autoridad.
- [x] E05. Incomparabilidad: conservar evidencia de alternativas compatibles y no elegir entre propuestas materialmente incompatibles sin un testigo causal.
- [x] E06. Simetría: comparar identidades de pivote, padre, objetivo y protección bajo OHLC recíproco, incluida frontera 2024→2025; las diferencias de escala no son prueba de exactitud.
- [x] E07. MSG V2: comprobar coexistencia de escalas y estados sin grafo paralelo; no forzar dominio entre métodos.
- [x] E08. Ablación: congelado frente a propuesta común, separar efecto geométrico, resolución de conflicto y resultado de autoridad; no elegir por cobertura.
- [x] E09. Replay: reusar genealogías de los 1.527 cierres opuestos, persistencia SQLite, prefijos, paridad y regresión acumulada.
- [x] E10. Controles adversariales: máximos/mínimos simultáneos, tolerancia de huecos, velas exteriores, empates, invalidación y recuperación legítima posterior.

Referencias de diseño, no validación de la regla ICT: [Harel, Statecharts](https://doi.org/10.1016/0167-6423(87)90035-9) para estados concurrentes; [W3C SCXML](https://www.w3.org/TR/scxml/) y [documentación de Sismic](https://sismic.readthedocs.io/en/1.2.2/execution.html) para pasos y conflictos (no se heredan prioridades por orden); [Intrinsic Time](https://www.oreilly.com/library/view/handbook-of-exchange/9781118445778/c20_level1_2.xhtml) y [Multi-scale representation](https://journals.sagepub.com/doi/10.3233/AF-160054) para escala de desplazamiento separada de autoridad; [TradingView](https://www.tradingview.com/pine-script-docs/concepts/strategies/) para distinguir observaciones OHLC de supuestos sobre la secuencia intravela.

### Resultado multiescala H4: cierre técnico e incertidumbre metodológica

**Dictamen:** E01 supera el control técnico en desarrollo. La variante es de laboratorio y optativa (`atomic_hierarchy=True`); no sustituye la referencia, no decide qué detector interpreta mejor el mercado y no certifica H4. La versión congelada `bbb9992435117ebf4ee298c90db27107058e5d8c` y D1 quedan intactos. Estado operativo: `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.

#### Fuentes y piezas reutilizadas

| Fuente | Decisión |
|---|---|
| [ICT2 y HSI-01](MINI_CHECKLIST_HSI_BOS_CHOCH.md): manifiesto local `hsi01-fuentes-v1`, 41 referencias fijadas | Contrato `docs/ict/02_MSS_CHOCH.md` en `f453bf2`: un aviso no confirma un giro y se comprueba el cierre contra un nivel conocido. El antiguo `choch.py.ref` usa medias 20/50 y extremos de 20; no se importó. |
| ICT3 `e170b53f`: `ict.py`, `poi_history.py`; `C04_CAUSALITY_CHARTS.md.ref` | Reusar el principio de corte común, disponibilidad separada del origen y distinguir toque, mecha y cierre. No importar MT5 ni resúmenes retrospectivos de POI. |
| ICT Enterprise `e3b6555`: `fractal_analyzer_enterprise.py`, `pattern_detector.py`, `choch_historical_memory.py` | Conservados como referencia negativa: origen retrodatado usado como conocimiento, reloj del equipo o recuerdos sin corte. No se importó código. |
| ICT4: `memoria_jerarquica_hsi.py`, `evidencia_cruce_hsi.py`, `replay_fractal_h4.py`, `proyectar_msg_v2.py`, `auditar_autoridad_h4.py` | Mismo detector, replay, almacenamiento SQLite, visor y grafo. Recibos y genealogías previas en lectura; candado de 96 h, D1 y reglas FVG sin cambios. |
| [Lamport: orden causal parcial](https://www.microsoft.com/en-us/research/publication/time-clocks-ordering-events-distributed-system/) y las seis referencias de arriba | Separar precedencia demostrable de orden de almacenamiento. OHLC por sí sola no dice cuál extremo ocurrió primero. Desplazamiento y escala sirven para identificar movimientos; ninguna fuente demuestra autoridad ICT ni resuelve el empate del proyecto. |

#### Qué corrige E01

Primero se procesan los hechos del cierre contra niveles conocidos al abrir; después se evalúan todas las nuevas confirmaciones contra la misma geometría vigente, sin dejar que una mutación preliminar alimente la siguiente propuesta. Si compiten por los espacios que sostiene el grafo actual, las dos propuestas quedan `UNRESOLVED`, con su evidencia de precio, inicio, fin y relación tipada de parentesco propuesto. Esa relación no equivale a parentesco admitido ni concede autoridad. El orden canónico se usa para serializar, no para favorecer alcistas o bajistas. Una ruptura requiere un objetivo confirmado antes de la vela; el orden dentro de ella no se infiere.

La revisión técnica interna reprodujo un fallo distinto: un enlace añadido al grafo podía usar un pivote del mismo cierre como inicio de otro. El resolvedor ahora rechaza ese enlace, valida la identidad del extremo final y conserva la causalidad de los padres propuestos sin cambiar el esquema del candidato por defecto. Se agregó prueba en ambos sentidos. No se contactó a un revisor externo.

| Par | Cierres simultáneos 2024+2025 | Solo 2025 | Lecturas de sesgo distintas frente a referencia (por A o B) | Cierres previamente opuestos | Mantienen exactamente los mismos pares de oposición | Nuevos opuestos |
|---|---:|---:|---:|---:|---:|---:|
| EUR/USD | 21 | 8 | 0 | 279 | 279 | 0 |
| GBP/USD | 17 | 7 | 44 | 141 | 135 | 0 |
| USD/JPY | 15 | 7 | 0 | 509 | 509 | 0 |
| AUD/USD | 21 | 14 | 215 | 356 | 294 | 53 |
| EUR/GBP | 18 | 9 | 0 | 242 | 242 | 0 |
| **Total** | **92** | **45** | **259** | **1.527** | **1.459** | **53** |

A y B coinciden también en esta comparación; **259 cortes únicos**, no 518 casos independientes. De los 1.527 opositores originales, 68 dejaron de presentar oposición acreditada y 53 cierres nuevos la presentan: 1.512 en total. No se optimizó para reducirlas. C y D coincidieron cuadro por cuadro con las salidas congeladas en esta prueba. Por A o B, de 184 propuestas en cierres simultáneos, 26 se admitieron como geometría, 150 se rechazaron y ocho se conservaron como alternativas sin resolver en cuatro cierres. Ninguna recibió autoridad por confirmar junto a otra.

#### Hipótesis y controles

- **E02, persistencia:** compatible con lo observado y con la validación causal, no una regla universal probada. Cada alta verifica BOS propio, objetivo/protector/linaje antes de abrir y protector intacto. Los reemplazos activos conservan dirección y avanzan más allá del objetivo anterior; una invalidación exige CHoCH, y la suspensión no cuenta como giro confirmado. No se adoptó caducidad por edad.
- **E03, contención:** una dirección interna opuesta puede coexistir con la externa y su protector. El grafo conserva ambos por separado; un aviso interno no invalida protección externa. Se rechaza la regla de «todo movimiento opuesto es reversión».
- **E04, promoción:** además de la antigua métrica de «alguna vez protector interno», se verificó el estado interno a la apertura, la misma identidad, un objetivo externo distinto y el BOS externo acreditado con enlace a la autoridad externa previa. Quedaron dos casos distintos (EUR/USD y AUD/USD, repetidos en A/B), tanto antes como después de E01. No autorizan extrapolar la regla a todo BOS interno ni a cambios opuestos con una protección previa intacta.
- **E05, conflicto:** se conservaron ambas propuestas incompatibles sin decidir por orden, amplitud, mayor cobertura o voto A/B/C/D. La geometría aceptada no concede autoridad.
- **E06, simetría:** se invirtió OHLC preservando tiempos y relaciones. En A/B no cambió ninguna categoría/topología normalizada de los cortes ni el sesgo espejado de 2025; los vínculos conservan la identidad de origen/confirmación de los pivotes, padres, objetivos y protectores. El control de precio recíproco contrastó aparte los protectores vigentes. Simetría no es validez metodológica.
- **E07, representación:** se usaron relaciones tipadas existentes y `hierarchy_proposed_parent` para no confundir posible parentesco con efectivo. Coexisten alcance, fase, dirección, protección y conflicto. No se inventó una autoridad única que compare o subordine linajes de detectores distintos.
- **E08, ablación:** intercambiar sólo el orden en la referencia reproduce la sensibilidad; en la versión atómica deja idénticos nodos, enlaces, velas, estado y panel, normalizando sólo presentación de nodos/enlaces. El contraste congelado→atómico mide el cambio conjunto de evaluar desde el mismo estado y abstenerse ante propuestas incompatibles. El contraste de BOS internos, cruces locales y saltos audita qué excluirían las salvaguardas, pero no constituye una nueva recalibración ni un ensayo factorial completo de cada regla de autoridad.
- **E09, replay:** se conservó el linaje antes/después de los 1.527 cortes mediante IDs de lectura, protección y estados, contra las bases existentes, y se reabrieron los cuadros de A/B desde SQLite. Efectos a partir del mismo contexto 2024, sin contaminar la frontera 2025. Sin defectos de FVG por geometría o ciclo de vida en la comparación; asociación a BOS es otro atributo que no se presume idéntico.
- **E10, adversariales:** conservar los controles anteriores de huecos, toque y velas exteriores; añadir permutación de dos confirmaciones, mismo cierre sin inicio causal, conflicto de dos propuestas geométricas con referencias propuestas y movimiento posterior válido, así como el enlace alterado en ambos sentidos. No abrir particiones reservadas para suplir incertidumbre.

**Límite de aceptación:** la ablación factorial de reglas de autoridad y una rúbrica independiente para relaciones de dominio entre escalas/detectores siguen pendientes. La geometría y el linaje hacen auditable cada discrepancia; no identifican por sí mismos qué variante «manda» en los 1.512 cortes aún opuestos. Mantener las variantes y los estados indeterminados. Antes de cambiar la política por defecto, contrastar en revisión independiente los episodios materiales de GBP/USD y AUD/USD, los cuatro conflictos preservados y controles simétricos. No activar H1 ni producción.

| Variante | BOS/CHoCH verificados | Altas externas (adquisición / sustitución) | Invalidaciones / suspensiones externas | Altas opuestas (tras invalidación / suspensión) | Cortes con momentum contrario al sesgo |
|---|---:|---:|---:|---:|---:|
| A (B coincide) | 301 | 164 (79 / 85) | 74 / 4 | 36 (33 / 3) | 425 |
| C | 230 | 136 (53 / 83) | 51 / 2 | 30 (30 / 0) | 361 |
| D | 238 | 130 (55 / 75) | 53 / 2 | 28 (27 / 1) | 326 |

En los tres caminos observables hubo **1.436 cruces locales**, **141 interacciones de salto de apertura** y **114 BOS internos** que no se convirtieron en BOS externo del mismo objetivo en el mismo corte. Son recuentos de eventos por camino, no ejemplos independientes ni aciertos de mercado.

#### Reproducción

```text
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_autoridad_h4.py DATOS_H4_PRE_RESERVA MATRIZ_PRIVADA SALIDA_NUEVA --atomico-desde BASE_SQLITE_CINCO_PARES
python -B -X utf8 -c "import sys; from pathlib import Path; sys.path.insert(0,'10_LABORATORIO/Experimentos'); from auditar_autoridad_h4 import compare_recorded_lineage as f; f(*(Path(x).resolve() for x in sys.argv[1:]))" BASE_SQLITE_CINCO_PARES SALIDA_NUEVA LINAJE_PRIVADO_NUEVO.json
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_CHROME_NUEVA --private-smoke REPLAY_PRIVADO
```

Guardar las salidas sólo bajo `Backtesting/Local` ignorado por Git. `BASE_SQLITE_CINCO_PARES` es el recibo anterior por instrumento; no exige repetir el replay congelado. Para Chromium, empaquetar los cuadros de A/B de las SQLite experimentales y los de C/D de la referencia como `H4_LECTURA_REPLAY_PRIVADO.json` (el mismo contrato MSG V2). La prueba del navegador comprueba selección de detector/corte, conteos y dashboard; identidad y enlaces completos se verifican adicionalmente en el comprobador de grafo y en SQLite.

- **285 pruebas** locales (282 anteriores y tres nuevas); **31.120** cuadros bajo permutación + reconstrucción SQLite; **194** prefijos truncados (184 simultáneos por método + 10 fronteras/probetas de desarrollo). **62.240** chequeos de estado y presencia del protector por carril para A/B y **22.754** comparaciones de precio recíproco no nulo en el control complementario, sin diferencias. Chromium: **16** cortes de EUR/USD por las cuatro variantes en el visor existente, sin diferencia de cuadro/panel.
- Fuentes congeladas; 7.790 velas de contexto 2024 y 7.770 cierres de desarrollo 2025. El punto de arranque no se recalibró. Sin GitHub Actions, datos privados publicados, producción, órdenes, H1 o reservas.
- Huellas privadas del control complementario: linaje `1b81bf918ead0fe8ec106d74bfa460a57acd1be19a26145fca77cb2c9700ed12`; precios recíprocos `a7878f5a9cd7c8ae5744907999c1f31ba5b95793b649718d03544ff303a45448`; diagnóstico de exclusiones `599f9fd1d2f9fc98378b0ef79c4bb8ac09fdaf7a35bfa118f65398d1d320dbc2`. Los recibos y las velas quedan en Eva.
- Graphify actualizado offline: 3.124 nodos / 8.041 aristas, código `e2675629765b66419fce1f1d4c16bfe04fd72b33`, grafo `1a29156ea34190fde2c68e9af81b31fce2421e2e2f24a52a7db7d3c6ab38b6ae`. Engram registra el dictamen de alcance y los criterios pendientes.

- Dos ejecuciones (antes y después de reforzar el resolvedor) produjeron el mismo agregado `8aac376b45958181d4cc4fa1e820193a575b6315717d418b766191b9c38e14a3` y el mismo linaje de 1.527 cortes; las diez bases de A/B coincidieron byte por byte. El caso adulterado sí cambió de aceptado a rechazado.

## E07/E08: ablación causal de autoridad H4

**Prerregistro.** Base `2280ba2`, E01 y candidato de referencia intactos. Usar SQLite MSG V2 de E01 para A/B en modo lectura, y los cuadros no alterados de C/D. Reusar lecturas de referencia para los 259 cambios. Correlación: unidad informativa = episodio por par y firma constante con velas contiguas, no tratar 1.512 cierres como 1.512 muestras independientes. Priorizar cuatro lotes con alternativas no resueltas y las divergencias de GBP/USD y AUD/USD. Mantener incertidumbre, y no elegir por voto, P/L o cobertura.

- [x] E07a. Recuperar los 1.512 cierres de oposición, los 259 cambios y los 4 lotes; trazar por corte cada lectura, protector, objetivo, pivote y parentesco vía IDs existentes. A/B es un camino para agregados; ambos se contrastan. No promover relaciones entre métodos por precio cercano, amplitud o simultaneidad.
- [x] E07b. Distinguir rector externo, momentum interno, promoción causal de linaje, conflicto entre detectores e indeterminación dentro de un método. Comparar autoridades rivales con niveles disponibles al abrir; sólo contar refutación si el mismo OHLC invalida directamente un protector vigente bajo una ruptura continua por cierre, nunca por un salto o toque. Si ambos siguen acreditados, conservarlos separados. La comparación no produce una quinta señal.
- [x] E08a. Ablación contrafactual de **un paso** desde el mismo estado registrado, no una nueva estrategia acumulativa. Quitar por separado persistencia, contención, promoción, requisito de testigo BOS externo, desplazamiento/escala, genealogía y abstención. Para no introducir evidencia futura, no retirar publicación causal, orden de cierres ni identidad de pivotes. Contrastar cinco pares, espejo exacto en controles, prefijos y guardas sobre datos autorizados. Un relajamiento cuenta como error de contrato si permite autoridad sin evidencia, no como pérdida/ganancia de mercado.
- [x] E08b. Tras los controles individuales, cruzar pares de guardas dos a dos con los mismos estados de partida. Distinguir guardas posiblemente redundantes sólo en la muestra de evidencia de que sean redundantes en general. Comparar por regla, par, método, episodio y signo. Una regla que reduzca abstenciones sin evidencia queda rechazada. Si la muestra no identifica una regla universal, no certificarla.
- [x] Cierre. Ejecutar regresión, verificar paridad con SQLite y repetición de prefijos; publicar resultados agregados, código y comandos; guardar evidencia privada sólo en Backtesting/Local, actualizar checklist, bitácora, Engram y Graphify. No abrir reservas, cambiar D1, activar H1/producción, usar Actions o contactar a Grok.

**Operacionalización fijada antes de examinar E08:** una oportunidad es un cruce de cierre registrado por el observador existente, no un cuarto detector. Comparar conservar la protección entre velas sin nuevo otorgamiento frente a exigir un otorgamiento cada vela; contener un cruce interno frente a tratarlo como aspirante externo; exigir una promoción explícita de un BOS interno; exigir testigo BOS externo; y exigir el objetivo y el protector exactos de un tramo externo confirmado antes de abrir. `Escala sola` es un control alternativo, no un umbral de admisión: usar la mediana del logaritmo del rango relativo de los tramos confirmados de 2024 por par y método, sin recalibrar con 2025; medir cruce con/sin respaldo en ambos lados del umbral. `Sin abstención` deja visibles todas las propuestas incompatibles, sin sustituirlo por una prioridad. La elegibilidad temporal no se abla: un pivote confirmado al cerrar sólo puede emplearse a partir de la apertura de otra vela. Las combinaciones de guardas se calculan después de las individuales y no se reutilizan como estados en velas siguientes.

### Resultado de E07/E08

**Dictamen de desarrollo:** se completó el protocolo de agrupación y ablación. **No se justifica elegir una autoridad común para los cinco pares.** No se introdujo ninguna regla nueva en el motor. Solo cambian el auditor, sus pruebas y la documentación; el histórico, E01, el candidato congelado, las estructuras de MSG V2 y el visor quedan intactos. La ablación es una comparación en el mismo corte, no una nueva trayectoria histórica de cada política ni una regla para operar.

#### E07: de cierres repetidos a episodios

Dos cortes pertenecen al mismo episodio sólo si son adyacentes en el historial H4 completo, sus aperturas están a cuatro horas y conservan la firma. La firma direccional incluye A/C/D, incluso si una lectura no participa en la oposición. La firma material añade fase, momentum, conflicto, estado e identidad de autoridad. A/B se verificaron por separado y se cuentan una vez.

| Par | Cierres opuestos | Episodios direccionales | Episodios materiales | Cierres que cambiaron con E01 | Episodios materiales de cambio |
|---|---:|---:|---:|---:|---:|
| EUR/USD | 279 | 19 | 52 | 0 | 0 |
| GBP/USD | 135 | 17 | 32 | 44 | 5 |
| USD/JPY | 509 | 34 | 76 | 0 | 0 |
| AUD/USD | 347 | 24 | 41 | 215 | 26 |
| EUR/GBP | 242 | 22 | 40 | 0 | 0 |
| **Total** | **1.512** | **116** | **241** | **259** | **31** |

- **Qué se pudo decidir:** la evidencia causal permite clasificar y trazar cada lectura. Bajo el criterio preregistrado, **0 de 1.512** cierres tuvo ruptura continua y acreditada de un protector con rival intacto en ese mismo corte. Hubo 4.050 observaciones protector×método intactas en el corte, 132 sin decisión por hueco y 3 compromisos sin cierre acreditado (saltos de precio en 2 cierres de GBP/USD, aunque los relojes fuesen contiguos). No convierten la observación en giro ni el empate en acuerdo. Esta cohorte observa el sesgo acreditado al cierre: por construcción puede dejar fuera a un detector que acaba de invalidar su protector. No prueba que nunca se rompan las protecciones rivales. En 1.486 cortes al menos un método opuesto conservó protección pero no una fase resuelta (`PROTECTED_UNRESOLVED`).
- **Control complementario posterior a la revisión interna:** seleccionar las oposiciones por lo que estaba activo **al abrir** evita excluir de antemano al que pierde su protector. De 1.511 cierres con lecturas opuestas a la apertura, **59** refutaron al menos una protección en ese corte: 101 comparaciones de pares, todas con el protector roto invalidado y el rival aún activo al cierre. En siete de esos cierres quedó otra oposición entre lecturas al final. Esto permite descartar una protección concreta, no coronar al detector sobreviviente ni decidir los 1.512 desacuerdos que se mantuvieron al cierre.
- **Dónde se concentra lo material:** 158 cambios de E01 pasan de autoridad activa a invalidada (44 GBP/USD y 114 AUD/USD); en otros 63 de AUD/USD la dirección cambia con ambos protectores activos. Los 38 restantes recuperan una dirección tras suspensión (24) o invalidación (14). Son comparaciones congelado/atómico, no transiciones de una sola trayectoria de mercado.
- **Empates preservados:** 4 lotes A/B, 2 de contexto y 2 de desarrollo; 8 propuestas y sus relaciones propuestas, sin padre efectivo ni BOS/CHoCH/alta de autoridad en esos cortes. En el ledger están los IDs existentes de lectura, nivel, testigo y parentesco; no se mezcla linaje de A/C/D en una quinta señal. Se comprobó por separado la paridad de 12.216 comparaciones de método×antes/después del linaje previo; los 53 casos nuevos se recuperan del SQLite E01, no de ese archivo previo.

#### E08: qué hace cada freno

**Denominador:** 2.236 oportunidades de cruce por identidad de objetivo, consolidando los duplicados de la misma vela dentro de cada camino. 430 tenían BOS externo acreditado. Los recuentos agregan A, C y D por par: no son observaciones de mercado independientes. Cuando se quita una guarda se siguen exigiendo todas las otras, además de disponibilidad a la apertura y cierre continuo. Los candidatos admitidos hipotéticamente nunca se incorporan a MSG V2 como autoridad.

| Regla o control | Resultado medido | Decisión |
|---|---|---|
| Renovar protección en cada vela, sin persistencia | Se perderían 14.214 estados por camino×corte con protector que seguía activo sin un nuevo otorgamiento. | Mantener persistencia mientras el protector siga vigente. No usarla para revivir niveles invalidados ni negar un hueco que comprometa el precio. |
| Quitar testigo BOS externo | Añade 45 admisiones sin BOS externo acreditado aun conservando el control geométrico de linaje externo vigente y los otros filtros del auditor. Ninguna provino de una interacción registrada sólo como defensa del protector. | No sustituir el testigo por un cruce local. Es necesario para este contrato; no es un resultado de precisión de mercado. |
| Quitar contención, promoción explícita o linaje, de uno en uno | 0 admisiones nuevas por separado con las demás guardas activas. No demuestra redundancia general: son condiciones que se solapan con el testigo. | Conservar alcance e identidad. Dos promociones previamente acreditadas conservan el mismo pivote interno, vigente a la apertura, con objetivo externo distinto. |
| Quitar juntos testigo y linaje | 1.121 admisiones sin respaldo, 1.076 no aparecen al retirar uno por separado. Quitar testigo y protección persistente contra transferencia opuesta da 95: 50 sólo aparecen al retirar ambas guardas. | Mantener estas salvaguardas coordinadas. Quitar las cinco admite 1.806 casos extra, un control negativo, no una alternativa candidata. |
| Usar sólo desplazamiento relativo | Sobre la mediana 2024: 342 cruces acreditados y 624 no acreditados. Bajo el umbral: 88 acreditados y 680 no acreditados. Otros 502 no tenían tramo de tamaño disponible al abrir. | El tamaño describe escala y no separa autoridad. No imponer este umbral como condición necesaria ni suficiente. |
| Quitar abstención en lotes incompatibles | Abriría 8 alternativas durante contexto+desarrollo (4 en 2025); la misma vela no aportó un testigo para elegir. | Mantener ambas en el grafo como propuestas, no como gobernantes. No usar el orden ni un voto duplicado de A/B. |

Se probaron las cinco guardas de admisión por separado y sus 31 subconjuntos no vacíos, incluyendo cada interacción de dos guardas. Persistencia como duración de autoridad, escala sola y abstención tienen además sus propios controles. **Ninguna guarda queda demostrada redundante en general.** Los efectos son de un paso sobre oportunidades del observador congelado: no estiman el recorrido que habría seguido una política alternativa acumulativa, ni falsos positivos o negativos de mercado. Una ablación que sólo produce más autoridad sin evidencia no se acepta.

#### Repetición y puerta de aceptación

- **288 pruebas locales** (285 acumuladas y 3 nuevas), **40 prefijos** comparados, **62.240 cuadros** para reflejar precios y lados sobre los mismos hechos de MSG V2, cero diferencias en el resultado de ablación. El control espejo verifica el auditor y no vuelve a calibrar los detectores. Chromium repitió los **16** cortes locales de EUR/USD con el visor existente.
- Recibo privado agregado: SHA-256 `b50a7a2165a427bc477c6fef39f55f3a8c10618a8712f168e8d5113ba6a6a60b`. Cinco ledgers privados generados en el Backtesting local, con identificadores y testigos por corte. Los seis JSON del protocolo primario (agregado y cinco ledgers) coincidieron byte por byte en la segunda corrida desde las mismas bases. El control complementario a la apertura conserva las métricas primarias y añade su propio agregado SHA-256 `1ddfec20733358f5a695cfbd339d939b937e514842523c09c87186586a6a79d7`. Se usan los archivos SQLite originales en modo inmutable, validando corte mínimo/máximo antes de leer cuadros.
- Graphify offline actualizado contra código `08ef595e92fa5fc2ed674d64f2efd133006971da`, **3.146 nodos / 8.093 aristas**, SHA-256 `48739885f10e699ef7c9187bb99576150a0ced07a84b62a2fdc8412ac6afe305`. Engram y bitácora guardan decisión y límites.

```text
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_autoridad_h4.py BASE_SQLITE_CINCO_PARES BASE_SQLITE_CINCO_PARES SALIDA_PRIVADA_NUEVA --reglas-desde SQLITE_E01_VERIFICADO
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_CHROME_NUEVA --private-smoke REPLAY_EURUSD_PRIVADO
```

Todos los insumos/salidas privados están bajo Backtesting/Local ignorado por Git. `BASE_SQLITE_CINCO_PARES` y `SQLITE_E01_VERIFICADO` corresponden a la corrida anterior de cinco pares y sus SQLite confirmadas. Se conserva `OBSERVE_ONLY_NO_ORDER` y `entry_authorized=false`. Sin D1, H1, reservas, Grok, GitHub Actions, OHLC privado publicado, producción ni órdenes.

**Siguiente puerta, no certificada:** revisión metodológica independiente, con rúbrica previa y selección estratificada por episodio: GBP/USD invalidaciones frente a saltos, AUD/USD autoridades activas opuestas, dos ascensos causales y cuatro lotes de abstención con controles simétricos. No elegir regla universal hasta contar con evidencia adicional que pueda refutarla. Los pasos de investigación E07/E08 quedan completados dentro de su alcance; la certificación H4 sigue abierta.

## Genealogía causal H4: autoridades que compiten

**Prerregistro.** Base `965c46c`; sólo 2024 contextual y 2025 desarrollo, SQLite inmutables, E01, E07/E08 y motor intactos. Un episodio agrupa cortes adyacentes en el historial completo con aperturas H4 separadas por 14.400 s y las mismas dos autoridades; otro episodio de la misma pareja no es evidencia independiente. Las ramas se nombran «referencia» y «E01» en el informe privado, nunca en las fichas ciegas.

- [x] Recuperar los 63 cortes AUD/USD con dirección opuesta y ambos protectores activos; agrupar por pareja exacta de autoridades e interrupciones.
- [x] Reconstruir pivotes confirmados, parentesco, BOS/CHoCH, origen y cierre habilitante, activos al abrir/cerrar, reemplazos y protección de cada rama. Contrastar el primer ancestro diferente y la primera lectura con efectos; no equiparar el origen de un pivote con el momento en que se conoció.
- [x] Falsación: para afirmar jerarquía compatible, exigir parentesco o contención estricta con evidencia conocida y distinguir alcance externo de momentum interno. Un cruce continuo del protector de una rama y el rival intacto refuta esa autoridad localmente; no valida una metodología. Un salto, mecha, amplitud, coincidencia de precios o orden de eventos no decide. Sin testigo, conservar el conflicto.
- [x] Separar qué se sabía en el primer corte de lo que sólo se supo más tarde. Comparar en cinco pares (oposición, invalidación verificada, dos ascensos y cuatro lotes de simultáneos preservados).
- [x] Fichas ciegas: un corte por pareja prioritaria (primera exposición); cubrir los cuatro pares restantes, refutaciones, ascensos y simultáneas, deduplicar. Una ficha recibe prefijo OHLC sin ramas, niveles seleccionados por el motor, resultados, símbolo, fechas originales ni etiquetas de estrato. Congelar rúbrica, identificadores opacos y SHA-256; clave privada aparte. No enviar a ningún revisor.
- [x] Validar con prefijos, pruebas espejo, SQLite y visor existente; publicar sólo código, agregados y recibos. Actualizar plan, bitácora, Engram y Graphify. Certificación pendiente de revisión independiente, no abrir reservas ni activar D1/H1/producción.

### Resultado de la auditoría genealógica H4

**Dictamen:** los 63 cierres prioritarios de AUD/USD contienen **dos pares de autoridades rivales y cuatro episodios materiales**. La diferencia surge al dar alcance a una pierna que usa pivotes compartidos, antes del BOS que acredita cada rama. No es un simple cambio de etiqueta, no es interno contra externo, y no hay evidencia suficiente para escoger una metodología común.

| Par de autoridades | Cierres y episodios | Primer testigo estructural relevante | Lo que se podía decir al corte | Qué ocurrió después |
|---|---|---|---|---|
| AUD-1 | 15; 1 episodio | Un mismo lote confirma un máximo y un mínimo. La referencia usa la pierna alcista como referencia externa; E01 rechaza el enlace simultáneo. El BOS de la referencia 44 horas después apunta al pivote exacto de ese lote. En ese mismo cierre, un CHoCH de E01 invalida **su propia** protección bajista anterior. | E01 no deduce el giro del CHoCH. Doce horas antes de su propio BOS bajista posterior, ambas ramas conocen los mismos extremos de esa nueva pierna: referencia la deja sin clasificar, E01 la admite como referencia geométrica. En el corte de disputa cada autoridad tiene su propio BOS externo y protector. Los intervalos objetivo–protector se solapan o tocan según la comparación, sin contención estricta. | Primero la alcista queda suspendida, no refutada por un cierre continuo; después se sustituye la bajista. No alcanza para elegir ganador del episodio. |
| AUD-2 | 48; 3 episodios (5, 16 y 27 cierres) | La primera diferencia de alcance en las piernas compartidas aparece 12 días y 4 horas antes de la sustitución alcista de referencia: ésta admite una referencia externa; E01 ve contacto con el borde, no contención estricta. Otras piernas de extremos iguales reciben clases distintas. La pierna bajista posterior queda sin clasificar en referencia y como externa geométrica en E01, cuatro horas antes de su BOS. | Referencia sustituye el protector alcista con BOS y E01 adquiere un protector bajista con su propio BOS. Sus intervalos objetivo–protector son disjuntos, no una relación padre–hijo probada. Ambas lecturas son externas en sus grafos; no atribuir la diferencia a momentum interno contra sesgo externo. | Tras el último corte compartido, la protección bajista queda invalidada por cierre y la alcista original es sustituida en ese mismo corte. Se descarta el protector bajista en ese momento, no se certifica la rama alcista ni se retrodata la decisión. |

**Linaje comprobado.** Para las decisiones auditadas, el enlace `h4_structural_cause` lleva de autoridad a BOS/CHoCH; `h4_leg` liga la pierna, `hierarchy_start/end` sus pivotes y `h4_target/h4_new_protection` los niveles realmente usados. Se distingue origen de confirmación y se comprueba disponibilidad a la apertura. En AUD-1 el CHoCH invalida la autoridad anterior de E01 pero no es padre directo del BOS bajista posterior. En ambos pares, la primera diferencia geométrica global en contexto 2024 **no demuestra** una causa para los casos de desarrollo; se registró aparte del primer testigo relevante y de cinco diferencias con extremos compartidos. La comparación de intervalos es geométrica; disyunción o solapamiento no acreditan autoridad.

**Contraste de los otros pares.** De los 1.512 cierres opuestos A/C/D del análisis anterior, la evidencia focal se cruzó con lecturas, autoridades y BOS/CHoCH de los cinco pares. Se verificó un ejemplo de refutación desde apertura por par y se separó de la oposición aún acreditada al cierre. En GBP/USD se conservó la diferencia activa→invalidada de E01 como control, sin tratar un salto como ruptura. Se conservaron dos ascensos de identidad estricta (EUR/USD, AUD/USD) y cuatro lotes simultáneos sin alta/BOS/CHoCH en ese corte (tres EUR/USD, uno EUR/GBP). No se cuentan 63 cierres ni cuatro episodios como 63 ni cuatro confirmaciones independientes.

#### Evidencia, reproducción y estado de revisión

- **290 pruebas locales**, 4 prefijos reconstruidos desde SQLite para los dos pares, **121 comprobaciones espejo de BOS/CHoCH referenciados** (pueden repetirse entre cadenas), y 16 cortes de AUD/USD en el visor MSG V2 con A/B/C/D. Se usan los mismos detectores y todas las lecturas heredadas; no se crea un grafo, laboratorio ni política paralela.
- Paquete ciego `H4_REVISION_METODOLOGICA_CIEGA_PRIVADA.zip`: **19 fichas**, prefijo H4 normalizado hasta el corte, gráfico sin etiquetas de motor, rúbrica congelada, plantilla y manifiesto. Sin símbolo, fechas originales, ramas, niveles destacados por el motor ni estrato. Clave y vínculos a los casos reales se guardan aparte, no viajan en el ZIP. SHA-256 del ZIP `26991a9b5f4fdbb53b14f5a8ec4c1c70a2af1e21c2831e52830d03c676308031`; manifiesto `50cb7368dc8c05eba24b5e78c75868b3e1c45439ab496540ca7598682e76cdc3`. La selección y las fichas se conservan privadas; no se contactó a Grok ni a otro revisor.
- Versionado: Prerregistro `cd20e5f`, auditor `83601be`. Una primera prueba unitaria detectó un supuesto innecesario sobre hojas sin aristas; se corrigió sin modificar la geometría ni las autoridades. Corrección `35362a2`, dejando 290 pruebas verdes. Una réplica de los cinco ledgers, el agregado, el ZIP y la clave coincidió byte por byte. SHA-256 del agregado `b0e0a544a0995b0a408c65a02e9e22781d9a2471032770ed36fd0aa0e6a9cf81`. Sin D1, H1, reservas, producción, órdenes o Actions.

```text
python -B -X utf8 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_autoridad_h4.py BASE_SQLITE_CINCO_PARES RECIBO_E07E08_APERTURA SALIDA_PRIVADA_NUEVA --genealogia-desde SQLITE_E01_VERIFICADO
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_CHROME_NUEVA --private-smoke REPLAY_AUDUSD_PRIVADO
```

Graphify se actualizó en modo offline sobre `35362a2e84c0edcb95c613d71c3931354d2db8e6`: 3.168 nodos, 8.157 aristas, huella `81f04048eb7ae58ecc42920a8f199fe3c2065552b2f06977b24f2aabd16243f5`. Engram registra el dictamen y los límites sin compartir la clave.

Mantener entradas y salidas bajo Backtesting/Local, modo `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`. La auditoría está cerrada en su alcance técnico y **H4 está listo para solicitar revisión metodológica independiente**, no para certificarlo. El siguiente paso, sólo si se autoriza, es entregar el ZIP sin el informe de respuestas, fijar la devolución por huella y recién después abrir la clave privada para conciliar desacuerdos. Hasta entonces se conserva el motor actual sin regla universal, sin H1 y sin abrir las reservas.

## Nacimiento y persistencia de autoridad H4: conciliación de la ronda ciega

**Dictamen: evidencia metodológica insuficiente; se refuta la hipótesis de que el motor necesita una autoridad previa para su primer nacimiento.** No se cambia el motor congelado. Auditoría privada de la ronda 19/19, seis JSON intactos, ocho hashes del entregable y seis manifiestos de evidencias verificados. Se cotejaron los IDs y cortes contra las velas neutrales y, al quedar sellados los dictámenes, se conciliaron los cortes en privado con SQLite. No se publican vela, ID, precio, fecha de caso ni clave.

| Comprobación | Resultado |
| --- | ---: |
| Ramas del Espía / cruces de cuerpo con nivel disponible estrictamente antes de abrir | 68 / 61 |
| Candidatos de ventana 8 / robustos en 4, 8 y 16 | 21 / 10 |
| Geometría válida al nacer / aún intactos al corte | 10 / 7 |
| Refutados después de la ruptura, no antes | 3 |
| Primeras adquisiciones en 5 pares × A/B/C/D y A/B con E01 | 30/30 sin autoridad previa |
| Ciclos de parentesco / autoridad anterior en los grafos consultados | 0 |
| Estados del motor en 19 fichas × 6 vistas | 76 activos, 38 invalidados |
| Concesiones con objetivo y protector exactos en las siete ramas × 6 vistas | 0/42 |

Los 76 estados activos refieren a autoridades del motor en el corte, **no** a confirmaciones del objeto que propuso el Espía. De 264 comparaciones referencia extrema × vista (no independientes, pueden repetirse entre ramas), 164 eran pivotes confirmados sin concesión previa como protector externo, 34 no eran pivotes confirmados en esa vista y 66 habían ejercido esa función alguna vez. Solo en dos comparaciones seguía activa esa protección al abrir la vela. Por tanto, intacto, previamente protegido y actualmente gobernante son tres atributos distintos.

### Condición inicial y límites de la rúbrica

La jerarquía emite primero una referencia **geométrica** (`INITIAL_GEOMETRIC_REFERENCE_ONLY`). El motor puede emitir `ACQUISITION_BY_CLOSED_BREAK` con asignación previa ausente: requiere una pierna elegible, un objetivo preconocido, un cruce válido por cierre y un protector causal no comprometido. Un reemplazo exige otra cadena; en la misma dirección puede ser `FRESH_SAME_DIRECTION_EXTENSION`, sin que el protector anterior tenga que ser roto. Suspender por discontinuidad, invalidar por cierre y reemplazar son transiciones distintas; ninguna borra el historial. No se demostró caducidad por edad ni subordinación por amplitud.

La rúbrica de la ronda aislada pide padre **o registrar su ausencia**; no exige explícitamente una autoridad anterior, pero no dice qué testigo permitiría aceptar un primer nacimiento sin ella. Los archivos no tienen etiquetas de autoridad del motor por diseño. En varios dictámenes el padre exterior fue usado como condición decisiva, y los métodos geométricos no fueron idénticos. La abstención no prueba error del motor ni independencia suficiente. Separar una prueba de nacimiento sin padre de una prueba de transferencia; especificar además si la confirmación exactamente al abrir es admisible. El filtro del Espía se reprodujo con desigualdad estricta y no redefine el contrato congelado del motor.

### Hipótesis y siguiente contraste

- **Nacimiento:** con una pierna geométrica causal y cierre elegible, el estado inicial puede pasar a activo sin apuntar a una autoridad anterior. Refutar si hace falta un nodo futuro, un padre acreditado o un cruce no corroborado.
- **Persistencia/reemplazo:** un protector previo intacto puede dejar de gobernar únicamente con una causa trazable; comparar reemplazo del mismo sentido e invalidación/suspensión mediante controles espejo. Refutar si un movimiento local promueve autoridad sin un nuevo testigo estructural.
- **No retroactividad:** comprobar nacimiento con el prefijo al cierre que concede autoridad y supervivencia por separado. Un cierre que invalide después no debe alterar el registro original.

Reproducción en el checkout congelado con los originales custodiados: ejecutar `python -B -X utf8 <carpeta-privada>/AUDITAR_PERSISTENCIA_H4.py <carpeta-privada>` desde la raíz. El auditor abre SQLite en modo lectura inmutable y comprueba que el rango permanece en 2024–2025. Verificación local de la suite unitaria del laboratorio: 266 ejecutadas, una omisión, cero fallos. La integración general no se declara revalidada en este entorno; depende de módulos heredados no disponibles. Se conserva la referencia histórica de 290 pruebas. Sin cambios de código del motor ni apertura de reservas.

### Validación visual obligatoria del ciclo de autoridad H4

**Prerregistro (base `b777932`).** Antes de elegir fichas finales, separar nacimiento, persistencia, reemplazo e invalidación. No adjudicar por concordancia con el motor. Un pivote nace geométricamente y se conoce al confirmarse; un protector sólo gobierna si existe un evento de autoridad trazable. Un nivel intacto no prueba autoridad. Un cierre contra un protector puede invalidar sin confirmar un giro. Si dos cadenas rivalizan y falta el testigo que las ordena, mantener incertidumbre. Comparar estrictamente antes de la apertura con el caso de confirmación exactamente a la apertura, registrando la diferencia sin cambiar el contrato congelado.

- [ ] V01. Nacimiento alcista sin autoridad anterior.
- [ ] V02. Nacimiento bajista sin autoridad anterior.
- [ ] V03. Persistencia de identidad y estado sin nueva concesión.
- [ ] V04. Reemplazo alcista: nuevo BOS, protector anterior intacto.
- [ ] V05. Reemplazo bajista: nuevo BOS, protector anterior intacto.
- [ ] V06. BOS interno sin traspaso externo.
- [ ] V07. CHoCH: invalidación sin reversión automática.
- [ ] V08. Concesión opuesta posterior por evidencia nueva y fecha propia.
- [ ] V09. Protector histórico intacto y sustituido, distinguible del vigente.
- [ ] V10. Autoridades candidatas incompatibles y sin selección arbitraria.

**Evidencia de cierre de cada casilla:** ejemplo artificial espejo, controles positivos/negativos/ambiguos, ejemplo histórico autorizado donde exista (si no, declarar ausencia), y comparación reproducible vela a vela en el visor H4 con MSG V2. Capturas antes, al cierre y después; mostrar nivel, pierna, origen, confirmación, corte de disponibilidad, evento acreditante o motivo de abstención, y enlaces tipados del grafo. Distinguir sesgo externo de momentum interno. BOS/CHoCH: segmentos horizontales; FVG: rectángulo entre precios; candidatos y confirmados: marcadores distintos; identificar protecciones vigente, sustituida, suspendida e invalidada sin borrar su historial. No exponer futuras confirmaciones en capturas de prefijos. Una captura no sustituye SQLite/replay ni el control de prefijos.

La evidencia sintética puede salir a GitHub con instrucciones; la histórica y sus capturas son privadas, sólo del desarrollo 2024–2025. Ejemplos explicados y respuestas van en el material didáctico, nunca en el futuro paquete neutral del revisor. El chat de explicación de GPT debe usar los ejemplos acompañados de su alcance; no dibujar en la conversación de Dot. Certificación independiente sigue abierta.

**Subhito visual de desarrollo:** [galería y replay sintético](Evidencias/H4_AUTORIDAD_VISUAL/README.md). Los diez escenarios están representados mediante siete familias espejo: 14 replays y 42 capturas del visor existente. Cada uno de esos 42 cortes coincide tanto con su prefijo rehecho desde cero como con su reconstrucción SQLite. El caso ambiguo usa A+E01: la primera búsqueda sin mechas amplias no produjo el caso espejo; una vela exterior sintética permitió reproducir dos propuestas simultáneas, sin promoverlas. No se infiere frecuencia de mercado. Paridad acumulada del visor: 88 visitas forward/back y 352 visitas con cambio de variante. Las diez casillas metodológicas no se marcan: faltan pares históricos focales, adjudicación y revisión independiente. No se reabrieron reservas.

### Contraste histórico del ciclo H4: protocolo previo al recuento

Base visual y de motor: `971e0f9`; 2024 aporta contexto y sólo 2025 integra los denominadores. Cinco pares, A/B/C/D congelados; A/B+E01 se informa aparte, no se mezcla para inflar el recuento. Cada fila es una vista-cierre o un evento; no equivale a observaciones independientes. No se abren reservas.

- [x] H1. Verificar primer otorgamiento: no hay autoridad anterior, ruptura por cierre continuo de objetivo previamente conocido, pierna y protector disponibles a la apertura, sin compromiso de protección. Reportar también corte exacto de apertura como clase separada.
- [x] H2. Persistencia: la misma identidad permanece activa entre cierres, sin nueva concesión. Contraejemplo: una invalidación o suspensión no se contabiliza como persistencia.
- [x] H3. Reemplazo: referencia anterior activa, misma dirección, objetivo nuevo de mayor alcance y protector nuevo; separar viejo nivel sin toque durante la vela de reemplazo de viejo nivel sin ruptura de cierre desde la concesión.
- [x] H4. BOS interno: confirmar objetivo a la apertura, preservación de autoridad externa en controles válidos y exclusión de coincidencias con un BOS externo por causa distinta.
- [x] H5. CHoCH: una ruptura continua del protector invalida, no autoriza sentido opuesto en el mismo cierre sin otro testigo independiente; distinguir salto y suspensión. Rearme opuesto: fecha posterior y BOS propio, no la pérdida anterior.
- [x] H6. Propuestas incompatibles: conservar ambas sin elegir por amplitud, edad u orden; no atribuir esta regla a variantes congeladas que no implementan E01.
- [x] H7. Reconciliar 7 ramas × 6 vistas con primera diferencia de evidencia y los dos protectores antiguos vigentes. Veredicto previo no es verdad de referencia.
- [x] H8. Confirmar paridad SQLite/prefijos y navegador mediante cortes pre/evento/post. Visualizaciones con velas reales sólo en el espacio privado autorizado.
- [x] H9. Ejecutar pruebas disponibles, publicar agregados y registrar límite metodológico. Rechazar cualquier transición causalmente inconsistente, no certificar por mero acuerdo.

Para primera adquisición, basta como **hipótesis comprobable** una pierna causal elegible con ruptura continua por cierre y un posible protector anterior a la apertura; no basta la geometría sola. Para sustituir autoridad previa, además debe explicarse cuál gobernaba a la apertura y por qué un nuevo testigo tiene alcance. La suspensión conserva historia pero no concede dirección. Estas reglas son falsables mediante casos espejo, controles negativos, y contraste de linaje y causa contra OHLC. No son criterios de verdad por concordancia con la implementación ni licencia para abrir reservas.


#### Resultado histórico y conciliación del ciclo H4

**Dictamen: comportamiento causal reproducido en desarrollo; aceptación metodológica independiente pendiente.** Base inicial sincronizada `971e0f9`; prerregistro `652a95d`. Se releyeron el plan, el índice HSI/H4, la bitácora, Engram, el inventario de Graphify, los seis dictámenes originales y los 14 replays / 42 PNG sintéticos. Las huellas coinciden y la conciliación conserva los originales sellados. El detector, la autoridad, el visor, D1, H1 y producción no se modificaron.

##### Cinco pares, variantes congeladas A/B/C/D

Cada par aporta **1.554 cierres únicos de 2025 × cuatro vistas**. Los números se contabilizan por vista y no constituyen muestras independientes. P = misma autoridad al abrir y cerrar sin nueva asignación; R = sustitución en la misma dirección sin toque del protector previo en la vela del reemplazo; I = BOS interno sin cambio externo / de esos, con un protector externo que sigue activo. C = CHoCH externo con invalidación sin alta opuesta en ese cierre; S = suspensión externa; O = alta en sentido contrario posterior a C / a S.

| Par | Cierres × vista | P | R alcista / bajista | I | C | S | O |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| EUR/USD | 6.216 | 4.021 | 55 / 22 | 47 / 32 | 42 | 2 | 26 / 2 |
| GBP/USD | 6.216 | 3.248 | 32 / 49 | 15 / 9 | 54 | 5 | 31 / 3 |
| USD/JPY | 6.216 | 3.902 | 22 / 20 | 28 / 22 | 44 | 3 | 18 / 2 |
| AUD/USD | 6.216 | 3.472 | 33 / 30 | 18 / 6 | 53 | 4 | 22 / 2 |
| EUR/GBP | 6.216 | 3.941 | 44 / 29 | 42 / 20 | 59 | 0 | 32 / 0 |
| **Total** | **31.080** | **18.584** | **186 / 150** | **150 / 89** | **252** | **14** | **129 / 9** |

- **Nacimiento:** las primeras 20 asignaciones congeladas y las 10 de A/B+E01 nacieron sin autoridad previa en el contexto de 2024. En las 30, objetivo, protector y pierna ya se conocían estrictamente antes de abrir. Ninguna se atribuye a los denominadores de 2025 ni a una certificación.
- **Reemplazo e integridad:** en las 336 sustituciones congeladas cambió la identidad del protector, hubo BOS propio y no se tocó el protector anterior en la vela del cambio. En **334/336** tampoco se observó un cierre del lado comprometido mientras protegía, según OHLC. Las otras dos comparaciones son **un episodio GBP/USD repetido en A/B**, también visible en A/B+E01. Un salto de precio cruzó la protección pese a que el reloj marcaba continuidad. El motor registró `OPEN_JUMP` / `OPEN_ALREADY_BEYOND`, no CHoCH, y conservó la autoridad y dirección alcista; el siguiente cierre regresó al lado protegido. Distinguir autoridad activa, precio intacto y continuidad del reloj. La conducta es reproducible; queda como límite metodológico y no se cambia sin decidir el tratamiento de estos saltos.
- **Separación interno/externo:** 150 de 161 BOS internos no tuvieron cambio externo en su vela. Los otros 11 coincidieron con un evento externo trazable por separado; la coincidencia no demuestra ascenso automático. Las 252 invalidaciones externas tuvieron CHoCH acreditado sin nueva autoridad en ese cierre. Las 129 adquisiciones opuestas posteriores tuvieron su propio BOS; no se retrodató el cambio.
- **Comparación E01 separada:** 15.540 cierres-vista; 8.280 persistencias, 170 reemplazos sin toque en esa vela (94 alcistas / 76 bajistas; 168 sin un cierre previo del lado comprometido), 84 BOS internos sin transferencia de 94, 148 invalidaciones sin giro inmediato y 8 suspensiones. Posteriormente hubo 66 altas opuestas tras invalidación y 6 tras suspensión. Cuatro lotes-vista incompatibles quedaron sin selección ni cambio exterior (EUR/USD 2, EUR/GBP 2); A/B pueden repetir el mismo episodio. No declarar que la política congelada se abstiene porque E01 lo haga, ni promover E01 por ese recuento.

##### Las siete propuestas de la ronda ciega: por qué no coinciden

| Par | Ramas | Comparaciones | Ambos pivotes disponibles | Falta objetivo | Falta protector, objetivo presente | Referencia anterior activa |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EUR/USD | 0 | 0 | 0 | 0 | 0 | 0 |
| GBP/USD | 2 | 12 | 12 | 0 | 0 | 2 |
| USD/JPY | 1 | 6 | 4 | 2 | 0 | 0 |
| AUD/USD | 2 | 12 | 8 | 0 | 4 | 0 |
| EUR/GBP | 2 | 12 | 0 | 4 | 8 | 0 |
| **Total** | **7** | **42** | **24** | **6** | **12** | **2** |

- **Primera diferencia causal:** en 18 vistas faltaba confirmar al menos una identidad exacta al abrir la vela. En las otras **24**, ambos pivotes sí estaban disponibles, pero el orden de los dos pivotes no permite la pierna congelada. Las siete lecturas ponen primero el objetivo y entre 6 y 54 velas H4 después el protector (todavía antes de la ruptura). La pierna congelada requiere protector como inicio y objetivo como final posterior, con ese mismo linaje para la asignación. Por tanto, **0/42 coincide en objetivo + protector exactos**; el desacuerdo comienza por disponibilidad u orden de linaje, no por una votación de autoridad al cierre.
- **Qué se ejecutó realmente:** 6/42 tuvieron CHoCH en el nivel exacto propuesto, porque ese nivel era el protector vigente, no un objetivo ganable mediante BOS. Las otras 36 no tuvieron evento estructural sobre ese objetivo exacto. Ni la alternativa del revisor ni el motor congelado son por sí solos verdad de referencia.
- **Referencias anteriores:** 66 comparaciones tenían una referencia que había sido protector, pero sólo 2 seguían activas al abrir. Ambas son el mismo protector de **una rama GBP/USD en C/D**. Se acreditó en una extensión bajista antes de formarse el objetivo del revisor; conservó identidad activa al abrir y cerrar, sin toque ni nueva concesión. No confundir estas dos vistas con dos episodios ni con el distinto ejemplo del salto GBP/USD.
- **Clasificación:** no se encontró un error de ejecución del motor frente a su contrato actual en los 42 contrastes. Sí se confirmó un defecto documental, la guía visual ausente del índice, corregido y probado. El orden protector–objetivo es una discrepancia metodológica verificable; la retención ante el salto con reloj continuo queda abierta. No se retocó el candidato.

##### Criterios, reprocesamiento y siguiente orden

- **Respaldado técnicamente:** nacimiento causal sin autoridad anterior; continuidad de identidad; sustitución del mismo sentido por BOS propio incluso si el nivel viejo no se toca; BOS interno sin transferencia automática; CHoCH sin giro retroactivo; adquisición posterior con nuevo testigo; abstención en los lotes E01 observados.
- **Rechazado:** que un nivel intacto necesariamente siga gobernando, que todo CHoCH acredite el sentido contrario, que las siete ramas queden descartadas sólo por no coincidir con el motor, o que las 42 comparaciones sean independientes.
- **No resuelto:** si un protector formado **después** del objetivo puede gobernar; cuándo un salto de precio con reloj continuo debe dejar la lectura indeterminada o suspendida; y qué método es mejor fuera de muestra. No se elige por cobertura, mayoría, magnitud ni rentabilidad.
- **Próxima orden, sin ejecutar en esta fase:** preparar un contraste neutral de hipótesis protector-antes vs protector-después, cruzado con autoridad anterior activa/ausente y con casos donde el objetivo es realmente un protector. Fijar cortes y etiquetas antes de seleccionar; incluir espejo alcista/bajista, salto vs cruce, suspensión sin reversión y empate sin señal. No dispensar guardas causales ni enviar respuestas ni casos solapados al revisor. La aceptación necesita el dictamen independiente; no contactar a nadie sin autorización.

**Comandos desde la raíz:** `BASE` es la carpeta privada del replay original; `CICLO` la carpeta nueva excluida por Git; usar ruta real, no un enlace público.

```powershell
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_ciclo_autoridad_h4.py BASE CICLO
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/capturar_ciclo_h4_privado.py BASE CICLO/INDICE_CASOS_PRIVADO.json CICLO/VISUAL_PRIVADO
python -B -X utf8 PRIVADO/REPRODUCIR_CONCILIACION_RAMAS_H4.py
```

La reconciliación privada conserva la ruta custodiada de los dictámenes y key; no copia OHLC, ID, fecha de caso ni precios a GitHub. Recibo de 42 comparaciones SHA-256 `12d0180fca72637c5a40032fca5b277bccfbb5277ce48520a315caf744f17e5c`. La réplica abre 30 SQLite en solo lectura inmutable y comprueba sus límites. **131 prefijos** recalculados desde OHLC y contrastados también con reconstrucción SQLite; **93.360 cuadros 2024–2025** reflejados sobre los hechos históricos para verificar simetría del auditor, no la calidad predictiva de los detectores. Los 93.360 son 3.112 cuadros × 30 vistas, no un segundo conjunto de mercado. [Agregado por variante y par](Evidencias/H4_CICLO_HISTORICO_AGREGADO.json).

**Regresión nueva:** la ejecución sin dependencias falló al importar; se recuperó el entorno autorizado del proyecto, con `MetaTrader5 5.0.6231`, `mcp 1.30.0`, `httpx 0.29.0` y `tzdata 2026.6` existentes. Tras corregir el índice, **290/290 pasaron, 0 omitidas**. Se ejecutó `ejecutar_pruebas.py` en modo aislado con auditoría Python que bloquea sockets y reemplaza `MetaTrader5.initialize/login/order_send` por funciones que fallan; no hubo ningún intento. Las cifras anteriores a este hito no se presentan como nuevas pruebas. Las pruebas de documentación `test_documentacion.py` también pasaron 3/3 en la comprobación enfocada.

**Para Rubén, en simple:** un protector puede seguir siempre por encima o por debajo del precio y, aun así, dejar de ser el que manda. También puede suceder que el precio salte al otro lado sin que exista una vela cruzándolo con el cuerpo; por eso ese caso no es un giro confirmado. La discusión de las siete fichas es más concreta: el Espía y el motor colocan el principio de esa pierna en sitios distintos. El motor no está aprobado por tener más respuestas; falta comprobar qué lectura estructural merece gobernar.

**Control operativo:** `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`. Sin tocar motor, D1, H1, reserva 2019–2023 y 2026, producción, órdenes, Grok ni Actions.


**Índice visual privado en Eva:** `CICLO_AUTORIDAD_H4_20261219/VISUAL_PRIVADO/LEEME_PRIVADO.txt` e `INDICE_VISUAL_PRIVADO.json` documentan **49 fichas** (incluidas las siete ramas y el protector anterior) y 147 capturas. El control adicional del salto se conserva en `CICLO_AUTORIDAD_H4_20261219/VISUAL_SALTO_PRIVADO/` (una ficha y tres capturas). Total **50 fichas / 150 capturas**. Cada ficha tiene tres cierres contiguos en el replay, no necesariamente contiguos en reloj; se verificaron las huellas del replay y de los PNG, corte en pantalla, OHLC de la última vela, membresía del grafo y líneas de los protectores activos. Abrir el HTML local, cargar el JSON de la vista y usar los cortes del índice. No es un paquete ciego: reúnen prefijos del mismo par y no deben entregarse así al revisor.

- Índice principal SHA-256: `fc5af0c1f0eea6a39b899b8aaaeb794ec0c76b361f618c30ea1b851a447bab33`.
- Índice del salto SHA-256: `910a3ca9a02c63a18d20742596c80605f2d35443dbd77d4a5e448b8d61e88295`.
- Agregado de auditoría SHA-256: `2ba1df606d367c5e38da4384f18ce853665c978094c16aad4fa9c0c04a7bd19f`.
- Graphify offline: **3.186 nodos, 8.516 enlaces, 182 fuentes de código**, SHA-256 `13a15d9cdf9b09c04d88378c30f5779c417e98784b2d8e4b459f5db7d0a87a6b`; conserva los 3.168 nodos anteriores, y el refresco sustituyó tres enlaces inferidos, no pruebas causales de mercado. Graphify es un índice de código, distinto del grafo privado MSG V2.

**Estado antes / después:** H1–H9 pasan de pendientes a verificados para el contraste técnico en desarrollo. Sigue pendiente la casilla de aceptación metodológica independiente en HSI y la validación reservada. La guía sintética anterior es material didáctico; las nuevas fichas históricas contrastadas pueden sustentar un capítulo de lectura estructural, pero no una regla aprobada de trading.

### Prerregistro H4: orden de pivotes y salto del protector

Base congelada `36c1cb0`. Sólo 2024 como contexto y 2025 como desarrollo, cinco pares y variantes congeladas (E01 separado si se usa), sin reservas ni producción. No certificar por número de señales, cobertura, concordancia con Espía o resultado financiero.

- [x] O1. Distinguir origen del impulso, extremo objetivo y protector adquirido. P→O y O→P son geometrías, no autoridad. Comparar nacimiento sin autoridad, continuación/reemplazo, alta opuesta y estructura interna bajo el mismo requisito de disponibilidad a la apertura. Refutar la suficiencia de un orden por caso con pivote posterior, CHoCH del protector, salto, linaje ausente o transferencia injustificada.
- [x] O2. Mantener los 18 controles de pivotes no disponibles como no elegibles; no tratarlos como errores. Examinar los 24 casos con ambos pivotes y los seis CHoCH. El apoyo empírico de una función distinta no demuestra que sea necesaria ni determina un ganador metodológico.
- [x] J1. Comparar `cierre previo`, `apertura` y `cierre` con protector vigente antes de abrir: salto sólo si el cierre previo estaba del lado protegido (o exactamente en el nivel) y la apertura ya está estrictamente al otro lado. `body_cross` es un control con apertura del lado protegido y cierre del lado contrario. Separar marcas temporales contiguas, hueco tolerado y continuidad desconocida. No se infieren operaciones intravela.
- [x] J2. Comparar, sin reescribir la serie base: A = autoridad observada; B = suspensión direccional por salto con cierre del lado comprometido (sin modificar la identidad histórica); C = misma suspensión con resolución posterior a partir de observaciones estrictamente posteriores: retorno confirmado por cierre continuo que no autoriza giro, o un BOS externo distinto acreditado por el motor con protector propio; mantener indeterminado si no hay testigo. Una mecha, la edad o una recuperación en la propia vela no otorgan autoridad nueva. Historial afectado por C es una proyección contrafactual, no un replay de un motor nuevo.
- [x] Q1. Probar disponibilidad, prefijos, espejo y preservar la regresión. Mostrar capturas causales con el visor existente, y conservar en Eva velas reales y claves. Preparar paquete neutral que no deje inferir cortes anteriores de una misma ficha; congelar rúbrica y respuestas aparte. No contactar revisores; entregar los resultados agregados al chat de planificación autorizado por Rubén.


#### Resultado del contraste de orden y salto

**El orden de los pivotes distingue una función posible, no quién gobierna.** A partir del baseline `36c1cb0` y del prerregistro `6fc9036`, se reprodujeron los dos desacuerdos sin cambiar el motor. Datos: 2024 contextual y 2025 de desarrollo. Se mantiene abierta la aceptación metodológica.

| Par | Rol geométrico O→P (sin autoridad) | CHoCH del protector vigente | Pivote no disponible | Saltos únicos con cierre comprometido | Saltos únicos recuperados en esa vela |
| --- | ---: | ---: | ---: | ---: | ---: |
| EUR/USD | 0 | 0 | 0 | 1 | 0 |
| GBP/USD | 10 | 2 | 0 | 1 | 4 |
| USD/JPY | 0 | 4 | 2 | 1 | 0 |
| AUD/USD | 8 | 0 | 4 | 1 | 0 |
| EUR/GBP | 0 | 0 | 12 | 0 | 1 |
| **Total** | **18** | **6** | **18** | **4** | **5** |

Las tres primeras columnas corresponden a 42 evaluaciones rama×vista del paquete anterior. Las dos últimas deduplican por par y corte **sólo** saltos que atravesaron el protector activo a la apertura en A/B/C/D (no todos los saltos del mercado). Las etiquetas de cada columna no son intercambiables.

**Pivotes y autoridad.** Entre las 18 vistas elegibles, agrupadas en cuatro ramas GBP/USD y AUD/USD, hubo 10 continuaciones en el mismo sentido que sí superaban el objetivo vigente; seis lecturas rivalizaron con una autoridad contraria aún activa; dos venían de una pérdida en el mismo sentido. Ninguna era un primer nacimiento sin contexto ni reversión tras pérdida. Ninguna de las 18 tenía alcance acreditado en el grafo para ese objetivo exacto. Los seis CHoCH son controles negativos: el nivel pasó a ser un protector roto, no un objetivo BOS disponible para conceder autoridad. Los 18 sin pivotes disponibles siguen descartados sin retrodatación.

En las 30 vistas congeladas de contexto más desarrollo, **1.924 altas externas** (30 primeros nacimientos en 2024, 1.130 extensiones del mismo sentido, 422 nuevas altas del mismo sentido tras pérdida, 342 opuestas tras pérdida) y **593 internas** usaron protector antes de objetivo. Es evidencia del contrato implementado, no una prueba de necesidad de ese orden. El orden alternativo es defendible como **rol geométrico** en continuidad del mismo sentido; no queda demostrada autoridad externa, ni aplicabilidad a primer nacimiento o giro. No se elige una regla por frecuencia; rechazar la suficiencia de cualquiera de los dos órdenes.

**Salto de precio.** En 31.080 cortes-vista A/B/C/D de 2025 hubo 19.186 protectores válidos a la apertura. Se encontraron 17 saltos-vista (nueve cortes par×tiempo): 10 recuperados al cierre de esa vela (cinco cortes), siete con cierre comprometido (cuatro cortes). Entre estos siete: cuatro en dos cortes de reloj continuo (GBP/USD y AUD/USD) retuvieron la autoridad en el congelado; tres en hueco tolerado (EUR/USD y USD/JPY) ya suspendían. Ningún salto de ese grupo originó CHoCH en ese corte. Los 252 cruces de cuerpo continuos se conservaron como control separado y cuatro cruces de cuerpo con interrupción tolerada no se confunden con ellos. No se deduce trayectoria intravela.

| Política | Resultado sobre siete suspensiones experimentales |
| --- | --- |
| A, congelado observado | Cuatro vistas retuvieron autoridad en la vela comprometida; tres ya estaban suspendidas. |
| B, suspender hasta otro BOS acreditado | Siete resoluciones por BOS propio entre 13 y 36 velas H4; 178 cierres-vista suspendidos, 38 mientras A conservaba estado activo. |
| C, suspender y permitir recuperación causal | Dos copias del mismo evento GBP/USD recuperaron el protector aún vigente al cierre siguiente por regreso continuo; cinco resolvieron con un BOS propio posterior. 154 cierres-vista suspendidos, 14 mientras A conservaba estado activo. |

B y C son proyecciones del estado sobre el replay congelado; no se simularon detectores nuevos ni se interpretan como políticas mejores. Si el cierre vuelve al lado protegido en la misma vela no se dispara esta proyección; si aparece BOS posterior se requiere identidad nueva y protector acreditado. AUD/USD demuestra que no todo salto comprometido se recupera en la vela siguiente. Cualquier aplicación fuera de esta muestra sigue sin resolver.

**Pruebas y reproducción.** 91 prefijos proyectados y rehechos a partir de MSG V2; 62.240 cuadros reflejados por inversión de precio para controlar la simetría del auditor (no del rendimiento). 30 grafos históricos contrastados para pivotes, 66 nodos exactos comprobados. Los seis dictámenes originales no se modificaron. Los replays visuales históricos y el recibo privado se guardan en Eva. El paquete neutral sintético se mantiene sin enviar, con diez historias de semilla distinta y un solo corte por historia; la clave separada conserva los estratos sin publicar veredictos. No equivale a una validación histórica independiente.

```powershell
python -B -X utf8 10_LABORATORIO/Experimentos/auditar_saltos_autoridad_h4.py BASE SALIDA_PRIVADA
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/capturar_orden_saltos_h4.py SALIDA_DIDACTICA_NUEVA
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/preparar_orden_saltos_h4_neutral.py SALIDA_NEUTRAL_PRIVADA_NUEVA
```

El receptor privado `GENEALOGIA_H4_FINAL/RONDA_CAUSAL_H4` conserva `CONTRASTAR_ORDEN_PIVOTES_H4.py` y `CONTRASTE_ORDEN_PIVOTES_H4_RECIBO_PRIVADO.json` (SHA-256 `7848374b072c5778c6048d3f1f796d55acbe41fc4d3729069dced470e0dd1b75`). Agregado de [saltos por par y variante](Evidencias/H4_ORDEN_SALTOS_AGREGADO.json). Rúbrica y borrador V2 (retirado como entrega en M02): SHA-256 manifiesto `7796ae5175b2edf308e7db37471d09734503b74640da318bd8e2e3561ca08a1c`, ZIP `ecfc826fdc44421600ba6acff2e6b5f46bf83d2baa7095dd61364a8c3013ca4c`. Ninguna clave, precio histórico, hora concreta ni OHLC salió de Eva.

**En simple:** una cosa es desde dónde despegó el precio y otra qué nivel lo protege ahora. Un mínimo que aparece después puede describir mejor el retroceso, pero de ahí no sale automáticamente una nueva autoridad. Tampoco sabemos por dónde pasó el precio entre el cierre y una apertura que ya saltó el nivel. Esa es la razón para comparar pausa vs conservación, sin declarar giro.

**Siguiente paso:** examinar sólo la hipótesis de continuación O→P y qué prueba independiente requiere, conservando los conflictos, los CHoCH y los casos sin ambos niveles como negativos. La revisión del chat de planificación es asesoría, no certificación. H4 pendiente; H1, reservas, motor, producción y órdenes intactos.


**Evidencia visual y regresión de esta ronda:** 8 replays sintéticos espejo / 24 capturas en Chromium, enlazados en la [guía existente](Evidencias/H4_AUTORIDAD_VISUAL/README.md). En Eva: `ORDEN_SALTOS_H4_20261219/VISUAL_PRIVADO/LEEME_PRIVADO.txt`, siete fichas y 21 capturas históricas con navegador vs SQLite; el gráfico representa el motor congelado y las políticas B/C se documentan por separado. Regresión de este hito: 290/290, cero intentos de red o MT5 bajo el mismo guardia offline. O1/O2/J1/J2/Q1 cerrados como investigación técnica, no como aceptación metodológica. Las casillas V01–V10 se mantienen abiertas para la aceptación final.

### Contraste focal de continuación tras respuesta de «Plan estructural H4»

Base `df6e022`. Se acota a las diez vistas O→P con incumbente del mismo sentido y cierre más allá de su objetivo. No se abren reservas ni se reejecutan auditorías cerradas. La respuesta del chat aporta dirección técnica, no independencia.

- [x] F1. Deduplicar por par, corte de ruptura, origen/lado de objetivo y protector propuestos; agrupar luego por identidad causal y tiempo de concesión del incumbente entre variantes. Mostrar si dos propuestas comparten el mismo cierre de mercado.
- [x] F2. Reconstruir en el prefijo la autoridad, el objetivo y el protector vigentes al abrir; comprobar disponibilidad estricta, continuidad y testigo exacto al cierre.
- [x] F3. Contrafactual emparejado: conservar todos los hechos, precios, horas y grafo congelado; retirar sólo la proposición «el pivote posterior protege externamente». El rol agrega evidencia de alcance únicamente si un enlace de contención causal lo sitúa en el linaje del incumbente y una evidencia estructural lo distingue del mero cruce; transferencia exige BOS y autoridad con identidades exactas, no tamaño, antigüedad ni repetición de variantes.
- [x] F4. Controles: seis vistas de incumbente opuesto, dos tras pérdida del mismo sentido, seis CHoCH, 18 pivotes no disponibles y los cuatro saltos comprometidos únicos de la ronda previa, sin mezclar numeradores. Verificar espejo y prefijos focales; reutilizar las imágenes y ejecutar regresión.
- [x] F5. Publicar resultados agregados y dejar en Eva la genealogía y precios. Detener este experimento tras clasificar cada episodio: evidencia adicional, sólo geometría, o indeterminado. No declarar invalidez universal ni certificar H4.


#### Resultado focal tras la respuesta del chat de planificación

En base `df6e022` y prerregistro `4096db8`, se ejecutó la orden acotada del chat «Plan estructural H4». Su dictamen fue dirección técnica, no revisión independiente.

| Par | Vistas | Rupturas únicas | Protectores propuestos | Ruptura × linaje previo | Clasificación |
| --- | ---: | ---: | ---: | ---: | --- |
| GBP/USD | 8 | 2 | 1 | 2 | Sólo información geométrica en ambas |
| AUD/USD | 2 | 1 | 1 | 2 | Sólo información geométrica en la ruptura |
| **Total** | **10** | **3** | **2** | **4** | **0/3 con evidencia nueva de alcance** |

GBP/USD comparte el mismo incumbente y el mismo pivote propuesto en sus dos rupturas; AUD/USD tiene un único par/cierre contra dos linajes incumbentes, C y D. Hay tres linajes incumbentes globales y las tres rupturas observadas son alcistas. Los espejos sólo comprueban lógica, no equivalencia empírica de mercado.

**Comparación con y sin el rol O→P:** ambos pivotes ya estaban confirmados antes de la apertura, el cruce fue continuo, el objetivo propuesto estaba más allá del objetivo vigente y el protector propuesto más afuera que la protección vigente. La envolvente candidata incluye el rango anterior; no es contención dentro de él. Conservar el precio y el nodo no equivale a darle autoridad. En las diez vistas, el pivote propuesto participa en otras piernas, pero ninguna aporta un vínculo de alcance con la pierna que gobierna para esa nueva pareja, ni BOS externo con objetivo y protector exactos. En AUD/USD el pivote ya había servido como protector externo en las dos vistas, pero **antes** y con otra pareja; no era el protector activo al cruce. Con o sin la etiqueta experimental, se mantienen la misma identidad incumbente y cero transferencias nuevas. Eso descarta la suficiencia de la etiqueta en esta muestra, no toda variante O→P.

**Controles y pruebas:** permanecieron separados los seis conflictos con autoridad opuesta, dos casos del mismo sentido tras pérdida, seis CHoCH, 18 faltas de disponibilidad y cuatro episodios únicos de salto con cierre comprometido. Pasaron diez prefijos SQLite, nueve prefijos recalculados desde OHLC (antes/cierre/después para una vista representativa por ruptura), diez verificaciones de espejo y **290/290 pruebas offline**, sin acceso a red ni inicialización de MT5. Se reutilizaron nueve capturas previamente verificadas, tres por ruptura, con su replay y genealogía privados. No hubo necesidad de generar imágenes duplicadas.

**Reproducción:** `python -B -X utf8 10_LABORATORIO/Experimentos/auditar_continuacion_orden_h4.py BASE SALIDA_PRIVADA_NUEVA`. El script verifica las huellas de los dos recibos privados previos antes de reconstruir. [Agregado focal](Evidencias/H4_CONTINUACION_FOCAL_AGREGADO.json). En Eva: `ORDEN_SALTOS_H4_20261219/CONTINUACION_FOCAL_VERIFICADA/CONTINUACION_H4_PRIVADO.json` conserva los vínculos y tiempos; `ORDEN_SALTOS_H4_20261219/INDICE_VISUAL_CONTINUACION_PRIVADO.json` enlaza por episodio las nueve capturas ya existentes y sus replays.

**Decisión:** F1–F5 verificados en el alcance técnico. No hay apoyo para activar el protector posterior ni elegir una política de saltos; detener el contraste focal. El próximo paso recomendado es una lectura metodológica independiente del paquete neutral, no otra repetición del auditor ni una modificación de la lógica. No se contactó ningún revisor ni se abrió H1, reservas, producción u órdenes. H4 sigue sin certificar.


### Puerta metodológica H4: paquete neutral y custodia

Base técnica `412cf51`. La respuesta del chat «Plan estructural H4» fijó el alcance de esta etapa: M01–M03 y preparación de M04; detenerse antes de cualquier envío. Ese chat no es el revisor independiente. Se usaron sólo OHLC sintéticos: sin mercado histórico, reservas ni cambios al motor.

- [x] **M01 Integridad.** Verificar ZIP, rúbrica y manifiesto, diez identificadores únicos, plantilla vacía y cinco miembros autorizados. Se repitió el paquete final byte por byte con la receta bajo custodia local.
- [x] **M02 Ceguera previa al envío.** Se descartó V2: reproducir su generador público regeneró exactamente el ZIP y la tabla de estratos. No se envió. Se selló una edición con muestreo y receta privados, códigos opacos y carpetas de entrega y custodia separadas. Las diez series son distintas, con al menos doce velas y un solo corte cada una, sin coincidencia de prefijo inicial con V2 ni con los replays didácticos comprobados, incluidos sus reflejos. El ZIP no contiene receta, estratos, clave, salidas del motor, precios de mercado ni velas posteriores. La independencia del futuro revisor aún debe verificarse al recibir su declaración y dictamen.
- [x] **M03 Congelamiento.** Fijar rúbrica, insumos, criterio de aceptación y archivos de entrega y custodia antes de cualquier dictamen. Abrir la tabla de correspondencias para conciliar sólo después de guardar y calcular la huella del dictamen original; no entregar receta, tabla ni capturas comentadas al examinador.
- [x] **M04 Envío autorizado.** Rubén designó a Espía GPT; entrega verificada en chat temporal nuevo, sin clave ni material del motor.
- [x] **M05 Dictámenes.** Diez respuestas por ID exacto, con evidencia causal y abstenciones justificadas; declaración de exposición previa y fuentes utilizadas.
- [x] **M06 Custodia del dictamen.** Guardar original y SHA-256, comprobar manifiesto y esquema antes de confrontar la clave. No corregir la respuesta original.
- [x] **M07 Reconciliación.** Verificar cada afirmación frente a OHLC al corte y genealogía existente; distinguir origen de confirmación y extender hacia el futuro sólo en una prueba separada.
- [x] **M08 Discrepancias.** Clasificar acuerdo, defecto reproducible, método alternativo defendible o ambigüedad no resuelta. No aceptar por coincidencia con el motor.
- [x] **M09 Dos ejes.** Dictaminar por separado orden/alcance del protector y saltos de precio con persistencia, suspensión o recuperación. No inferir precio intravela ni otorgar giro automáticamente.
- [x] **M10 Recomendación.** Aceptar, rechazar o mantener indeterminados los criterios. Una discrepancia causal material sin resolver bloquea aceptación. Diez fichas sintéticas no son validación histórica ni certificación completa.

**Criterio de cierre:** un revisor sin acceso previo a casos ni respuestas devuelve las diez fichas, citando precios y tiempos cuando hace una afirmación, y explica sus abstenciones. Invalidan un juicio: datos futuros, retrodatación, un BOS/CHoCH sin testigo causal o atribuir autoridad externa sólo a amplitud, recencia, un cruce local o un salto. No imponer una cuota de acuerdo con el candidato. El material de explicación publicado no se comparte con el revisor. La identidad y la separación del examinador se documentan; un chat de planificación expuesto no es elegible.

| Huella SHA-256 | Paquete sellado para eventual entrega |
| --- | --- |
| ZIP | `85422049f8fec8ea321ff180efe317aa6ec26bcbb5f046f525ba0acade43cb85` |
| Manifiesto | `d549c56dfd5efb4d649cf99393924e0c2bbfa72d331a2f1288a36b06cf67c7d7` |
| Rúbrica | `18e2ebbb86dae6c9033b3fadf8e3731545a726f6775772dde7b31d23bab5ea56` |

**Custodia:** bajo `ORDEN_SALTOS_H4_20261219` en Eva: `REVISION_METODOLOGICA_H4_ENTREGA_FINAL/` sólo contiene el ZIP; `REVISION_METODOLOGICA_H4_CUSTODIA_FINAL/` contiene la receta y tabla privada. `INSTRUCCIONES_REVISOR_H4_LISTAS_NO_ENVIADAS.txt` y `RECIBO_PREFLIGHT_METODOLOGIA_H4.json` quedan aparte. No publicar ZIP ni archivos de custodia. El generador ahora recibe dos directorios privados disjuntos; para reproducir exactamente se pasa `--recipe` con la receta local bajo custodia. No se entrega esa receta ni las respuestas de referencia.

**Antes del envío:** M01–M03 cerradas; M04 preparada. La conciliación que sigue documenta el cierre de ejecución de M04–M10, no aprobación de H4. F1–F5 no se repiten. Candidato congelado, H4 sin certificar, H1 y reservas cerrados. `OBSERVE_ONLY_NO_ORDER`, `entry_authorized=false`.


#### Dictamen ciego de Espía GPT y conciliación sintética

El dueño autorizó a Espía GPT como revisor ciego. Se envió únicamente el ZIP sellado y la consigna a un chat temporal nuevo con «Sin personalización». No se adjuntaron clave, receta, capturas comentadas, respuesta del motor ni datos de mercado. El revisor declaró no haber reconocido las fichas ni consultado memoria, chats anteriores, fuentes externas o motor. Es la declaración de procedencia y el modo observado de la sesión, no certificación absoluta de aislamiento. El chat «Plan estructural H4» sólo ejerció dirección técnica.

**Recepción y sello:** 10 identificadores exactos y campos válidos. ZIP y cuatro miembros registrados en el manifiesto verificados por el revisor y en Eva. Antes de abrir la correspondencia se conservó el JSON descargado, sin modificaciones. Veredicto original SHA-256 `44ef93132b13a00f2ec8e4160270c1a22d179a6f25131a142e6a28f74f5681bc`. Nota de procedencia SHA-256 `9819eb21716edd9deb6bf5c5369d5dc21e79ba5eb1b9b79786072686bf941a90`. Ambos archivos originales, los scripts de sellado, los testigos y la matriz por ficha están sólo en Eva (`ORDEN_SALTOS_H4_20261219/DICTAMEN_ESPIA_H4_20261219`).

**Hechos contrastados:** 10/10 velas finales correctas; los **62 pivotes OHLC** explícitamente fechados y los **103 giros auxiliares de cierre** se reproducen bajo la regla declarada del Espía. Seis pivotes confirmaron exactamente al abrir según esa regla; no se trataron como prueba estrictamente anterior. Se reconstruyeron tres variantes por ficha (A, C y A+E01); en esas vistas los 19 cruces estructurales y 16 asignaciones activas auditadas tienen testigos reproducibles. Esos recuentos son por vista, no por episodio. El recuento de pivotes verifica geometría y tiempo, no valida su alcance como autoridad externa.

| Resultado de conciliación | Fichas | Hallazgo |
| --- | ---: | --- |
| Acuerdo de salvaguarda | 2 | Un toque/competencia no concede autoridad; perder el protector por cierre no confirma giro automático. |
| Acuerdo parcial | 1 | El Espía describió el toque en un nivel. C acreditó además un BOS sobre otro nivel interno, sin cambiar la autoridad externa. |
| Discrepancia metodológica | 5 | La regla local bilateral y el desplazamiento C no conocen necesariamente los mismos pivotes en el mismo momento ni acreditan el mismo alcance. En una sustitución los dos protectores tenían igual precio pero distinta identidad. El candidato posterior que sólo se conoce al cierre no puede gobernar esa misma apertura. |
| Política de salto no resuelta | 2 | El Espía propone suspensión; C conserva la identidad activa en ambos ejemplos de reloj continuo. Coinciden en que un salto no es CHoCH ni giro, pero la ficha donde el precio vuelve al lado protegido tampoco valida una política general. |

**M10, recomendación:** aceptar como corroboración sintética limitada las salvaguardas de causalidad, abstención y ausencia de giro automático. **No aprobar todavía la metodología H4.** Persisten discrepancias de alcance/identidad y de suspensión/recuperación ante salto; no hay defecto causal probado del motor en las comprobaciones realizadas, ni base para promover O→P como autoridad. La diferencia entre un nivel geométrico y una concesión externa no se arregla con cuota de acuerdo. No se cierran V01–V10 ni se abre la validación reservada. El siguiente contraste recomendado es un protocolo metodológico medible que separe: disponibilidad del pivote (incluida igualdad al abrir), alcance con linaje exacto y estado por salto con reloj continuo, con controles espejo. No se autoriza una nueva revisión o cambio de motor por este informe.

**Estado:** M04–M09 ejecutadas; M10 emite una recomendación de aceptación parcial de salvaguardas, no de la metodología completa. M01–M10 son casillas de ejecución y salida de esta ronda, no una certificación. [Recibo agregado de la conciliación](Evidencias/H4_DICTAMEN_ESPIA_AGREGADO.json). Sin compartir custodia, reservas, H1, producción u órdenes.

### Contraste posterior: identidad, reloj y alcance del pivote

Orden técnica del chat de planificación tras el dictamen. Base `57c9fc4`. Limitarse a las cinco discrepancias ya conciliadas. No repetir el dictamen ni elegir política de salto.

- [x] I1. Reutilizar los cinco casos y fijar identidad por origen, lado, precio, confirmación y referencias.
- [x] I2. Separar la confirmación estrictamente previa, exactamente a la apertura y posterior; comparar alcance sólo cuando los pivotes comparables ya estaban disponibles.
- [x] I3. Identificar primer testigo distinto y, si sólo coincide el objetivo pero no la pareja completa, declarar ese límite. Mantener el motor congelado.
- [x] I4. Repetir prefijos y controles espejo de la relación causal, reutilizar las capturas didácticas y emitir agregado sin revelar las fichas ni su correspondencia.
- [x] I5. Actualizar plan, checklist, bitácora y Engram. No elegir un método, certificar H4 ni iniciar H1.


#### Resultado: cinco discrepancias, tres causas distintas

Se volvió sólo a las cinco discrepancias metodológicas ya selladas, desde `57c9fc4` y el prerregistro `e39febb`. Se conservó cada pivote con identidad de origen, confirmación, precio y enlaces del grafo; la coincidencia de precio no basta. Apertura y confirmación se compararon en el eje real de cada ficha sintética, no por el orden en que aparecía el texto del reporte.

| Ficha por función | Primera diferencia causal reproducida | Dictamen |
| --- | --- | --- |
| Primera concesión | C confirma objetivo y pierna justo en el cierre que coincide con la apertura de la ruptura; el método geométrico bilateral no tenía un pivote previo confirmado en esa referencia. | Disponibilidad exactamente al abrir, no desacuerdo puro de alcance. |
| Adquisición tras pérdida | Sobre el mismo extremo geométrico, C fija el pivote antes; la meseta del Espía se confirma exactamente al abrir. | Diferencia temporal de confirmación. |
| Protector anterior al objetivo | C protege con un pivote anterior; el protector tardío descrito por Espía sólo se confirma al cierre de la ruptura. A y A+E01 conocen el objetivo exactamente al abrir, C antes. | Identidad de protección y borde temporal; no hay pareja común estrictamente preconocida. |
| Objetivo anterior al protector | A, A+E01 y C conocen el mismo objetivo estrictamente antes de abrir; aun igualando al momento de confirmación más tardío, todos lo conocían. A/A+E01 lo dejan como cruce local, C enlaza pierna externa y protector anterior con BOS. El propuesto después por el Espía se confirma en el cierre evaluado. | Diferencia real de alcance en el objetivo común entre variantes. No se atribuye al Espía un juicio sobre una pareja exacta que no estaba disponible. |
| Reemplazo sin toque | Los dos protectores de C tienen idéntico precio y distinto origen; ambos eran preconocidos. El nuevo BOS enlaza a la identidad nueva. El precio aislado no permite detectar la sustitución. | Identidad distinta al mismo precio; no es «la misma protección». |

**Criterio verificado:** de cinco objetivos bajo C, cuatro estrictamente previos a la apertura y uno exactamente en la apertura. Los cinco protectores de C que acreditaron la transición estaban confirmados antes. Sólo un caso demuestra alcance distinto con el mismo objetivo y disponibilidad estrictamente previa en los métodos comparados. No demuestra superioridad ni resuelve el emparejamiento de objetivo y protector en todos los métodos. No se volvió a evaluar la política de saltos.

**Pruebas y evidencia:** 15 prefijos frescos (cinco fichas × A/C/A+E01) coinciden con el prefijo del replay completo y cinco cruces por cierre conservan su semántica bajo reflejo de precio; no se presentan como una validación de los mercados. [Agregado reproducible](Evidencias/H4_IDENTIDAD_ALCANCE_AGREGADO.json). En Eva se preservan `CONTRASTAR_IDENTIDAD_ALCANCE_H4.py` e `IDENTIDAD_ALCANCE_ESPIA_PRIVADO.json` bajo `DICTAMEN_ESPIA_H4_20261219`. Para explicar la distinción de identidad se reutiliza [el ejemplo sintético de reemplazo](Evidencias/H4_AUTORIDAD_VISUAL/reemplazo_intacto_original_evento.png), distinto de la ficha ciega. Sin enviar otra ronda, cambiar el motor, abrir reservas ni habilitar H1.

**Cierre:** I1–I5 completadas. La siguiente decisión metodológica debe fijar si el feed justifica considerar la confirmación exactamente en la apertura y cómo exige probar el linaje para que el alcance sea externo. Mantener indeterminada la política de saltos y H4 sin certificar.

### Elegibilidad al abrir y evidencia de alcance externo

Base `202858c`. Contraste indicado en «Plan estructural H4» después de I1-I5. Dos casos sintéticos ya conciliados y sus espejos, sin nueva revisión ni cambios al motor.

- [x] T1. Recuperar el objetivo común y el caso de confirmación exactamente a la apertura.
- [x] T2. Reconstruir objetivo, protector propuesto, pierna y BOS; distinguir historial previo de ancestros que realmente acreditan el nuevo alcance.
- [x] T3. Retirar sólo la calificación de la pierna en una copia de entrada al clasificador de autoridad y volver a proyectar la decisión.
- [x] T4. Distinguir confirmado antes de abrir, en el mismo límite y después, y separar la precedencia del replay de la garantía del proveedor.
- [x] T5. Comparar prefijos A, A+E01 y C, repetir en espejo y verificar la regresión protegida sin tocar reservas.
- [x] T6. Registrar el resultado y conservar la reproducción local; no certificar H4.

**Alcance.** Para el objetivo común, C confirma antes de abrir el mismo objetivo que A y A+E01, y lo une con un protector propuesto también previo. La pierna es una referencia inicial geométrica (`INITIAL_GEOMETRIC_REFERENCE_ONLY`): no tiene padre ni otro testigo de expansión. El grafo conserva una autoridad externa anterior, pero ya invalidada; no la enlaza con esta nueva pierna. El BOS de la vela evaluada explica la concesión que emite el motor, pero no puede actuar como prueba anterior de su propio alcance. Al retirar sólo la calificación de la pierna, C conserva exactamente el cruce por cierre del objetivo, pero lo clasifica como `LOCAL_BREAK` y no concede autoridad externa para ese objetivo. Lo mismo ocurre en espejo. **Se rechaza la suficiencia del testigo propuesto en ese caso**; no se concluye que el cruce fue inválido, ni que sea imposible acreditar el nacimiento de una autoridad sin padre.

**Reloj.** El replay usa la foto de la vela anterior ya procesada: efectivamente puede conocer el pivote en el límite sintético antes de evaluar la vela siguiente, que sólo publica su BOS al cierre. El exportador de barras Forex Club asigna el cierre de la barra previa con el tiempo de apertura de la siguiente; no conserva una marca independiente de publicación del cierre ni un orden de llegada. El contrato de cierres simultáneos de Fase 8 no acredita ese orden histórico del proveedor. Por tanto, la igualdad de los dos instantes **no acredita disponibilidad histórica antes de abrir**. Confirmación anterior: temporalmente apta, no suficiente por sí sola. Confirmación posterior: no apta para una decisión al abrir. Igualdad: indeterminada para aceptación histórica; el contrato implementado queda intacto.

**Evidencia.** 12 comparaciones de prefijos sin divergencias (dos casos × original/espejo × tres variantes) y cuatro ablaciones emparejadas: en todas el cruce permanece y el BOS externo para ese objetivo desaparece. En Eva se conservan `CONTRASTAR_ELEGIBILIDAD_H4.py` y `RECIBO_ELEGIBILIDAD_H4.json`; desde el checkout verificado se ejecuta el primero con Python `-I -B` y el directorio local `DICTAMEN_ESPIA_H4_20261219` como único argumento. Se reutiliza [la guía visual sintética](Evidencias/H4_AUTORIDAD_VISUAL/README.md), que no contiene estas fichas. La rama documental no cambia las fuentes indexadas por Graphify. H4 sigue sin certificar, V01-V10 abiertos, política de saltos sin elegir, reservas cerradas. Sin D1, H1, producción ni órdenes.

Regresión acumulada: 290/290 en Eva, con bloqueo de conexiones y operaciones MT5 y cero intentos registrados.


### Nacimiento de autoridad externa sin padre

**Prerregistro.** Base `ac744a4`. No se reabre el dictamen ni se modifica el motor. Un origen geométrico no adquiere autoridad por llamarse externo. La primera alta carece de autoridad previa; persistencia no es una alta; sustitución requiere un titular activo; readquisición sigue a una invalidación y no borra ese historial. La etiqueta congelada sólo se usará al final para comparación, nunca para activar los criterios exploratorios.

- [x] N1. Recuperar resultados previos y auditar la secuencia de raíz geométrica, propuesta y alta.
- [x] N2. Separar primera alta, persistencia, sustitución, invalidación y readquisición.
- [x] N3. Contrastar tres criterios fijados antes del replay, usando sólo velas cerradas y pivotes confirmados.
- [x] N4. Conservar positivos construidos, negativos locales, casos ambiguos y espejos; no retocar el criterio para mejorar cobertura.
- [x] N5. Verificar reloj, prefijos, simetría y referencias resolubles en MSG V2.
- [x] N6. Conservar las pruebas de regresión, evidencia antes/evento/después y un resultado reproducible.

**Criterios.** C0 es control débil: cualquier cierre nuevo que atraviese por cuerpo el último pivote confirmado de cada lado (no mecha, toque, salto ni recruce de ese pivote), disponible estrictamente antes de abrir. C1 pide además cruzar alguna vez la primera envolvente bilateral confirmada del tramo continuo, sin cierre competidor anterior más allá del otro borde; un cruce de un pivote interior que no supera esa envolvente no cuenta. C2 pide un segundo hecho: tras ese primer cruce, confirmar un extremo de extensión más allá del borde y después el origen de un retroceso del lado contrario, luego cruzar por cierre el extremo de extensión con el retroceso aún intacto. El retroceso debe haberse confirmado antes de abrir, no haber sufrido un cierre de invalidación ni estar comprometido al abrir o cerrar en la vela evaluada. Los dos cruces usan velas e identidades de objetivo distintas; los límites de referencia y ambos extremos del segundo hecho se fijan sin consultar el BOS o la etiqueta del motor. Si ambos lados rompen la envolvente, si falta un testigo o si la disponibilidad empata con la apertura, no acreditar. Los huecos reinician sólo la observación exploratoria de esta prueba, no el motor congelado ni su política aún pendiente. C1/C2 no se vuelven a emitir como primera evidencia dentro del mismo tramo.

**Controles y falsación.** Reutilizar los dos casos focales conciliados y los siete escenarios públicos con sus espejos; no abrir reservas. Si no hay un positivo claro con dos cruces, añadir una secuencia sintética mínima con avance, retroceso y segundo avance, y su prefijo con el primer cruce solamente; esos datos prueban comportamiento, no verdad de mercado. Comparar prefijos frescos, invertir precios recíprocamente y comprobar relaciones contra eventos proyectados y SQLite. Contrastar el cambio de punto inicial como prueba de dependencia de contexto, no como ajuste de parámetros. Un cruce local admitido o una clasificación explicada por la etiqueta congelada refuta la suficiencia de ese criterio; la existencia de controles positivos no basta para certificar autoridad histórica.

#### Resultado del nacimiento de autoridad sin padre

**N1–N6 ejecutadas; hipótesis general no acreditada.** Base de pruebas `ac744a4`, prerregistro `eba1aa3`. No se reabrieron dictámenes ni los datos reservados.

El motor congelado sigue una secuencia de tres pasos: `hierarchy_h4` crea una geometría inicial cuando no hay raíz activa (`INITIAL_GEOMETRIC_REFERENCE_ONLY`); `authority_h4` prepara una propuesta externa con el comienzo y el extremo de la pierna; un cierre continuo más allá del extremo puede emitir BOS y conceder protección si pasan los demás controles. La raíz también puede reaparecer después de una invalidación. Por eso se reconstruyó el estado anterior del grafo para no confundir primera adquisición con conservación, reemplazo ni readquisición. Los criterios C0–C2 no consumen esas etiquetas ni resultados. Sus testigos provienen de OHLC y de confirmaciones geométricas, resolubles en el grafo existente.

| Criterio | Qué salió en las pruebas | Decisión |
| --- | --- | --- |
| C0: cruzar por cierre un pivote conocido | Detectó un cruce también en el episodio público de invalidación sin giro. En el primer nacimiento público hubo cruce, pero no evidencia adicional de escala. | Sirve para describir el cruce, no para asignar autoridad. |
| C1: salir de la primera envolvente bilateral | Apareció una salida inicial en el control construido que luego rompe por el lado opuesto. La observación inicial es válida, pero no justifica que esa envolvente gobierne. | Conservar como contexto geométrico, no como alta. |
| C2: ruptura, retroceso confirmado y segunda ruptura | Se reprodujo la secuencia en el positivo construido y su espejo. No la acreditó en los dos casos focales conciliados ni en el control de competencia. Pero sí apareció en el corte de **invalidación sin giro**, en ambos sentidos. Además, en el positivo construido el motor ya tenía titular: ese ejemplo demuestra dos etapas, no una primera alta independiente. | Rechazar como regla autónoma de nacimiento. Mantener como evidencia candidata; no acredita ni giro ni traspaso. |

**Visual positivo, no certificación:** en la secuencia construida, un cierre en 116 cruza 112,25. Tras la extensión a 120,25 aparece el retroceso de 107,75, confirmado y aún intacto cuando 121 cruza el extremo de extensión. El visor muestra las velas y el grafo congelado, no dibuja C2 como si fuera un evento ya integrado. [Antes](Evidencias/H4_AUTORIDAD_VISUAL/doble_cruce_original_antes.png) · [Segundo cruce](Evidencias/H4_AUTORIDAD_VISUAL/doble_cruce_original_evento.png) · [Después](Evidencias/H4_AUTORIDAD_VISUAL/doble_cruce_original_despues.png). Comparar con [invalidación sin giro](Evidencias/H4_AUTORIDAD_VISUAL/invalida_sin_giro_original_evento.png), el contraejemplo publicado. El primer borrador del positivo rompía los dos bordes y se abstuvo; se conservó esa observación y se corrigió la secuencia del control, no el criterio.

**Verificación.** Once escenarios por dirección (siete públicos, dos focales sintéticos bajo custodia y dos construidos), 62 comparaciones con prefijos frescos y reconstrucción SQLite, 60 referencias causales cotejadas con MSG V2 y cero diferencias direccionales en la comparación espejo de predicados. Seis controles negativos adicionales: toque exacto, salto en apertura y vela ausente, ambos sentidos. Retirar las primeras cuatro velas del ejemplo conserva el segundo cruce; retirar doce elimina la evidencia inicial y deja C2 sin corroborar: no se afirma robustez frente al inicio del historial. La regresión acumulada pasó **290/290** con los accesos a red/MT5 bloqueados y sin intentos. La reconstrucción requiere desde Eva el guion `CONTRASTAR_NACIMIENTO_H4.py`, el recibo `RECIBO_NACIMIENTO_H4.json` y el directorio existente `DICTAMEN_ESPIA_H4_20261219`; ejecutar con Python `-I -B` desde el checkout y pasar el directorio como argumento. `--visual` reproduce la captura del caso construido. Recibo local SHA-256: `8e40de4ad91c2b555c462a24166317c87845a4bd1d7c4b54e2bb03ee346d55a6`. Sin cambios a las fuentes indexadas por Graphify.

**Pendiente exacto:** para separar nacimiento de invalidación o readquisición hace falta un anclaje de jerarquía independiente de la primera envolvente y de la propia etiqueta externa. Hasta demostrar ese testigo no promover C2 ni exigir un padre por definición. H4, V01–V10 y política de saltos siguen abiertos, sin D1/H1 nuevos ni activación.


### Tesis aplicada: cierre del nacimiento de autoridad H4

**Pregunta.** ¿Puede acreditarse una referencia externa antes de la ruptura sin pedir al motor que se valide por su propia etiqueta? Baseline `92a1fec`. Usar sólo los replays ya sellados de cinco pares: 2024 construye contexto, 2025 se mide. Ninguna reserva ni experimento repetido de dictamen.

**Hipótesis final, fijada antes de medir.** Un nivel por sí solo no gobierna. Como testigo alternativo a C2, exigir en orden: a) el mismo pivote (lado, origen y precio) confirmado estrictamente antes de abrir por un detector de ventana A y uno de desplazamiento C; b) un rechazo ya observable después de ambas confirmaciones, con mecha más allá del nivel, cuerpo entero del lado interior y continuidad; c) un pivote contrario (retroceso) con origen posterior a ese rechazo, también común a A y C y conocido antes de la ruptura, no vulnerado por cierre desde su origen; d) un primer cierre continuo que atraviese el objetivo desde dentro, sin saltar al abrir. El último candidato contrario común es el propuesto como protector. Sin cierres intermedios más allá del objetivo desde su disponibilidad; no se acepta confirmación empatada con la apertura. Este testigo no mira BOS, CHoCH, sesgo ni autoridad para construir candidatos. Después se compara contra esos hechos del grafo congelado, no como etiquetas de verdad.

**Regla de cierre.** Contrastar por par y sentido los candidatos con primeras altas, reemplazos, recuperaciones, quiebres de protección y cruces locales, usando las cinco series 2025 y el contexto 2024, y comprobar prefijos, signos y referencias. Si el testigo también aparece en un cruce local o invalidación, no aprobarlo como regla suficiente. Si coincide con alguna alta pero no discrimina alcance, no promoverlo. Si no queda testigo suficiente, cerrar esta investigación con abstención en el nacimiento sin padre y conservar los límites de evidencia: esto no reemplaza el motor ni certifica H4. Un nuevo intento deberá aportar evidencia distinta; no repetir la misma búsqueda ni abrir reservas.

#### Dictamen de cierre: autoridad inicial H4

**Se cierra la investigación, no se aprueba una nueva regla de alta.** El ensayo prerregistrado en `458b532` cubrió 7.770 cierres de desarrollo (1.554 por cada uno de cinco pares), reutilizando las trayectorias A y C de MSG V2 y su contexto de 2024. Se midió el testigo sin mirar las etiquetas del motor; sólo después se hizo la conciliación. No hay datos de reserva ni calibración nueva.

- **Resultado a favor de la causalidad, no del alcance:** 166 combinaciones objetivo/protector candidatas en 129 cortes distintos, con 111 lecturas alcistas y 55 bajistas. El rechazo, retroceso y ruptura se pudieron fechar sin usar el BOS como premisa.
- **Falsación:** 17 candidatos aparecieron en el objetivo exacto de un CHoCH externo existente; en 16 de esos 17 no hubo otro BOS externo sobre ese objetivo al mismo corte en A ni C. Hay ejemplos en ambos sentidos. También hubo un cruce local inequívoco dentro de esta comparación, sin BOS externo sobre el mismo objetivo. Por lo tanto, aun coincidiendo dos familias de detector, la secuencia no separa por sí sola ruptura local, pérdida de la estructura previa y nueva autoridad.
- **No hubo primera alta corroborada:** de nueve coincidencias por objetivo con BOS externo, seis eran sustituciones y tres readquisiciones tras invalidación. En las nueve difería la identidad exacta del protector. Otros 138 candidatos no coincidieron con ninguna etiqueta comparable en ese objetivo. Las clases se pueden solapar entre A y C; no son tasas de precisión ni se toma al motor como verdad.
- **Controles:** 139 prefijos reconstruidos desde cortes causales de los replays guardados; 1.328 referencias de evidencia resueltas y disponibles en su corte; 15.560 velas de contexto y desarrollo bajo inversión del eje de precios para el predicado, sin discrepancia. No es un nuevo ensayo de simetría de los detectores. 290 pruebas protegidas, sin intentos de red/MT5.

**Contrato de trabajo para esta decisión, no cambio de código.** Si un nacimiento no tiene un testigo de jerarquía independiente, conservar por separado el cruce observado, la invalidación que se haya probado y el estado de autoridad externa indeterminada. No elevar el objetivo ni invalidar otro protector por estos patrones. No comunicar a H1 un sesgo nuevo como acreditado a partir de este criterio. Las reglas de continuidad y producción existentes no se cambian. Si en otra etapa se propone reabrir este tema, debe presentarse un testigo nuevo, previo a la ruptura, que resista los negativos de pérdida sin giro y de cruce local, con dictamen independiente; más ejemplos del mismo patrón no bastan.

**Reproducción.** En Eva, `CONTRASTAR_TESIS_H4.py REPLAYS_5_PARES DIRECTORIO_RESULTADOS` se ejecuta con Python `-I -B`. Lee los cinco `H4_LECTURA_REPLAY_PRIVADO.json` ya limitados a 2024–25, conserva la matriz local y emite `RECIBO_TESIS_H4_AGREGADO.json`. No se publica la matriz ni velas. Visual didáctico público: [pérdida de protección sin giro](Evidencias/H4_AUTORIDAD_VISUAL/invalida_sin_giro_original_evento.png). La puerta de certificación H4, V01–V10 y la política de saltos quedan abiertas; no se inicia H1. El siguiente capítulo es verificar la abstención y la trazabilidad de los estados de H4, sin ascender las lecturas inciertas.


### Lote experimental H4: CUSUM, permanencia y desplazamiento

**Prerregistro antes del replay de evaluación.** Base `cdcd51b`. La autoridad inicial queda **abierta y no demostrada**; el cierre anterior sólo descartó una hipótesis. Sin cambios al motor. Cinco pares, velas 2024 para calibración/contexto y 2025 para evaluación, sin reservas ni reajustes posteriores. Se usa [CUSUM bilateral de Page](https://doi.org/10.1093/biomet/41.1-2.100) como alarma, no como etiqueta de autoridad.

**Cohorte común, independiente de los detectores.** Ruptura por cierre desde dentro de la envolvente alto/bajo de las 30 velas H4 terminadas anteriores, con continuidad real entre barras y sin apertura fuera en el sentido del cruce. Se congela la envolvente en coordenadas logarítmicas, para simetría bajo inversión del precio. Se excluye la misma vela de la evaluación y se deduplican episodios del mismo par/escala con 12 velas de seguimiento sin solape. Se añade control interno: cruza la envolvente de 10 velas sin salir de la de 30, separado de la cohorte externa. Un positivo supera por cierre media amplitud logarítmica adicional antes de regresar al rango, dentro de doce velas siguientes; un negativo vuelve antes de alcanzar esa extensión. Huecos antes de resolver, fin de muestra o ausencia de ambos resultados quedan indeterminados. El desenlace sólo califica; el algoritmo no lo lee. Una propuesta en la misma vela del desenlace no se cuenta como anticipación: se registra la demora por separado.

**Protector común.** Comprobar en el replay C el último pivote geométrico contrario nacido a partir de la vela de ruptura, confirmado en un cierre anterior a la apertura que evalúa la propuesta. No se usan las etiquetas de autoridad. Debe quedar del lado protector, permanecer intacto por cierre desde su origen y no quedar comprometido al abrir. El seguimiento de propuestas usa sólo la información disponible en ese corte y se cancela al reingresar o al perder continuidad.

**Lote en paralelo sobre cada episodio:**
1. Protector solo (control que puede activarse incluso en cruce interno).
2. Protector + escala (control principal, exige envolvente de 30 y continuidad).
3. Protector + escala + CUSUM bilateral: retornos logarítmicos H4 continuos, media/desvío muestral por par en 2024, k=0,5 y h=5, ambos acumuladores arrancan en cero, reinicio en huecos y en alarma; se exige alarma en la dirección del cruce a partir de su vela y antes de proponer. Las alarmas aisladas se cuentan, pero nunca conceden autoridad.
4. Protector + escala + permanencia: tres cierres consecutivos fuera del rango congelado, diseño fijo de control, sin optimización.
5. Protector + escala + distancia: cierre más allá de un cuarto de la amplitud logarítmica congelada; no se usa la media amplitud de la etiqueta como condición de propuesta.
6. C2 (dos rupturas, sobre la lógica preexistente y mismos episodios) y grafo congelado C en el mismo intervalo, sólo como referencias. No se tratan como verdad.

**Criterio previo.** Para atribuir valor incremental, exigir frente a protector + escala: menos falsos positivos antes del desenlace, ningún positivo detectado adicionalmente perdido y no aumentar mediana de demora en los positivos compartidos. Exigir al menos diez positivos resueltos y diez negativos resueltos en cohorte, y al menos diez negativos propuestos por la base para recomendar avance; si la base nunca dispara falsos, no se puede demostrar reducción. Mostrar alertas internas, abstenciones y propuestas tardías por separado. Paridad de prefijos y espejo recíproco; control de regresión y dos ejemplos visuales causales cuando existan. Un resultado positivo sólo apoya el filtro medido, no certifica autoridad H4 ni habilita H1.

#### Resultado del lote H4

**Decisión:** CUSUM no aportó valor incremental con el diseño congelado; permanencia fue redundante; distancia fue el único filtro que superó el criterio emparejado, **como candidato para otra prueba**, no como regla de autoridad. Los tres positivos conservados son demasiado pocos para validar el alcance externo y faltó anticipar 45 de los 48 positivos. El nacimiento de autoridad H4 sigue abierto.

En 7.770 cierres H4 de cinco pares en 2025, con contexto y normalización de 2024, hubo 536 episodios de evaluación: 48 extensiones sostenidas, 170 regresos al rango, 52 sin desenlace usable y 266 cruces internos de control. La etiqueta de extensión se calculó sólo para evaluar, no para generar propuestas. Las muestras se deduplicaron dentro de cada tipo de episodio por par; los controles internos no son una muestra independiente adicional para inferencia.

| Método | Positivos anticipados / 48 | Falsas propuestas / 170 | Tardías | Propuestas internas / 266 |
| --- | ---: | ---: | ---: | ---: |
| Protector solo | 3 | 12 | 14 | 137 |
| Protector + escala, base | 3 | 12 | 14 | 0 |
| Base + CUSUM | 0 | 1 | 6 | 0 |
| Base + permanencia | 3 | 12 | 14 | 0 |
| Base + distancia de un cuarto de rango | 3 | 3 | 14 | 0 |
| C2 anterior | 0 | 7 | 1 | 8 |
| Replay C congelado | 12 | 32 | 4 | 38 |

Los tres positivos compartidos por base y distancia tuvieron la misma mediana de demora: siete velas H4 desde la ruptura. CUSUM también emitió alarma direccional en 21 episodios internos antes de que la compuerta de escala la excluyera. Las tres detecciones conservadas por distancia se distribuyeron en EUR/USD, AUD/USD y EUR/GBP; las tres falsas propuestas quedaron en GBP/USD (una) y USD/JPY (dos). No se modifica el umbral para mejorar estas cifras. La base también registró 11 propuestas en casos indeterminados, y distancia, ocho; no se reclasificaron como aciertos ni fallos.

**Evidencia:** 70 verificaciones de prefijo, 292 usos de protector con identidad y confirmación previa verificadas, 15.560 velas con inversión recíproca y resultados equivalentes del predicado, 290 pruebas protegidas sin intentos MT5/red. La captura positiva y negativa se conservan en Eva: vista anterior, propuesta y desenlace de evaluación por separado, sin incorporar este último al replay causal de la propuesta. Reproducir desde el checkout con Python `-I -B` y `EJECUTAR_LOTE_CUSUM_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`; `CAPTURAR_LOTE_CUSUM_H4.py` acepta los mismos argumentos. Los guiones y las velas de los cinco pares quedan en custodia local. Sólo se publica agregado. Sin reservas, motor, H1, producción ni órdenes.

**Próximo contraste que sí aporta:** usar la distancia como filtro candidato congelado y auditar los 45 positivos no anticipados: distinguir ausencia de un protector válido de protector que sólo se conoce después del desenlace, sin relajar causalidad. El filtro discrimina mejor que la base dentro de esta muestra, pero no acredita un nacimiento externo.

#### Auditoría paralela de los 45 positivos no anticipados

**Base `15b7d8b`.** Cinco lotes simultáneos, uno por par, sobre los mismos replays de 2024–2025. No se recalibró el filtro de distancia ni se volvió a seleccionar la cohorte. Huellas del replay verificadas contra el recibo original. Se reprodujeron exactamente las decisiones del filtro congelado en los 48 positivos y 170 negativos resueltos. Los cambios de condición que se muestran a continuación son diagnósticos sobre esa misma muestra, no reglas promovidas.

| Primera limitación efectiva en los 45 omitidos | Casos |
| --- | ---: |
| Había un candidato contrario, pero no obtuvo confirmación utilizable antes de terminar el episodio | 23 |
| El protector sí fue utilizable, pero en el corte del desenlace o después | 14 |
| No apareció un candidato contrario dentro del episodio | 8 |
| Había un protector utilizable a tiempo y sólo faltó alcanzar el umbral de distancia | 0 |

De los 14 tardíos, uno fue elegible en el corte del desenlace y 13 después; en seis el origen geométrico precedía a la vela resolutiva, aunque su disponibilidad estricta no. En 17 de los 45 el desenlace llegó en dos velas H4 o menos; este conteo es descriptivo y se solapa con los grupos. **El cuello de botella observado es la disponibilidad del protector**, no la distancia.

**Contrafactuales emparejados, positivos / falsas propuestas antes del desenlace:** C congelado con distancia, **3 / 3**; sustituir geometría por A, **4 / 2** pero pierde uno de los tres aciertos y añade otros dos; usar D, **2 / 3** y pierde un acierto; permitir igualdad temporal en C, **4 / 4**, sin resolver la precedencia histórica del feed. Permitir orígenes también dentro de las 30 velas previas, aún exigiendo confirmación estricta para decidir, alcanza **39 / 29**: conserva los tres originales, añade 36 positivos y 26 falsos. Ese último resultado no demuestra que los niveles anteriores gobernaran la estructura; sólo desplaza el cuello de botella de disponibilidad a selección de autoridad. No se incorpora ningún cambio al motor.

**Reproducción:** en Eva, `DIAGNOSTICAR_45_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS` con Python `-I -B` abre un proceso por par, usa `EPISODIOS_LOTE_CUSUM_H4_PRIVADOS.json` preexistente, verifica las huellas de origen y conserva `DIAGNOSTICO_45_H4_PRIVADO.json` y `RECIBO_45_H4_AGREGADO.json`. La prueba siguiente, si se construye un criterio nuevo, debe filtrar **qué nivel anterior merece proteger** en lugar de bajar el umbral o aceptar todos. H4 sigue abierto. Reservas, D1/H1, motor y producción intactos.


### Lote de selección: qué pivote previo merece proteger H4

**Prerregistro.** Base `1abaa83`, mismo conjunto y umbrales: 48 positivos y 170 negativos resueltos de 2025, cinco pares, contexto 2024. Analizar todos, no sólo los 45 omitidos. La evaluación posterior no se entrega a los filtros. C estricto y C con orígenes permitidos en las 30 velas previas son controles. No se promueve una variante a partir de este mismo desarrollo. Se evalúan cuatro filtros sobre **el mismo candidato intacto más reciente** que el control elige en cada corte; se permite propuesta al primer corte que cumple. Para aislar el efecto sobre niveles con origen previo, no se restringen candidatos nacidos tras la ruptura. No se cambian distancia, reloj estricto, continuidad ni la geometría C.

1. **Conocido antes del quiebre:** exigir que el nivel previo ya estuviera confirmado estrictamente antes de la apertura de la vela de ruptura, no sólo antes de la propuesta.
2. **Identidad común A–C:** exigir misma dirección, identidad geométrica por origen y precio, ambos confirmados antes de abrir la vela de ruptura, sin votar por variante.
3. **Nivel que impulsó una ruptura previa:** buscar un máximo/mínimo direccional originado antes del protector y conocido antes de la vela de testigo. Entre el origen del protector y la ruptura evaluada debe existir otro cierre continuo que lo cruce desde dentro sin salto; el testigo y el objetivo son identificables y el objetivo está estrictamente dentro del rango de 30 ya congelado. Esto acredita una contribución previa, no autoridad externa por sí misma.
4. **Linaje conjunto:** aplicar 2 y 3. En 3 y 4 se exige además conocimiento previo del protector (criterio 1). El testigo pertenece a una vela anterior, nunca a la ruptura que se quiere explicar.

**Falsación.** Contar positivos nuevos conservados y falsos nuevos respecto del control C estricto, y diferencia emparejada contra C con origen previo, separando pérdidas, latencia y casos ya cubiertos. No escoger un ganador por la tasa aislada: para recomendar validación ulterior debe conservar todos los aciertos de C estricto, aportar positivos adicionales en ambos sentidos, recuperar al menos la mitad de los 36 adicionales del control ampliado, reducir al menos a la mitad sus 26 falsas adicionales y no demorar la mediana en los positivos compartidos con el control ampliado. Si ningún filtro cumple, registrar qué evidencia aporta y qué falsos sobreviven. Lo que supere este ensayo seguirá siendo candidato de desarrollo y no acreditará por sí mismo el nacimiento externo. Sin reservas, D1/H1, producción ni cambios al motor.

#### Resultado: ningún filtro de protector previo pasó el umbral

Base `1abaa83`; prerregistro `cc0983f`. Cinco lotes paralelos sobre los mismos 218 episodios externos resueltos (48 positivos de extensión y 170 negativos de reingreso). Se reprodujeron exactamente ambos controles antes de interpretar las diferencias. El conteo califica extensión observada, no autoridad verdadera ni rentabilidad.

| Filtro sobre el mismo candidato | Positivos anticipados | Falsas propuestas | Positivos / falsas añadidos frente al estricto |
| --- | ---: | ---: | ---: |
| C estricto, origen posterior o en la ruptura | 3 | 3 | 0 / 0 |
| C con origen previo permitido | 39 | 29 | 36 / 26 |
| Conocido antes de abrir la ruptura | 31 | 23 | 28 / 20 |
| Identidad común A y C antes de la ruptura | 18 | 19 | 15 / 16 |
| Ruptura previa trazable, con protector preconocido | 30 | 23 | 27 / 20 |
| Identidad común más ruptura previa trazable | 18 | 19 | 15 / 16 |

Los cuatro filtros conservan los tres aciertos estrictos y no incrementan la mediana de demora frente al control ampliado en los positivos que comparten. Pero ninguno conserva al menos 18 positivos añadidos y deja a lo sumo 13 falsas añadidas, según el corte fijado antes de ver resultados. **El testigo de ruptura previa casi no mejora por sí solo la disponibilidad anticipada; combinado con A/C no cambia ninguna clasificación de resultado agregada**. Que dos detectores conozcan el mismo mínimo o máximo y que éste preceda a otro cruce local no demuestra que gobierne la estructura externa.

**Verificación:** 275 prefijos causales, inversión recíproca de los 218 casos sin cambio en selección del predicado. Primer intento: la prueba de prefijo intentó consultar la vela excluida del desenlace al comprobar continuidad; se acotó esa comprobación a los datos entregados y se repitieron los lotes sin tocar filtros ni clasificación. Regresión protegida 290/290 sin intentos de red/MT5. Reproducir con Python `-I -B` y `SELECCIONAR_PROTECTOR_PREVIO_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`; conservar `RECIBO_SELECCION_PROTECTOR_PREVIO.json` y matriz privada en Eva. No publicar datos de velas. Motor, reservas, D1/H1 y producción intactos.

**Decisión:** no promover ninguno. El siguiente contraste debe separar un cruce local del objetivo de un tramo externo ya trazable antes del evento, con una referencia de jerarquía que no exija usar la etiqueta que queremos demostrar. No repetir el mismo filtro de antigüedad, consenso de pivote o cruce previo. El nacimiento de autoridad sigue abierto.


### Marcar el tramo principal antes de ver la ruptura

**Prerregistro.** Base `da09bb8`. Se evalúa si una pierna de escala mayor observable antes del evento ayuda a separar ruptura interna, pérdida de protección e inicio de extensión. No presupone que esa pierna tenga autoridad. Se reutiliza la misma muestra de 218 episodios externos resueltos en los cinco pares, sin reservas. No se usa el desenlace para seleccionar escalas, límites o identidad.

**Marcado causal.** En los cierres logarítmicos aplicar un cambio direccional simétrico, usando la escala por par ya congelada del recibo de contexto 2024 del replay. Escala fina: 1×. Escala gruesa principal: 3×; 2× y 4× sólo como análisis de sensibilidad fijado de antemano. Un extremo se vuelve utilizable en el cierre que confirma un retroceso de esa amplitud; no en el origen. En cada episodio se recorta físicamente la serie hasta la vela inmediatamente anterior. Basta procesar los pivotes cuya confirmación sea estrictamente anterior a la apertura evaluada. La última pareja consecutiva confirmada en escala gruesa define dirección, origen protector **geométrico** y extremo objetivo. Si un cierre anterior salió de sus límites después de la confirmación, se registra la pierna como ya cruzada y no se inventa otra. La última pareja fina consecutiva, temporal y geométricamente contenida desde el origen grueso, es el tramo interno potencial; si no existe o ya salió de sus límites, se marca ausente/ya cruzada. No se requieren etiquetas BOS/CHoCH para marcar. Los saltos no confirman extremos: el marcador reinicia el extremo aún en formación al llegar a una vela discontinua; el historial de extremos ya confirmados se conserva.

**Separación de fases y contraste.** Sellar marcas de los cinco lotes sobre prefijos sin vela de ruptura, dirección del resultado ni seguimiento; una segunda lectura abre los resultados. Comparar si el primer cierre continuo cruza el objetivo grueso, rompe su protector, queda sólo en el tramo interno o no permite concluir. Contrastar positivo/negativo en la misma dirección y, si hay coincidencia exacta, en el mismo par y misma firma de escala gruesa/interna. Explorar sensibilidad 2×/3×/4× y espejo para distinguir jerarquía reproducible de un umbral afortunado. Antes de sugerir validación ulterior, un cruce grueso debe tener mayor proporción de extensión sostenida que uno sólo interno en ambos sentidos, sin invertir esa relación en las dos escalas de sensibilidad y con presencia de positivos y negativos en ambos grupos. Es un criterio de discriminación, no de autoridad: la presencia de un positivo y un negativo con la misma firma niega suficiencia determinista. H4 no se certifica ni se cambian motor/producción.

#### Resultado: un mismo quiebre del tramo principal, dos desenlaces

Base `da09bb8`, prerregistro `329cfcd`. Cinco procesos marcaron **218 prefijos físicamente truncados** sin vela de ruptura, dirección evaluada ni desenlace. Sus marcas se guardaron y sellaron antes de abrir la evaluación; SHA-256 del manifiesto `be671bac9108cfe5fdc441420fd3af8f706ae8fbc1003a989b8632f6e5fa0c10`. Identidad temporal estricta y espejo de los 218 marcados verificados. Es reconstrucción causal de una muestra ya estudiada, no revisión ciega independiente ni prueba reservada.

| Escala gruesa | Baja: positivo/negativo grueso | Baja: positivo/negativo sólo interno | Alza: positivo/negativo grueso | Alza: positivo/negativo sólo interno |
| --- | ---: | ---: | ---: | ---: |
| 2× | 7/15 | 2/3 | 12/24 | 0/2 |
| 3× principal | 4/12 | 3/7 | 7/14 | 1/8 |
| 4× | 5/5 | 4/8 | 2/9 | 3/11 |

En 3×: **11 de 37** cruces gruesos se sostuvieron, contra **4 de 19** sólo internos. Parece mejor en conjunto, pero al separar sentidos mejora al alza y no a la baja; en 4× el contraste se invierte. En 120 episodios no había tramo grueso utilizable porque faltaba una pareja válida o la que había ya había sido cruzada; otros 42 no cruzaron ninguna de las marcas admisibles. El criterio previo requería mejora en ambos sentidos y sensibilidad consistente: **no pasó**.

**Contraste visual.** En una pareja EUR/GBP alcista, marcada antes de romper, ambas velas cruzan el protector geométrico de un tramo grueso aún vigente y tienen la misma firma de tramo fino/grueso. Una alcanza la expansión definida y la otra vuelve al rango. Es un control directo contra «si rompe el protector grueso, ya nació autoridad». La pareja sellada más cercana y esta pareja didáctica adicional cumplen finalidades distintas; ninguna se usa para calibrar o certificar. La gráfica muestra en amarillo el tramo grueso y en azul el interno; el panel antes no incluye la vela evaluada y su escala visual sólo usa el prefijo. El ZIP se entrega al dueño en privado, sin publicarlo ni compartirlo con un revisor futuro.

**Reproducción:** desde el checkout en Eva, Python `-I -B` con `MARCAR_ANTES_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`, luego `MOSTRAR_PAREJA_TRAMOS_H4.py` con los mismos argumentos. El recibo `RECIBO_TRAMOS_H4_AGREGADO.json` y la carpeta `TRAMOS_H4_PREFIJO_SELLADO` conservan trazabilidad. Sin cambios de motor, reservas, H1 ni producción.

**Decisión:** preservar la distinción entre alcance del quiebre y nacimiento de autoridad. El tramo grueso ayuda a nombrar qué se rompió; no basta para decidir qué estructura lo reemplaza. Si se retoma, probar evidencia de aceptación posterior y de un protector nuevo con criterio congelado y casos no vistos; no reciclar cobertura de esta cohorte para certificar H4.


### Máximo y mínimo de la vela H4 anterior como prueba de descarte

**Prerregistro.** Base `39f39af`. Misma cohorte de episodios ya resueltos en cinco pares (2025; contexto 2024); no es validación independiente. Tomar el alto/bajo de la H4 inmediata ya cerrada, sin esperar una vela intermedia. El cierre anterior puede coincidir con la apertura: se usa la barra anterior conocida en el replay, no se afirma una garantía histórica independiente de llegada. Medir sólo la fase posterior a la primera ruptura de la envolvente, desde el siguiente cierre y estrictamente antes del desenlace, sin alimentar la regla con ese desenlace.

**Clasificación por vela:** sin continuidad, no decidir. Si excede estrictamente ambos extremos, registrar doble barrido/orden desconocido aunque cierre fuera; no se usa para descartar. Si abre fuera del rango anterior, clasificar salto y abstenerse en esa vela. En los demás casos: cierre estrictamente fuera, avance o ruptura en ese lado; mecha estrictamente fuera y cierre de vuelta dentro (igualdad en el borde incluida), intento fallido; contacto exacto sin exceder, toque, no rechazo. No inferir la secuencia intravela.

**Condiciones fijadas en paralelo:** R = primer rechazo en el sentido que seguíamos (arriba para lectura alcista, abajo para bajista); O = primer cierre que atraviesa el borde contrario, no mera mecha; R+O = primera de ambas; RR = dos rechazos en el sentido seguido, en cierres consecutivos. Todos son avisos sobre la lectura original, nunca una concesión de sesgo opuesto. Medir en los 218 casos cuántos retornos al rango avisaron con antelación, cuántas expansiones sostenidas habrían descartado incorrectamente, demora y tiempo restante hasta el desenlace. Mismo denominador por variante, espejo y controles de borde. Mostrar la pareja EUR/GBP conocida, sin escoger otra para embellecer el resultado.

**Criterio de investigación, no operativo:** un descarte automático sólo merecería validación ulterior si detecta al menos la mitad de los 170 fracasos antes del desenlace y pone en riesgo a lo sumo al 10% de los 48 positivos; comprobar que no se explique sólo por un sentido. Si no pasa, distinguir el valor como aviso del permiso para descartar. No ajustar umbrales ni cambiar H4, producción o reservas.

**Control secundario antes de medir:** repetir exactamente las mismas alarmas con las envolventes previas de 3 y 30 velas H4 cerradas. Contrasta la idea de que el tramo grande es demasiado lento; no es búsqueda de parámetros ni se elige un horizonte por mejor cobertura.

#### Resultado: la vela anterior avisa, pero no basta para descartar

Base `39f39af`, diseño `839bff9`; cinco pares y los mismos 218 casos resueltos. Cada aviso debe llegar **antes**, no en el cierre que ya revela el desenlace. No se cambiaron los tramos ni la regla C/H4.

| Regla de una vela anterior | Avisó antes de regresar al rango (170) | También habría descartado expansiones que sí se sostuvieron (48) | Antelación mediana en negativos |
| --- | ---: | ---: | ---: |
| R: rechazo por mecha y cierre de vuelta | 68 | 29 | 4 H4 |
| O: cierre más allá del borde contrario | 29 | 10 | 4 H4 |
| R u O, lo primero que llegue | 71 | 32 | 4 H4 |
| Dos rechazos consecutivos en ese sentido | 6 | 3 | 3 H4 |

**¿El rango grande hacía llegar tarde?** El mismo rechazo marcó **68 negativos y 33 positivos** con 3 velas previas, y **66 negativos y 33 positivos** con 30. Con una sola vela bajó a 29 las lecturas positivas comprometidas por el aviso, no eliminó ese ruido y no demostró ventaja temporal general: en los 63 negativos que detectaron tanto 1 como 30 velas, la de una vela avisó primero en **uno**, empataron en **59** y la de treinta avisó antes en **tres**. No se compara la mediana de cohortes distintas como si fuera ventaja emparejada.

**Los dos EUR/GBP muestran el límite.** En el positivo, la primera H4 posterior barrió el máximo anterior y volvió a cerrar bajo él; más tarde el movimiento sí alcanzó la extensión. En el negativo, el mismo tipo de rechazo llegó en la primera H4 posterior, pero ese cierre ya era el regreso al rango que definía el desenlace. Fue una advertencia en un caso y una descripción de un fallo ya observado en el otro; no separó ambos con antelación.

**Decisión:** conservar la vela anterior como *aviso local de debilidad*, no como descarte automático, giro confirmado ni nueva autoridad. Ninguna variante superó la condición preregistrada. Se compararon 15.560 barras en espejo y 14 controles de borde; cada primera alerta se verificó reconstruyendo su prefijo. En Eva, `PROBAR_RECHAZO_VELA_ANTERIOR_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`, `RECIBO_RECHAZO_VELA_ANTERIOR_H4.json` y `RECHAZO_VELA_ANTERIOR_EVIDENCIA_PRIVADA.json` conservan la reproducción. No se publicaron velas ni se cambió el motor. H4 sigue abierto, reservas y producción intactas.


### Experimento híbrido H4: memoria vinculada y observaciones separadas

**Prerregistro.** Base `4bef99a`. Ejecutar en secuencia: recuperación de piezas existentes, controles de identidad, comparación de memoria, ablaciones de los filtros y reconstrucción visual. Se conservan el motor y el histórico congelados. En el estudio de cinco pares se usan sólo las barras auditadas 2024–25; los 218 episodios de evaluación ya se usaron para investigar y no son una validación independiente.

**Reutilización.** La [auditoría HSI](MINI_CHECKLIST_HSI_BOS_CHOCH.md) ya fija ICT2 `bos.py.ref` para observar un cierre, ICT3 `poi_history.py` y contrato C04 para identidad/tiempo, e ICT Enterprise `choch_historical_memory.py` para un control negativo: memoria mutable y sin corte temporal. De ICT2 `lineage.py.ref` se conserva la separación entre resolver el padre y comprobar su reloj. Reusar MSG V2, SQLite y `evidencia_cruce_hsi.py` como contrato de geometría; no copiar módulos viejos, importar MT5 ni convertir máximos de velas en fractales confirmados. La evaluación compacta de interacciones se contrasta con ese clasificador.

**Comparación fijada.** A conserva sólo alto/bajo de la última vela cerrada; B conserva exactamente todos los máximos y mínimos pendientes con identidad por vela y lado; C comparte con B el mismo flujo de observaciones, pero añade vínculos de la primera ruptura continua por cierre con el extremo opuesto de la misma vela *de origen*, si ese extremo no estaba consumido. No se sustituye por el extremo más reciente, ni por el más cercano en precio. La pareja nace al cierre de su vela; se admite la apertura de la siguiente barra en el orden lógico del replay, pero no se afirma una precedencia histórica del feed que no esté documentada. Los empates de precio conservan IDs distintos. Toque, barrido, salto y ruptura se distinguen. En una vela que se extiende más allá de ambos extremos del par original no se adjudica un vínculo nuevo por orden intravela desconocido; el cierre observado sí queda registrado. Si se rompe después el extremo asociado, se registra pérdida del **apoyo candidato de ese movimiento** y no una inversión automática; si muchos vínculos comparten corte, deduplicar las estadísticas de episodio. Los huecos y aperturas fuera no consumen el nivel como ruptura continua. No expirar niveles por edad, no publicar los precios históricos.

**Prueba de valor incremental.** Controles sintéticos definidos antes del replay: ruptura de un nivel antiguo omitido por A; nivel opuesto de origen frente a uno reciente; dos mínimos iguales con IDs distintos; múltiple cruce en una vela sin ordenar mechas; apertura con salto y toque exacto; un extremo consumido antes de romper su par no puede ser protector. B y C deben tener la misma geometría. B no guarda aristas; además se le reconstruyen fuera de línea con las reglas fijadas para distinguir la mejora de trazabilidad incremental de una supuesta mejora informativa. El grafo existente debe resolver los nodos de vela y movimiento en los cortes antes/durante/después sin filtrar futuro al prefijo. Ningún candidato se sube a autoridad externa.

**Filtros sobre C, uno por uno.** En la cohorte disponible de 218 episodios se compara sólo la ruptura inicial de la envolvente congelada: elegir el extremo del mismo precio y lado dentro de las 30 velas previas, identidad del origen más reciente si hay empate, sin escoger por supervivencia posterior. Medir si se pudo asociar y si se rompió su apoyo antes del desenlace. Mantener estos hechos idénticos y etiquetar aparte: rechazo de la vela previa (primera advertencia estrictamente anterior al desenlace), distancia (cierre de ruptura alcanza un cuarto del rango logarítmico congelado) y escala (la marca anterior de 3× señala cruce del tramo grueso, sólo descriptivo). Comparar cada filtro con la propuesta de vínculo sola en positivos y negativos, y avisos sin pérdida de apoyo registrada. Estos desenlaces y filtros no definen por sí mismos autoridad. Guardar espejo, prefijos, tamaño de memoria y recepción en MSG V2, más evidencia sintética y publicación agregada.

#### Resultado del híbrido: más memoria y trazabilidad, no autoridad acreditada

**Base `4bef99a`; prerregistro `a149543`.** Cinco pares, 7.770 cortes de desarrollo de 2025, con contexto 2024 y huellas de los replays cotejadas. En ICT2/ICT3 se reutilizaron los principios de cruce y trazabilidad temporal, no un motor anterior. La memoria Enterprise queda como antecedente conceptual, no como dependencia: su consulta sin corte y los resultados mutables no cumplen este contrato. Se usó el proyector y SQLite MSG V2 existentes, sin retocar motor, visor ni Graphify del código versionado y sin llamar fractales a los extremos de una vela.

| Memoria | Cruces de identidades en 2025 | Cortes con al menos un cruce | Valor demostrado |
| --- | ---: | ---: | --- |
| A: última vela | 3.350 | 3.350 | Referencia local; olvida los niveles anteriores. |
| B: pendientes persistentes sin aristas | 15.103 | 4.121 | Recupera **771 cortes distintos** y conserva cada identidad aunque coincida el precio. |
| C: mismos pendientes, más vínculos a movimientos candidatos | 15.103 | 4.121 | Misma geometría que B. En 2025 dejó **6.492 vínculos** y atribuyó **6.168 pérdidas de apoyo candidato**, agrupadas en **1.954 cortes**; no son giros ni autoridades externas. |

La pérdida de un mínimo en C se anuncia cuando ese mínimo asociado cruza por cierre, **no** cuando aparece otro mínimo más reciente. Se resolvieron correctamente los controles de nivel antiguo, parejas distintas al mismo precio, extremo ya consumido, doble barrido y salto. Un cruce puede dejar varios vínculos porque son referencias diferentes; contar por corte evita confundirlos con movimientos independientes. B permite reconstruir **exactamente** los vínculos y pérdidas de C retrospectivamente con el mismo historial causal y el criterio fijado. El beneficio de C es dejar la relación consultable en el momento en vez de volver a calcularla; no crea evidencia nueva ni demuestra que el extremo de la misma vela sea el protector externo. El pico de referencias pendientes en 2025 fue de 223–264 por par; son datos de dimensionamiento, no un límite propuesto.

**Ablaciones sobre 218 episodios ya usados en desarrollo.** A pudo ver la identidad exacta del extremo de referencia inicial en 57 episodios; C enlazó 87 en total, **45 de ellos fuera de la vista de A**. Se enlazaron 19 extensiones sostenidas y 68 retornos al rango. **En ninguno de esos 87 se rompió el apoyo candidato antes del desenlace geométrico**. En cuatro retornos se rompió en el mismo corte, y en 25 después del retorno, aún dentro de las doce H4 posteriores a la ruptura inicial. La memoria explica qué terminó comprometido; no anticipó los retornos en esta cohorte.

| Lectura adicional, sin cambiar la memoria | Extensiones / retornos al rango |
| --- | ---: |
| C solo: vínculo de apoyo candidato en la ruptura inicial | 19 / 68 |
| C con aviso posterior de rechazo de la vela anterior, previo al desenlace | 11 / 28 |
| C con avance de un cuarto de rango en el cierre inicial | 8 / 1 |
| C con quiebre del tramo grueso ya marcado | 3 / 5 |

El rechazo merece quedar como advertencia y no como invalidación; los 39 avisos anteriores coexistieron con un apoyo todavía intacto hasta el desenlace. Distancia dejó 8 extensiones y un retorno entre enlaces, pero cubre sólo **8/48** extensiones y es desarrollo reutilizado. La escala aporta contexto y poca cobertura. No se combinan filtros hasta entender su contribución y no se pretende que ninguna fila mida exactitud de autoridad.

**Verificación y reproducción.** 55 prefijos, espejo recíproco de 15.560 barras, 6.690 verificaciones de geometría contra el clasificador HSI existente. 290 pruebas protegidas, cero intentos de red/MT5. En el ejemplo sintético, 14 referencias tipadas resueltas y cinco cortes reconstruidos tras reabrir SQLite; el visor verificó cuatro pasos incluidos retroceso al corte original. Primer intento: el proyector pedía listas propias de `MOVEMENT`; se declaró su ausencia con listas vacías, sin simular pivotes ni modificar el proyector. El capturador Chromium no encontró su puerto al arrancar; se cambió a verificaciones de los cortes del mismo visor en el HTML interactivo. En Eva: `EJECUTAR_HIBRIDO_MEMORIA_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS` desde el checkout con Python `-I -B`; `VERIFICAR_VISOR_MEMORIA_H4.py DIRECTORIO_RESULTADOS` verifica la demostración. Los archivos de mercado y el recibo desglosado quedan locales.

**Decisión:** conservar memoria vinculada como experimento de trazabilidad; dejar los filtros como anotaciones. Para continuar hacia autoridad, contrastar por separado el extremo de la misma vela con el origen causal de un impulso, usando casos negativos de atribución equivocada y sin corregir la elección mirando el desenlace. H4, autoridad inicial y política de saltos siguen abiertas. Sin cambios en D1, H1, reservas, producción u órdenes.

### Tres apoyos y pérdida escalonada de niveles H4

**Prerregistro** desde `1ae3c9a`. Dos experimentos acotados, mismo replay aprobado de cinco pares y misma cohorte de 218 resueltos de 2025, más 52 casos ya catalogados sin desenlace como control de abstención. No es una validación no vista. Separar identidad, disponibilidad y hecho posterior; sellar los tres candidatos antes de revelar rupturas posteriores y desenlace.

**E1. Tres identidades, no tres nombres para un precio.** Alrededor del objetivo de la envolvente congelada de 30 H4, usar: V, extremo opuesto exacto de la vela que originó el objetivo (si coexisten varios extremos iguales, se conserva la identidad más reciente de ese origen, y no se cambia si confirma tarde); R, último pivote opuesto confirmado, nacido después del origen del objetivo y disponible estrictamente antes de abrir; I, origen geométrico de la pierna de MSG V2 que termina en el pivote del objetivo exacto, con ambos pivotes y relación conocidos estrictamente antes de abrir. Si hay más de un origen posible, no elegir; si el objetivo no enlaza con una pierna conocida, I queda ausente. No se usan etiquetas de autoridad. Los niveles sin vigencia verificada, con empate temporal de confirmación o ya consumidos no pueden servir de protector. Comparar identidad y precio por separado, controles espejo, y registrar pérdidas locales con I intacto, pérdidas simultáneas y contraejemplos. Cruzar varios límites al mismo cierre no aporta orden intravela. Se distingue aporte estructural de la facilidad de consulta: la memoria sin aristas puede reconstruir un vínculo si reproduce el mismo historial y la misma regla.

**E2. Pérdida escalonada.** En cada episodio congelar todos los extremos contrarios pendientes, sin borrar los demás niveles de la memoria, y seguirlos durante las siguientes 12 H4 hasta un hueco o el final de la muestra; grupos a igual precio representan un solo escalón de precio y varias identidades. Después de una ruptura alcista, se rastrean los mínimos; después de una bajista, se rastrean máximos. Toque, salto y barrido no consumen un escalón como pérdida por cierre. Marcar pérdidas en un mismo cierre como lote, no inventar orden. Medir los escalones antes del desenlace, en el mismo corte y después. Contrastar umbrales de 1/2/3 escalones como descriptores exploratorios, no escoger un ganador por esos conteos.

**Qué puede venir después.** Si cae I, pasar a transición del tramo candidato, no a giro. Probar por separado esta evidencia posterior: a partir de esa pérdida, vigilar el extremo de la vela que la registró; exigir otro cierre continuo que lo cruce en sentido contrario a la lectura inicial, con un nuevo pivote protector del lado opuesto, originado después de la pérdida y confirmado estrictamente antes del nuevo cierre evaluado (antes de abrir su vela), vigente e intacto. Limitar a las mismas 12 H4. Es una propuesta de continuación contraria observable, nunca una acreditación automática. Si no se observa, dejar transición; si no puede evaluarse, abstenerse. Mantener todo en laboratorio y MSG V2, sin motor, H1, reservas, producción, órdenes ni revisión externa nueva.

#### Resultado: tres referencias distintas y pérdida por escalones

Base `1ae3c9a`, prerregistro `5f288f9`. Cinco lotes independientes sobre 270 episodios del replay 2024–25: 218 resueltos y 52 sin desenlace. Las marcas se sellaron por par antes de cruzarlas con las pérdidas y los resultados; 270 comparaciones de prefijo y espejo. Las etiquetas de desenlace sólo se usaron para evaluar. Reanálisis de desarrollo, no muestra nueva.

**E1. Qué perdió apoyo.** Antes de abrir, había 66 candidatos pendientes de vela de origen, 104 de retroceso confirmado y 67 con origen de impulso trazable. Faltó una pierna preconocida en 172 casos y había 31 orígenes ya consumidos; no se reemplazaron por el pivote más cercano. Los tres candidatos eran utilizables y distintos en **cuatro casos**: tres regresos al rango y un indeterminado. En cuatro regresos cayó el mínimo de vela mientras el origen aún seguía intacto; en dos cayó el último retroceso mientras el origen seguía intacto. Esos grupos pueden coincidir. Esto demuestra que las funciones geométricas no son intercambiables, pero cuatro comparables no dan una base para escoger un protector universal ni para calibrar por acierto.

**E2. Qué pasa cuando se van cobrando los niveles.** Con la memoria congelada antes de la ruptura, hubo pérdida por cierre de al menos un escalón previo en **80/170** regresos y **2/48** extensiones sostenidas. En los 80 regresos fue en el cierre del desenlace (21) o después (59); **ninguna pérdida llegó antes**. Hubo 67 regresos con dos escalones perdidos y 60 con tres dentro del horizonte, sin volverlos alertas anticipadas. En 65 de los 80 regresos con pérdida, una sola vela consumió más de un precio: se registró el lote, no una secuencia intravela imaginada. Los empates de precio conservan identidad separada y sólo un escalón de precio.

**Después de perder el origen.** Se observaron cinco pérdidas de un origen trazable. Sólo una, en GBP/USD, tuvo también el nuevo pivote protector confirmado y un cierre continuo en dirección contraria según el criterio predefinido, dentro de las doce H4. Eso **no demuestra un giro externo**; los cuatro casos restantes no completaron el patrón en el horizonte. Decisión de laboratorio: si cae un nivel local, registrar daño local; si cae el origen, abrir transición; sólo elevar a candidato de nueva estructura si después aparecen protector y ruptura verificables. Si falta evidencia, seguir en transición o marcar no evaluable. No promover ningún detector ni fijar un número mágico de mínimos.

**Reproducción y controles.** En Eva, `COMPARAR_TRES_APOYOS_ESCALERA_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`; `RECIBO_TRES_APOYOS_ESCALERA_H4.json` y los cinco sellos conservan el comprobante. Se corrigió una comparación inicial del espejo que exigía igualdad literal del lado en un ID crudo; ahora verifica la misma vela temporal con el lado invertido. Seis controles sintéticos cubren pérdida local/origen, mismo precio con varias identidades, espejo y secuencia posterior positiva/negativa incluida confirmación empatada. 290 pruebas protegidas sin intentos de red/MT5. Visor de control separado, no mercado real: `MOSTRAR_TRES_APOYOS_ESCALERA_H4.py` usa proyección existente y SQLite, con siete cortes reconstruidos, 12 aristas resueltas y cinco pasos comprobados en navegador. Sin cambios al motor, D1, H1, reservas ni producción.

### Después de perder el origen: prueba de transición H4

**Prerregistro desde `f716b6a`.** Reutilizar los cinco replays H4 autorizados y los sellos de los 270 episodios del experimento anterior. No repetir ni reetiquetar la cohorte. Sólo entra a la prueba quien pierde por cierre continuo un origen I pendiente y trazable dentro del horizonte anterior. La pérdida no certifica un giro.

- Contrastar por cada cierre: (1) avance contrario por cierre continuo más allá del extremo de la vela que perdió I; (2) el mismo avance, pero con un nuevo pivote de apoyo nacido después de la pérdida, confirmado estrictamente antes de abrir y aún intacto; (3) cierre continuo que vuelve a cruzar el precio de I a favor de la dirección anterior. El tercero recupera precio, nunca la autoridad ni la identidad de protección invalidada.
- Registrar tiempos y orden por cierre, también cuando las lecturas cambien después. No usar máximos/mínimos intravela para ordenar eventos. Separar primer avance sin apoyo, apoyo confirmado tarde, censura por hueco/fin y ausencia de continuación.
- Principal: mismo final del episodio anterior. Sensibilidad: doce nuevas velas H4 desde la pérdida, hasta el primer hueco/fin. No elegir parámetros ni tratar la sensibilidad como muestra independiente.
- Verificar por prefijo, espejo, geometría y casos sintéticos de continuación con/sin apoyo, recobro, toque, salto, empate temporal e interrupción. Publicar sólo conteos y reglas. Sin cambios de autoridad, detector ni producción; ninguna reserva abierta.

#### Resultado: el único avance con apoyo volvió a cruzar el origen

Base `f716b6a`, prerregistro `52f1f91`. Reutilizados el cruce continuo, los pivotes del grafo MSG V2 y los cinco sellos de la prueba anterior. Se verificaron huellas y se filtraron 270 episodios ya estudiados; sólo entraron las cinco pérdidas comprobadas de un origen I. No se consultaron otras particiones.

| Evidencia | Horizonte original | Hasta 12 H4 después de perder I |
| --- | ---: | ---: |
| Avance contrario por cierre con apoyo nuevo previamente confirmado | 1/5 | 1/5 |
| Avance contrario por cierre sin pivote preconocido | 3/5 | 3/5 |
| Recobro por cierre del precio del origen anterior | 1/5 | 2/5 |
| Seguimiento extendido cortado por discontinuidad | — | 3/5 |

Las filas pueden coincidir en un caso. La sensibilidad no aporta más casos con protector. Sí revela que el único avance con apoyo, GBP/USD, ocurrió en la quinta vela H4 posterior a la pérdida; la séptima vela cerró cruzando de vuelta el precio del origen anterior. Este recobro **no prueba** que se reactivó la autoridad anterior ni que el pivote nuevo se invalidó en ese cierre: acredita un recobro de precio. Es un contraejemplo a tratar la primera secuencia como cambio externo consolidado. Tres discontinuidades se registraron como censura del experimento, no como pérdida de autoridad ni como rechazo del calendario de 96 horas.

**Decisión:** mantener por separado pérdida del apoyo anterior, avance opuesto con/sin apoyo y recobro de precio. No ascender a sesgo ni a CHoCH externo por esta evidencia. Próxima hipótesis: comparar, sobre episodios de desarrollo no usados para proponer la regla, si una defensa verificable de un protector nuevo tras un retesteo añade información frente al primer avance con protector; si no hay retesteo, mantenerlo sin evaluar y medir cuánto tarda el criterio y qué casos deja fuera. No añadir una vela de espera arbitraria para salvar GBP/USD.

**Reproducción:** en Eva, `python -I -B -X utf8 CONTRASTAR_TRANSICION_POST_ORIGEN_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`, desde el checkout y con los recibos y sellos previos. SHA-256 del script: `07b77dacef4947a65f982b0e75d73d6d4c40029d555496f0d813c506b2a1f244`; del recibo agregado determinista: `a7e21bcbe0d6507cdf9fd978e451088e80c7b5f18e0c8ad02479e1e138565f54`. 65 prefijos, cinco espejos, 5/5 paridad con el resultado previo, siete controles sintéticos, 290 regresiones offline sin intentos de red o MT5. Se corrigió la expectativa sintética que omitía una mecha simultánea; no se modificó ninguna regla tras consultar los resultados. Sin cambios de código al motor, visor o grafo; sin datos privados publicados, reservas, D1, H1, producción ni órdenes.

### Volumen de ticks como contexto H4

**Prerregistro desde `f1231a9`.** Unir los CSV H4 privados ForexClub con cada replay C de 2024–25 por par, apertura, cierre en reloj del bróker y OHLC. Identidades sin correspondencia o datos incompletos no se imputan. Ninguna conexión a MT5 ni descarga. El número de ticks es actividad del feed, no contratos negociados.

- En cada ruptura o señal cerrada, calcular actividad alta si los ticks llegan al percentil 80 (rango entero superior) de las últimas 30 velas cerradas del mismo par y hora de apertura en el eje del bróker. Usar sólo muestras anteriores, mínimo 20 observaciones. Sin ajuste ni búsqueda de umbrales.
- Contrastar en los mismos 218 episodios resueltos el filtro de distancia con protector ya publicado, con y sin exigir actividad alta en su vela de señal, sin mover el instante de emisión. Toda señal debe ocurrir estrictamente antes del desenlace. El filtro sólo gana interés si reduce retornos sin perder ninguno de los positivos previos ni degradar un sentido. Reportar también la tasa de extensión/retorno para actividad alta en la ruptura inicial, de forma descriptiva.
- Desglosar por lado, par, faltantes y censura. Exigir reconstrucción de prefijos en cada evaluación. No cambiar la regla de autoridad ni abrir reservas. Reutilización de desarrollo, no validación independiente.

#### Resultado: más actividad, no un filtro de autoridad

Se unieron **15.560/15.560** velas de cinco pares con el replay por sus dos tiempos y OHLC exactos. Todas con volumen de ticks positivo, sin que el replay ni el motor cambien. El observado se interpreta al cierre y el umbral se reconstruye sólo con cierres anteriores del mismo par y hora (eje del bróker). Sin faltantes en los 224 cortes comparados. Se mantienen 52 indeterminados fuera de las tasas.

| Contraste | Extensiones sostenidas | Regresos |
| --- | ---: | ---: |
| Ruptura inicial con actividad alta | 22/69 (31,9 %) | 47 |
| Ruptura inicial sin actividad alta | 26/149 (17,4 %) | 123 |
| Distancia con protector, aviso antes del desenlace | 3 | 3 |
| Misma regla y mismo corte, exigiendo actividad alta | 1 | 0 |

Ruptura inicial: altas frente a no altas dieron 15/40 frente a 15/91 al alza; a la baja, 7/29 frente a 11/58. Cuatro de cinco pares muestran una proporción descriptiva mayor con actividad alta; AUD/USD no. La muestra proviene del mismo desarrollo, no mide probabilidad operativa ni causalidad económica. No se obtiene el volumen real del mercado. **El filtro no pasa el criterio**: quitó tres falsos avisos pero perdió dos de tres extensiones detectadas, ambas alcistas. Se conserva como anotación contextual, no como requisito ni señal de giro. No ajustar el umbral con estos resultados.

**Reproducción:** `python -I -B -X utf8 CONTRASTAR_VOLUMEN_TICKS_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS RAIZ_CSV_FOREXCLUB` desde el checkout de Eva, con los mismos recibos del lote base. Base `f1231a9`, prerregistro `60d76dd`; SHA-256 del recibo `d52facacfc8b889fd522159651d0c4f7702381b897fdcbc809bae847ab5d5281`. El recibo genera huellas sobre las secuencias de ticks reconciliadas, sin publicarlas como datos. 224 comprobaciones causales y tres controles de rango/empate/muestra insuficiente. El lote no requiere pandas, MT5, red ni publicación de velas. D1, H1, reservas y producción intactos.

### Defensa por retesteo de un apoyo nuevo tras CHoCH H4

**Prerregistro desde `d960469`.** Usar los CHoCH externos registrados por C en los cinco replays de desarrollo 2025 y verificar por OHLC, sin aceptar la etiqueta como verdad, que son cruces continuos al cierre sobre un nivel confirmado estrictamente antes de abrir. Excluir ventanas que se solapen con las cinco pérdidas que motivaron la hipótesis. No es una muestra independiente; 2024 sólo da contexto. Conservar ventanas solapadas entre nuevos episodios como observaciones dependientes, sin inferencia estadística.

1. Durante 12 H4 desde el quiebre inicial, hasta discontinuidad, buscar primer avance continuo por cierre más allá del extremo de esa vela con pivote confirmado opuesto al avance, nacido después del quiebre, conocido antes de abrir e intacto. Es candidato, no autoridad.
2. Congelar la identidad/precio de ese apoyo. Durante las mismas 12 velas, registrar primer contacto posterior con él y distinguir cierre de defensa en su lado válido, cierre más allá (pérdida), empate (sin resolución) y ausencia de contacto. Si antes se recobra el precio del nivel anterior, ya no cuenta como defensa de esta secuencia. No reactivar el nivel anterior por recobro.
3. Comparar avance inicial y defensa por separado: desde el cierre de cada señal, mirar las siguientes seis H4, hasta discontinuidad. Primer avance por cierre más allá del extremo de la vela de señal versus primera pérdida del apoyo o recobro anterior. Si ambas decisiones compiten en un cierre, no inventar orden. Informar casos sin desenlace, sin retesteo, retraso y espejo. No usar esas velas para emitir señales ni promover por una tasa favorable con pocos casos. Ticks como contexto, no filtro.

#### Resultado: no hubo retesteo en los cuatro avances con apoyo

Base `d960469`, prerregistro `ff8740a`. Se recuperaron 51 CHoCH externos de C en 2025; tres no superaron la comprobación geométrica/temporal estricta y dos se excluyeron por solaparse con los casos que originaron la hipótesis. La cohorte nueva quedó en **46 quiebres elegibles** (26 al alza, 20 a la baja).

Sólo **4/46** produjeron avance con apoyo nuevo y previo al cierre (dos en cada sentido). Ninguno de los cuatro volvió a tocar ese apoyo durante su ventana: **0 defensas observadas, 4 sin contacto**, no cuatro defensas fallidas. Desde el primer avance, dos casos extendieron por cierre dentro del margen de seis H4; los otros dos quedaron censurados por discontinuidad. Entre los 42 sin avance con apoyo, 21 tuvieron menos de las doce H4 continuas previstas. Por tanto, no existe comparación pareada de utilidad del retesteo en esta cohorte; exigirlo como puerta habría excluido incluso las dos extensiones observables.

**Decisión:** no exigir retesteo ni relajar la definición tras ver el resultado. Conservar como estado informativo: si hay contacto observable, registrar su resolución; si no, dejarlo sin evaluar. Mantener evento de avance separado de autoridad. Ticks se mantienen como anotación. Próximo contraste útil: muestrear primero contactos de apoyos ya confirmados y luego medir la reacción, en lugar de condicionar el estudio a una secuencia que rara vez llega al retesteo.

**Reproducción:** `python -I -B -X utf8 CONTRASTAR_RETEST_APOYO_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS` desde el checkout de Eva, reutilizando `COMPARAR_TRES_APOYOS_ESCALERA_H4.py` y los recibos de desarrollo. Recibo `946a126854d0d62141fe99353ebd4cf73c09ce01c4d4ac28457bc10adc0ea77f`. 51 comprobaciones por prefijo en las secuencias con avance, simetría recíproca de candidatos/decisiones y siete controles sintéticos. Sin inferencia estadística, sin valores de velas publicados, sin motor, D1, H1, reservas, producción u órdenes.

### Primer contacto con un apoyo H4 ya acreditado

**Prerregistro desde `4593cbb`.** Tomar las asignaciones externas activas de C publicadas en MSG V2 durante 2025, verificar el pivote confirmado por su arista y congelar su identidad. La etiqueta del grafo delimita la muestra, no es verdad independiente. Cinco pares, contexto 2024, reservas cerradas. Una observación por primer contacto válido de cada identidad; no contar como independientes episodios próximos.

- Desde la asignación observar hasta 12 H4. Detener en discontinuidad o cuando la autoridad haya sido sustituida/suspendida/invalidada antes de evaluar el contacto. Exigir que tanto la asignación como el pivote sean conocidos estrictamente antes de abrir. Un contacto contemporáneo a esa disponibilidad es ambiguo: no desplazarlo a una vela posterior para inventar un primer contacto.
- Al tocar: distinguir toque exacto y cierre válido, mecha que atraviesa y vuelve a cerrar del lado válido, cierre que pierde el nivel, empate al cierre, y apertura más allá del nivel; no adjudicar orden intravela ni tratar saltos como quiebre continuo. Mantener los ticks como contexto, no filtro.
- Medir en las seis H4 posteriores al contacto qué extremo de la vela de contacto se cruza primero por cierre continuo: favorable a la dirección original o contrario. Es la misma regla para todas las clases y no usa el propio apoyo como desenlace, para evitar tautologías. Separar censura por hueco, final, y ausencia de cruce; conservar simetría. Verificar prefijos. No pasar a motor ni certificar por conteos de desarrollo.

#### Resultado: defender el nivel no confirmó continuación

Base `4593cbb`, prerregistro `53b7a3e`. De 136 asignaciones externas activas de C, 12 tuvieron un primer contacto elegible; 52 se truncaron por hueco, 27 se sustituyeron antes del contacto, 43 completaron el plazo sin tocar y dos quedaron al final de serie. No se interpretó censura como fallo.

| Primer contacto | Cruce favorable | Cruce contrario | Sin cruce en 6 H4 | Hueco |
| --- | ---: | ---: | ---: | ---: |
| Defensa con mecha | 1 | 2 | 3 | 2 |
| Defensa tras toque exacto | 0 | 1 | 0 | 0 |
| Pérdida al cierre | 1 | 1 | 0 | 1 |

De las nueve defensas, tres tuvieron primero un cierre que cruzó el extremo contrario de la vela de contacto; sólo una el favorable. No se deduce que la pérdida cause un giro: un caso de pérdida incluso cruzó primero en el sentido original. Las tres pérdidas observadas fueron de apoyos bajistas: el caso espejo comprueba la lógica, no la simetría empírica. Sin saltos ni empates entre los contactos elegibles, pero ambas categorías se probaron en sintético. Resultado descriptivo con muestra pequeña y censura alta; no es tasa operativa.

**Decisión:** registrar defensa y pérdida como hechos diferentes y no promover ninguno a confirmación direccional. Un cierre de defensa prueba que ese cierre respetó el nivel, no que la estructura siga avanzando. El siguiente contraste con poder para decidir tendría que ampliar contactos elegibles o cambiar la pregunta a una transición explícita; no alargar esta ventana sólo para obtener un mejor número.

**Reproducción:** `python -I -B -X utf8 CONTRASTAR_PRIMER_CONTACTO_APOYO_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`. Reutiliza la geometría de HSI y los cinco replays privados MSG V2 cotejados por huella; recibo `81984be2898b4dcae87026cc1bafea0772ad286c1e6725c03fc7a623685eb102`. 12 prefijos del contacto, 84 del seguimiento, cinco series espejo, siete controles sintéticos. Sin cambios al motor, producción, órdenes o reservas.

### Robustez del primer toque en A/B/C/D

**Prerregistro desde `bada8d9`.** Aplicar sin cambios la regla del primer contacto (12 H4) y su desenlace geométrico (6 H4) a A/B/C/D, en los mismos cinco pares de 2025. Duplicar el detector no duplica la evidencia: deduplicar por par, origen, lado, precio y corte de contacto. Mostrar también número de cortes únicos y, como contraste, episodios no detectados en C ni en una vela ya utilizada en C. Contabilizar censura y apoyo perdido, y desglosar por lado. Verificar paridad exacta de C con el recibo anterior, espejos y prefijos; no tomar una variante como verdad ni presentar esto como réplica independiente. Sin cambiar umbral, ventanas, motor o reservas.

#### Resultado: la ampliación no confirma un sesgo después del toque

Base `bada8d9`, prerregistro `326cde6`. A/B/C/D aportaron 27/27/12/13 contactos respectivamente: **79 registros, 41 contactos únicos en 40 cortes**. A y B coincidieron en este experimento. La identidad se deduplicó por par, origen, lado, precio y corte. En los contactos compartidos las variantes coincidieron en clase y desenlace; la diferencia está en qué apoyos llegan a seleccionar, no en lo que hizo la vela.

| Muestra y primer contacto | Favorable | Contrario | Sin cruce | Hueco |
| --- | ---: | ---: | ---: | ---: |
| Todos, 26 defensas | 9 | 10 | 3 | 4 |
| Todos, 15 pérdidas | 4 | 6 | 1 | 4 |
| Fuera de los cortes de C, 17 defensas | 8 | 7 | 0 | 2 |
| Fuera de los cortes de C, 11 pérdidas | 3 | 5 | 1 | 2 |

La muestra nueva deja defensas casi parejas: 8 a favor y 7 en contra. En toda la muestra, tras defensa alcista hubo 4 cruces favorables y 7 contrarios; tras defensa bajista, 5 favorables y 3 contrarios. Catorce de las quince pérdidas fueron de estructuras bajistas. No se promueve una regla a partir de una asimetría de muestra ni se cuentan las filas superpuestas como réplicas. C conserva su recibo exacto.

**Decisión:** persistir el evento de defensa o pérdida como observación de qué hizo el precio, nunca como sesgo por sí solo. Para romper este empate, la pregunta siguiente es si, después del contacto, aparece una secuencia causal que supere un nivel estructural preconocido sin perder el apoyo, no contar más copias del mismo toque.

**Reproducción:** en Eva, `python -I -B -X utf8 CONTRASTAR_ROBUSTEZ_CONTACTO_ABCD_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS`. Reutiliza `CONTRASTAR_PRIMER_CONTACTO_APOYO_H4.py` con selector de variante, sin reescribir el recibo anterior. Recibo `3770796acc14a6eb1dbcacb15d428f5f2c5b0479efa2b76f0009f8a95f3260b8`. 79 prefijos de contacto, 553 de desenlace, cinco pares espejo en cada variante y siete controles sintéticos repetidos. No se modificó motor, grafo, datos, D1, H1, reservas ni producción.

### Cadena causal H4: de la defensa a la siguiente ruptura

**Prerregistro desde `17d1c75`.** Conservar los 41 contactos deduplicados y sus 26 defensas. Congelar antes de cada vela de defensa, por variante, el último fractal confirmado del lado del avance (máximo para continuación alcista, mínimo para bajista), nacido después del origen del protector y situado más allá del cierre anterior. Debe estar estrictamente disponible antes de abrir. Nunca sustituirlo después de observar la ruptura; si varias variantes lo ven distinto, informar el desacuerdo. Resultado principal por contacto deduplicado, usando C si observó ese contacto y, si no, el orden A/B/D, fijado de antemano. Verificar además paridad del conjunto base.

1. Sobre las seis H4 ya fijadas después de la defensa, registrar la primera ruptura continua por cierre del objetivo congelado antes de perder el apoyo por cierre o salto. Separar censura, objetivo ausente o ya roto por cierre previo, objetivo cruzado durante la defensa, y sin cruce. Comparar orden con el desenlace antiguo del primer extremo de la vela de contacto. Ruptura coincidente o posterior no es aviso anticipado. Un cruce antes de desenlace contrario es un contraejemplo. No otorgar autoridad.
2. Si la señal no tiene cobertura suficiente, auditar sin relajar reglas qué faltaba: nivel entre apoyo y extremo, disponibilidad, distancia geométrica, pérdida o hueco. En los que sí señalan, comprobar durabilidad geométrica: desde el cierre que rompió el objetivo, durante seis H4, extensión por cierre más allá del extremo de esa vela frente a recobro del objetivo por cierre; informar censura y no extrapolar. Es otro desenlace, no prueba independiente.
3. Parar si tras estos contrastes no hay por lo menos cinco señales evaluables por sentido para distinguir hipótesis sin reajustar sobre el mismo desarrollo; si aparecen, comparar en una fase posterior contra controles compatibles en tiempo y distancia antes de hablar de utilidad general. No abrir nuevas particiones ni tocar el motor.

#### Cierre de la cadena: una sola ruptura adicional y no se sostuvo

Base `17d1c75`, prerregistro `c5d77ea`. Reproducción exacta de la cohorte A/B/C/D deduplicada. Se aplicaron el contraste geométrico y, a continuación, las auditorías de cobertura y durabilidad, sin cambiar la regla ni la ventana.

| Escalón | Resultado |
| --- | --- |
| 26 defensas | 18 con objetivo previo válido; siete objetivos ya consumidos; uno ausente. |
| 18 objetivos válidos | 17 fuera del extremo de la vela de defensa; uno dentro. Un contacto compartido mostró objetivos distintos entre variantes. |
| Antes de perder el apoyo, en seis H4 | Una ruptura bajista por cierre, en EUR/USD; siete pérdidas previas del apoyo, cinco huecos y cinco sin cruce. Ninguna ruptura alcista. |
| Evaluación anterior de la vela de defensa | El único caso estaba entre los que no cruzaron ningún extremo de la vela de defensa. Rompió un pivote distinto, no anticipó un desenlace favorable de aquella prueba. |
| Durabilidad desde esa única ruptura | Se volvió a cruzar por cierre el precio del objetivo en sentido contrario antes de extender más allá del extremo de la vela de ruptura. No se observó continuación sostenida según este contrato. |

**Decisión:** se cumple la condición de parada por falta de casos evaluables, con cero alcistas y sólo un bajista. No se zanja la autoridad ni se declara inútil la memoria: conservar qué nivel se perdió, cuál seguía intacto y qué se recobró; no usar la secuencia como confirmación ni adaptar el umbral para rescatar la muestra. El requisito para reanudar este contraste es ampliar, con datos de desarrollo autorizados y no empleados para diseñar la hipótesis, la cobertura de episodios en ambos sentidos. No considerar el simple cambio de detector una réplica independiente.

**Reproducción:** `python -I -B -X utf8 CONTRASTAR_CADENA_DEFENSA_H4.py RAIZ_REPLAYS DIRECTORIO_RESULTADOS` desde Eva. Reutiliza los selectores y la cinta A/B/C/D privados; sólo se publican agregados. SHA-256 del recibo `4c1e922e17dbbe5c620d9ce6085db229b958607249907ae673492ab0af66a0d2`. 26 sellos causales de objetivo, 126 prefijos de seguimiento, 26 espejos, nueve controles sintéticos y 290 regresiones protegidas; cero intentos de red o MT5 durante la regresión. Un control inicial confundía una mecha con una brecha de apertura; se ajustó sólo la vela sintética a un salto real. Sin cambios de motor, D1, H1, reservas ni producción.

### Réplica H4 en un par nuevo y volátil

**Prerregistro desde `618d20e`.** Estudio de un solo par no usado en los cinco replays. Universo de cribado fijado: GBPJPY, GBPAUD, GBPNZD, GBPCAD, GBPCHF, EURJPY, EURAUD, EURCAD, EURCHF, AUDJPY, NZDJPY y CHFJPY. Proveedor preferido ForexClub Demo del mismo terminal; no consultar cuenta real ni operar. Elegir por mediana de rango D1 relativo (máximo−mínimo dividido por apertura) de 2014 exclusivamente, mínimo 245 días válidos; empate por mediana de retorno absoluto cierre a cierre y código. No afirmar que sea el más volátil de todo el mercado: sólo de la lista, proveedor y periodo. Informar ausentes. Sólo el ganador pasa a H4.

Separar 2014 como contexto H4 y cuatro años consecutivos 2015–2018 como evaluación, eje del bróker, sin leer aperturas 2019 o posteriores. Verificar cobertura, huecos, huellas y disponibilidad causal. Congelar configuraciones A/B/C/D, el primer contacto (12 H4), su desenlace (6), deduplicación y la cadena de objetivos del experimento anterior; no recalibrar geometría por mayor amplitud. Desglosar por año y dirección, y no interpretar el ganador del cribado como representativo de todo Forex. Esta réplica histórica no abre validación ni reserva. Si no hay 2014 suficiente, registrar el bloqueo del proveedor sin escoger por desenlaces ni bajar silenciosamente el mínimo.

**Ruta operativa adicional, antes de ver desenlaces:** la consulta histórica al demo no devolvió un recibo dentro de la ventana observada. Si se completa la réplica con Dukascopy, toda la criba y todo el H4 usarán BID UTC de ese único proveedor, con dukascopy-node 1.52.0 sin recuperación WAF. Aplicar los mismos años y criterios; separar los recibos y no atribuir diferencias sólo al instrumento.

**Control de calidad de proveedor (antes de evaluar H4):** el CSV diario sin volumen devolvió 365 filas, incluidos 52 sábados planos en cada par pese a no pedir velas planas. La primera descarga de criba y su ganador provisional quedan descartados; no son resultado de evaluación. Repetir toda la criba D1 con el indicador de actividad del proveedor y admitir sólo velas con volumen positivo. Aplicar idéntica exclusión de velas sin datos en H4, sin interpolación ni imputación. La métrica, la lista y la separación de años no cambian.

#### Resultado: réplica de cuatro años en NZD/JPY

Base `618d20e`; prerregistro `19002cb`, proveedor alternativo `0536b44`, control de velas sin actividad `502ff6d`. La consulta de ForexClub quedó sin recibo y se detuvo sólo el proceso de lectura; el terminal quedó abierto. Criba íntegra con [Dukascopy](https://www.dukascopy.com/swiss/english/marketwatch/historical/), BID UTC, 313 barras D1 con actividad por cruce en 2014. Ganó **NZD/JPY, 0,697% de rango diario mediano**, seguido de GBP/NZD (0,692%) y AUD/JPY (0,684%). Es el primero de los 12 cruces en ese año y fuente, no de todo Forex. El rango preliminar que incluía sábados planos no se usó. Sólo NZD/JPY pasó a la réplica H4 definitiva.

2014 se usó de contexto; 2015–2018, cuatro años consecutivos de evaluación (6.439 velas con cierre disponible por año de apertura; 8.049 con contexto). No se abrió ninguna reserva. No hay huecos mayores de 96 horas; máximo entre aperturas de 72 horas. La prueba original, más estricta, sigue censurando los recorridos no continuos. Los cuatro años evaluados bajaron en el balance año a año (−12,25%, −1,33%, −1,50%, −8,01% de apertura a cierre), aunque 5/16 trimestres avanzaron. Es contexto retrospectivo descriptivo, no criterio de selección ni un balance artificial.

| Resultado | 2015 | 2016 | 2017 | 2018 | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Primeros contactos únicos | 9 | 6 | 15 | 6 | 36 |
| Defensas por mecha | 6 | 3 | 3 | 2 | 14 |
| Objetivo adicional preconocido y pendiente | 5 | 3 | 2 | 2 | 12 |
| Ruptura por cierre del objetivo sin perder el apoyo | 0 | 0 | 0 | 0 | **0** |

A/B/C/D aportaron 23/23/16/14 registros (76 en total): 36 contactos únicos en 33 cortes después de deduplicar. **Siete defensas alcistas y siete bajistas**; ninguna completó la cadena. De los 12 objetivos válidos, ocho perdieron el apoyo antes, tres no cruzaron en plazo y uno se censuró por hueco. 6/14 defensas cruzaron primero el extremo favorable de la vela de contacto, 7 el contrario y una no cruzó. En las 22 pérdidas al cierre, 16 rompieron después el extremo contrario, una rompió el favorable y cinco se censuraron. Ese último patrón describe continuación local tras pérdida en esta muestra, no significa giro externo ni se añade al motor.

**Conclusión:** la hipótesis de muestra estrecha merecía prueba y ahora hay evidencia de un par y proveedor nuevos. La secuencia sigue siendo rara y no se valida con cuatro años adicionales, incluso con balance exacto de direcciones en las defensas. No podemos separar por completo efectos de instrumento, proveedor y régimen. Se conserva la memoria de estructura y no se incorpora una regla direccional.

**Recibos y reproducción:** `ADQUIRIR_REPLICA_DUKASCOPY_H4.py RUTA_PRIVADA_DESCARGA` (con versión 1.52.0, volumen positivo, UTC y sin recuperación WAF); `REPRODUCIR_REPLICA_PAR_NUEVO_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS RUTA_PRIVADA_DESCARGA` usando rutas absolutas en Windows y Python `-I -B` desde Eva. Criba `001decec2f0e5fc473124820f415e77bd80f2b4a1240917bfa4fa0d0aabbb971`; datos H4 `74fa15104aec45bf2889ba2d1df3fb5969ffdfed134628914f1deac15e236532`; resultado `b57673a50d95a6be22fad40cbd2dea0858aede9969c2f899e94ee7688d523475`. 16 prefijos de geometría, 76 de contacto, 532 de desenlace, 14 de objetivos, 84 de seguimiento y espejo en las cuatro variantes. Pasaron **290 regresiones protegidas**. Se resolvieron una ruta relativa demasiado larga en Windows y una referencia al escritor de recibos, sin cambiar la evaluación. Sólo agregados en GitHub; motor, D1, H1, producción y reservas intactos.

### Anatomía del deterioro NZD/JPY H4

**Prerregistro desde `683c76a`.** Reconstruir exactamente los 36 contactos deduplicados: 22 pérdidas y 14 defensas de contraste, una sola fuente y sin usar otros años. Emplear la misma prioridad C/A/B/D y conservar ambas direcciones. No tomar el 16/17 como tasa de giro: se trata de cuál extremo de la vela de contacto se cruza primero. Reproducir ese desenlace en 6 H4. Auditar la pérdida inicial con el clasificador de cruce continuo, precio de apertura/cierre y disponibilidad de pivote antes de abrir.

Seguir el proceso en hasta 12 H4 desde el contacto, cortando en la primera discontinuidad. Congelar el pivote de protección perdido y el protector geométrico más cercano que quede por fuera, con origen más antiguo, confirmado antes de abrir e intacto hasta ese momento (si ninguno existe, no sustituir tras ver el futuro). Separar: avance que cruza el extremo de la vela de pérdida, cruce de esa segunda referencia, recobro por cierre del precio perdido y nueva autoridad externa opuesta en la variante elegida. Para distinguir nueva estructura de etiqueta del grafo, exigir además un protector opuesto nacido después de la pérdida, conocido antes de abrir la vela de asignación y no comprometido por apertura/cierre. Un recobro de precio no reactiva una identidad. Anotar los cortes tras huecos y el desacuerdo entre variantes cuando exista; no filtrar por resultado. Comparar el avance contrario de las defensas en las mismas seis velas y mantenerlas como control descriptivo. Verificar prefijos y espejo sin abrir reservas, sin reglas nuevas en el motor.

#### Resultado: deterioro no equivale a giro externo

Base `683c76a`, prerregistro `0cb266a`. Se reconstruyeron los 36 contactos de la réplica (22 pérdidas y 14 defensas) sin cambiar su selección. **22/22** pérdidas fueron cruces continuos por cierre, no saltos en la apertura.

| Evidencia observada desde la pérdida | Casos |
| --- | ---: |
| Cruce local en contra dentro de seis H4 | 16/22 (un cruce a favor y cinco censurados) |
| Pérdida del siguiente pivote antiguo conocido | 15/22: seis en el mismo cierre inicial, nueve después, sin solapamiento |
| Regreso por cierre al lado anterior del nivel perdido | 8/22, desde la primera hasta la cuarta vela |
| Nueva autoridad externa opuesta en el grafo, con pivote nuevo disponible antes de abrir | **1/22**, en la sexta vela |
| Sin nueva autoridad observada dentro del horizonte | 21/22; no equivale a descartar una transición futura |

Las filas comparten casos. Los 16 cruces locales aparecieron entre una y cinco velas; 14 en las tres primeras. Tres de esos 16 no cruzaron el nivel antiguo ni adquirieron autoridad opuesta. Los 14 controles con defensa tuvieron 7 cruces en contra, 6 a favor y uno sin cruce dentro de seis H4: el movimiento contrario tampoco es exclusivo de la pérdida. Son comparaciones descriptivas y no independientes. Dentro de 12 H4, 15 seguimientos quedaron cortados al llegar a una vela que, por el convenio de disponibilidad al siguiente open, se asociaba a una separación de 48 horas. No se cuentan como rechazos ni se reinicia el estado. Un contacto compartido discrepó en la elección del segundo pivote.

**Ejemplo de la diferencia.** Partiendo de una protección bajista perdida, en la vela +1 se recobró el precio de esa protección, en +2 se cruzó el extremo y la segunda referencia, y en +5 volvió a recobrarse el precio. Sólo en +6 quedó acreditada en el grafo una asignación alcista con un protector distinto, nacido tras la pérdida y conocido antes de abrir. Es una observación única, no certificación de giro ni duración. No hubo asignación opuesta comparable en las 14 pérdidas de un apoyo alcista.

**Decisión:** una pérdida por cierre abre deterioro; cruzar otra referencia describe profundidad, no dirección nueva; el recobro no da autoridad al nivel antiguo. Registrar y exigir separadamente la evidencia de autoridad nueva. No promover regla. Próximo contraste, si se amplía la evidencia: comparar esta genealogía con controles que recuperan precio sin obtener protector externo y exigir ejemplos del lado espejo en historia de desarrollo nueva.

**Reproducción:** `python -I -B -X utf8 AUDITAR_DETERIORO_REPLICA_NZDJPY_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS RUTA_PRIVADA_DESCARGA` con rutas absolutas en Eva, reutilizando el replay congelado y el CSV privado ya cotejado por huella. Recibo `319a03ed486e999a08d4d0ff2469e33ede6035679ad97b334e078a5c9c602ab3`; 22 prefijos del segundo nivel, 286 de seguimiento, 22 espejos y cuatro controles sintéticos. No se publicaron precios, datos privados ni cambios al motor; reservas intactas.

### Genealogía de la asignación opuesta NZD/JPY sin etiquetas

**Prerregistro desde `9c9519e`.** Caso proponente H4+6 y los siete contactos con recobro de precio sin nueva autoridad dentro del horizonte anterior. Comparar todos a +6, distinguir censura antes de la vela y conservar recobros y cortes simples. El recibo anterior delimita la muestra; sus veredictos no entran al cálculo independiente. No solicitar revisión externa ni repetir filtros ya descartados.

- Conservar una copia de trazabilidad semántica privada; para el contraste proyectar sólo velas, fractales confirmados con lado/origen/disponibilidad, y aristas geométricas inicio/fin de pierna que ya existían. Quitar nodos/etiquetas de autoridad, BOS/CHoCH, función externa, protección asignada y dependencias que pasan por ellos. Trazar por separado las aristas de la asignación original, sin pasarlas al evaluador.
- Al iniciar congelar la envolvente geométrica de las 30 H4 anteriores a la pérdida, como referencia externa ortogonal al clasificador, no como definición universal de autoridad. Separar recobro, cruce por cierre del extremo de la vela de pérdida con pivote contrario nuevo e intacto, y ruptura de la frontera previa independiente. Para acreditar el testigo externo completo en un cierre, exigir frontera rota en ese cierre y pierna preconocida que conecte el nuevo protector con un pivote de esa frontera exacta; ambas confirmaciones y la pierna estrictamente antes de abrir. Si la frontera no se rompe, la pérdida sólo aporta lectura local bajo esta prueba; no afirmar que toda definición alternativa queda refutada.
- Verificar controles de etiqueta alterada, prefijos, espejo y sentido inverso. Conservar los 22 diagnósticos previos y negativos. Si el caso no se distingue por evidencia externa, dejar transición o indeterminado. Publicar resultados agregados en el plan existente, identidades/precios exactos y evidencia visual sólo privados. Sin motor, GitLab, reservas, D1/H1, producción ni órdenes.

#### Dictamen: el cruce existe, el alcance externo no queda acreditado

Base `9c9519e`, protocolo `d7a6635`. Se congeló el corte +6 para un candidato y siete controles de recobro. Dos controles quedaron censurados antes del corte. Ninguno de los cinco restantes produjo el cruce local, la ruptura de la envolvente exterior ni un nuevo pivote elegible en el corte comparable. No se convierten los controles censurados en negativos.

El caso sí cruzó por cierre tanto una referencia local como la frontera geométrica independiente de 30 H4. También tenía un protector nuevo confirmado **ocho horas antes** de la apertura de la vela +6. Los dos hechos sobreviven al retirar la semántica del motor. No apareció una pierna preconocida que conectara ese protector con un pivote exacto de la frontera. El objetivo que empleó el motor era **distinto** de la frontera y también se cruzó por cierre; su confirmación y la disponibilidad de la pierna coinciden con la **apertura** de +6, mientras que la causa BOS y la asignación aparecen al cierre de esa vela. Coincidencia de timestamps no demuestra que objetivo y pierna fueran conocidos estrictamente antes de abrir. No se oculta que el cierre sí rompió la frontera geométrica; lo no acreditado es la procedencia externa de la nueva autoridad.

**Decisión:** se rechaza la suficiencia del testigo con el criterio temporal estricto. Se conserva la asignación original como evento del motor y la lectura independiente sigue en **transición / autoridad no acreditada**. Una observación no valida el método, ni el rechazo de esta justificación prueba que no hubiera giro de mercado. No cambiar el reloj para salvar el caso ni volver a seleccionar filtros de CUSUM, ticks, distancia o retesteo. CUSUM quedó como antecedente no promovido: redujo falsos avisos, pero perdió los tres aciertos del contraste base.

**Reproducción y controles:** en Eva, `python -I -B -X utf8 AUDITAR_GENEALOGIA_NZDJPY_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS RUTA_PRIVADA_DESCARGA` con los directorios absolutos autorizados. SHA-256 del recibo: `33fb8fa4d8eb3428cd32e29aa049fc720f4997f9f7fc58867f76cd2111a3c1e0`. Ocho reconstrucciones por prefijo, ocho espejos y ocho alteraciones de semántica que no cambian la proyección geométrica; cuatro controles sintéticos, 39 cortes reconstruidos en SQLite, cinco pasos en el visor incluido el retroceso y 290 regresiones protegidas. Se corrigió el orden de las anotaciones por disponibilidad en el visor privado, sin tocar el proyector. Las identidades, precios y horas exactas quedan en el paquete privado, no en GitHub. Graphify del código no requiere cambio de arquitectura. Motor, D1, H1, reservas y producción intactos.

### Inventario de disponibilidad al abrir H4

**Prerregistro desde `9e4607f`.** Reutilizar A/B/C/D de los cinco pares ForexClub (desarrollo 2025) y NZD/JPY Dukascopy (2015–18), cada uno con contexto original y sin cruzar reservas. Inventariar ocurrencias por variante, feed, alcance, tipo y sentido; no son observaciones independientes.

Separar BOS/CHoCH y nuevas asignaciones activas externas/internas. Para cada evento enlazar la vela evaluada, fractal objetivo, pierna y protector exactos. En rupturas preferir protector de referencia previo; en asignaciones tomar el nuevo. Registrar ausencia explícita, no resuelto/no tipado y `at < apertura`, `at = apertura`, `at > apertura`. No exigir que el BOS causal de una asignación esté antes de la apertura: se conoce al cierre. Comparar las tres referencias completas bajo la lectura lógica inclusiva del grafo y bajo la prueba estricta de disponibilidad. No reeditar ni reclasificar históricos.

Diagnóstico de los empates: cotejar si la marca coincide con el cierre observado de la vela previa, si esa vela fue continua y si existe una hora independiente de recepción o un ordinal lógico probado. Un ordinal del replay no equivale a llegada previa en producción. Verificar IDs, ausencia de futuro en prefijos y controles T−1/T/T+1. Los hallazgos no se convierten en regla del motor.

**Siguiente contraste, sin cambiar la definición del inventario.** Sobre las asignaciones externas completas que sólo pasan por empate, congelar la identidad/precio exactos del objetivo y protector originales. Registrar si dentro de seis H4 posteriores aparece un **nuevo** cruce continuo por cierre de ese objetivo, ya estrictamente conocido, con el protector intacto. La permanencia al otro lado, los saltos y las mechas no cuentan. Cortar por hueco o pérdida del protector. Distinguir ocurrencias por variante de firmas deduplicadas por par/corte/origen de objetivo/origen de protector. No atribuir un cruce posterior a la vela original ni transferir autoridad.

#### Resultado: el empate de apertura es recurrente

Base `9e4607f`, protocolos `fdb7747` y `030ddb8`. Inventario de **3.409 registros por variante** de BOS, CHoCH y activaciones (no son casos independientes). Los 450 empates del objetivo coincidieron uno a uno con los de su pierna; todos coincidieron con el cierre registrado de la vela anterior, con intervalo de cuatro horas. No hubo valores de referencia posteriores a apertura entre los enlaces inventariados. En 732 registros no había protector enlazado para este contrato; no se contaron como empate ni se rellenaron.

| Registros completos de activación externa | Total | Tres referencias estrictamente previas | Empate de objetivo y pierna en apertura |
| --- | ---: | ---: | ---: |
| ForexClub 2025, 5 pares | 604 | 519 | 85 |
| Dukascopy NZD/JPY 2015–18 | 480 | 422 | 58 |
| Total | 1.084 | 941 | **143 (13,2%)** |

El protector nuevo estaba estrictamente disponible en las 1.084 asignaciones. Hay empates en ambos sentidos y en los dos feeds; los 442 CHoCH externos observados, en cambio, tenían las tres referencias estrictamente antes. La puerta lógica de MSG V2 rechaza `available_at > apertura` para las referencias de `H4_AT_OPEN`, y por eso un recibo técnico puede aceptar una igualdad. Que el cierre de una vela y la apertura de la otra compartan valor no documenta una recepción previa en vivo. No se encontró evidencia independiente de llegada en estos archivos OHLC. El empate no es, por sí solo, un defecto ni una prueba de conocimiento previo.

**Segundo contraste: esperar no reemplaza el evento original.** Las 143 ocurrencias se reducen a **79 firmas** por par, corte y orígenes de objetivo/protector. En las seis H4 siguientes, 22 firmas tuvieron un nuevo cruce verificable con el mismo protector intacto (9 al alza, 13 a la baja), 19 quedaron al otro lado sin nuevo cruce, 17 regresaron pero no recruzaron, cinco comprometieron el apoyo y 16 quedaron censuradas por hueco o final. Por ocurrencia de variante fueron 40/143, no 40 casos independientes. El nuevo cruce sólo sirve como evidencia posterior, con su identidad y fecha; no rescata la asignación anterior.

**Decisión:** conservar el reloj lógico del replay y distinguir tres estados en la validación: **previo acreditado**, **empate sin orden físico demostrado** y **posterior/no elegible** (una referencia ausente queda incompleta, no posterior). El caso NZD/JPY +6 sigue en transición en la rama independiente. Si uno de los empates necesita acreditarse, hace falta una fuente de tiempo independiente que pruebe la llegada antes de abrir o una nueva evidencia en otro corte. El siguiente avance de implementación sería exponer esta diferencia de forma de sólo lectura en MSG V2, sin alterar decisiones históricas.

**Reproducción:** `INVENTARIAR_RELOJ_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY` y `CONTRASTAR_RECRUCE_TRAS_EMPATE_H4.py` con los mismos argumentos absolutos desde el checkout Eva, Python `-I -B`. Recibos `031009401ea15d296b220d381b9280423b6f12cb827f4b1a9d7fee5884065a49` y `a5bd05e7f4ace4e262fda3b39c1e4f17ca0fdfce6671a7fe1a8d8aaf2a90d8d7`. 9.495 referencias localizadas en el prefijo disponible, 995 prefijos de seguimiento y 143 espejos; 290 regresiones protegidas sin red/MT5. Sin publicación de datos, cambio al motor, producción, órdenes ni reservas.

### Auditoría de disponibilidad en el inspector MSG V2

Desde `f8b6fc1`, el inspector H4 muestra por separado cuándo se conocieron **objetivo, tramo y protector** respecto a la apertura de la vela que el evento enlaza. Los estados son previo, empate sin orden demostrado, posterior, ausente y no resuelto. La ausencia y la referencia no resuelta no se confunden, y ninguna referencia futura respecto al evento se expone. El inspector dice explícitamente que aprobar el tiempo no acredita autoridad y que el cruce posterior cuenta sólo en su corte. El indicador de marco del visor distingue H4 de D1 al cargar el paquete.

Sólo presentación: no se modificaron motor, SQLite, proyección de eventos, esquema, dashboard ni datos del replay. No se incluyó una segunda máquina de estados. Variantes A/B/C/D conservan sus hechos originales; NZD/JPY +6 sigue sin acreditación independiente. Las pruebas usan casos sintéticos además de proyectar en navegador las marcas de las 1.084 activaciones históricas normalizadas, sin cargar velas privadas; coinciden 143 empates de variante y 79 firmas deduplicadas.

**Pruebas:** `autoprueba_tiempo_h4.py DIRECTORIO_SALIDA --inventory INVENTARIO_RELOJ_H4_PRIVADO.json` reconstituye 16 prefijos SQLite y comprueba por navegador prioridad/empate/posterior/ausente/no resuelto, espejo, retroceso, inmutabilidad del paquete y aparición causal del recruce. El inventario es opcional para ejecutar la demostración sintética pública. La paridad H4 completa pasó 88 pasos de navegador en ambos sentidos, 44 prefijos SQLite, 352 cambios de variante y conserva los mismos estados, segmentos y zonas. SHA-256 del visor compilado: `f5d42ce2ca87cd841c4dd0cc85bde6c6a4d74892c6ae575876055c6b96254d78`; fixture: `a3e6e8f157e650fc0d12fd05befda6e8362740dcd9a39cd216025783e6731efc`. 290 regresiones sin red ni MT5. [Cuatro capturas sintéticas](Evidencias/H4_AUTORIDAD_VISUAL/README.md#auditor%C3%ADa-de-disponibilidad-al-abrir). No se publicaron precios privados; reservas cerradas.

### Contraste acumulativo de CUSUM con reloj y deterioro H4

**Prerregistro desde `bad3c62`.** Reutilizar la alarma bilateral del lote ya archivado sin reajuste: K=0,5, H=5, media y desviación muestral de los rendimientos H4 continuos de contexto 2024 por par/proveedor; reinicio al disparar o al cortar continuidad. En NZD/JPY aplicar la misma calibración sólo sobre su contexto 2024 sellado. No convertir las alertas en autoridad ni cambiar decisiones/ventanas.

1. En las **79 firmas** del empate externo, reproducir la clasificación causal del nuevo cruce del mismo objetivo antes de perder el protector. Puntuar por separado alerta en la dirección del cruce en la vela original o durante las seis H4, estrictamente antes de un nuevo cruce (alerta adelantada), coincidente, tardía o ausente. Comparar con casos resueltos sin recruce y censurar huecos/fin; no usar el desenlace para generar alertas.
2. En las **22 pérdidas** de NZD/JPY, medir CUSUM en sentido opuesto al movimiento original frente al primer cruce del extremo en seis H4. Conservar los huecos y comparar con el único candidato +6 y los siete controles de recobro de la ablación. No equiparar una alerta, coincidencia o extensión local con testigo externo.
3. Aplicar por separado la envolvente de 30 velas conocida antes de la asignación inicial como contraste geométrico de los **22 recruces**; decir si CUSUM adelanta alguno que la cruce por cierre, sin atribuirle nivel de autoridad ni cambiar el marcador de empate. Un cruce posterior no valida el anterior.
4. Reunir la evidencia y decisiones previas sobre CUSUM, cambio direccional, jerarquía multiescala, memoria de niveles y estados, eventos simultáneos, retesteo, distancia, continuidad y ticks. Conservar teoremas/hipótesis, lo verificado y las preguntas abiertas en el mismo plan. Verificar prefijos y espejo, censura y resultados negativos. Sin reajustar parámetros, abrir reservas, tocar motor o añadir infraestructura.

#### Resultado acumulativo: CUSUM avisa en algunos deterioros, no anticipa el recruce

Base `bad3c62`, protocolo `c92a2f4`. Se conservaron los mismos episodios, ventanas, guardas, marcadores del reloj y fórmula original. Los umbrales no se eligieron mirando los resultados.

| Experimento ya hecho | Qué añadió CUSUM al conservarlo al lado de la evidencia |
| --- | --- |
| 22 recruces nuevos de 79 casos de empate | **0 antes**, 1 en el mismo cierre y 21 sin alerta hasta el tramo evaluable. En otros 41 casos observables sin recruce hubo 3 alertas; 16 censurados se reportaron aparte (2 con alerta). |
| Frontera de 30 H4 congelada antes del cruce original | 12 de 22 recruces cruzaron esa frontera al cierre, 10 no. CUSUM no anticipó ninguno de los 12: coincidió con uno y no se observó en 11. Cruzar esa referencia de precio no demuestra un nuevo vínculo externo. |
| 22 pérdidas de NZD/JPY, primer extremo en 6 H4 | Avisó antes de **3 de 16** avances en contra (2 avisos bajistas y 1 alcista), sin aviso previo en 13. El único desenlace a favor no tuvo aviso contrario. De cinco censurados, dos tuvieron aviso y tres no. |
| Genealogía del caso +6 contra los siete recobros | Sin alerta coincidente o anterior a +6 en el candidato ni en cinco controles evaluables; dos controles censurados. No cambia la lectura en transición. |

**Decisión:** mantener CUSUM a la vista como alarma experimental en el seguimiento de deterioro, no como requisito ni como prueba de giro o autoridad externa. No usar el silencio para descartar un evento: a esas escalas se perdieron cruces claros. No retocar el umbral para rescatar esta cohorte. El dato positivo es acotado: tres avisos tempranos en deterioros observados, no tres giros acertados.

**Trazabilidad de hipótesis que pasan al siguiente contraste.** Cada nuevo estudio debe indicar qué reutiliza, qué compara con/sin, qué evidencia negativa conserva y qué pregunta no puede contestar; no debe disparar una repetición automática ni mezclar todas las variables.

| Línea | Estado que se mantiene |
| --- | --- |
| Memoria de niveles y dependencias, pérdida por escalones | Base demostrada de trazabilidad: qué nivel cayó y qué seguía activo. No pronóstico de giro. |
| Cambio direccional, geometría de varias escalas y distinción tramo interno/externo | Candidatas para construir un testigo externo. El tamaño, dos cruces o un extremo intacto no conceden autoridad por sí solos. No seleccionar A/B/C/D por cobertura. |
| Estados de deterioro, transición, recobro y nueva autoridad | Separarlos explícitamente. Hora igual sin orden probado, eventos simultáneos y secuencia intravela desconocida van anotados, nunca se completan con inferencia. |
| CUSUM / cambio secuencial | Mantener como alarma experimental. BOCPD es alternativa teórica, no verificada en este lote. |
| Distancia, permanencia, vela anterior, retesteo y ticks | Conservar resultados negativos y efectos parciales como contexto. No hacerlos necesarios, ni darles autoridad. |
| Segmentación jerárquica, Dow y persistencia topológica | Referencias conceptuales para generar hipótesis; no han otorgado una regla acreditada. |
| Continuidad conservadora y tolerancia de 96 h | Mantener separados. Los huecos censuran los contrastes definidos para continuidad estricta; no se imputan velas ni se convierten en fallos. |

**Reproducción:** `python -I -B -X utf8 CONTRASTAR_CUSUM_ACUMULATIVO_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY` desde Eva con los recibos sellados. SHA-256 `211c1234095009310d66b53ac612e782711b1ab139e7378bbffe37c0d49dbb75`. 109 prefijos y espejo de 23.609 velas con contexto; tres controles de orden de aviso. Se reutilizaron función y continuidad originales (incluido el primer retorno sin vela anterior); se corrigieron sólo el enlace en el adaptador y el escritor de recibo, sin alterar método. Ningún cambio de motor, visor, reservas ni producción.

### Seis pruebas acumulativas sobre teorías H4

**Prerregistro desde `45af3d8`.** Una cinta autorizada por fuente: cinco pares ForexClub con 2024 de contexto y 2025 de desarrollo; NZD/JPY Dukascopy con contexto 2014 y desarrollo 2015–2018. Reutilizar 79 firmas, incluidas 22 con recruce; no tocar producción, motor ni reservas. Los seis bloques miden cosas distintas y no votan autoridad. Contrastar sin recalibrar en desarrollo.

1. **CUSUM:** misma K=0,5/H=5. Comparar aviso previo acumulativo contra un solo cierre extremo estandarizado, fijando por par el umbral de la alternativa para igualar la tasa de alarmas en contexto (orden estadístico y regla inclusiva, registrar empates). En el reloj ya congelado comparar anticipación, coincidencia, controles sin recruce y censuras. No usar alarma como puerta.
2. **Directional Change / Intrinsic Time:** detector separado por cierres y log-precio, con cambios desde el extremo móvil, margen de 1× la mediana log(alto/bajo) del contexto por par, y reinicio en interrupción estricta igual a la prueba previa. Emitir evento sólo al cierre de confirmación, conservar origen previo, comparar conteo de acontecimientos con el reloj de seis velas y comprobar prefijos/espejo. C/D no son este detector.
3. **Multiescala:** correr exactamente el mismo cambio direccional a 1×, 2× y 4×, sin elegir la escala por cobertura. Contar estados coexistentes y observar si los recruces conllevan un evento menor, mayor o ninguno. Un cambio de escala no acredita mando.
4. **Statecharts (Harel):** combinar en lectura sombra regiones independientes de disponibilidad del vínculo original, estado del protector y actividad posterior. Alimentar con las 79 firmas; el cambio de una región no debe borrar otra ni convertir el pasado en válido. Contrastar con el atajo «recruce implica actualizar el empate original».
5. **Atomicidad (SCXML/Sismic, sólo principios):** para casos de ambos extremos alrededor de los límites conocidos de 30 H4, probar órdenes UP→DOWN y DOWN→UP, contra instantánea previa común. El lote conserva ambos cruces y no transfiere autoridad. Comparar con el control secuencial de último evento que gana; no afirmar que reproduce un defecto nuevo del motor.
6. **Ambigüedad OHLC:** sobre aperturas dentro de los límites y máximos/mínimos que cruzan ambos, reconstruir los dos órdenes compatibles O→H→L→C y O→L→H→C sin preferir uno. Contar cuántos casos cambian el primer contacto y cuántos conservan un cierre direccional inequívoco. Mantener ambigüedad de recorrido aunque el cierre sea claro.

Congelar preguntas y umbrales antes de mirar resultados. Mantener las pruebas y el registro acumulativo, sin promover filtros ni certificar H4.

**Sensibilidad fijada después del primer lote, antes de mirar el resultado:** repetir sólo el conteo OHLC y las dos permutaciones con la referencia de 10 H4 ya usada por el laboratorio. Informar 10 y 30 en paralelo; no cambiar el estudio principal ni escoger la ventana por producir más casos. Se conserva apertura dentro, cierre continuo previo y cruces estrictos de ambos límites.

#### Resultados de los seis contrastes

Base `45af3d8`, protocolo `764c85b`, sensibilidad `0187007`. Misma cohorte sellada de 79 firmas, 22 con recruce; no se reajustaron umbrales con los desenlaces. Las referencias metodológicas aportan controles de diseño, no autoridad ICT: [Directional Change y multiescala](https://arxiv.org/abs/1402.2198), [Harel](https://doi.org/10.1016/0167-6423(87)90035-9), [SCXML](https://www.w3.org/TR/scxml/), [Sismic](https://sismic.readthedocs.io/en/1.2.2/execution.html) y [OHLC intravela](https://www.tradingview.com/pine-script-docs/concepts/strategies/).

| Línea | Resultado nuevo | Qué conservar |
| --- | --- | --- |
| CUSUM frente a movimiento de un solo cierre | Igual número de alertas en contexto por par. Ninguno anticipó un recruce; CUSUM coincidió con 1/22 y el cierre extremo con 2/22. En 41 casos resueltos sin recruce alertaron 3 y 7 respectivamente; 16 censurados aparte. | CUSUM fue menos ruidoso en esta comparación, pero no gana una puerta de autoridad ni anticipación. |
| Directional Change / Intrinsic Time, sólo cierres | 2.434, 1.249 y 530 cambios a 1×, 2× y 4× en desarrollo. Entre el evento original y los 22 recruces transcurrieron 2–6 velas H4; en 13/22 no hubo ningún nuevo cambio direccional a 1× en ese intervalo. | Los ojos del calendario y del cambio direccional no miden lo mismo. Conservar origen/confirmación distintos y no leer cierres como extremos intravela. |
| Representación multiescala | En **1.971 de 5.823** cortes que tenían estado definido a 1× y 4×, los sentidos eran opuestos. En la ventana hasta el recruce, sólo seis de 22 tuvieron cambio 4× en su propio sentido; tres no tuvieron cambio en ese sentido en ninguna escala. | Mostrar escalas coexistentes; un evento grande no certifica por sí mismo autoridad. |
| Statecharts de Harel | Tres regiones sombra conservaron los 79 empates originales. En los 22 recruces quedó simultáneamente «empate original» + «protector intacto» + «recruce posterior». 346 pasos verificados al permutar los cambios de región. | Evitar que una observación nueva borre lo que no se sabía antes. Prototipo conceptual de regiones, no integración de Harel ni alteración del grafo. |
| Procesamiento atómico (principios SCXML/Sismic) | El rango de 30 velas dio dos casos de doble cruce intravela; el de 10 dio 32. Evaluar ambos extremos contra el mismo estado produjo el mismo resultado en los dos órdenes en todos; el control artificial «manda el último» dio resultados distintos. | Conservar ambos hechos y su conflicto; es una prueba del diseño, no un nuevo defecto histórico del motor ni uso de la biblioteca Sismic. |
| Ambigüedad OHLC | Las dos trayectorias compatibles invierten el primer toque en los 32 casos del rango de 10. Aun así, **18** cerraron fuera de un lado inequívoco (11 abajo, 7 arriba) y 14 cerraron dentro o iguales al borde. En el rango de 30 fueron 1 y 1. | Se puede saber de qué lado cerró sin afirmar qué extremo tocó primero. |

**Decisión acumulativa:** conservar las seis líneas con esta evidencia. Cambio direccional es una medida por escala, no sustituto del reloj causal; Harel y el procesamiento atómico ayudan a representar los hechos sin fabricar precedencia. No promover un detector ni una regla de autoridad. Si se sigue hacia una regla estructural, contrastar el **vínculo preconocido entre escalas** con una referencia geométrica externa independiente y controles, no sumar alertas.

**Reproducción:** `EJECUTAR_SEIS_CONTRASTES_H4.py RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY` y `SENSIBILIDAD_DOBLE_TOQUE_H4.py` con los mismos argumentos y rutas absolutas en Eva (Python `-I -B`). Recibo lote `c74b0ecb9fa8af6c111393109211b2346dbf6d11baee1e0a667f90a3d980766d`; sensibilidad `1b7b8ce18cfda68eeca65d0583e8d06a671ac385604186ffa2c5a1479a9dd107`. Espejos de detector y alarmas por par, 183 prefijos del cambio direccional, cuatro controles sintéticos y 290 regresiones protegidas. Se verificó la inicialización antes de la primera vela y se corrigió la comparación del espejo que confundía «alto primero» con el recorrido original en sentido opuesto; no se cambió el umbral ni los desenlaces. Sin datos privados publicados, motor, producción, H1/D1 o reservas.
## Auditoría de genealogía causal entre escalas H4

### Protocolo fijado antes del recuento

Se conserva el resultado de los seis contrastes y la base 4f5ba9fa. Se reutilizan
los mismos replays y ventanas autorizadas: contexto 2024 y desarrollo 2025 de los
cinco pares ForexClub; contexto 2014 y desarrollo 2015–2018 NZDJPY. No se abren
reservas. OBSERVE_ONLY_NO_ORDER; entry_authorized=false.

Para cada uno de los 79 episodios únicos del inventario, tomar el corte final
de la ventana de seis velas, el recruce fresco o la pérdida de apoyo, lo que
ocurra primero. Excluir huecos y fin sin seguimiento del comparativo resuelto.
Usar Directional Change (DC) 1× y 4× ya congelados; un extremo de cierre es
observable en su vela de origen, pero sólo se identifica como ancla del tramo
al cierre confirmatorio. Exigir confirmaciones estrictamente anteriores a la
apertura evaluada, sin cruzar huecos. Marcar el empate por separado.

* **Geometría:** existe tramo fino activo con origen dentro de la ventana
  temporal del tramo grueso (desde su origen hasta su confirmación) y extremo
  dentro del intervalo de precios grueso entre origen y confirmación.
* **Dirección:** signos activos coincidentes, independientemente de geometría.
* **Genealogía de ancla común:** además de geometría y dirección, identidad
  exacta de vela/ancla y confirmación fina estrictamente anterior a la gruesa.
  No escoger un hijo alternativo después de conocer el resultado. Comparar
  controles de ancla diferente con geometría y dirección coincidentes en la
  misma pareja, lado y condición de cruce; si no hay pares el contraste queda
  insuficiente. No confundir que el control rechace un enlace falso con una
  validación externa del alcance.
* **Testigo de escala gruesa:** el último evento DC 4× opuesto del segmento
  anterior proporciona un objetivo independiente; el nivel debe ser conocido
  antes de la apertura. Exigir primer cruce de cuerpo por cierre (no salto ni
  mecha), apoyo de ancla gruesa opuesta no perdido desde su confirmación y
  coherencia con la dirección del episodio. Informar el testigo separado de
  la genealogía y contrastar la coincidencia con fractales confirmados del
  grafo congelado por identidad de vela y lado, sin reutilizar sus etiquetas.
  Un testigo geométrico independiente no acredita por sí solo autoridad.
* Comparar con las asignaciones externas congeladas del MSG V2 sólo después
  del cálculo. Usar acuerdos, desacuerdos, casos no resueltos y controles de
  padre falso, empate, doble toque sin orden y apoyo invalidado. Reproducir
  prefijos y reciprocales, y registrar los cortes en el visor/SQLite.

No se declara valor causal incremental si la única diferencia es una
coincidencia por construcción o no hay controles comparables. No se declara
autoridad externa por coincidencia direccional, contención, BOS o CUSUM.

### Resultado de la auditoría causal entre escalas

**Dictamen: evidencia insuficiente de valor estructural incremental; el
parentesco geométrico no acredita autoridad externa.** El protocolo quedó
fijado en `33b5c4c`. Se evaluaron las 79 firmas únicas previamente inventariadas;
16 quedaron censuradas por hueco o fin de serie, no cuentan como negativos.

| Señal disponible antes de abrir | Recruce (22) | Sin recruce (41) |
|---|---:|---:|
| Ambas escalas disponibles | 15 | 30 |
| Contención geométrica | 11 | 14 |
| Misma dirección | 13 | 16 |
| Direcciones opuestas | 2 | 14 |
| Contención y dirección | 9 | 10 |
| Ancla común exacta con precedencia fina | 4 | 7 |
| Ancla común coincide con fractal dinámico conocido, por vela y lado | 1 | 4 |
| Empate de confirmación con apertura, alguna escala | 8 | 6 |
| Asignación externa congelada, mismo corte y dirección | 3 | 2 |
| Primer cruce del objetivo grueso con apoyo intacto | 0 | 0 |

El mismo extremo, confirmado primero a escala fina y luego gruesa, aporta
trazabilidad que no da la simple contención. No demuestra quién gobierna H4.
Entre 19 casos con geometría y dirección sólo se pudieron emparejar dos
controles distintos con ancla no compartida, dentro de estratos por par,
dirección y tipo de corte; no se estima una ventaja predictiva con esos
estratos. Ninguno de los cinco cortes con asignación externa congelada
presentó el testigo grueso requerido por el protocolo. Eso no refuta por sí
solo al clasificador: éste utiliza una definición distinta de nivel. El
testigo propuesto tiene control sintético positivo, pero cero históricos en
esta ventana. No generalizar a otros umbrales, feeds, horas ni cohortes.

Se verificaron 79 prefijos recalculados, 79 inversiones recíprocas y seis
controles: vínculo verdadero, falso por ancla distinta, confirmación conjunta,
empate con apertura, apoyo perdido y reflejo. En el doble toque de control
sólo se califica el cierre, sin inferir orden intravela. La asociación con
fractales usa coincidencia de vela y lado antes de abrir, no coincidencia de
precio ni nomenclatura de autoridad. El comparador no emplea CUSUM como veto
ni reabre ninguna de las seis conclusiones anteriores.

El visor MSG V2 privado conserva las dos confirmaciones, el extremo compartido
y la relación tipada de movimiento; el recruce se muestra en su propio corte.
Se reconstruyeron 16 cortes en SQLite, 3 prefijos exactos y 4 pasos en
Chromium (antes, evento, después y regreso). Las 290 regresiones pasaron
sin conexión a MT5 ni órdenes; la primera ejecución del arnés usó un stub
sin constantes de MetaTrader y se corrigió sustituyendo sólo las llamadas
operativas, sin cambios de código del motor.

Reproducción en Eva, desde el checkout y utilizando el directorio existente
de recibos privados: ejecutar `AUDITAR_GENEALOGIA_ENTRE_ESCALAS_H4.py` y
`VISOR_GENEALOGIA_ENTRE_ESCALAS_H4.py` con Python 3 y los parámetros
`RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`; reutilizan los
replays verificados y el detector DC de los seis contrastes. SHA-256 de
recibo agregado: `c2c52f0f6507f0bdbf2c32ca8848f6f0e2ecf8f2e990fcb8b3c86c722e000288`.
No se publican velas, sellos de casos ni el visor privado.
H4 permanece sin certificar; D1, H1, reservas y producción no cambiaron.
OBSERVE_ONLY_NO_ORDER; entry_authorized=false.
## Barrido previo de la frontera gruesa H4

### Protocolo para todos los cierres autorizados

Se conserva el contraste focal de 79 casos y sus resultados negativos. Para
evitar sesgo de selección por recruce local, se aplica el mismo testigo
Direccional 4× a todos los cierres de desarrollo de los seis replays congelados,
sin ajustar escalas, umbrales ni ventanas. Cada corte usa el último giro 4×
conocido estrictamente antes de abrir y el giro opuesto inmediatamente anterior
del mismo segmento continuo. El ancla de cierre del último giro es el apoyo;
el ancla de cierre del anterior es la frontera. Ninguno es automáticamente
un protector externo de MSG V2.

1. Contar primer cruce por cuerpo hacia la frontera y primer cruce por cuerpo
   contra el apoyo de cada pareja de giros. Separar saltos; una mecha o un
   empate a la apertura nunca se contabilizan como ruptura acreditada.
2. Abrir una transición sólo al romper el apoyo de una pareja que ya mostró
   un cruce válido de frontera. Conservar esa pérdida en su corte; no
   recalificarla con información posterior.
3. En las seis velas H4 continuas siguientes, buscar un testigo independiente
   en sentido contrario que use ancla de apoyo nacida no antes del corte de
   pérdida (vela siguiente o posterior), confirmada antes de su propio cruce,
   y sin pérdida de su propio apoyo. Clasificar sin testigo observado, hueco
   o fin de muestra por separado. Repetir el conteo descriptivo para pérdidas
   sin el antecedente de un cruce propio, sin promoverlas a transiciones.
4. La concordancia de la etiqueta congelada MSG V2 se calcula al final,
   nunca se usa para elegir los cortes. Control recíproco al invertir precios,
   truncamiento de prefijos y causalidad estricta. No se estima rendimiento,
   no se modifica el motor y no se abren 2019–2023 ni 2026.
### Resultado del barrido de rupturas gruesas

De **14.210 cierres H4** se identificaron 855 con pareja gruesa evaluable
según la regla fijada, 2 con pareja que ya había perdido su apoyo antes de
ser utilizable y 13.353 sin pareja admisible en el segmento continuo.
Se observaron **40 primeros cruces por cierre de la frontera gruesa**
(15 ForexClub, 25 Dukascopy) y un salto de apertura de frontera separado.

De 11 primeras pérdidas de apoyo por cierre, **sólo una** tenía un cruce
previo de frontera que acreditaba al movimiento bajo esta regla. Fue un
posible relevo bajista y quedó **censurado por hueco** antes de completar
las seis velas. De las otras 10, 3 quedaron censuradas y 7 tuvieron ventana
completa sin testigo con apoyo nuevo; los cruces contrarios con cualquier
ancla no sustituyen el requisito de ancla nacida después de la pérdida.
No hubo relevo completo acreditado por este protocolo. El denominador
para validar la hipótesis estricta no es 14.210: es **un caso elegible,
sin seguimiento completo**. No es evidencia de que el relevo sea imposible.

Se reprodujeron 158 prefijos y 14.210 cierres bajo inversión recíproca;
102 referencias temporales de cruces/pérdidas quedaron verificadas antes
de abrir. Recibo SHA-256:
`cff836a4c200577f631a41d0016e572b4b2c5364219dffc941f327a7170db31f`.
Para reproducir desde Eva, ejecutar `BARRER_FRONTERA_GRUESA_H4.py` en el
directorio existente de la auditoría con los mismos tres argumentos:
`RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`. Prerregistro `08b7e57`.

**Alcance de este resultado:** la censura del caso NZD/JPY corresponde sólo al control estricto (48 h entre aperturas). Bajo la [regla transversal](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) el seguimiento se retoma al reabrir; todavía no se ha adjudicado el relevo con esa política.

**Siguiente contraste, separado y sin recertificar este resultado:** aislar
el efecto de reiniciar 4× en cada discontinuidad. Conservar sólo referencias
anteriores que no requieran reconstruir el tramo ausente; registrar por
separado el estado visible al reabrir y las rupturas posteriores. El control
estricto anterior se conserva. No se ajusta el umbral para conseguir un
relevo ni se presupone orden intrahueco. Motor, reservas y producción
intactos. OBSERVE_ONLY_NO_ORDER; entry_authorized=false.
### Reejecución de seguimientos censurados con la regla de 96 horas

Comparar sin sobreescribir recibos: misma cohorte sellada, referencias,
relojes y ventanas medidas en velas reales; conservar fin de serie y
discontinuidades graves como censura. Usar tolerancia en el seguimiento,
no para cambiar el nacimiento de episodios sellados ni reajustar alarmas.
Separar salto de apertura de ruptura por cuerpo dentro de la vela; no
deducir orden durante el hueco. La confirmación registrada al reabrir no
se retrotrae al último cierre nominal. Distinguir pruebas reejecutadas de
diagnósticos que sólo heredan su población de una prueba anterior.
### Resultados de reejecución H4 con la regla de 96 horas

Se conservaron los recibos estrictos y el límite de las ventanas en velas
reales. Sólo cambió el seguimiento de la discontinuidad y el tratamiento de
la reapertura: nunca se imputaron velas, se separaron saltos de cruces por
cierre y se respetó la hora de disponibilidad original. Los resultados no
certifican calendario, autoridad externa ni fases.

| Prueba histórica | Estricta → tolerante |
|---|---|
| NZD/JPY, único candidato a relevo grueso | Recupera las seis velas: el antiguo nivel se recobró por cierre antes del fin de semana; al reabrir se observó un toque, no un salto. No se confirmó un apoyo grueso bajista nuevo a tiempo. |
| Frontera gruesa, cuatro seguimientos censurados | Los cuatro completaron su ventana; ninguno mostró testigo nuevo. Sólo uno tenía el antecedente completo de ruptura gruesa. |
| Inventario de 79 recruces | Se resuelven 15 censuras por hueco: 4 recruces, 6 permanecen al otro lado, 4 retornan sin recruce y 1 compromete el apoyo. Total 26 recruces; el fin de serie persiste como incompleto. |
| Genealogía de esos 15 casos recuperados | 1 ancla compartida; 0 testigos gruesos. |
| Primer contacto A/B/C/D, cinco pares | 41 → 51 contactos únicos. En los 8 seguimientos antes cortados: 3 favorables, 2 contrarios y 3 sin cruce. |
| Secuencia de defensa, cinco pares | Los 5 seguimientos cortados terminan en 2 pérdidas de apoyo y 3 sin cruce. |
| Después de perder el origen | Tras reanudar los 3 observados con hueco, ninguno muestra avance con apoyo utilizable. |
| Retesteo | 46 → 49 casos de geometría elegible; 4 → 6 avances con apoyo; ninguno hizo retesteo en la ventana. Se resuelven 2 desenlaces antes cortados. |
| NZD/JPY, réplica A/B/C/D | 36 → 44 contactos únicos. Los 5 desenlaces cortados pasan a 4 contrarios y 1 sin cruce; la única cadena de defensa antes cortada termina sin cruce. |
| NZD/JPY, deterioro y genealogía enmascarada | 15 recorridos de deterioro reanudados: 1 nueva asignación opuesta del grafo congelado, no testigo independiente. Los 2 controles enmascarados antes censurados terminan sin testigo. |
| 52 episodios indeterminados de la cohorte CUSUM | 29 pasan a tener desenlace geométrico (10 positivos y 19 negativos); 23 siguen indeterminados. No valida CUSUM. Con umbral congelado: 0 alertas previas, 1 simultánea y 25 sin alerta en los 26 recruces. |
| Tres apoyos / escalera | Se completan 107 ventanas truncadas; 18 casos suman pérdidas de niveles. No aparece otra pérdida de origen de impulso I en ese tramo recuperado. |
| Diagnóstico de 45 protectores | Misma cohorte: 17 ventanas se amplían y en 10 cambia el motivo del diagnóstico. |
| Vela anterior y doble toque | Reaperturas recalificadas con rangos congelados, apertura fuera separada de cierre y sin reconstruir orden intravela. |

El resultado focal usa un límite necesario: con sólo cierres conocidos
estrictamente antes de cada apertura, el mayor avance bajista desde cualquier
nuevo extremo posterior a la pérdida fue 0,347% logarítmico frente a 1,215%
requerido por DC 4×. No hace falta inventar lo que pasó durante 44 horas
sin nueva H4. Se verificaron seis prefijos y seis reflejos para este caso.

Recibos SHA-256 y reproducción desde la carpeta privada existente del
laboratorio:
- `VERIFICAR_CASO_RELEVO_H4_96H.py DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`:
  `473194b486dd81e5ee1bfa2aa1230efcd8f2a2f3e23c6d8c1d4750b38455ef24`.
- `REEJECUTAR_HUECOS_H4_96H.py RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`:
  `f88bea1980974dbb644b483e1f1efc83973906a4ef675fa4587f915b93b86313`.
- `REEJECUTAR_ESCALERA_FRONTERA_96H.py RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`:
  `9ac24005d5cf956f2228cd6f09b9946989540d8b62eafe2277bb96a710796211`.

Alcance: estudios H4 históricos de esta línea con censura, seguimiento
recortado o exclusión previa por continuidad. Otras pruebas que conservan
cohortes o motores distintos no se recalibraron. Los ensayos de D1/H1/M15
y producción no se modificaron. No se publicaron velas privadas.
## Ensayo de relevo: pérdida, protector nuevo y segunda frontera

### Prerregistro

Usar el inventario congelado de CHoCH externos de los seis replays
autorizados sólo como fuente de candidatos iniciales; no usar su etiqueta
como respuesta. Exigir identidad del protector previo, disponibilidad
estrictamente anterior a la apertura y pérdida por cruce de cuerpo
confirmado al cierre. Auditar deduplicación por par, corte, dirección y
origen del protector, conservando la discrepancia entre A/B/C/D.

Antes de la vela de pérdida congelar el extremo contrario de las treinta
H4 reales anteriores como **segunda frontera geométrica independiente**;
si el cierre de pérdida ya la superó o coincide con el nivel perdido,
no hay segunda frontera utilizable. No mover la frontera ni bajar el
umbral en función del resultado. En las doce velas reales siguientes
(regla transversal 96h) clasificar: recuperación por cierre del nivel
anterior antes de la segunda ruptura, salto de apertura por frontera,
ruptura de frontera sin protector, ruptura de frontera con protector
nuevo, sin evento y censura. No imputar velas; no deducir orden si se
tocaron ambos extremos.

El protector candidato es el último fractal confirmado de lado opuesto
al avance en cada variante, nacido después de la vela de pérdida,
conocido estrictamente antes de la apertura de la segunda ruptura, del
lado correcto de la frontera, e intacto desde que se originó hasta el
cierre que evalúa la ruptura. Un recobro previo impide acreditar ese
relevo en el episodio, no reactiva por sí mismo la autoridad previa.
Una primera ruptura sin protector no se valida retroactivamente.

Comparar contra cruce de frontera sin filtro de protector, y contra
casos de recobro que conservan par/dirección cuando exista comparación.
Medir durante seis velas reales después de las primeras rupturas de
frontera, no antes: extensión por la mitad del rango congelado o recobro
por cierre de la frontera (primer desenlace observable); salto separado
y censura explícita. Es una comprobación geométrica, no una evaluación
de trading ni de autoridad externa verdadera. Probar reflejo recíproco,
prefijos y divergencias entre variantes. No tocar motor, reservas ni
producción; no autorizar orden ni revisión externa. No volver a elegir
horizonte por resultados.
### Resultado: segunda frontera y protector nuevo

Prerregistro `2539415`. Los 442 registros CHoCH externos de las variantes
A/B/C/D se redujeron a **223 episodios** por par, corte, dirección y origen
del protector previo (111 alcistas y 112 bajistas). Se verificó la referencia
temporal anterior a la apertura; la etiqueta del motor sólo selecciona
candidatos, no acredita el relevo.

| Estado de la prueba en doce velas reales | Alcista | Bajista | Total |
|---|---:|---:|---:|
| Sin segunda frontera admisible | 71 | 66 | 137 |
| Recuperó el nivel anterior antes de la segunda ruptura | 23 | 24 | 47 |
| Segunda frontera cruzada por cierre sin protector nuevo válido | 13 | 20 | 33 |
| Segunda frontera cruzada por cierre con protector nuevo válido | 0 | 0 | 0 |
| Saltos de apertura (frontera nueva o anterior) | 1 | 2 | 3 |
| Ventana completa sin evento | 3 | 0 | 3 |

En los 33 cruces sin protector utilizable, el seguimiento de seis velas
observó 18 recobros de la segunda frontera por cierre, seis extensiones
de media amplitud logarítmica, tres saltos de apertura y seis sin desenlace.
Hubo recobros para ambos sentidos. No hubo ningún estrato par/dirección
con un relevo candidato y un control de recobro; no es posible estimar
capacidad discriminante del filtro completo. Cero cadenas completas en
esta regla y muestra no significa que el relevo no pueda existir.
No se observaron discrepancias de clasificación/vela decisiva entre
variantes para los grupos compartidos en este contraste.

Fueron necesarios 442 reflejos recíprocos y 442 comprobaciones de prefijo
sobre el mismo conjunto original; seis controles sintéticos incluyen
protector preconocido, protector ausente, empate al abrir, inversión,
recobro y salto. Se mantiene la regla inclusiva de 96 horas sin rellenar
huecos ni convertir saltos en rupturas. Sin cambios de motor ni reservas.
Para reproducir en el laboratorio existente: `ENSAYAR_SEGUNDA_FRONTERA_H4.py
RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`. Huella del recibo:
`47fa356ae8f0c2f5fbe49c245eec063ceb39257d9be0729984f6d764290ef25d`.

Siguiente diagnóstico: en los 33 cruces, medir cuándo y por qué se vuelve
utilizable el protector, si llega a hacerlo; distinguir no nacido,
confirmado al mismo instante, confirmado más tarde y comprometido. No
relajar ni retrotraer la regla para fabricar un relevo.
### Prerregistro del diagnóstico de los 33 protectores ausentes

Mantener los 33 cruces focales y el orden de selección de la prueba de
segunda frontera. Comparar todas las variantes presentes sin sustituir la
variante representativa. En la apertura de ruptura distinguir: protector
estrictamente conocido pero comprometido; confirmado al mismo instante
(orden no demostrado); candidato pendiente; candidato descartado; o
ningún candidato previo del lado admisible. Separar confirmaciones de
candidatos que ya se observaban antes, las de candidatos visibles durante
la vela y las de extremos que nacieron después. Revisar hasta seis H4
reales posteriores, con la regla de 96h, sin acreditar retrospectivamente
el cruce ni cambiar las etiquetas del motor. No confundir un candidato
tardío con uno realmente utilizable: evaluar disponibilidad estricta e
integridad en cada apertura posterior. Informar si llega antes, en el
mismo corte o después del desenlace geométrico ya congelado. Sin reservas,
órdenes, producción o revisión externa.
### Resultado del reloj de los protectores

Prerregistro `588d23f`; misma cohorte de 33 segundos cruces y 67 lecturas
A/B/C/D. **31** no tenían candidato admisible previamente visible, **uno**
tenía un candidato pendiente y **uno** confirmó al mismo instante que la
apertura. No hubo casos con un protector ya conocido pero comprometido,
ni candidatos descartados como categoría principal. La conclusión no
cambió por variante del mismo caso.

- En las seis velas reales posteriores **9/33** obtuvieron un protector
  utilizable: cinco de origen a más tardar en el cruce, cuatro nacidos
  después. En los otros 24 no hubo protector utilizable. Una disponibilidad
  tardía fue anterior al desenlace geométrico; seis posteriores, y dos no
  tienen desenlace geométrico observado.
- **Dos** episodios dieron un nuevo cruce por cierre de la misma frontera
  con protector ya utilizable, sin haber recobrado antes el nivel inicial:
  EUR/GBP alcista en la quinta vela posterior al cruce original y EUR/USD
  bajista en la sexta. Con el mismo criterio de seguimiento, ambos
  recobraron la frontera luego (seis y cinco velas, respectivamente).
  Son cruces nuevos observados, no validación retrospectiva ni prueba de
  transferencia externa duradera.

Se hicieron 67 comparaciones con el ensayo congelado, 67 prefijos y 67
reflejos recíprocos. Cero censuras en la ventana posterior de esta cohorte.
Reproducir con `AUDITAR_RELOJ_PROTECTOR_SEGUNDA_FRONTERA_H4.py
RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`; SHA-256 del recibo:
`7e88d0c81be7bd0d52f5db37177c7b8af09639ac89015cd852e7b4b2dfab270e`.
Para el seguimiento de ambos recruces, usar el marcador
`first_body` del recibo privado y la función `post` del ensayo original
con la misma frontera y media amplitud logarítmica congeladas. No se
publican precios de las velas ni registros privados. Sin cambios del
motor, reservas, producción ni órdenes.

La prioridad siguiente es distinguir persistencia de un cruce seguido de
recobro, con estos dos como contraejemplos. No extender o mover la
confirmación de manera retrospectiva.
## Contraste nocturno: persistencia después del cruce con apoyo

### Prerregistro de la primera prueba

Comparar los dos recruces con protector confirmado con las 33 primeras
rupturas (controles sin protector) en las cohortes ya autorizadas. Mantener
la frontera, media amplitud logarítmica y lado originales. Buscar, en seis
velas reales después del cruce, primer recobro por cierre de la frontera,
pérdida del protector cuando existía, extensión por media amplitud, salto
o censura. Separar extensión que eventualmente devuelve la frontera de la
que aún no la devolvió dentro de ventana. El indicador en prueba se evalúa
después del segundo cierre real posterior al cruce y sólo si antes no hubo
recobro, salto, pérdida de apoyo ni extensión terminal. Comparar dos
cierres consecutivos del lado quebrado, contra base que conserva los casos
todavía en seguimiento a igual corte. No utilizar como predicción una
observación que ya incluye el desenlace, ni llamar confirmación a la
ausencia de datos. No mezclar el denominador de los dos con el de los 33:
comparación por tipo, par y sentido, con tamaños explícitos.

Regla inclusiva de 96 horas, sin velas imputadas y saltos separados.
Verificar prefijos y reflejo; si no hay controles comparables, declarar
evidencia insuficiente. Después de este contraste, continuar sólo con una
prueba falsable que surja de un resultado observado, sin reajustar este
umbral. Motor, producción, órdenes y reservas fuera de alcance.
### Primer punto de control del contraste nocturno

La regla de dos cierres del lado quebrado **no separó** ningún caso todavía
abierto al corte de comparación: pasaron los dos cruces con apoyo (ambos
recobraron) y los 15 controles elegibles (3 extensiones, 6 recobros, 6 sin
evento). Los demás 18 controles ya habían tenido evento al segundo cierre
y no cuentan en esa comparación. No hay base para instalar ese filtro.
Se verificaron 35 pares de reflejo, 35 prefijos completos y 35 prefijos de
elegibilidad. Recibo `RECIBO_PERSISTENCIA_H4_NOCTURNO.json`, SHA-256
`e8e207a56073bc58256de6af7baf1e699b665bd32857b528c80a15a98b00ec0d`;
reproducir en el entorno existente con `CONTRASTAR_PERSISTENCIA_H4_NOCTURNO.py
RAIZ_REPLAYS DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`. Para continuar, no
repetir este contraste ni extrapolar a autoridad: buscar primero evidencia
precisamente observable de protección intacta y de no recobro posterior,
separando oportunidad de comparación y censura. Motor y reservas intactos.
### Contraste nocturno 2: recobro de frontera frente a pérdida de protector

Para los nueve casos que obtuvieron protector utilizable en seis velas,
congelar la identidad a la primera apertura elegible del diagnóstico
anterior y mantener la frontera predefinida. Seguir doce velas reales
desde esa apertura, con todos los cortes observables; no backfill.
Registrar por separado el primer recobro de frontera, el primer compromiso
por apertura, el primer cierre que cruza el protector y el primer cruce
a favor con el protector aún intacto. Si una apertura ya está al otro lado
del protector, no contar su cierre como cruce nuevo por cuerpo. Una vez
comprometido no se restaura retrospectivamente. Informar orden al cierre
conjunto sin inventar secuencia dentro de la vela. En los dos casos con
recruce respaldado ya sellados, comprobar explícitamente si su devolución
observada ocurrió antes de que se comprometiera ese mismo protector.
Es una auditoría de estados, no una señal ni acreditación de autoridad.
### Resultado nocturno: dos hechos que deben quedar separados

En los **nueve** episodios con protector utilizable más tarde, cinco
devolvieron por cierre la segunda frontera **con el protector aún
intacto**; en dos se observó un cruce por cierre del protector en algún
momento del seguimiento, en tres hubo un cruce a favor con el protector
intacto y cuatro no mostraron ninguno de esos eventos. Las categorías
pueden coincidir en el mismo episodio: no sumarlas como clases excluyentes.

Los dos recruces con apoyo confirmado devolvieron la frontera sin
perder ese protector en ese horizonte. En EUR/GBP no hubo otro cruce a
favor en esa ventana de seis velas, mientras que en EUR/USD sí lo hubo.
Por lo tanto, **devolver la frontera no invalida por sí solo el
protector; que el protector siga intacto tampoco prueba que se sostenga
el avance**. El estudio de dos cierres no pudo distinguir un avance
sostenido de un recobro. Dos ejemplos y nueve episodios condicionados
a disponibilidad tardía no justifican un nuevo clasificador ni
permiten estimar una ventaja de la que sea sensato fiarse.

Se conservaron los resultados separados del seguimiento de doce velas y
del seguimiento de seis después del recruce. Hubo 108 verificaciones por
prefijo y nueve reflejos; el visor privado de ambos casos reconstruyó
72 cortes en SQLite, con ocho pasos comprobados en Chromium. Las 290
pruebas del motor actual pasaron, con red y ejecución de operaciones MT5
bloqueadas. Sin defecto reproducible ni mejora de clasificación validada:
**no se modificó ni se instaló una versión de motor**. Mantener separados
los estados de frontera, integridad de protector y autoridad acreditada.

Reproducción desde Eva:
`CONTRASTAR_PROTECTOR_FRENTE_A_FRONTERA_NOCTURNO.py RAIZ_REPLAYS
DIRECTORIO_RECIBOS MUESTRA_DUKASCOPY`; SHA-256 del recibo agregado
`64b5f7f03f19ce0a770607a792d289d1a0064fa8046e3bd62ac440fd0889b319`.
El visor se construye con `MOSTRAR_PROTECTOR_FRENTE_A_FRONTERA_NOCTURNO.py`;
se entrega sólo de forma privada, nunca en el repositorio.

**Cierre del encargo nocturno: evidencia insuficiente para acreditar un
relevo sostenido o cambiar el motor.** La inferencia técnica válida es
mantener fronteras y protectores como hechos distintos. Para una prueba
de discriminación posterior se requiere una cohorte fijada de cruces con
protector y desenlaces de ambos tipos; no repetir los nueve para ajustar
un criterio hasta obtener un positivo. Motor, producción y reservas
intactos. OBSERVE_ONLY_NO_ORDER; entry_authorized=false.

### Qué se sabía al abrir cada vela

**Revisión documental del 20-dic-2026 sobre `2f1a5a1`. H4 sigue sin certificarse.**
En EUR/USD, mirar solo el último cierre habría ocultado la devolución
de la frontera en la vela anterior. Para describir el recorrido hacen
falta el primer cruce de vuelta y el estado al final de la ventana.
Ninguno resuelve por sí mismo qué estructura mandaba.

La **frontera** marca el extremo que se cruzó. En este ensayo se fijó
con las 30 H4 reales anteriores a la pérdida del apoyo previo. El
**protector nuevo** es el fractal identificado que sostiene el avance
candidato. En un avance alcista, el precio puede cerrar de vuelta por
debajo de la frontera y seguir por encima del protector. En uno bajista
puede cerrar por encima de la frontera y seguir por debajo del protector.
La **autoridad principal** exige además demostrar qué tramo protege ese
fractal y desde cuándo.

#### Dos recorridos de ForexClub en 2025

**C** es el primer cruce por cierre de la segunda frontera. **R** es el
recruce posterior a favor con protector ya conocido. Los desplazamientos
cuentan velas H4 reales. La frontera ya estaba fijada en ambos casos
al cierre de C−9. Hasta C+6 se usa el reloj del primer cruce. Las últimas filas se
alinean por R para comparar las seis velas posteriores en ambos pares.

| Momento | EUR/GBP al alza | EUR/USD a la baja |
|---|---|---|
| Al abrir C | El fractal se originó en C−3. Su confirmación coincide con la apertura de C. Hay empate. | El fractal se originó en C−1. Aún no había candidato utilizable. |
| C+1 | Primera apertura con protector previo. Cierra por encima de la frontera. | Cierra por debajo de la frontera. El protector se confirma al cierre. |
| C+2 | Sigue por encima. | Primera devolución por cierre. La apertura empata con la confirmación del protector. |
| C+3 | Sigue por encima. | Primera apertura con protector previo. Cierra por encima de la frontera. |
| C+4 | Primera devolución por cierre con el apoyo ya conocido. | Sigue por encima. |
| C+5 | Recruce R al alza con protector previo. | Sigue por encima. |
| C+6 | Primer cierre posterior a R, por encima. | Recruce R a la baja con protector previo. |
| R+1 a R+4 | Los cuatro cierres siguen por encima de la frontera. | Los cuatro cierres siguen por debajo de la frontera. |
| R+5 | Sigue por encima. | Devuelve la frontera por cierre. |
| R+6 | Devuelve la frontera por cierre. | Cruza otra vez a favor. |
| Protector de R | Ninguna apertura ni cierre lo comprometió hasta R+6. | Ninguna apertura ni cierre lo comprometió hasta R+6. |

**El momento de confirmación cambia la lectura.** Cuando EUR/USD devolvió
por primera vez la frontera, aún no se podía usar ese protector al abrir.
En EUR/GBP ya se podía. En ambos casos R es un hecho nuevo. Atribuir a C
el apoyo observado en R cambiaría lo que se sabía en C.

Se recorrieron los 23 y 49 cortes del paquete privado MSG V2, respectivamente,
comprobando las referencias, los lados de apertura y cierre y las marcas
de disponibilidad contra el [diagnóstico del reloj](#resultado-del-reloj-de-los-protectores).
La huella del recibo agregado coincide con el [resultado nocturno](#resultado-nocturno-dos-hechos-que-deben-quedar-separados).
El visor presenta interacciones anotadas y deja la autoridad sin determinar.
Esta revisión leyó esos cortes existentes. No regeneró los replays ni repitió
las 290 regresiones. Los precios, horas e identificadores quedan en privado.

Para explicar la diferencia, la [guía sintética de MSG V2](Evidencias/H4_AUTORIDAD_VISUAL/README.md)
muestra una invalidación en el cierre 21 y otra autoridad recién en el 33.
En el ejemplo de reemplazo, el cierre 59 cambia el protector activo aunque
el anterior siga intacto. Esos ejemplos y sus espejos ilustran el programa.
Los dos recorridos reales solo acreditan la secuencia de cruces.

### Continuación del contraste de autoridad H4

**Rubén aprobó esta actualización documental el 20-dic-2026.** El próximo
investigador aplicará los [criterios acordados para ambos grupos](#comparación-con-y-sin-ancla-común).
Antes de consultar desenlaces, deberá [comprobar si quedan episodios independientes](#antes-de-consultar-nuevos-desenlaces)
y fijar el mínimo de casos comparables por sentido. El contraste sigue
pendiente y H4 continúa sin certificarse.

**Continúa** el [ensayo de segunda frontera](#ensayo-de-relevo-pérdida-protector-nuevo-y-segunda-frontera).
Se conserva el [resultado negativo de dos cierres](#primer-punto-de-control-del-contraste-nocturno).
**Se reemplaza solo para la comparación futura** la selección por protector
obtenido más tarde por una selección definida antes de abrir la vela de cruce.
De los 33 cruces originales, ninguno tenía protector válido al abrir. De
los nueve con apoyo posterior, solo uno lo tuvo antes del desenlace, seis
después y dos quedaron sin desenlace observado. La serie de nueve conserva
su valor descriptivo. No puede medir cuánto anticipaba el protector en C.

#### Qué falta para acreditar la escala principal

- **Nacimiento.** Sin autoridad anterior, conservar el [dictamen de autoridad inicial](#dictamen-de-cierre-autoridad-inicial-h4).
  Hace falta una referencia de escala mayor conocida antes del cruce que
  distinga también un BOS interno y una pérdida sin giro. Sin ella, registrar
  el cruce y dejar la autoridad indeterminada.
- **Relevo.** Tras la pérdida demostrada del protector anterior, identificar
  la pierna que une al protector nuevo con la frontera exacta. Debe constar
  antes del cruce qué anclas la forman y cuándo se confirmaron. Si falta el
  vínculo o compiten dos lecturas sin desempate causal, mantener la transición.
  Un recobro del antiguo nivel tampoco restaura su autoridad automáticamente.

#### Comparación con y sin ancla común

**Decisión de Rubén del 20-dic-2026.** Comparar los cruces que comparten
ancla entre la escala fina y la gruesa con cruces de anclas distintas.
Ambos grupos entran en el estudio. La pregunta es si compartir el ancla
aporta información sobre la extensión, la devolución de la frontera y la
pérdida del protector cuando la geometría y la dirección son comparables.

Identificar las dos anclas con el prefijo disponible antes de abrir la
vela de cruce. Mantener el mismo criterio de protector previo y de
[frontera independiente de escala mayor](#protocolo-para-todos-los-cierres-autorizados)
en los dos grupos. La frontera de 30 velas de los ejemplos, por sí sola,
no acredita esa escala.

**Orden acordado para ambos grupos.** Primero se confirma la escala fina
y después la gruesa. Ambas confirmaciones y sus registros deben estar
disponibles antes de abrir la vela de cruce. Mantener el mismo orden
permite comparar las anclas sin confundir su efecto con el del reloj.

`confirmación fina < confirmación gruesa < apertura de la vela de cruce`

Aplicar el criterio temporal antes de formar los grupos. Comparar las
horas de confirmación, sin sustituirlas por el origen de los extremos
ni por el orden en que aparecen los registros en MSG V2.

| Evidencia disponible al abrir | Tratamiento |
|---|---|
| Se cumple el orden y ambas escalas identifican la misma vela y el mismo lado. | Grupo con ancla común. |
| Se cumple el orden y las anclas identificadas corresponden a extremos distintos. | Grupo de control con ancla distinta. |
| La escala gruesa se confirma primero. | Excluir de ambos grupos y registrar orden inverso. |
| Las dos confirmaciones coinciden o una referencia queda disponible justo al abrir. | Excluir y distinguir empate entre escalas de empate con la apertura. |
| Falta una identidad o una hora, o la referencia solo se conoce después de abrir. | Separar los casos sin evidencia suficiente de los casos con disponibilidad tardía. |

Comparar dentro de la misma fuente, par, dirección y condición de cruce.
Conservar la selección original de las anclas al avanzar el replay.
Informar cuántos casos se excluyeron por cada motivo. Si faltan controles,
mantener el orden acordado y declarar la insuficiencia de la muestra.

**Ampliación autorizada (20-dic-2026, 08:51 Ecuador).** Usar sólo
ForexClub H4 de 2012–2018 para aumentar la muestra de este contraste;
2019–2023 y 2026 permanecen cerrados. Se congelan los umbrales numéricos
de ForexClub que salieron de 2024, sin ajustarlos al lote antiguo.
Es una aplicación retrospectiva de una regla ya fijada, no una validación
cronológica hacia adelante. El replay no debe usar velas posteriores a
cada corte para decidir su elegibilidad. Mantener el mínimo de cinco
comparaciones independientes por sentido; no tocar D1, H1, motor ni producción.

La [auditoría anterior](#resultado-de-la-auditoría-causal-entre-escalas)
solo permitió dos pares de control y ningún testigo grueso. La decisión
fija cómo comparar los grupos. Sigue pendiente demostrar si quedan casos
independientes y si el vínculo distingue la autoridad principal.

#### Antes de consultar nuevos desenlaces

1. **Comprobar si queda muestra.** Mantener por separado ForexClub MT5 Demo
   (EUR/USD, GBP/USD, USD/JPY, AUD/USD y EUR/GBP, contexto 2024 y evaluación
   2025) y [Dukascopy NZD/JPY](#resultado-réplica-de-cuatro-años-en-nzdjpy)
   (selección y contexto 2014, evaluación 2015–2018). El barrido ya examinó
   14.210 cierres. Cambiar el nombre de un episodio no lo vuelve inédito.
   Excluir los episodios explorados, incluidos los 223 del ensayo y sus
   recruces, y las ventanas solapadas del mismo par y fuente. Contar A/B/C/D
   como lecturas del mismo episodio y conservar sus desacuerdos.
2. **Fijar la comparación.** Antes de ver resultados, dejar constancia de las
   exclusiones, el criterio de solapamiento, el mínimo de comparables por
   sentido y los controles del mismo proveedor, par y dirección. Conservar
   ambos sentidos por separado. Si no se puede demostrar independencia o
   faltan controles, informar cuántos quedan y por qué. No abrir 2019–2023
   ni 2026 para completar grupos.
3. **Verificar el reloj en MSG V2.** Para cada referencia registrar origen,
   confirmación, disponibilidad y apertura evaluada. Exigir confirmación y
   disponibilidad estrictamente anteriores a la apertura. El [proyector](../../10_LABORATORIO/Experimentos/proyectar_msg_v2.py)
   admite igualdad en las referencias `H4_AT_OPEN`. El [control temporal](../../10_LABORATORIO/Experimentos/MSG_V2/autoprueba_tiempo_h4.py)
   distingue ese empate. Un prefijo válido con empate no prueba prioridad.
   Congelar identidades y niveles al abrir. Comprobar al cierre el cruce de
   cuerpo y cualquier compromiso del protector sin sustituirlo por otro.
4. **Separar los hechos.** Conservar el seguimiento de seis H4 reales tras
   el cruce, separado del diagnóstico de doce desde la primera apertura
   elegible. En el ensayo de 30 velas se mide la extensión desde la frontera
   por media amplitud logarítmica del rango congelado. Si se usa DC 4×,
   definir antes su propio rango de referencia y separar los resultados.
   Registrar primera extensión, primera devolución por cierre, primera pérdida del protector
   por cierre y lado final. Otro cruce a favor no equivale a alcanzar la
   extensión. Conservar coincidencias sin deducir orden intravela. Separar
   salto de apertura, mecha y compromiso previo. Si la vela ya abre más allá
   del protector en contra del avance, marcarlo comprometido en la apertura.
   No atribuir una nueva ruptura al cierre ni restaurarlo al volver el precio.
5. **Declarar la cobertura.** Aplicar la [regla inclusiva de 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas)
   y guardar la comparación estricta. Reanudar en la vela real siguiente,
   sin rellenar. Si el hueco supera el límite, investigar y dejar incompleto
   el tramo no verificable. Conservar los hechos previos al corte. Distinguir
   ventana completa sin evento de seguimiento truncado. En la [reejecución](#resultados-de-reejecución-h4-con-la-regla-de-96-horas)
   se completaron los cuatro seguimientos de frontera gruesa y ninguno aportó
   el testigo nuevo.

**Criterio de cierre.** Si faltan casos comparables, desenlaces distintos o
una referencia independiente, el resultado es evidencia insuficiente. El
recuento de elegibles sigue pendiente. No se ha seleccionado una variante,
certificado H4 ni autorizado cambios en D1, el motor o producción.

**Base metodológica.** [Giobbie-Hurder y colaboradores](https://pmc.ncbi.nlm.nih.gov/articles/PMC3732313/)
explican el sesgo de agrupar desde el inicio por información que aparece
después. [Van den Akker y colaboradores](https://open.lnu.se/index.php/metapsychology/article/view/2625)
proponen declarar el conocimiento previo al analizar datos existentes.
Estas referencias orientan el diseño de la comparación. La evidencia de H4
procede del [laboratorio](BITACORA_LABORATORIO_ICT4.md#2026-12-19-cierre-nocturno-persistencia-h4)
y sus [controles](MINI_CHECKLIST_HSI_BOS_CHOCH.md#h4--frontera-protector-y-autoridad).

#### Resultado con ForexClub H4 2012–2018

**Resultado parcial: pendiente de cierre.** En la muestra analizada, el ancla común no mostró una ventaja para identificar autoridad externa. Se superó el mínimo pactado; no se descarta la hipótesis en general ni se certifica H4.

- ForexClub MT5 Demo, cinco pares, reloj del bróker no certificado como UTC histórico. Umbrales 1× y 4× congelados a partir de 2024; la aplicación a 2012–2018 es retrospectiva. De 54.330 aperturas, se incluyeron 54.325 velas completas; el último cierre de cada par quedó en el límite o fuera. No se incorporaron episodios de ForexClub 2025 ni NZD/JPY de Dukascopy.
- De 742 cruces gruesos por cierre se excluyeron 363 por orden inverso, 118 por empate en la apertura y 45 por empate entre escalas. De los 216 que pasaron el orden y la geometría, se excluyeron 21 por solapamiento o ancla gruesa repetida. Se emparejaron 116 episodios de 195; quedaron 79 sin control. Se emparejó dentro de cada par y sentido por cercanía de la amplitud gruesa normalizada, congelada al abrir. Empates: cercanía temporal y luego primera apertura. No se supone independencia estadística entre instrumentos.
- Seguimiento de seis velas H4 reales, continuidad de 96 h, sin imputación. La extensión exige cierre a media amplitud logarítmica desde la frontera, según el rango grueso congelado. Devolución y pérdida se registran por separado al cierre; saltos aparte. Los acontecimientos pueden coexistir en una ventana.

| Sentido | Comparaciones | Extensión: común / distinta | Devolución: común / distinta | Pérdida del protector: común / distinta |
|---|---:|---:|---:|---:|
| Alcista | 27 | 12 / 12 | 12 / 9 | 1 / 1 |
| Bajista | 31 | 6 / 6 | 21 / 16 | 1 / 0 |

Sin seguimientos censurados. Ocho saltos de frontera y ninguno del protector. Entre comparaciones discordantes, la extensión favoreció al común y al distinto por igual: 7–7 al alza y 4–4 a la baja. El ancla común devolvió más veces la frontera, pero eso no demuestra pérdida de mando: sólo hubo tres pérdidas del protector. Conservar como vínculo genealógico, no promover como criterio de autoridad.

**Evidencia reproducible:** script privado CONTRASTAR_ANCLAS_FXCLUB_2012_2018_H4_EXACTO.py, fase seal antes de score. SHA-256 del sello: b32acde412e3bb0499ef7186f18753cac1bdaf9e83c7a2062c26378817c8cf61. SHA-256 del recibo: f2e5260cd5d32c1c96742bb5fedde9163d640b772d800497ac1d7634dbeb3b73. Pasaron 116 prefijos, el espejo de selección de los cinco pares y 116 espejos de desenlace. Es un contraste de referencias de precio independientes de etiquetas, no una reconstrucción MSG V2 de autoridad para todo 2012–2018. Motor, D1, H1, producción y reservas intactos.

## Auditoría acumulativa del ciclo de autoridad H4

**Dictamen: evidencia metodológica insuficiente para nacimiento y relevo externos.** Sí se reproducen geometría, interacciones, estado y genealogía; eso no valida la interpretación del alcance. Investigar continuación del precio es una pregunta distinta. Esta meta-auditoría no ajusta umbrales, no cambia el motor y no abre una nueva prueba de mercado.

### Matriz acumulativa de evidencia

La muestra, regla causal, recibo y reproducción completos se mantienen en el apartado de origen indicado. Los denominadores pertenecen a cada contraste y no se suman como observaciones independientes. Cierre y referencias previas no eliminan por sí solos la circularidad.

| Familia e hipótesis original | Muestra y puerta causal | Resultado, uso válido y límite |
|---|---|---|
| Fractales dinámicos, J6 y jerarquía provisional: separar candidato de nivel conocido | Casos sintéticos, variantes y replays truncados; confirmar antes de usar | **Representación:** origen/confirmación y jerarquía provisional reproducibles. El nivel visible no obtiene mando automáticamente. [Plan y verificación](#ict-40--desarrollo-estructural-h4). |
| BOS/CHoCH, sesgo/momentum, FVG, contexto D1, entrega H1 y replay | Regresiones y caso sintético consolidado con 12 fichas; grafo reconstruible | **Representación y arquitectura:** interacciones, estados y zonas se pueden reproducir. Las variantes discrepan en alcance y ciclo; ni pasar regresión ni recibir contexto externo certifica la etiqueta. [Conciliación y alcance](#dictamen-ciego-de-espía-gpt-y-conciliación-sintética). |
| A/B/C/D, simultáneos y ablación E07/E08: escoger qué lectura gobierna | Cinco pares 2025, prefijos causales y espejos; precedencia conocida | **Arquitectura:** procesamiento conjunto de propuestas; **inconcluso:** no hay desempate acreditado por escala, orden o tamaño. [Ablación](#resultado-de-e07e08). |
| Genealogía y blind review: persistencia de referencias anteriores | 19 fichas, 61 cruces causales, siete lecturas superaron el filtro adicional; referencias anteriores conservadas | **Representación:** la genealogía permite reconstruir niveles; **no sustentado como autoridad:** ni compartir extremo ni que quede intacto un extremo más antiguo acredita jerarquía. [Auditoría](#resultado-de-la-auditoría-genealógica-h4). |
| Bootstrap y orden de pivotes, con o sin padre previo | Cinco pares/con variantes; reloj, ablaciones, continuidad y salto separados | **Metodológicamente abierto:** quitar el alcance asignado deja cruces observables, pero no demuestra el nacimiento de un testigo externo. Tampoco exigir un padre resuelve cómo nacería el primero. [Nacimiento](#dictamen-de-cierre-autoridad-inicial-h4) y [orden/salto](#resultado-del-contraste-de-orden-y-salto). |
| CUSUM, permanencia, distancia, 45 omisiones y protector previo | 218 episodios; umbrales en contexto y protección conocida antes del corte | **No promovidos:** distancia mejora falsas propuestas de 12 a 3 manteniendo tres aciertos, cubre sólo 3/48; CUSUM pierde los tres. Recuperar niveles previos aumenta falsos positivos; el problema precede al filtro. [Contraste](#resultado-del-lote-h4), [omisiones](#auditoría-paralela-de-los-45-positivos-no-anticipados) y [protectores](#resultado-ningún-filtro-de-protector-previo-pasó-el-umbral). |
| Tramo grande, vela anterior, memoria, escalera, ticks | Cinco pares y controles causales; no sustituir niveles retrospectivamente | **Representación:** memoria recuperó 771 cierres con rupturas y preserva qué apoyo se pierde. **No promovidos:** mismo quiebre grande, dos desenlaces; rechazo de vela y ticks quitan aciertos; pérdida por escalones describe deterioro, no giro. [Tramo](#resultado-un-mismo-quiebre-del-tramo-principal-dos-desenlaces), [memoria](#resultado-del-híbrido-más-memoria-y-trazabilidad-no-autoridad-acreditada), [escalera](#resultado-tres-referencias-distintas-y-pérdida-por-escalones) y [ticks](#resultado-más-actividad-no-un-filtro-de-autoridad). |
| Retesteo, primer contacto, cuatro variantes y cadena tras defensa | Antes de la ruptura siguiente, guardia y objetivo ya conocidos; deduplicación y censura | **Representación:** toque/defensa/pérdida son hechos distintos. **No promovidas:** defensa o retesteo obligatorio no separan continuación; de 26 defensas sólo una completó la secuencia y no se sostuvo. [Retesteo](#resultado-no-hubo-retesteo-en-los-cuatro-avances-con-apoyo), [variantes](#resultado-la-ampliación-no-confirma-un-sesgo-después-del-toque) y [cadena](#cierre-de-la-cadena-una-sola-ruptura-adicional-y-no-se-sostuvo). |
| Réplica y caso opuesto de NZD/JPY | Dukascopy 2015–2018, contexto 2014, sin mezclar proveedores; auditoría sin etiquetas | 16/17 resueltos siguieron deterioro contrario, pero el supuesto relevo en +6 no conservó alcance independiente con el reloj estricto. **Inconcluso para transferencia.** [Réplica](#resultado-réplica-de-cuatro-años-en-nzdjpy) y [máscara](#dictamen-el-cruce-existe-el-alcance-externo-no-queda-acreditado). |
| Reloj, recruces y huecos | 1.084 asignaciones; 143 empates, 79 casos únicos; tope de 96 h sin imputar | **Arquitectura:** igualdad al abrir no prueba orden causal. Llegaron 26 recruces tras reabrir seguimientos; cada uno pertenece a su vela. No acredita el evento original. [Reloj](#resultado-el-empate-de-apertura-es-recurrente) y [reejecución](#resultados-de-reejecución-h4-con-la-regla-de-96-horas). |
| Seis metodologías: CUSUM acumulativo, DC e Intrinsic Time, multiescala, Harel, atomicidad, OHLC | Mismo replay, niveles congelados, réplicas y controles espejo | **Representación:** escalas pueden divergir y el desplazamiento no es tiempo cronológico. **Arquitectura:** conservar estados simultáneos y orden intravela no demostrado. CUSUM contextual, no autoridad. [Seis resultados](#resultados-de-los-seis-contrastes). |
| Genealogía entre escalas, frontera gruesa y segunda frontera | 63 casos resueltos, 11 anclas compartidas sin testigo grueso independiente; 14.210 cierres/40 cruces gruesos estrictos; 223 episodios deduplicados de segunda frontera | **Representación de cruces**, no relevo: cuatro seguimientos gruesos completos sin acreditar. En segunda frontera hubo 33 cruces y cero protectores válidos antes de abrir; dos recruces posteriores apoyados devolvieron frontera. [Genealogía](#resultado-de-la-auditoría-causal-entre-escalas), [barrido](#resultado-del-barrido-de-rupturas-gruesas), [segunda frontera](#resultado-segunda-frontera-y-protector-nuevo) y [disponibilidad](#resultado-del-reloj-de-los-protectores). |
| Dos cierres, recobro y anclas comunes | Dos recruces con protector y controles; nueve con apoyo posterior; 58 comparaciones ForexClub 2012–2018 con selección sellada y umbrales 2024 | **Representación:** cinco de nueve devolvieron frontera con protector intacto. **No promovidos:** dos cierres no distinguen, extensión 18–18 para anclas. **Inconcluso para autoridad:** contraste retrospectivo; no sustituye evidencia independiente. [Persistencia](#primer-punto-de-control-del-contraste-nocturno), [recobro](#resultado-nocturno-dos-hechos-que-deben-quedar-separados), [anclas](#resultado-con-forexclub-h4-20122018). |

### Ciclo y puntos de falsación

| Etapa y puerta existente | Hecho que ya se reproduce | Supuesto o límite; control que lo refutaría |
|---|---|---|
| **Nacimiento, V01–V02** | Identidades de objetivo, tramo, regreso y protector; cruce de un objetivo confirmado y asignación registrada por la variante | En el código, el primer tramo puede recibir EXTERNAL_REFERENCE por INITIAL_GEOMETRIC_REFERENCE_ONLY. Que el BOS use ese alcance y produzca ACTIVE no es una corroboración independiente. Si con idéntico prefijo y sin esa etiqueta todo se reduce a cruce local, no se acredita nacimiento. Se necesita un testigo de escala externa con origen, reloj y justificación independientes del tramo candidato. |
| **Persistencia y sustitución, V03–V06/V09** | Mantener identidad y trazabilidad; BOS interno con protector externo intacto; protector retirado del rol aunque siga sin tocarse | La persistencia es condicional a una concesión anterior válida. El recobro de frontera no equivale a pérdida del protector ni el reemplazo en la misma dirección a giro. Se refuta una conservación si se observa pérdida causal de su protector exacto; una sustitución sin testigo independiente debe seguir como candidata y no anular retroactivamente al anterior. |
| **Invalidación, V07** | Cruce al cierre de un protector conocido, retiro del estado y transición sin asignación opuesta automática. El salto, la suspensión y la doble mecha se registran por separado. | La ruptura se comprueba sin usar una etiqueta externa; su carácter **externo** depende de que el protector hubiera gobernado. Un salto de apertura, un solo toque o el orden intravela no observado refuta una lectura de ruptura continua; no demuestra por sí solo qué hacer metodológicamente con la autoridad al reabrir. |
| **Transferencia y competencia, V08/V10** | Decisiones con fecha propia, alternativas simultáneas y abstención; nueva asignación observada no modifica el pasado. | Ni el resultado de seis velas ni el nuevo BOS pueden ser su propia prueba. Refutación: al retirar la etiqueta o las aristas derivadas, falta la referencia externa distinta, se rompe la precedencia estricta o un control de mera recuperación produce la misma supuesta evidencia. Se requiere protector viejo identificado y perdido, nuevo protector previo, vínculo con una frontera externa independiente y cruce confirmado en su propia vela. |

**Coincidencia de tiempos:** un replay puede ordenar registros con el mismo
timestamp para ejecutarse de forma determinista; eso no demuestra cuál se
conoció primero en el mercado. Para admitir un testigo histórico, la frontera,
el protector y su vínculo deben constar en un registro original fechado
estrictamente antes de abrir la vela del cruce. Un empate a la apertura no
acredita orden, y una reconstrucción posterior no reemplaza al registro original.

**ICT 2.0 y 3.0: auditoría focal de procedencia.** Los contratos e informes
fechados de ICT 2.0 revisados aportan contexto, pero no registran el vínculo
explícito entre protector y frontera H4 antes del cruce. El [inventario de
ICT 3.0](https://github.com/vjack666/SMC3.0/blob/main/reports/ict3_recovery_20261210/INVENTARIO_HISTORICO.md)
documenta que sus capturas usaron el motor ICT 2.0 fijado en `f453bf2`; una
coincidencia producida por ese mismo cálculo no ofrece una segunda confirmación.
No se encontró un registro independiente admisible en el material revisado.
Estos archivos pueden orientar la búsqueda, pero no acreditan V01 ni V02.
V08 requiere además documentar qué protector previo se perdió antes del relevo.
Las tres puertas siguen abiertas; el hallazgo no excluye otras fuentes.

**No certificar V01–V10:** hay soporte
técnico de representación más fuerte para V03, V06, V07, V09 y V10; para
V04–V05 y V08 hay candidatos, no promoción metodológica. V01–V02 carecen
de un testigo independiente confirmado.

**Decisión de investigación.** No repetir los filtros de continuación ni
abrir otro barrido. El bloqueo es una referencia de escala externa que no
nazca de la propia clasificación y que también falle en un control de
recuperación local. La única reanudación justificada sería, si aparece un
testigo nuevo con esa procedencia, registrarlo antes de abrir resultados y
hacer un contraste puntual contra un control homologado en espejo. Hasta
entonces dejar nacimiento y relevo sin acreditar. La reversión, reservas,
D1, H1, motor, órdenes y producción quedan fuera.

**20-dic-2026 · Dependencia del protector, prueba focal.** Se fijaron antes de la relectura tres cortes ya existentes: EUR/GBP alcista y EUR/USD bajista (recruces con apoyo) y NZD/JPY +6 (control negativo). Se usaron sólo los replays ForexClub de desarrollo 2024–2025 y el histórico autorizado de Dukascopy, con procedencias separadas. Se fijaron P (protector candidato), Q (ancla gruesa anterior de comparación, no origen acreditado) y F (frontera previa), y se reconstruyó el prefijo OHLC con escalas congeladas 1×/4× sin leer etiquetas ni aristas de autoridad. Los tres P estaban disponibles antes de abrir (20, 16 y 8 horas, respectivamente), intactos, y hubo cruce verificable de F por cierre. En ningún caso se reconstruyó a tiempo una pierna gruesa que uniera P con F. EUR/GBP y EUR/USD devolvieron F en +6 y +5 sin perder P; en los tres cortes no se observó pérdida de P por cierre en la ventana de seis velas. Eso no convierte los P en internos por descarte ni prueba qué se invalidaría si cayeran. Tres prefijos y tres reflejos coincidentes. **Cero testigos admisibles: no procede aceptar ni emparejar un caso positivo.** Mantener transición y V01/V02/V08 abiertos; no abrir otro barrido. Recibo agregado privado SHA-256: `ef7d6c074cfc15c262455c6360bd1da74ff99748e0d278e76635838630ecc409`. Las tres gráficas son privadas; no se publican OHLC.

**20-dic-2026 · Frontera independiente en los cuatro vínculos con pérdida parcial del piloto en la nube.** EUR/USD H4, ForexClub 2024, variante A sólo para fijar las identidades previas; sin etiquetas de autoridad ni muestra reservada. Se congeló la frontera geométrica de las 30 velas reales anteriores a cada cruce local y se exigió que fuera distinta del objetivo local, conocida estrictamente al abrir y cruzada por cierre en esa misma vela. En 4/4 la frontera era distinta y estaba disponible a tiempo; 0/4 la cruzaron por cierre. Cuatro verificaciones de prefijo y cuatro espejos coincidentes. Los cuatro son alcistas y algunos comparten la misma referencia mayor; no constituyen cobertura bidireccional ni observaciones independientes. El resultado es un descarte de elegibilidad para este protocolo, no prueba de que un apoyo sea interno ni de que no existan relevos. No se formó un par con control de recuperación porque no hubo testigo admisible. Recibo privado SHA-256 `46eccf6d7124af41ba2e2874abd6e6b09c8b79781af109230b18cd3b6ab4ad91`. No se amplió la muestra, cambió el motor ni se abrieron reservas.

**20-dic-2026 · Doble apoyo en cruces gruesos previos.** Se reconstruyó el catálogo congelado de 40 primeras rupturas 4× por cierre (40 velas de evento, 19 al alza y 21 a la baja, sin buscar episodios adicionales). Se fijó, estrictamente antes de abrir, el ancla gruesa y el último giro fino 1× del mismo sentido, más reciente y geométricamente entre el ancla gruesa y su frontera. No se sustituyó un giro fino ya perdido por otro. Se excluyeron 13 con apoyo grueso ya comprometido bajo la comprobación reforzada, 19 sin candidato fino anidado y 2 con el último candidato fino ya perdido. Quedaron 6 dobles apoyos elegibles, 4 alcistas y 2 bajistas. Sus 36 velas posteriores reales fueron distintas por par y tiempo. Ninguno perdió sólo el apoyo fino ni ambos en la ventana; en un GBP/USD bajista la frontera se recobró dos veces, en +1 y +6, sin perder ninguno. Los límites 1×/4× son constructos geométricos, no autoridad acreditada; no se obtuvo testigo de pérdida diferencial y no se amplió el seguimiento. Verificados 40 prefijos y 40 reflejos de elegibilidad y 6+6 del seguimiento. Recibo privado SHA-256 `c3c43378ec9231dd2ecade205893bc6f4cc967282a78eb1162a6a7e70e48729c`. Sin cambios de motor ni reservas.

**20-dic-2026 · Lote de 40 escenarios sintéticos para falsar atajos de autoridad.** Ocho familias de cinco casos (reloj; alcance del cruce; identidad; apoyos competidores; estado anterior; continuidad; orden intravela; falsación temporal), cuatro reglas por caso, 160 evaluaciones. En los 28 negativos construidos, el cierre local promovió indebidamente 25, el cierre externo 21 y el cierre externo con un apoyo superviviente 20. La compuerta de dependencia previa se abstuvo en los 28 negativos y conservó 12 positivos, definidos con vínculo independiente suministrado por construcción. Verificadas 40 reflexiones del orden de precios y 40 truncaciones de información futura en los casos sintéticos. Esto valida el comportamiento del protocolo en los ejemplos diseñados, **no** que la dependencia pueda reconstruirse en mercado. Como referencia separada, se cotejó nuevamente el recibo existente de 40 cruces históricos: 6 con doble apoyo, 36 velas posteriores y 0 pérdidas diferenciales; no constituye una cohorte adicional. No tocar motor ni reservas. Recibo del lote SHA-256 `f0df061e0e1f0704c9228a7f27580218d5a7208a51dc13cb2459db9940dc0cb4`.

**Contraste histórico separado de las simulaciones.** Sobre las 40 rupturas de frontera gruesa ya identificadas, se siguieron seis velas reales por episodio (240 velas distintas por par y tiempo; ventanas completas). Se observaron 18 episodios de devolución por cierre y dos con salto de apertura de la frontera, categorías que pueden coexistir. En 12 devoluciones, el apoyo grueso estaba intacto según la comprobación previa y no registró pérdida por apertura ni cierre en esa ventana. Este resultado rechaza tratar el recobro de frontera como pérdida automática del apoyo, pero no acredita la autoridad del apoyo ni la transferencia. Verificados 40 recortes del seguimiento y 40 reflejos adicionales. Recibo privado SHA-256 `2362cb6e9ace14674ba305e1eda152ed12fb5a33b4594242898714c9976ac161`.

**20-dic-2026 · Genealogía previa entre apoyo y frontera.** Se evaluaron los 12 apoyos candidatos de los seis cruces históricos con doble apoyo ya fijados (cuatro alcistas, dos bajistas). Se congelaron identidad y reloj del apoyo y de F, y se reconstruyó una referencia anterior intacta Q con giros 4× derivados de los cierres, sin usar etiquetas o aristas de autoridad. Para admitir una cadena se exigió una referencia intermedia opuesta, distinta de F y conocida antes del origen de P, cruzada por cierre después de confirmar P pero antes de la vela que cruza F. Los 12 candidatos admitían un Q anterior geométrico; el fino y el grueso compartían Q en 5/6 cruces, incluido el GBP/USD de recobro. Ninguno de los 12 presentó el puente intermedio bajo este criterio. Compartir Q, por sí solo, no adjudica el mando; sin testigo admisible no se formó una pareja de validación. Doce prefijos y doce espejos verificados. Recibo privado SHA-256 `dc5b5160863cadb2faef20ca0734f51664baf239f67c9798c3b5e721d6152524`. Resultado focal, no refutación general; sin nuevo barrido, motor ni reservas.

**20-dic-2026 · Seis hipótesis de jerarquía a partir de OHLC.** 36 escenarios sintéticos (seis por familia, 18 pares de historia) y 36 espejos, sin inyectar aristas de autoridad ni dependencias. Grafo obtenido de cierres 1×/4× confirmados antes de abrir; caminos geométricos contados exactamente y ablación virtual de candidatos interiores, excluidos extremos obligatorios por definición. En 17/18 pares cambió la secuencia fina conocida con el mismo tramo final, pero en 0/18 cambió el camino grueso bajo la regla de admisión. Los 36 casos sintéticos tuvieron un camino y ninguno un apoyo interior indispensable. Se comprobaron límites por cierre, incursiones de mecha y solapamiento, 36 cortes sin futuro, 36 inversiones de orden de inserción de aristas y 108 inicios alternativos de contexto, sin diferencias en la proyección gruesa de esos ejemplos.

En los seis cruces históricos fijados previamente (12 candidatos) hubo cinco reconstrucciones con un camino y una con cuatro alternativas (NZD/JPY); ningún apoyo interior fue indispensable. Los seis apoyos gruesos coincidían con extremos elegidos por definición; los seis finos no acreditaron un papel indispensable. El GBP/USD de recobro produjo un camino único, de modo que unicidad geométrica no demuestra autoridad. Se mantuvieron la abstención y V01, V02 y V08 abiertos. 6 verificaciones de prefijo y 6 espejos históricos; visor MSG V2 real/sintético comprobado en Chromium y 68 cortes reconstruidos en SQLite. Regresión offline: 290 pruebas, sin acceso real a MT5 ni a red (adaptador de bróker sustituido por bloqueo de pruebas). Recibo privado SHA-256 `ca7cb1569fa0631a4dd9db80dea6a95bb7ad3ad86c56502709455b0820fa14bb`. Sin nuevo barrido, cambios de motor, D1/H1, reservas ni producción.

**Evidencia visual privada.** Atlas histórico de ocho recorridos y 24
capturas de MSG V2 (15 archivadas y nueve nuevas); seis reconstrucciones
SQLite y prefijos exactos de las dos anclas. Distingue la asignación del
motor de la prueba independiente, que falta. SHA-256 del atlas:
ee4cf4e757e39d9e77571a2dd4bfcb42aa751fdee636836ac8fb077d58e64518.
No se publican las capturas. 290 regresiones offline y tres pruebas
documentales aprobadas. Graphify conservó el mismo grafo de código:
3.213 nodos, 8.663 aristas y coincidencia de los tres módulos auditados.
