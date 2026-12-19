# ICT 4.0 — Desarrollo estructural H4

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

### Checklist

- [ ] Reutilizar el clasificador de evidencia HSI-02.
- [ ] Registrar contactos y mechas.
- [ ] Registrar cruces confirmados mediante cuerpo.
- [ ] Diferenciar saltos de apertura.
- [ ] Comprobar que el nivel era conocido antes de la ruptura.
- [ ] Identificar el protector estructural anterior.
- [ ] Clasificar BOS interno.
- [ ] Clasificar BOS externo.
- [ ] Clasificar CHoCH interno.
- [ ] Clasificar CHoCH externo.
- [ ] Separar advertencia de giro confirmado.
- [ ] Evitar rupturas duplicadas.
- [ ] Conservar el historial de autoridad.
- [ ] Auditar casos de ascenso de niveles exclusivamente en H4.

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