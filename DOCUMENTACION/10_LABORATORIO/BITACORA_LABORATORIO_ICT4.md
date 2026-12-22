# Bitácora de laboratorio ICT 4.0

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

## 18 de diciembre de 2026 · Piloto EUR/USD

**Propósito.** El laboratorio construye la estrategia: medir qué añade cada herramienta a la estructura y a la secuencia de un setup. Comparar una herramienta a la vez con los mismos cortes; dejar rentabilidad para cuando la receta esté definida.

| Trabajo | Evidencia de laboratorio | Pendiente |
| --- | --- | --- |
| F3.01–F3.03 | Borrador de acta e inventario de selección sin consultar precios reservados. El ensayo sintético separó nacimientos fuera del período, resultados al final o posteriores y casos pendientes. | Firmar el acta solo con evidencia del tramo elegible, registrar las fechas y sellar sin mirar resultados. Plan: 9/23. |
| Auditoría técnica de 12 meses conocidos | Desde diciembre de 2025 hasta noviembre de 2026: 24.853 cierres M15; dos corridas idénticas. 29 escenarios: 10 confirmados, 7 invalidados, 12 sin evidencia. | 57 bordes sin causa acreditada. No confundir un hueco compartido con un cierre documentado. |
| Aporte por herramienta | H4 vinculó 29 BOS a 29 FVG; H1 tocó 17 zonas; M15 confirmó 10. D1 no dio rango vigente en los 29 casos. La adaptación local recuperó las 29 referencias como no verificadas y no alteró los desenlaces. 152 pruebas Python y visor local en Chromium. | Mantener D1 como contexto compartido de H4/H1/M15, no como filtro. Revisar continuidad antes de declarar un rango vigente. |
| Foto 2024 y replay 2025 | Umbral de movimiento fijado con 259 cierres D1 de 2024, sin recalibrarlo en 2025. D1 actual: 1 BOS, 0 CHoCH. Variante estricta: 6 BOS, 1 CHoCH. Variante por orden de velas: 14 BOS y 7 CHoCH, 20 de los 21 con bordes sin verificar. Se probaron 260 prefijos por variante. | Revisar individualmente los siete eventos estrictos antes de cambiar el detector. No confundir más marcas con mejor calidad. |
| Evidencia de reloj de desarrollo | En la apertura de la prueba del 18 se observó UTC+2 en la demo. | No extrapolar al histórico. El segundo corte de la prueba está pendiente al redactar esta entrada. |

Los resultados nuevos son referencias de la rama local de laboratorio; **esta publicación actualiza documentación, no incorpora el código nuevo ni los datos originales**. No se abrió la muestra ciega, no se desplegó nada ni se enviaron órdenes.

**Reproducción con el script entregado:** [informe de foto 2024 y replay 2025](INFORME_REPLAY_CONTEXTO_2024_2025.md). Se preservaron la foto, el diario por fecha y cuatro verificaciones de corte en el laboratorio privado.

## 18 de diciembre de 2026 · Rastreo causal de C2

[Informe de auditoría de C2](INFORME_AUDITORIA_C2.md). Los tres cruces
discrepantes (dos H1, uno M15) comparten la reapertura del 7 de abril.
El filtro cambia el nivel protegido que sigue defendiendo cada detector;
el cruce de precio fue visible y no equivale automáticamente a un BOS.
Cuatro comparaciones por caso, 171 pruebas locales. C2 sigue en laboratorio:
no se abrió OOS ni se desplegó. Solo se publica documentación.

## 18 de diciembre de 2026 | Respuestas sobre fractales y sesgo D1

[Informe y checklist de seguimiento](RESPUESTAS_AUDITORIA_FRACTAL_D1.md) y [259 dictámenes por cierre](Evidencias/dictamen_d1_259_cierres.csv), resultados derivados. Revisión independiente pendiente. No incluye velas originales ni datos reservados.

## 18 de diciembre de 2026 | HSI-01 disponible para revisión

[Auditoría de fuentes, checklist y pruebas sintéticas](MINI_CHECKLIST_HSI_BOS_CHOCH.md).
ICT3 se apoya en ICT2; Enterprise no se conectó al replay. HSI-01
cierra la auditoría, no valida el clasificador. Sin datos de mercado
brutos en esta entrega; la siguiente casilla es HSI-02.

## 18 de diciembre de 2026 · ICT4-D1-FRACTAL-01

[Comparación de fractales A–D](PLAN_FRACTAL_ESTRUCTURAL.md): foto 2024 y replay
EUR/USD 2025 en cuatro escalas. En D1: A 0, B 96, C 89, D 76 cierres con sesgo
direccional experimental de 259. C y D: 1 vela de latencia mediana; A y B: 2.
Comprobados 1.148 prefijos, 159 pruebas y causalidad del grafo en SQLite.
Hallazgo: 32 de 47 BOS de reapertura ya habían abierto más allá del nivel.
Calendario histórico del demo no acreditado; sin revisión ciega u OOS,
sin promoción, publicación de datos crudos ni cambios en producción.

## 18 de diciembre de 2026 · Continuación de variante C

[Iteración C2](PLAN_FRACTAL_ESTRUCTURAL.md) en el mismo replay 2025: una
reapertura que ya empieza al otro lado del nivel no confirma un BOS o CHoCH.
D1 quedó idéntico. BOS H4 67→66, H1 290→282 y M15 1.152→1.145.
163 pruebas y 574 prefijos. Pendiente revisión ciega de 30 casos y OOS;
sin producción, órdenes ni publicación de datos crudos.

## 18 de diciembre de 2026 · Revisión inicial del plan C2

Control local sellado de 30 casos: C2 separa 5 saltos, dos métodos aciertan
en 14, quedan 8 indeterminados y 3 cruces posteriores no reproducidos por C2
(vinculados a la misma reapertura). No se confunde cruce OHLC con BOS completo.
Restauración de SQLite y observador aislado verificados. 170 pruebas.
C2 sigue en laboratorio; el OOS, observación operativa y producción, intactos.

## 18 de diciembre de 2026 · Metodología causal, ciclo multisesión

[Plan y recibo del ciclo](PLAN_FRACTAL_ESTRUCTURAL.md). 52 grupos de reapertura;
C2 quitó 15 BOS de apertura adelantada y conservó 6 cruces al cierre.
Se explicaron 7 casos D1 inciertos y 96 transiciones pendientes. C3 no alteró
el sesgo diario en ninguno de los 259 cierres; no se promueve. 178 pruebas.
Pendiente etiquetado ciego independiente y validación reservada. Rama aislada,
sin promoción ni cambios al motor de producción.

## 18 de diciembre de 2026 · Objetivo 01 y revisión ciega ampliada

[Plan de lectura estructural](PLAN_FRACTAL_ESTRUCTURAL.md). Anotados 27 casos
sin ver las marcas del detector: 17 reaperturas del panel y 10 controles
negativos. C2 conserva los 4 cruces intravela que abrieron del lado previo
y no etiqueta los 10 saltos sin recruce; quedan 3 recruces de reapertura
que deben estudiarse aparte. No se exige una cuota de sesgo. Sin OOS,
despliegue ni modificación de main.

## 18 de diciembre de 2026 · C4: recruce de reapertura

Ajuste en el [Objetivo 01](PLAN_FRACTAL_ESTRUCTURAL.md): 3 recruces observados
frente a 20 saltos sin regreso. Los tres coinciden con la hoja ciega y
no se añade ninguna ruptura estructural. 88 cortes causales y 185 pruebas.
Solo rama de laboratorio; OOS, main y producción intactos.

## 18 de diciembre de 2026 · Protección en los tres recruces

[Plan del Objetivo 01](PLAN_FRACTAL_ESTRUCTURAL.md): H4 conserva el nivel
protegido; la continuación H1 de C ampliaría el rango protegido; el tercer
caso arranca en transición. Dos protecciones anteriores intactas incluso
para la mecha, 188 pruebas; ninguna ruptura nueva habilitada.

## 18 de diciembre de 2026 · Replicación del ancla intacta

[Objetivo 01](PLAN_FRACTAL_ESTRUCTURAL.md). En 68 observaciones de tres pares
de desarrollo, dos conservaron la protección: el H4 bajista conocido de
EUR/USD y uno M15 alcista nuevo de GBP/USD, en semanas diferentes.
No se replicó H4 en otra semana; no promover la señal. 191 pruebas.

## 18 de diciembre de 2026 · E04/E05/E06

El [Plan del Objetivo 01](PLAN_FRACTAL_ESTRUCTURAL.md) separa marcas
estructurales y admisión. Replay Fase 8: 32 escenarios, 22 toques, 7
confirmados, 19 invalidados y 6 sin evidencia. Retirar D1 no cambia
los 24.855 cortes; exigir sesgo alineado al nacimiento retendría solo
3 de 7 confirmaciones. El umbral C2 sigue congelado tras medir sensibilidad.
192 pruebas; sin publicar velas ni cambiar producción.

## 18 de diciembre de 2026 | E02: inventario cruzado M15/H4

La [lectura preliminar E02](PLAN_FRACTAL_ESTRUCTURAL.md#e02-inventario-de-contexto-entre-m15-y-h4-lectura-preliminar)
confirma 304 BOS M15 contra un H4 con proteccion intacta, y 29 avisos H4
tras un cierre propio al otro lado del ancla. Son recuentos del grafo C2
sellado, no etiquetas independientes ni oportunidades. Pendiente E07.

## 18 de diciembre de 2026 | Contraste independiente E02/E07

Preparadas 12 láminas ciegas EUR/USD, cuatro marcos al mismo corte,
plantilla de dictamen y clave separada. Los cuatro recuentos del otro
laboratorio coinciden con nuestro manifiesto; falta cotejar sus huellas y
recibir su lectura independiente. Sin acceso al tramo reservado.

## 18 de diciembre de 2026 | Datos del contraste verificados

Los cuatro CSV adjuntos coinciden byte a byte con los EUR/USD del ZIP de
Eva y su manifiesto. En 2025, las 7862 reconstrucciones OHLC comparables
coinciden; 162 no se juzgan por duración o cuadrícula. No se reetiquetó
ningún hueco ni se leyó el precio reservado. Dictamen independiente pendiente.

## 18 de diciembre de 2026 | Respuestas de auditoría fractal D1

Contestadas las dos listas de GPT, con ficha local de 259 cierres.
C2 marcó 89 con dirección y separó los 170 restantes: 67 rangos, 96
transiciones y siete incertidumbres. En el clasificador se observaron
32 niveles consumidos, 24 sin BOS en ese cierre. Agregados F-01 a F-05
al plan existente; ninguno se da por validado por este recuento.

## 18 de diciembre de 2026 | Revisión externa incorporada

Siete subchecks en el plan existente cruzan INV-01 a INV-10 con F-01 a F-05. Prioridad: conciliar la causa de los 24 niveles D1 consumidos sin BOS. Las dos memorias por marco y la separación entre sesgo, momentum, fase y protección son hipótesis de laboratorio.

## 18 de diciembre de 2026 | F-02a conciliado

Trazados 32 niveles consumidos D1: 8 BOS y 24 sin BOS, seis causas, 29 cortes reproducibles. Se aisló un consumo en hueco no verificado; impedirlo no cambió el grafo ni los 259 sesgos del desarrollo. Pendiente dictamen ciego F-02b.

## 18 de diciembre de 2026 | F-02b: contraste ciego listo

Conciliadas seis rachas de espera D1 (21 cierres, seis pivotes
distintos), un tramo de etiqueta RANGO (67 cierres) y cuatro de
TRANSITION (96 cierres). Las dos esperas de cinco cierres volvieron a
esperar una ruptura al confirmarse un pivote sustituto. Preparadas 84
fichas privadas, 85 comprobaciones por prefijo. Pendiente dictamen
independiente; ninguna etiqueta de mercado se declara validada.

## 18 de diciembre de 2026 | Rescate BOS anterior

ICT2 .ref reproducido como control causal en D1/H4/H1/M15, no como reemplazo. En D1 recupera 6 de 24 cruces con el mismo nivel. Clasificación sombra separa 3 internos candidatos, 4 avisos sobre protección, 3 cruces por otro pivote y 14 sin base suficiente. Pendientes dictamen independiente y grafo de doble alcance.

## 18 de diciembre de 2026 | HSI-01 auditado

ICT3 reutiliza ICT2; adaptar corte y ciclo POI. Enterprise no se activa: el pivote marca la fecha de origen, el detector indicado usa longitud en vez de ruptura y la memoria ve desenlaces posteriores. Dos controles causales y sus negativos verificados sobre la memoria ICT4. Sin datos reservados. Sigue HSI-02.

## 18 de diciembre de 2026 | Consolidación GitHub y HSI-02

El laboratorio pasó a GitHub main en 7adf21e sin conectar la lectura
experimental al escáner ni a la gráfica de producción. HSI-02 separa
2.016 cruces al cierre, 37 saltos y siete casos insuficientes entre
2.060 eventos C2 del desarrollo. Cinco controles específicos; sin OOS.
Sigue HSI-03, memorias interna y principal.

## 18 de diciembre de 2026 | HSI-03: doble memoria experimental

Restaurados 32882 cierres y 78 prefijos; 52 BOS internos y 15 avisos. Principal C2 intacta por construcción. D1 no formó un par suficiente; no se modifica el umbral. Sigue revisión ciega.

## 18 de diciembre de 2026 | Contraste ciego y paridad HSI

HSI-04: 84 fichas sin clave; 259 cierres preparados, sin dictamen.
HSI-05: 101 cortes y 20 clips verificados contra la ficha del candidato,
incluyendo nacimiento e invalidación de FVG en cuatro marcos y
lectura de DOM en Chromium. HSI-06: código para congelar el candidato
de desarrollo y mantener bloqueada la apertura de la reserva.

## 18 de diciembre de 2026 | Control de cola de pivotes D1

Filtrar antes de conservar dos pivotes recuperó dos pares completos en 39 cortes comparables; no produjo ningún BOS. Candidato y reserva intactos.

## 18 de diciembre de 2026 | HSI-04: revisión independiente preparada

Rubén coordina la entrega privada a GPT. Paquete sellado: 84 fichas,
259 prefijos D1 y contexto 2024, sin decisiones ni clave. Queda
pendiente el dictamen. Candidato congelado y reserva cerrada.

## 18 de diciembre de 2026 | HSI: dos escalas sin corredor previo

Reproducidas 84/84 etiquetas exploratorias y 259/259 estados del
revisor. Diferencia de hashes aclarada: manifiesto de integridad y
manifiesto de identidad. Dos variantes causales con diez BOS internos
cada una: las diez quedarían fuera por el corredor C2, sin acreditar
por ello que las rupturas fueran correctas. Se preserva el candidato
y la reserva; no se desbloquea la revisión final.

### 2026-12-18 · SLA D1, linaje inicial, base a2278804

Auditados cuatro BOS y un CHoCH comunes en el grafo C2 de solo lectura,
contexto 2024 y 259 cierres de desarrollo 2025. BOS: 0/4 coinciden en
protección y 0/4 en origen; fija conserva dos anclas y asigna dos,
desplazamiento asigna cuatro. CHoCH: 1/1 mismo origen y precio, diferente
confirmación. C2 no aportaba estado direccional a la apertura en los
cinco cortes. Los 40 cierres bajistas externos de desplazamiento
coinciden con transición interna; el árbol de causas para la variante
fija separa persistencia, falta de pivotes, geometría y discontinuidad.
Se mantiene autoridad externa indeterminada; no se certifica HSI.
Próxima prueba: origen del impulso, ruptura que respalda cada protección
y falsos cambios de autoridad bajo controles. Sin reserva, clave,
velas privadas publicadas ni cambios operativos.

### 2026-12-18 · SLA-04/05, trayectoria y ámbito D1, base edcbd0b

Reconstrucción causal de 259 cortes por método y verificación de 518
prefijos. Los cuatro BOS comunes comparan una protección situada antes
del pivote cruzado (fija) con una situada después (desplazamiento).
El CHoCH común rompe la protección interna, con padre intacto en
ambas lecturas. De diez BOS estrechos por método, solo 4 de la fija
y 1 del desplazamiento tienen suficiente evidencia de anidamiento.
La observación posterior termina en reapertura no certificada en los
31 registros de BOS; no se usó para clasificar al corte. Se verificaron
referencias temporales para alimentar SLA-09. Candidato congelado y
reserva intactos; no se creó el grafo de autoridad todavía.

### 2026-12-18 · MSG D1 y comparación SLA-08, base 2b3e7a6

Diario SQLite en solo adición, dos métodos en paralelo y 518
reconstrucciones causales verificadas. Primer visor D1 sin red,
inspector por corte, líneas BOS/CHoCH y navegación por cierre.
Demo sintética y caso privado comprobados en Chromium. No se
seleccionó ganador ni se abrió reserva, clave o producción.

### 2026-12-18 · MSG V2 D1, base 029656d

Reconstrucción tipada: 812/950 registros, 1.982 enlaces resueltos,
411 nulos explícitos, cero no nulos sin resolver. Se cotejaron 518
prefijos independientes y 518 lecturas tras reiniciar SQLite.
El archivo histórico permanece separado de las proyecciones que
consume el visor. Dashboard calculado en laboratorio; momento interno
significa dirección estructural, no un oscilador ni consejo de entrada.

### 2026-12-18 · Controles históricos en el mismo laboratorio

Base GitHub/Eva `dbb1ac1`: 219/219 en regresión inicial. Tras cotejar
las cinco rutas con `a2b6b7b`, se mantuvo la demo SQLite actual y se
adaptaron solo la proyección del contexto D1 y las fronteras
sintéticas UTC. Se reutilizan `expectativas.briefing`,
`proyeccion_visual.Projection` y `auditoria_piloto_sintetica.boundary`.
El control de visualización viejo no se reincorpora a producción.
Caso clave: un BOS previo a un hueco queda como referencia aun si
subsisten máximos/mínimos; el CHoCH pendiente no confirma giro.
Límites UTC sintéticos verificados hasta un microsegundo del fin,
sin arrastrar costos/resultados no elegibles. Pasaron 222 pruebas.
No se usó reserva ni se certificó tiempo histórico.
Demo sintetica EURUSD: 20.352 cierres M15, tres prefijos, reinicio y Chromium PASS; manifiesto exacto y mismo hash de replay a8d9f27b.

### 2026-12-18 · SLA-10/11, contraste D1 con base 89ca2ea

Se reusaron el diario SQLite, la proyección MSG V2, HSI-02 y el paquete
exploratorio HSI-04. Se verificaron 259 cierres de 2025 por método y
84 fichas por método, con 518 prefijos nuevos; los resultados de comparación
se calcularon después de construir los dictámenes de laboratorio.
Las protecciones externas activas coinciden en disponibilidad en cinco
cierres, nunca en pivote. La causa de los cinco BOS internos no
acreditados fue un padre en pausa por continuidad no verificada.
Los 26 cruces de cierre se separaron en 14 sin evento, dos sobre
otro pivote y diez sin alcance activo. Se mantiene la condición de
independencia para cerrar HSI-04 y las restricciones de HSI-06.
Regresion completa: 224 pruebas PASS. Recibo SLA10/11 SHA-256 58223950d69d894da15c7dcba933ab61b541d58f3666c8c159afd9baf053079e.

### 2026-12-18 · Ampliación de aceptación SLA-10/11/13/14

Base `c5c6801`: relectura de 259 cierres D1 de desarrollo por método
desde SQLite sellado de solo lectura; se reutilizaron el linaje y diario
MSG con validación de referencias. No se ejecutó una variante nueva ni
se alteró el resultado anterior. Ventanas fijas: cuatro suspensiones
externas y una reanudación. Desplazamiento: siete suspensiones externas
y ninguna reanudación. Las once suspensiones corresponden a reaperturas
semanales esperadas sin verificar, no a huecos desconocidos. En la
reanudación fija, el objetivo del BOS nació antes de la última pausa y
se confirmó después de la suspensión. La agrupación geométrica permite
unir fines de semana esperados; no es evidencia de continuidad del bróker.
Se añadió el contraste de recuperación al checklist y al plan maestro
existentes. Quedan pendientes la prueba comparativa de reglas, las 84
fichas, los controles simétricos, la paridad completa y el dictamen
independiente. Sin cambios en la clave, la reserva ni producción.

### 2026-12-18 · Contraste causal de origen posterior a la reapertura

Base `c4d7e10`. Se reusó el auditor SLA-10/11, el linaje, el diario y
la proyección MSG V2. El modo explícito `--compare-recovery` no cambia
la ruta por defecto. Al retener en pausa un objetivo del BOS anterior a
la última reapertura, la única reanudación fija queda excluida y tres
cierres cambian de elegibilidad externa. En desplazamiento no cambia
ningún cierre. Los cinco candidatos internos y las 84 fichas por método
no cambian. 518 prefijos del contraste y 226 pruebas PASS. No se ajustan
umbrales ni se usa el dictamen exploratorio como objetivo. El filtro
se conserva solo para comparar; falta evidencia afirmativa de recuperación,
revisión de invalidaciones y validación independiente.
Recibo agregado SHA-256: 6d260b2e1e3be8a320f43405521cb29b923c68d0465cc1bbf1464fc10bd4c83e.

### 2026-12-18 · Evidencia afirmativa e invalidación observada, base 0d9d50a

El auditor y diario MSG V2 se reutilizan con el modo opcional
`--compare-authority-proof`. El patrón posterior a la pausa requiere
objetivo nuevo, apoyo confirmado y velas consecutivas sin atravesar
la protección; no prueba el hueco. No pasó ninguna reactivación histórica
en 259 cierres por método. Desplazamiento registró dos invalidaciones
externas de niveles suspendidos, con cierre continuo y referencia causal
al pivote correcto. No hubo cruces de cierre contra niveles externos
suspendidos sin invalidación registrada en la muestra. Las tres
invalidaciones internas correspondían a alcance no acreditado.
Los cinco BOS internos y las 84 observaciones se mantienen. Controles
sintéticos simétricos, 228 pruebas y 518 prefijos PASS. Sin cambio de
la proyección vigente, el candidato, la clave o la reserva.
Recibo agregado SHA-256: 0042582b8e9e9189df6398327d535ab40e51f3521e3692a75dc518cf4ebef900.

### 2026-12-18 · Calendario y continuidad, base 38dee4f

54 bordes verificados en el eje del bróker contra aperturas M15
selladas; 52 semanales de 48 horas, Año Nuevo 26 horas y Navidad 24.
El horario general y los avisos públicos están enlazados en el
checklist, sin dar por certificado el servidor histórico. El contraste
`--compare-calendar` reutiliza MSG V2: 4→1 y 7→0 suspensiones en la
suposición semanal, respectivamente; los cinco padres quedarían activos
en ese escenario, no en el vigente. Se preservan la evidencia, las
abstenciones, el congelado, la clave y la reserva. La ejecución base
conserva su diario y su proyección sellada; el detalle queda privado.
229 pruebas aprobadas, 518 prefijos causales. Sin logs locales de MT5 de 2025 en la ubicación estándar consultada. Recibo privado SHA-256: b28823af86dacb77b9200221846e60da0ea6d28c9409d0e3149e7a51ae833238.

### 2026-12-18 · Cotejo multimarco y reloj histórico, base 409a613

Se trazaron 54 límites en D1/H4/H1/M15. Año Nuevo diferencia 24 horas
nominales en D1/H4 de 26 observadas por H1/M15. Los avisos fechados
de horario estadounidense aportan una hipótesis coherente de cambio
de reloj, no un calendario del servidor demo. El auditor archivó los
estados y cinco casos y construyó el diario MSG V2 de contraste privado.
Controles simétricos incluyen toque exacto, mecha y salto. No se tocó
la política oficial, el candidato, la clave ni los datos reservados.

### 2026-12-18 · Simetría y controles negativos, base 57061fa

La lectura fija tenía 190 alcistas brutos y ninguna bajista; sus
142 nuevas elegibilidades se concentran en tres pivotes. Treinta
cortes de dos máximos y mínimos descendentes no muestran un solo
cierre de ruptura bajista admisible. La inversión recíproca conserva
todas las identidades geométricas evaluadas al intercambiar dirección.
Se reexaminaron 38/24 conservaciones condicionales sin exceso del
nivel en las velas observadas. Se prepararon cinco controles sintéticos
por dirección para las cinco fichas, sin dictamen ni clave. Horario
histórico demo y revisión independiente pendientes; no se tocó reserva,
candidato, producción ni la política vigente.
231 pruebas, 518 prefijos por política y 518 lecturas tras reabrir SQLite. SHA-256 recibo privado: de40dfd50c1f7634bf77b65f7b0d7ea1e1875d003c031525c76512e40cdf2a77.

### 2026-12-18 · Linaje de 95 cierres de desacuerdo, base ee47e82

Se reusaron MSG V2, su diario SQLite y el auditor SLA-10/11. Se
aislaron siete pares únicos de pivotes y adquisiciones en 30 tramos
consecutivos. Los 95 cortes tienen objetivos de BOS distintos:
63 comparten sesgo alcista y 32 tienen sesgos opuestos. En 49,
el pivote de desplazamiento cae dentro del intervalo de precio del
BOS fijo; en cinco coincide exactamente con un nivel interno
acreditado por el método fijo. Esto acota el contraste de jerarquía,
pero no certifica la lectura de ninguno. Sin cambios de motor,
políticas, visor, candidato, clave o reserva.
Las cinco coincidencias interna/externa corresponden a dos pares de adquisiciones. 232 pruebas, 518 prefijos por politica y 518 reaperturas SQLite. Recibo privado SHA-256: 1ecf1cbc3a1b0f05f0bc606327a22340ebE3a910ec39cb6a0a5abBCf7d8b433a.

### 2026-12-18 · Contraste de parentesco causal, base 253d613

A la apertura y cierre del BOS se cotejaron los siete pares: dos
conflictos del mismo BOS por alcance (17 cierres agrupados), dos
encajes sin dictamen interno coincidente (29), dos trayectos que
no encajan (42) y un padre aún no disponible (7). En los dos
primeros, los dos detectores coinciden en origen, objetivo y tiempo;
no se introdujo adaptación de motor ni cambio de política. Las dos
fichas prioritarias siguen separadas del resultado de laboratorio.
Pendientes dictamen independiente y evaluación de una regla en D1.
233 pruebas y 518 prefijos por politica. Recibo privado SHA-256: 54f9a45c4fcd8e4825c595eed574232c16e74ab3dc989a85f8117fb48dae0a43.

### 2026-12-18 · Recepción verificable de las fichas prioritarias D1

ZIP privado de dos casos verificado contra la huella del paquete y el
manifiesto de miembros. Base analítica conservada en `5e12cb9`.
Se reutilizó el control de revisión HSI-04 para validar la plantilla
devuelta y sellarla sin abrir la clave ni comparar dictámenes.
Las pruebas usan únicamente una entrega sintética; no hay dictamen
real, cambios del motor ni certificación.

### 2026-12-18 · Dictamen exploratorio y cambio de alcance D1

Se contrastaron cuatro asignaciones de las dos fichas, sin sellar
como independiente el texto del revisor. La ruptura local citada
del 2 de junio no acredita un BOS; el cruce admisible quedó
disponible el 6. En el corte del 13 se observó un nuevo otorgamiento
externo de ventanas fijas sobre el mismo pivote previamente interno
no activo, y otro otorgamiento de desplazamiento con objetivo y
protección distintos. No se generaliza desde un caso ni se cambia
el motor, la política o la reserva.

### 2026-12-18 · Ampliación histórica ForexClub demo, antes de la reserva

El auditor de backtesting existente prepara series privadas con
volumen, límite por fecha, validación OHLC, deduplicación estricta
y recibo verificable. Los cinco símbolos exactos se confirmaron sin
activar visibilidad ni alterar la cuenta. La ampliación es un archivo
de laboratorio separado de la fuente D1 sellada y de la reserva 2026.


### 2026-12-18 | Recuperación del histórico por fechas y dependencias D1

La consulta por cantidad para USDJPY D1 excedió el tiempo de espera.
La consulta por fechas recuperó 21 velas en 1,5 s desde el 2 hasta el 31
de diciembre de 2025. Los 12 tramos faltantes arrancaron sin volver a
descargar las ocho series iniciales. Se guardan puntos de control por
símbolo y marco, límites exclusivos antes de 2026, tiempos de cada
intento y reintentos acotados en procesos separados del terminal.
No se atribuye la causa interna de la demora al proveedor. La verificación
inicial de desarrollo pasó 235 pruebas. Los archivos y recibos de
ForexClub se mantienen privados.

En paralelo, la ablación causal de reaperturas retiró un permiso a la vez
entre el otorgamiento del padre fijo y el corte de cada BOS coincidente.
En los dos casos prioritarios retiradas de 9/9 y 16/17 fronteras,
respectivamente, dejaron el padre suspendido y el pivote interno en
UNKNOWN sin cambiar su geometría. Esto acota el problema de calendario,
no acredita la política alternativa. No se tocó la reserva ni la clave.

### 2026-12-18 | Corte de verificación de la ingesta de cinco pares

El corte de cobertura inicial validó 20/20 series (306.588 velas)
contra archivos y recibos privados, incluidos los ocho archivos de
referencia sin perder filas. En 60.786 ventanas completas de agregación
D1/H4, H4/H1 y H1/M15 no hubo discrepancias OHLC. Los intervalos sin
cobertura completa se contabilizan aparte; su origen no se infiere del
tamaño del hueco. La primera ampliación D1 recuperó años adicionales
partiendo del punto de control, con límite antiguo corroborado para el
terminal; los otros intentos de ampliación siguen abiertos. Las fechas
están en el eje del bróker, no implican UTC histórico certificado.

### 2026-12-18 | Seguimiento de ampliacion de las 20 series

Corte 17:28 Ecuador: 555.829 velas verificadas; 107.659 agregaciones
OHLC completas comparadas sin discrepancias. USDJPY corroboró la cota
del terminal en D1, H4, H1 y M15. AUDUSD D1 conservó su tramo inicial
tras cuatro timeouts de 22 s; se continuó con los demás marcos sin
interpretar la demora como ausencia de histórico. Se conserva el
manifiesto privado con fechas, hashes, cobertura y huecos nominales.
La ingesta sigue activa; no hay certificación de cobertura máxima
del bróker ni modificación de la reserva.

### 2026-12-18 | Avance AUDUSD: H1 y M15 corroborados

20 series auditadas con 724.829 velas, antes del corte de la reserva.
En 148.975 agregaciones con cobertura completa no hubo diferencias
OHLC. AUDUSD H1/M15 llegaron a la cota antigua observada del terminal;
H4 se amplió pero sigue con cota sin verificar, y D1 mantiene el tramo
inicial por timeout. El lector continúa con EURGBP. No se infiere
el calendario del proveedor a partir de huecos nominales.

### 2026-12-18 | Cierre de cobertura y replay D1 en cinco pares

ForexClub demo: 1.104.908 velas en 20 series, con SHA-256 por archivo,
recibos, extremos temporales y huecos nominales en manifiesto privado.
Todas terminan el 31-dic-2025 en eje del bróker.

| Par | D1 (velas · primera fecha) | H4 | H1 | M15 |
| --- | --- | --- | --- | --- |
| USDJPY | 9.421 · 1989-10-16 | 44.434 · 1989-10-16 | 93.978 · 2010-11-05 | 75.927 · 2022-12-09 |
| AUDUSD | 7.018 · 1999-01-04 | 42.021 · 1999-01-04 | 93.978 · 2010-11-05 | 75.918 · 2022-12-09 |
| EURGBP | 7.018 · 1999-01-04 | 42.033 · 1999-01-04 | 93.978 · 2010-11-05 | 75.914 · 2022-12-09 |
| EURUSD | 7.295 · 1997-12-11 | 42.312 · 1997-12-11 | 94.002 · 2010-11-04 * | 75.915 · 2022-12-09 |
| GBPUSD | 9.420 · 1989-10-18 | 44.432 · 1989-10-18 | 93.978 · 2010-11-05 | 75.916 · 2022-12-09 |

* EURUSD H1: tres verificaciones por cursor devolvieron error MT5 -1;
  no se pudo corroborar el límite. Las otras 19 son cotas observadas en
  el terminal, no límites del archivo del proveedor. Véase
  [referencia de MetaQuotes](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesrange_py).
  En 235.509 intersecciones completas no hubo diferencias OHLC;
  17.396 intersecciones no completas quedaron separadas. Sin imputación.

EURUSD contiene 275 registros pre-1999 en D1 y 275 en H4; EURGBP
no devolvió ninguno. Los tramos EURUSD se preservan como procedencia
no acreditada y se excluyen de replay. El [BCE](https://www.ecb.europa.eu/pub/pdf/mobu/mb199901en.pdf#page=17)
documenta la referencia ECU/euro y el inicio de negociación en enero
de 1999. No se ha probado si ForexClub usó ECU, una reconstrucción u
otra fuente anterior. No se infiere el origen por volumen o coincidencia.

Replay D1 de desarrollo 2012–2018: 9.085 cortes de cinco pares, con
2011 solo como contexto. Pasaron 80 verificaciones causales por prefijo
(4 por par, método y política); 2.442 eventos de estructura y autoridad
tuvieron contraparte recíproca exacta en tipo/sentido/instante/alcance.
No hubo un ascenso desde una protección interna previamente activa entre
225 otorgamientos externos tras BOS; no se acredita una regla de ascenso.
La prueba que exige evidencia nueva descartó las 12 reactivaciones
externas que aceptaba la comparadora, sin demostrar que fueran falsas.
Persistencia MSG separada por símbolo; no se abrió validación ni 2026.

Control EURUSD 2025 sellado: 1.554/1.554 prefijos idénticos bajo tres
políticas. Habilitar únicamente las 9 fronteras decisivas de junio o las
16 de octubre recupera cada autoridad; cualquier prefijo acumulativo
incompleto no. La del 17-jun es control no determinante. El BOS superior
del 13-jun es un otorgamiento externo nuevo, no un ascenso desde un
nivel interno activo. La reactivación del 26-jun no pasa el criterio de
objetivo nuevo. Las invalidaciones se conservaron en las tres políticas
(2 fijo / 3 desplazamiento). No se promovió calendario ni candidato.

Reproducción: función `replay_five_development` del diario existente
`grafo_estructural_msg.py`, con manifiesto local verificado y destino
privado. Regresión de repositorio: 236 pruebas aprobadas. Control de
reapertura: `journal(..., preserve_on_pause=gate_filter)` sobre los
prefijos D1 sellados y evidencia M15 truncada al mismo corte; comparar
con conservadora y `resume_evidence=proof_gate(rows)`.

### 2026-12-18 | Continuidad de hasta 96 horas (solo laboratorio)

Se mide el tiempo ausente desde el fin nominal de la vela anterior
hasta la siguiente apertura observada. El límite de 96 h es inclusivo;
una separación irregular inferior a una vela no se da por tolerada.
El diario conserva el contexto, los niveles y su autoridad si la apertura
y el cierre siguiente no cruzan la protección. Si la comprometen,
suspende la autoridad para reevaluarla, sin inventar BOS/CHoCH. Una
mecha sola no basta. Si faltan más de 96 h se separa el segmento. La
causa se registra como no verificada; no se generan velas ni se modifica
el histórico de eventos FVG o liquidez. Esta comparación solo actúa en D1.

Los 134 huecos cortos reconsultados devolvieron ambas velas vecinas y
ninguna interior. En las 20 series del manifiesto, 1.104.908 velas,
no se hallaron intervalos ausentes superiores a 96 h bajo esta fórmula.
No certifica calendario ni máximo archivístico; EURUSD H1 sin cota
antigua sigue siendo una limitación distinta.

| Detector | Sesgo direccional | Autoridad externa activa | BOS interno+externo | CHoCH interno+externo |
| --- | ---: | ---: | ---: | ---: |
| Ventanas fijas | 3.088 → 3.275 | 253 → 2.943 | 307 → 303 | 101 → 94 |
| Desplazamiento | 3.401 → 3.190 | 335 → 3.064 | 381 → 378 | 121 → 117 |

Denominador: 9.085 cortes por detector en 2012–2018, contexto 2011.
Hubo 1.850 interrupciones toleradas contadas por instrumentos (las
mismas para ambos detectores). Se conservaron 593/618 autoridades
(fijo/desplazamiento); 8/12 se suspendieron por protección comprometida.
No se emitió ninguna ruptura en velas de reapertura; simetría:
974/1.227 eventos recíprocos respectivamente, cero sin contraparte.
40 prefijos independientes del candidato coinciden con su historial
truncado; 237 pruebas aprobadas.

Fichas EURUSD D1 6-jun y 9-oct 2025: los 12 contrastes por prefijo
de los dos métodos y tres políticas coincidieron. El calendario de
fines de semana activaba ambas autoridades fijas; la regla de 96 h
no reprodujo esa activación: externo invalidado por CHoCH propio
anterior ya en el tramo de contexto (7-oct-2024, corte continuo),
interno indeterminado. Desplazamiento mantuvo el externo activo
y el interno indeterminado/invalidado respectivamente. El incremento
de autoridad se compara, no se interpreta como precisión.

Recibos privados de desarrollo/fichas+intervalos:
`72c71aa5197bc315a176efbc1640464577eb0bfc9565deadf083ec504e5e458e` /
`87a4aff34fd3a57ed3c34900a2629f1936fd821066a8c23cc476e63a2de1aad6`.
Reproducción: `replay_five_development(..., compare_96h=True)` y
`journal(..., tolerate_96h=True)`, frente a los mismos datos y opciones
sin la regla. Validación 2019–2023 y reserva 2026 cerradas. No despliegue.

### 2026-12-18 | Autoridad y sesgo D1 por episodios comparables

Mismos 9.085 cierres (2012–2018, cinco pares) por detector y política.
Los episodios son secuencias contiguas en el orden de velas observadas
con la misma identidad de autoridad comparada y estados de sesgo.
Cada fila privada retiene asignación, BOS, objetivo, protección,
momentum interno y fase. No se cuentan cierres repetidos como nuevas
rupturas ni como dictámenes independientes.

| Detector | Ganó dirección | Perdió dirección | Saldo | Episodios ganados / perdidos |
| --- | ---: | ---: | ---: | ---: |
| Fijo | 859 | 672 | +187 | 33 / 43 |
| Desplazamiento | 656 | 867 | −211 | 32 / 76 |

Cero cortes con autoridad externa activa y sesgo bruto no direccional
en cualquiera de las dos políticas. La diferencia proviene de retener
más autoridad sobre dirección que el comparador ya tenía: 1.899
de 2.738 cierres con autoridad nuevamente activa (fijo), y 2.178 de
2.808 (desplazamiento), mantuvieron el mismo sesgo direccional. Los
867 desplazamientos perdidos están en transición; 764 siguen a CHoCH
externo y 103 a un borde/reapertura según el evento del inicio de la
transición. AUDUSD explica −275 netos; GBPUSD compensa +140. Es una
atribución del diario, no causalidad validada con etiquetas externas.

Ganancias fijas: 782/859 con autoridad activa del mismo lado, protección
respetada y vínculo causal al BOS; 53 con autoridad indeterminada y 24
suspendida no acreditan dirección. Para desplazamiento 626/656 están
respaldadas por su propio grafo, 30 indeterminadas. Ninguna es validación
independiente. El panel privado compara los mismos cortes para los cinco
pares con el visor existente; no se subieron velas a GitHub.

Control EURUSD: vela que abrió 4-oct-2024 y quedó disponible en el corte
7-oct cruza su protección al cierre desde el lado válido. El ingreso
3→4-oct era continuo y el nivel se conocía al abrir. Ambas políticas
invalidan el fijo; no se confirma reversión por CHoCH solo. Ninguna
protección invalidada recobró autoridad en los cuatro diarios del
control, ni en los veinte diarios de desarrollo comparados. El
contrafactual localizado permitió reconfirmación original después de
esa advertencia solo con pivotes nuevos y BOS posterior: tres nuevas
asignaciones fijas, ninguna reusó la protección invalidada (10 prefijos).
Hipótesis, no promoción ni ajuste sobre resultados reservados.

Reproducción: `replay_five_development(..., compare_96h=True, audit_episodes=True)`.
Recibo agregado SHA-256: `b16bbbae979c69586676d971ee647c64a6dcbfc1a090f730ff340e24571db3fe`.
238 pruebas aprobadas, incluidas las 237 anteriores.

### Verificación adicional del paquete y desacuerdos de dirección

El ZIP privado entregado contiene ambos archivos por par. Para cada
detector, los cortes y las velas OHLC son idénticos entre políticas,
y hay diferencias en los estados que muestra el visor. No es un
paquete ciego y no sustituye el dictamen independiente.

En las filas pareadas, se contabilizaron aparte cambios directos
alcista↔bajista, que no modifican el total direccional: 59 fijo
(45 alcista→bajista, 14 inversos) y 11 desplazamiento (2 y 9).
La regla de 96 h no vuelve equivalentes las direcciones de ambas
políticas. Para la revisión ciega, muestrear esos cambios, ganancias
sin autoridad acreditada y casos negativos, de forma separada de
los ejemplos diagnósticos. Sin tocar la validación ni 2026.

### Paquete privado para revisión independiente D1

Se prepararon 27 fichas causales de desarrollo en los cinco pares:
4 cambios directos de dirección, 3 ganancias sin autoridad, 5 pérdidas
hacia transición, 5 retrocesos compatibles y 10 controles. Se eligió
un corte mediano por estrato y símbolo donde existían casos distintos;
la mezcla no representa frecuencias de mercado. Se anonimizaron las
fichas, se limitó cada prefijo a su corte y se verificó el ZIP. No
contiene dictámenes del motor, tabla de selección ni datos reservados.
SHA-256 del paquete: `c4cb53a866a372c576aa4bcb939bbd6a4940c75429d6cf5bf4f321aa21f5493e`.
La entrega al dueño no sustituye el dictamen independiente firmado.

### 2026-12-18 | Acreditación separada y autoridad ascendente

Los 107 cierres direccionales ganados sin respaldo se agrupan en cuatro
episodios. Los cuatro empezaron con BOS externo observado en cierre
continuo, pero sin alcance reconocido: el origen del movimiento
ya había sido atravesado por mecha antes del BOS
(`ORIGIN_WICK_BREACHED_BEFORE_BOS`).

| Par / método | Inicio disponible, eje bróker | Cierres | Estado |
| --- | --- | ---: | --- |
| AUDUSD / desplazamiento | 12-oct-2015 | 30 | Indeterminado |
| AUDUSD / fijo | 23-ene-2015 | 31 | Indeterminado |
| EURUSD / fijo | 14-nov-2016 | 24 | Suspendido |
| USDJPY / fijo | 10-nov-2016 | 22 | Indeterminado |

No se eliminan las observaciones ni se fuerza un sentido: MSG V2 muestra
por separado dirección recordada, sesgo acreditado en el laboratorio,
estructura interna, último impulso interno observado, fase y protección.
El sesgo acreditado exige autoridad externa activa, BOS causal enlazado,
dirección compatible y protección respetada al cierre. La lectura del
impulso interno refleja un evento previo; no garantiza que siga vigente.
Comprobada paridad entre la auditoría y la proyección en 36.340
combinaciones corte–detector–política, con 9.085 cortes por combinación.
Las 238 pruebas previas más una prueba de la distinción: 239 aprobadas.
No se cambió la lógica de detección ni la referencia conservadora.

En desarrollo, el control de ascenso encontró con 96 h cuatro
candidatos en los que el mismo nivel interno era activo al abrir y
el BOS externo posterior superó el objetivo interno. Conservadora:
0/90 fijo, 0/135 desplazamiento; 96 h: 3/94 fijo, 1/118 desplazamiento.
Al congelar también el objetivo del padre en el corte de origen,
solo tres pasan: el cuarto supera el objetivo actualizado pero no
el original. Mantener como contraste, no activar una promoción.
No sustituir la prueba de ascenso desde autoridad interna activa por
la de reactivación tras pausa: son estados de origen distintos.

Se preparó un anexo ciego de ocho fichas con casos y controles;
el ZIP no lleva etiquetas, veredictos ni claves y no contiene
velas posteriores al corte de cada ficha. SHA-256:
`a068c1ab2f045c979ce65840686760ad61527ef527cafefedaba78a293240874`.
Usar junto al paquete previo de 27, no como sustituto de la revisión
independiente. Validación 2019–2023 y reserva 2026 siguen cerradas.

### 2026-12-18 | Revisión local de ascenso fractal y barridos

Ocho prefijos verificados desde las velas de Eva y el grafo MSG V2,
sin abrir el ZIP de revisión. Se compararon por separado el objetivo
superior, el objetivo interno, la protección y el límite original
del padre, conocidos antes de abrir la vela que se está juzgando.

Cuatro casos cumplen la regla de mismo pivote interno activo, mismo
padre vigente y BOS continuo propio que supera el objetivo interno.
Tres también cierran más allá del límite original del padre y su
objetivo superior alcanza ese límite. En el caso fronterizo la misma
vela rompe al cierre el objetivo superior vigente, pero en el límite
original deja una mecha y vuelve: barrido en ese nivel, no confirmación
de ascenso bajo el criterio estricto. Los otros cuatro son asignaciones
externas sin ascenso con esta rúbrica; uno tiene mechas en niveles
relacionados pero no cumple el estado de autoridad anterior.

Solo uno de los cuatro candidatos tuvo un barrido previo del mismo
objetivo superior. No exigirlo como condición ni usar un barrido
aislado como confirmación: muestra seleccionada, no estimación de
frecuencia. `WICK_CROSS` es evidencia OHLC descriptiva, no certifica
posiciones, órdenes o liquidez ejecutada. Los saltos de apertura
se mantuvieron fuera de confirmación.

Reproducción con `hierarchy_liquidity_case(rows, snaps, method, scale)`
sobre prefijos locales, sin modificar el comparador ni el detector.
Recibo privado SHA-256
`c51ae3d3b07a6f76d9db8bb142242efd36a6067949eedf908815b69406859a90`.
240 pruebas aprobadas; añadido el espejo alcista/bajista de la misma
vela que rompe un objetivo y solo barre el otro. No es revisión
independiente y no modifica los paquetes ciegos ni la validación.

### Lectura ciega interna y puerta de congelamiento D1

Una lectura separada, sin acceso a los veredictos del motor, cerró las
ocho fichas de jerarquía: tres ascensos de escala local, una nueva
asignación y cuatro abstenciones. No es el dictamen externo exigido.
Cotejo posterior local: dos de los tres candidatos técnicos estrictos
recibieron lectura de ascenso, aunque en uno no se identificó el cap
original. El tercero quedó indeterminado al usar un padre de otra
escala. Un control que el lector clasificó como ascenso no tenía
autoridad interna activa; además, el pivote identificado por el
lector no era el que llevaba el diario. No ajustar el motor para
resolver diferencias de escala con una sola ficha.

Se incorpora `lock-episodes` en la herramienta existente de revisión.
Comprueba los paquetes emitidos, las decisiones de todos los casos
y la ausencia de tiempo futuro; guarda un recibo sin sobreescribir.
Distingue lectura interna de una entrega externa declarada y no
concede por sí solo aprobación de independencia, congelamiento ni
validación. Dos pruebas sintéticas nuevas: 242 aprobadas. Se dejó
el plan de congelamiento listo, sin elegir ni activar una regla.

### Cotejo de las 27 fichas de fases, sin certificar

Lectura técnica ciega interna separada de la implementación, cerrada antes
del cotejo. Comparación de dirección categórica contra sesgo acreditado
del candidato: 6 coincidencias direccionales, 2 direcciones opuestas,
9 solo direccionales para el lector, 6 solo acreditadas en el grafo
y 4 sin dirección en ambos. La selección es diagnóstica, no frecuencia
poblacional. En los dos desacuerdos opuestos el lector vio reversión
bajista, mientras la variante 96 h conservaba protección externa alcista
activa con impulso interno bajista. La conservadora acredita bajista en
uno y suspende la autoridad alcista en el otro. Esto delimita la pregunta
de padre/escala y no justifica cambiar una regla por conteo.

El candado acepta anotaciones estructuradas de protección con precio
y confirmación causal hasta el corte, sin forzar un valor cuando es nulo.
242 pruebas aprobadas; ambas lecturas internas se mantienen separadas
del dictamen externo exigido. Congelamiento, 2019–2023 y 2026 cerrados.


## 18-dic-2026 | Adjudicación focalizada D1
Dos casos revisados con MSG V2 en Eva y datos previos a cada corte; se preservan los 15 asimétricos. GBPUSD: continuidad cambia la escala del BOS; no promueve el protector interno. EURGBP: nivel local roto, pero no el protector exterior; la política conservadora suspende sin acreditar reversión. Espejo de desplazamiento invierte las direcciones, sin ascensos. 244 pruebas; sin cambios al motor y sin abrir reservas. Paquete privado no ciego; no sustituye una evaluación externa.


## 18-dic-2026 | Transferencia de autoridad D1
Base dce418f. Seis sustituciones en el mismo sentido con ancla anterior intacta bajo 96 h; tres ascensos estrictos, uno parcial y dos sustituciones sin ascenso. Las inversiones vistas con invalidación previa o con política conservadora no prueban un giro con autoridad antigua activa. Se mantienen motor, caso ciego y reserva sin cambios.


## 18-dic-2026 | Emisión ciega unificada
Base 02a8e69. 43 fichas con OHLC causal, 35 originales y 8 adicionales no usados en los paquetes originales. Clave externa al ZIP; predicciones excluidas. 248 pruebas, incluidas las 246 anteriores. No se genera dictamen ni se abre la validación.


## 18-dic-2026 | Primer dictamen externo D1
Original intacto, hash verificado. 43 fichas y cuatro variantes contrastadas. Se documentan discrepancias de causalidad y de alcance, se conservan resultados privados y se prepara aclaración neutra. 251 pruebas; reservas cerradas.


## 18-dic-2026 | Adjudicación de aclaración D1
43 explicaciones revisadas, etiquetas conservadas. 21 confirmaciones verificadas; 20 cruces de cuerpo y un salto. Definición del revisor de «reversión» normalizada como pérdida sin nueva autoridad. Trece ascensos auditados sin prueba estricta al nivel y momento alegados. 253 pruebas; no se congela ni se abre validación.


## Contraste ciego acotado tras la aclaración
Cuatro fichas respondidas. No se compartieron salidas del motor. Se registraron diferencias de identidad, escala y fecha del evento. No se abrió la ventana de validación ni se cambió el motor.


## 18-dic-2026 | Cierre experimental de ascenso
Reproducción dirigida de cuatro fichas sin defecto de implementación demostrado. Dos ascensos estrictos de laboratorio y dos controles. No se registra dictamen favorable, no se cambia el candidato y siguen cerradas ambas particiones.


### 2026-12-19: evidencia auxiliar para la revisión focal D1

El dictamen focal de Grok dejó cuatro casos indeterminados; sus rangos coinciden con la ventana visual de 120 velas, no con el histórico completo. El nuevo ZIP privado añade 741 candidatos geométricos 3+3 y 12.246 interacciones, sobre 4.027 velas de desarrollo. Se verificaron 32 prefijos de la exportación completa, igualdad byte a byte y 254 pruebas. No incluye roles, claves ni conclusiones del motor. No se modificó D1 ni se contactó a Grok otra vez. Aceptación independiente pendiente; 2019–2023 y 2026 sellados.

Reproducción: `python -B -X utf8 10_LABORATORIO/Experimentos/preparar_aceptacion_d1.py --neutral-focal ZIP_FOCAL_PRIVADO ZIP_NUEVO_PRIVADO`.


### 2026-12-19: procedencia del dictamen focal D1

`REVIEW_NOT_ACCEPTABLE — PACKAGE_PROVENANCE_MISMATCH`. Copia de recepción preservada byte a byte en Eva (5.732 bytes; SHA-256 `9ec86e7711392c123079bbd64bc18cbbc4ceabdda78d2668543a07dbcbda2a5e`). El hash comunicado, ausente del TXT recibido, `fae03c8492988e07b4a8acd6874a7978f0e2c99718f885998e6a79bc581618d3`, coincide con el manifiesto del ZIP focal anterior; no con `b205f63fe1af3416bd1463fcf7a166e57c910f592f51934632bdff2f945b2cdb` del export neutral. Ambos ZIP y los hashes por miembro son válidos. Las cuatro fichas y sus cortes se conciliaron con la clave privada y el paquete original; los cuatro rangos citados coinciden con la vista de 120 velas de ambos paquetes, no permiten distinguirlos solos. El dictamen no contiene evidencia verificable de acceso a los 741 pivotes y 12.246 interacciones; no se acredita un defecto de empaquetado ni del motor. Recibo en la carpeta privada del dictamen. Sin nueva llamada a Grok, regeneración, replay ni apertura de reservas.


### 2026-12-19: preparación técnica D1 → H4

- [x] Reutilización: `fractal_estructural.detect/run_frame` recibe cadencia y escala; comprobado con D1 (86.400 s) y H4 (14.400 s) en 32 prefijos sintéticos. El grafo anterior registra escalas separadas por marco; no constituyen parámetros H4 aprobados.
- [x] En el grafo multitemporal existente de EUR/USD 2024–2025, cotejado con su recibo, se verificaron 3.107 enlaces H4→D1 por variante C/C2 (6.214). Ninguna referencia futura u obsoleta al cierre. En 518 casos por variante ambos marcos cierran juntos: la nueva foto D1 está disponible al cerrar H4, no al abrir esa vela. No usar el enlace de cierre para simular decisiones al abrir.
- [x] Ruta del simulador identificada: reutilizar `Fase8/expectativas.contexto_diario` para diferenciar referencia y sesgo acreditado, y `replay_paridad_hsi05.projection` para mostrar solo marcas conocidas al corte. No trasplantar etiquetas ni recalcular el sesgo en el visor.
- [ ] MSG V2 actual: `audit()` carga D1 y `persist_frames` separa por método y corte, no por temporalidad. Antes de juntar las dos historias en un visor, separar la identidad por símbolo, marco, método y corte, y demostrar convivencia en un corte compartido sin mezclar estados. El grafo histórico multitemporal no certifica esta función de MSG V2.
- [ ] En laboratorio, integrar un punto de consulta explícito (apertura o cierre) y un contrato con sesgo acreditado, impulso, protección, objetivo, BOS/CHoCH, transición y referencias causales; estado sin evidencia cuando falte un campo. No usar el contexto D1 para forzar la dirección de H4.
- [ ] Activación y certificación H4: fuera de alcance. No promover la metodología D1 ni usar su autoridad como requisito operativo mientras falte la aceptación independiente. Reservas 2019–2023 y 2026 selladas. Sin órdenes ni producción.

### 2026-12-19: Fases 0 y 1 de H4

Inventario y baseline D1 verificados. En H4, 1.558 cierres de 2024 para la escala, 1.554 de 2025 para desarrollo, 100 prefijos A/B/C/D reproducibles. En C y D todos los movimientos cruzaron el umbral de candidato externo: no convierte esos movimientos en autoridad. Quedan contención y fase estructural. Recibo privado sin órdenes, activación ni reservas abiertas.


### 2026-12-19: ciclo causal de fractales H4

**Recibo local final:** 1.558 cierres de contexto 2024 y 1.554 de desarrollo 2025; 6.216 comparaciones exhaustivas de prefijo en las cuatro variantes, cero diferencias. SQLite MSG V2 reabierto y comparado en sus 12.448 cortes; sin referencias sin resolver. 257 pruebas locales; Chromium 9 H4 y 25 D1. Salidas D1 A/B/C/D/C2/C3 idénticas al baseline. Replay privado SHA-256: `064d62daa8dc44dcb339dffd8fb43b165083280f5e13fa3e84f94a0948683b78`. D5 sigue abierta; no se inició otro objetivo H4.

Se preservan las velas, el replay y el SQLite en Eva. Fallos de desarrollo corregidos: cierre explícito de la conexión SQLite del fixture Windows y extensión del enum del esquema MSG V2; no se ajustaron detectores por cantidad de señales. El paquete se detiene en la revisión independiente D5.


## 19 de diciembre de 2026 | D5 H4 reproducida en sesión separada

Se abrió una sesión temporal de ChatGPT en modo **Sin personalización**, sin memoria ni informes previos. La primera revisión fue estática: el entorno no resolvió GitHub. En la misma sesión se entregó una copia de 101 archivos Python públicos del commit `c0c5fc5d51b711df986b49a7250ce5ab3f08b400`, sin OHLC, claves ni resultados. El revisor calculó el SHA-256 del ZIP `8e10f29af2d37e1251bd744db148b22e7e9d9512942aa6be33b7af0ed4108890`; en Eva se cotejó cada miembro contra el objeto Git de origen. Dio **REPRODUCED — PASS en el alcance ensayado** desde Linux / Python 3.13.5: 14/14 pruebas de la suite focal, dos contrapruebas de diseño propio, 20/20 prefijos propios y cuatro reaperturas de SQLite.

Comando: `python -B -X utf8 -m unittest discover -s 11_CALIDAD_AUDITORIA/Pruebas_Unitarias -p test_fractal_estructural.py -v`. Controles nuevos: huecos de 345599/345600/345601 segundos; y velas sintéticas con cierres 90, 91, 92, 93, 94, 99, 111. Manteniendo el objetivo en 110, conocerlo únicamente al cierre de 100800 produjo cero BOS; conocerlo desde la apertura 86400 produjo uno. Eva reprodujo ese mismo par de resultados. El dictamen no reejecutó los 6.216 prefijos históricos, no diseñó un CHoCH exclusivo ni un empate adicional en A/B, y no simuló un cierre abrupto de SQLite. La revisión separada cubre el paquete sintético de D5, no certifica el mercado, la jerarquía H4 ni D1. Recibo privado SHA-256 `ee89c720639c1d7b32f023fba0c9080af82560730b8a6266d94b9799dfda25ad`. Reservas selladas; sin siguiente objetivo, producción u órdenes.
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


## 2026-12-19 — Apertura de Fase 4 H4 y ejecución continua

Rubén autoriza encadenar fases 4–9 al pasar sus controles internos. Las revisiones independientes restantes quedan pendientes hasta el paquete consolidado de Fase 10. Base A09: `d7cba2a`. Se reutiliza Fase 3 para autoridad y MSG V2 para evidencia. No se modifican D1, reservas ni producción.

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

### Fase 5 — Cierre técnico interno de MSG V2 (19-dic-2026)

**G01–G05 verificados internamente.** Base de Fase 4 `36dba1a505b74cf71224b27ba3df4cfdf36b68aa`; código `fcc5bbc2de2c9a006a1e97b7feb6ee08215cb997`. Se reutilizan visor, esquema y SQLite, sin alterar los 12.448 cuadros históricos de Fase 4: mismo SHA-256 de la base `20ed13922a6a5a24ab619e999f3626ee93f50790c09d611dd0e37264b370a86e`. Se reconstruyó la lectura desde nodos y enlaces sin confiar en el tablero; 116 prefijos OHLC recalculados. El navegador dibujó los dos sentidos: 44 cortes, 88 visitas, 704 comprobaciones de tablero y 28 comprobaciones del inspector (vela causal o lectura previa).

272/272 regresiones. Verificación interna del Espía: 30 cortes sintéticos en dos sentidos; encontró y confirmó correcciones para referencias con tipo no válido, momentum o fase inválida, conflicto inconsistente y lectura ausente al iniciar o cambiar autoridad. Se rechaza apuntar a un protector desactualizado o falsear la dirección acreditada. La paridad valida datos, no la exactitud metodológica del momentum. La conexión real a D1 queda en su fase existente (7); no se inventó un enlace ni se cambió D1.

Recibos histórico `63ad95af9c67a1885d1ce9606cb167482f902400c2496ee89915a22bd635ccbf` y Chrome `165962be3dbf343056f2d244d3d6029ea21dc24ad3f29710d8eac99a4d18d66d`. Graphify offline de código: 1639 nodos, 5058 enlaces en JSON, SHA-256 `5e34384a016d63cc19e885579319c1095e0270be3c9d8a7c73378fa22f70b902`. Reproducción con los comandos `--reading` de Fase 4 en directorios nuevos. Sigue Fase 6. La aceptación independiente sigue diferida al paquete final. Reservas cerradas. Sin producción, órdenes ni publicación de datos privados.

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

### Fase 8 — Cierre técnico interno del replay consolidado (19-dic-2026)

**R01–R03 verificados internamente.** Base `4b4702c57381e0b3b78138cc3295080209199fef`, código `3e5ee241d506d24bf4d457bb4fa5de5585345e69`. Ningún modelo ni dato se modificó. Se reutilizan 12.448 cortes reabiertos desde SQLite y 116 reconstrucciones desde prefijos OHLC del mismo artefacto sellado de Fase 7. Chromium real admitió el archivo histórico privado de 89,801,809 bytes con el mismo flujo de carga del visor, y verificó 16 cortes representativos (inicio, contexto, desarrollo y final en A/B/C/D) mediante grafo y tablero. El límite anterior de 50 MB impedía abrirlo; el selector local admite hasta 128 MB. El servidor de prueba solo escucha en loopback, no expone archivos; su transporte de prueba no cambia el CSP del visor entregado.

En sintético: 352 visitas con cambios de variante hacia adelante/atrás en ambos sentidos, además de las 88 visitas focales del método C. Paridad de nodos, aristas, marcadores, protecciones, zonas, segmentos y tablero; reinicio y rechazo de nodos futuros. No se cambia a una variante si todavía no posee un corte conocido. Verificación interna del Espía por ejecución de los manejadores reales en Node: tres cambios válidos/causales, una variante sin cortes, y umbral de archivo en tres límites; no es un dictamen externo. Regresión: 280 pruebas locales.

Recibos privados `b809e56a6f8b37c3562487d5217d54daf37e9c66042ef25f8c171b19ef1701da` y sintético `e14907b26d5f92932b0c83a6672fab73fb27f097950405ddcf45621b0597475d`. Graphify offline `8fe4185ab8b59fd698f7e8069d01760c1ca39c6d6759fe35d9ea577729445ad1`. Comandos del mismo guion `MSG_V2/autoprueba_paridad_h4.py SALIDA --complete` y `MSG_V2/autoprueba_paridad_h4.py SALIDA_LOCAL --private-smoke REPLAY_SELLADO_DIR`. La inspección visual histórica es muestral; no certifica la interpretación del mercado. Se habilita Fase 9. Reservas cerradas, sin órdenes ni producción.

### Fase 9 — Cierre técnico interno de la entrega H4 → H1 (19-dic-2026)

**H01–H03 verificados internamente.** Base `7d638fbfd4fb325ea88e74454fe054bb2e3c3781`, código `d10fde8f728cce9780ec6ae9bfb5a0d58bde0cd5`. H1 recibe únicamente la foto más reciente de H4 a su momento de consulta, sin modificar el detector de H1. El contrato indica símbolo, variante, fuente, corte, consulta de apertura/cierre, sesgo y momentum H4, protección, objetivos, POI vigentes y D1 provisional. El contexto todavía no conocido permanece nulo. Sin ejecución de órdenes.

Se probaron 12.428 consultas H1 de desarrollo 2025 (apertura y cierre de 6.214 velas H1) por variante: 49.712 devoluciones totales, 84 reconstrucciones de prefijo; tiempos y objetos coinciden con SQLite. Verificación interna del Espía: 704 consultas sintéticas, control de zona inválida retirada al cierre, símbolo y variante ajenos rechazados, y defecto de lista H4 desordenada corregido y reproducido en ambos sentidos. 282 regresiones acumuladas. No se modifica la estrategia ni se infiere un sesgo H1.

Recibo SHA-256 `8b8a3518c38a3d1735c5da20ba26258f4b1d609e3bc2f29f5df6d61645511739`; Graphify offline `3b8de7f9963d047078f80eed527804cfd87e96e2de187b981e78feff108975f0`. Reproducción: `replay_fractal_h4.py --handoff REPLAY_SELLADO_DIR FUENTE_SELLADA_2024_2025 SALIDA_LOCAL_NUEVA`. Se prepara el paquete único de Fase 10, sin contactar al revisor. Reservas y producción intactas.


### Fase 10 — Paquete consolidado listo; puerta independiente abierta (19-dic-2026)

**Q01–Q04 completados exclusivamente como preparación interna.** H4 Fases 4–9 cerradas técnicamente; 282 pruebas acumuladas. Candidato congelado para revisión: bbb9992435117ebf4ee298c90db27107058e5d8c; árbol: dee252d70c5c90aa321d4cd6af6ed7d5e0c81cb0. No se congela una metodología aprobada ni se selecciona A/B/C/D.

Paquete privado ICT4_H4_AUDITORIA_CONSOLIDADA.zip, SHA-256 e2eac4daa227b34081b62ae32c13b0723b951a6860d3357f04fb41d55f9eae7b, con instrucciones, versión, hashes por fuente, recibos agregados, comandos y alcance de verificación. Contiene el ZIP interno PAQUETE_CIEGO_ENTREGAR_PRIMERO.zip, SHA-256 c8d5a09108293afc67f911a9e97cc047e172510652f329a5541a9dc2ef521621: 12 fichas sintéticas, velas hasta cada corte, gráficas sin anotaciones, rúbrica y plantilla. La clave de comparación queda en Eva en archivo separado; no se entrega al revisor. No se publica ningún ZIP, vela, respuesta o archivo privado en GitHub.

Siguiente acción fuera de ejecución autónoma: un revisor no expuesto recibe **solo** el ZIP ciego y devuelve el dictamen bloqueado. Solo después puede contrastar paquete técnico y desacuerdos. La prueba sintética no certifica metodología histórica ni D1. OBSERVE_ONLY_NO_ORDER, entry_authorized=false. Reservas 2019–2023 y 2026 cerradas. Sin consultas a Grok, GitHub Actions, órdenes o producción.

- [ ] Aceptación consolidada independiente del candidato H4. **Dictamen recibido y conciliado; la aceptación metodológica sigue pendiente.**

### 19-dic-2026 · Reconciliación de auditoría H4

Dot, auditoría de laboratorio desde `b217b52`, candidato `bbb9992`. Original sin
editar (SHA-256 `b7c04d07160fd8a60a0961e878fee3218870f175d601946f7824fe42ed646b4f`).
32 pivotes, 14 cruces y 98 FVG del revisor reproducidos; 7 alertas no aparecen
como eventos en el JSON original. Clave abierta únicamente para contrastar contra
el dictamen ya bloqueado. 840 prefijos, 48 reconstrucciones SQLite, 282 pruebas.
Sin defecto demostrado que justifique editar el candidato. Dictamen final:
**INSUFFICIENT INDEPENDENT EVIDENCE** para metodología histórica. Comparativa
privada en Eva y detalle/reproducción en el plan existente. Sin nueva revisión
externa, reservas cerradas, sin H1.

### 19-dic-2026 · Autoridad H4, cinco pares

Base f146a18, hipótesis b9371c7, auditor db579605ef2e2f51db2636f4ee3224717c25625e. 7770 cierres de 2025, 1527 con sesgos acreditados opuestos; 260 prefijos, 62240 cortes SQLite, 80 comprobaciones visuales históricas y 282 pruebas. Identificado y aislado el defecto de orden simultáneo en A/B. El motor congelado y D1 no se tocaron. Las 16 diferencias FVG corresponden al registro del contacto o a continuidad, no a autoridad. Hipótesis automatismo de promoción y simetría plena A/B rechazadas. Seguimiento privado en Eva; documentación pública y respuestas Q01–Q40 en plan H4. Evidencia metodológica todavía insuficiente; sin H1, producción, órdenes o reservas.

### 19-dic-2026 | H4 multiescala E01–E10

Base `f3d49be`; código aislado `37a08d6`, validación MSG V2 `bcc20b7`, lectura canónica del linaje `e267562`. Primera ejecución y repetición coinciden en datos válidos; la revisión interna reprodujo un enlace indebido del mismo cierre y la regresión nueva lo rechaza. 285 pruebas, 92 cierres simultáneos, 194 prefijos y 31.120 cuadros A/B permutados y reabiertos. Los resultados cambiaron 44 cortes de GBP/USD y 215 de AUD/USD por camino fijo; permanecen 1.512 cierres con oposición. Dos evidencias de ascenso no duplicadas sobreviven a la prueba estricta de identidad, vigencia a la apertura y objetivo externo distinto. Se descartan voto duplicado A/B, prioridad por orden y ascenso por BOS interno o amplitud. Pendientes: jerarquía entre escalas y validación externa. Reservas cerradas, sin H1 ni producción.

[Informe y comandos reproducibles](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-multiescala-h4-cierre-t%C3%A9cnico-e-incertidumbre-metodol%C3%B3gica).

### 19-dic-2026 | E07/E08: análisis por episodios y ablación aislada

Base `2280ba2`, prerregistro `df0874c` y `1e4e6aa`, auditor `ea62441`. Los 1.512 cortes opuestos forman 116 episodios direccionales y 241 materiales; los 259 cambios de GBP/USD/AUD/USD forman 31 episodios materiales. Cero refutaciones de lecturas acreditadas opuestas al cierre; el control posterior de apertura (código 08ef595) detecta 59 cortes con una protección refutada y rival intacta. Se conservan 4 lotes de E01 sin autoridad. En las 2.236 oportunidades, retirar el testigo de BOS externo permite 45 casos sin respaldo, y retirarlo junto con el linaje permite 1.121. La mediana de amplitud 2024 no basta para acreditar. Pasaron 288 pruebas, 40 prefijos, espejo en 62.240 cuadros y 16 cortes en el visor. Réplica de seis recibos byte por byte. No se cambia el motor ni se certifica H4. [Evidencia y límites](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-e07e08).

### 19-dic-2026 | Genealogía H4 y revisión ciega preparada

Base `965c46c`, preregistro `cd20e5f`, auditor `83601be` y guardia de hojas `35362a2`. Los 63 cierres AUD/USD son dos pares de autoridades (15 y 48), cuatro episodios materiales. Cinco piernas comparten extremos pero no clases/vínculos; los dos BOS externos de E01 corresponden a su propia genealogía, no a la reinterpretación de un CHoCH como giro inmediato. Un grupo acaba por suspensión/sustitución; el otro muestra invalidación bajista y sustitución alcista en el mismo cierre, sin backdating. Controles de cinco pares, 290 pruebas, 4 prefijos, 121 comprobaciones espejo y 16 cortes de visor. Se prepararon 19 fichas privadas, con clave separada y sin enviar a revisor. No se cambia el motor ni se certifica H4.

[Detalle y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-la-auditoría-genealógica-h4).

## 2026-12-19 — Conciliacion privada H4: nacimiento y persistencia

Base auditada: `6368e34`. 19 fichas y seis dictamenes preservados; 30 vistas, cero ciclos de parentesco/autoridad previa en los enlaces auditados y 30 nacimientos sin autoridad previa. Tres candidatos geometricos cayeron por cierres posteriores, no al nacer. El desacuerdo no demuestra defecto del motor. No se cambia H4 ni se abren reservas. [Evidencia agregada](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#nacimiento-y-persistencia-de-autoridad-h4-conciliación-de-la-ronda-ciega).

### 2026-12-19 · H4: ejemplos didácticos del ciclo de autoridad

Base `b777932`. Se reutilizaron detector, replay, grafo y visor MSG V2. Sólo se agregó un generador de evidencia sintética, 14 replays verificados y [galería y replay sintético](Evidencias/H4_AUTORIDAD_VISUAL/README.md). Antes de seleccionar ejemplos se dejó el criterio visual en el plan. Se documentan los cortes anterior, de confirmación y posterior. Paridad navegador: 88 visitas y 352 comprobaciones al cambiar de método. El lanzador global ejecutó 284 entradas con una omisión y tres errores de importación en este entorno (`MetaTrader5`, `httpx`, `mcp`); no se presenta como regresión global aprobada. Los experimentos visuales y su prueba de navegador pasaron. Sin cambios al motor, datos reservados, órdenes, contacto externo ni certificación.

### 2026-12-19 · Ciclo de autoridad H4 con histórico sellado

Inicio `971e0f9`; protocolo previo `652a95d`. 30 bases vista/par sólo lectura. Se confirman 336 reemplazos del mismo sentido sin tocar el protector previo en esa vela; dos comparaciones GBP/USD del mismo episodio tuvieron antes un cierre al otro lado por salto de precio, no por CHoCH. Las siete ramas ciegas anotan primero objetivo y después protector: 24/42 conocían ambos al abrir pero el motor exige la pierna con orden inverso; 18/42 faltaba un pivote exacto. Sin concesión exacta en las 42 comparaciones. No es un empate por amplitud ni una prueba de error del revisor. 131 prefijos y 93.360 cuadros espejo de auditor. Regresión recuperada con entorno existente, 290/290 sin red ni conexión MT5. El índice documental que omitía la guía se corrigió en `8eefa79`. Sin cambios al motor. Evidencia histórica en Backtesting/Local, agregados en el plan y condición de aceptación independiente intacta.

### 2026-12-19 · Orden de pivotes y saltos H4
Base `36c1cb0`; prerregistro `6fc9036`. El protector posterior al objetivo describe un candidato de continuación, no una alta de autoridad. Los saltos separan reloj continuo de precio continuo. A/B/C son observación congelada y dos proyecciones, no otro motor. Regresión 290/290; siete fichas históricas y 21 capturas se quedan en Eva; ocho replays espejo y 24 capturas sintéticas acompañan la guía. Rúbrica neutral congelada, no enviada. H4 sin certificar.

### 2026-12-19 · Respuesta del chat de planificación ejecutada
Base `df6e022`; prerregistro `4096db8`. La respuesta del chat «Plan estructural H4» pidió deduplicar y falsar el rol protector posterior. 10 vistas → 3 rupturas, 2 protectores candidatos y 4 combinaciones ruptura×linaje. Con y sin etiqueta no cambiaron alcance ni autoridad. Se deja el índice visual privado y pruebas 290/290, sin motor ni revisores. Se cierra este contraste, no la certificación de H4.

### 2026-12-19 · Puerta de revisión H4 preparada
Plan estructural H4 orientó M01–M04, sin ejercer de examinador. V2 del ZIP fue recreable junto con su tabla desde el generador público y no se envió. Paquete correctivo con diez series sintéticas nuevas, receta privada y custodia separada. ZIP, manifiesto y rúbrica verificados; reproducción byte por byte local. M01–M03 completas; M04 redactada y bloqueada antes del envío. Sin cambios al motor, reservas ni contacto con revisores.

### 2026-12-19 · Dictamen ciego H4 conciliado
Espía GPT recibió exclusivamente el ZIP sintético autorizado en chat temporal. Se verificaron los diez IDs y se selló el original antes de abrir la correspondencia; 62 pivotes locales y 103 giros auxiliares del revisor reprocesados. Resultado: dos acuerdos de salvaguarda, un acuerdo parcial, cinco discrepancias metodológicas y dos políticas de salto no resueltas. Se preserva el motor y no se acepta aún la metodología H4 completa. Sólo se publica el agregado; custodia y declaraciones originales quedan en Eva.

### 2026-12-19 · Contraste de identidad y alcance tras el dictamen
El chat de planificación indicó contrastar únicamente las cinco discrepancias. Se verificaron 15 prefijos y cinco cruces espejo. Separados origen, confirmación y alcance; sólo una diferencia estricta de alcance para el mismo objetivo entre A/A+E01 y C. El protector tardío correspondiente no es intercambiable. Identidad distinta a igual precio en el reemplazo. No se reabrió el dictamen, no se cambió el motor y H4 sigue sin certificar.

### H4 | Alcance externo y empate temporal

El contraste desde `202858c` separó disponibilidad de autoridad en dos casos sintéticos y sus espejos. Cuatro ablaciones de la etiqueta geométrica dejan el mismo cruce local sin nueva concesión externa para el objetivo evaluado; no aparece un testigo externo independiente. Doce comparaciones de prefijo coinciden. El replay tiene orden determinista, pero el archivo Forex Club no prueba el orden de disponibilidad cuando cierre y apertura comparten marca. [Plan, casillas y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#elegibilidad-al-abrir-y-evidencia-de-alcance-externo). Sin cambios al motor, datos privados publicados, reapertura de reservas ni selección de política de saltos.

### H4 | Nacimiento de autoridad sin padre

Prerregistro `eba1aa3`. C2 prueba que se puede reconstruir ruptura–retroceso–nueva ruptura sin leer la etiqueta externa, pero también se activa en invalidación sin giro. No separa primera alta de readquisición ni justifica una nueva concesión. 62 prefijos y SQLite, 60 referencias causales, seis negativos de borde, simetría en los 11 pares de controles y 290 regresiones protegidas. [Resultado y visuales](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-nacimiento-de-autoridad-sin-padre). Sin cambios al motor ni acceso a reservas.

### H4 | Dictamen de la tesis de autoridad inicial

Base `92a1fec`; prerregistro `458b532`. En 7.770 cierres de 2025 el testigo no circular presentó 166 combinaciones en 129 cortes: 17 coincidencias con pérdida de protección (16 sin BOS externo sobre el objetivo), un cruce local sin BOS externo y cero primeras altas corroboradas. Cerrado como investigación; la falta de testigo exige abstención metodológica. Ver [dictamen y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#dictamen-de-cierre-autoridad-inicial-h4). Reservas, motor y producción intactos.

### H4 | Contraste aislado de CUSUM y filtros

Prerregistro `186be00`. 536 episodios en 7.770 cierres de 2025. CUSUM descartado como filtro incremental del diseño: 1 falso y 0 positivos anticipados frente a 12 y 3 de la base. Distancia: 3 falsos, los mismos 3 positivos anticipados y mediana de demora intacta. Cobertura insuficiente para acreditar autoridad inicial. 70 prefijos, espejo recíproco y 290 pruebas protegidas. [Informe](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-lote-h4). Evidencia visual histórica en Eva; sin datos privados en GitHub y sin cambios al motor, reservas ni producción.

### H4 | Diagnóstico de los 45 positivos omitidos

Cinco lotes paralelos: 23 candidatos sin confirmación utilizable, 14 protectores tardíos, ocho sin candidato contrario. Con el protector congelado, distancia no descartó ningún positivo que tuviera protector válido a tiempo. Admitir orígenes anteriores recupera 36 positivos, pero añade 26 falsas propuestas; no aprobado. [Auditoría y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-paralela-de-los-45-positivos-no-anticipados). Motor sin cambios.

### H4 | Selección de protectores previos

Prerregistro `cc0983f`; cinco lotes, 218 episodios, 275 prefijos y espejo. Conocimiento previo 31 positivos/23 falsas; identidad A/C 18/19; ruptura previa trazable 30/23; combinación 18/19. Ninguno supera el criterio preregistrado. [Resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-ningún-filtro-de-protector-previo-pasó-el-umbral). Investigación abierta, sin cambios del motor.

### H4 | Marcado previo del tramo principal

Prerregistro `329cfcd`. Cinco procesos, 218 prefijos sellados y espejo. Escala 3×: 11/37 extensiones entre quiebres gruesos, 4/19 entre internos; no mejora en ambos sentidos y es sensible a escala. Dos casos alcistas EUR/GBP rompen protectores gruesos con la misma firma y terminan distinto. Se rechaza suficiencia de este criterio, no la investigación. [Resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-un-mismo-quiebre-del-tramo-principal-dos-desenlaces). Motor y reservas intactos.

### H4 | Nivel alto/bajo de la vela anterior

Prerregistro `839bff9`. Una vela previa: 68/170 fracasos anticipados y 29/48 expansiones que habría descartado mal. 3 velas: 68/33; 30: 66/33. En 63 fracasos compartidos por 1 y 30 velas, la primera avisó antes en uno y empató en 59. [Contraste y casos EUR/GBP](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-la-vela-anterior-avisa-pero-no-basta-para-descartar). No se aprueba como descarte duro; motor y reservas intactos.

### H4 | Lote completo de memoria vinculada y filtros

Prerregistro local `a149543`. Memoria persistente pasó de 3.350 a 4.121 cortes con rupturas; los vínculos añadieron trazabilidad, no autoridad ni predicción de reingresos. Rechazo se deja como aviso; distancia 8/1 entre vínculos en 218 episodios de desarrollo, no certificación. 55 prefijos, 6.690 verificaciones de geometría, 290 regresiones y cuatro pasos de visor. [Matriz y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-híbrido-más-memoria-y-trazabilidad-no-autoridad-acreditada). Sin motor, reservas ni producción.

### H4 | Tres apoyos y pérdida escalonada

Prerregistro `5f288f9`. 270 prefijos sellados y espejo, cuatro casos con tres candidatos distintos; en cuatro regresos cae apoyo de vela conservando el origen, y en dos cae retroceso sin caída del origen. Escalera: 80 regresos con pérdida, 21 en el desenlace, 59 después. Cinco orígenes caídos; un solo caso GBP/USD completó el testigo posterior, sin acreditar giro. 290 pruebas. [Informe y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-tres-referencias-distintas-y-pérdida-por-escalones). Reservas y motor intactos.

### 19-dic-2026 — H4: transición después de perder el origen

Base `f716b6a`, protocolo fijado en `52f1f91`. 270 episodios previos inspeccionados por sus sellos, cinco pérdidas elegibles; sólo un avance contrario con apoyo nuevo. La sensibilidad hasta doce H4 desde la pérdida reveló que dos velas después ese caso recobró por cierre el precio del origen anterior. Sin promoción metodológica. 65 prefijos, cinco espejos, siete controles y 290 regresiones protegidas. Se mantiene la arquitectura; no hay cambios de código que indexar y no se afirma haber regenerado Graphify. [Informe reproducible](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-el-%C3%BAnico-avance-con-apoyo-volvi%C3%B3-a-cruzar-el-origen). Reservas selladas y modo de observación sin órdenes.

### 19-dic-2026 — H4: contraste del volumen de ticks

Base `f1231a9`, prerregistro `60d76dd`. Conciliadas 15.560 velas H4 de desarrollo con cinco replays C. En 218 casos, el filtro anterior pasó de 3 extensiones/3 regresos a 1/0 al exigir ticks altos: se rechaza como puerta por pérdida de cobertura. Se conserva como contexto. 224 prefijos. [Resultado y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-m%C3%A1s-actividad-no-un-filtro-de-autoridad). Sin cambios de motor, reservas o producción.

### 19-dic-2026 — H4: defensa después de un quiebre

Desde `d960469`, prerregistro `ff8740a`, 46 quiebres elegibles y cuatro avances con apoyo: ninguno retesteó. Dos extendieron y dos quedaron censurados al puntuar el avance. No se impone una espera al motor ni se modifica la definición de retesteo. [Reproducción y comprobaciones](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-no-hubo-retesteo-en-los-cuatro-avances-con-apoyo).

### 19-dic-2026 — H4: contactos de apoyos externos activos

Desde `4593cbb`, prerregistro `53b7a3e`. 136 asignaciones, 12 contactos. Nueve defensas: una extensión favorable, tres cruces contrarios, tres sin cruce, dos censuradas. Tres pérdidas: una favorable, una contraria, una censurada. No se activa confirmación por defensa ni giro por pérdida. [Fuente y reproducción](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-defender-el-nivel-no-confirm%C3%B3-continuaci%C3%B3n).

### 19-dic-2026 — H4: robustez del primer toque entre variantes

Base `bada8d9`, protocolo `326cde6`. 79 registros de A/B/C/D representan 41 contactos únicos; 28 fuera de cortes analizados en C. Defensas nuevas: 8 favorables, 7 contrarias y 2 censuradas. Paridad de C verificada. Se conserva como observación, sin acreditación. [Detalle](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-la-ampliaci%C3%B3n-no-confirma-un-sesgo-despu%C3%A9s-del-toque).

### 19-dic-2026 — H4: cierre de la cadena tras una defensa

Base `17d1c75`, protocolo `c5d77ea`. 26 defensas, 18 objetivos previos válidos, una ruptura posterior cuyo precio se recobró; ninguna ruptura alcista. Detenida por cobertura insuficiente antes de tocar reservas, sin promover regla. 290 regresiones protegidas. [Resultado reproducible](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#cierre-de-la-cadena-una-sola-ruptura-adicional-y-no-se-sostuvo).

### 19-dic-2026 — Réplica H4 NZD/JPY, 2015–2018

Base `618d20e`, protocolo `19002cb`. NZD/JPY ganó la criba 2014 de 12 cruces Dukascopy BID UTC tras excluir filas sin actividad. Cuatro años evaluados, 36 contactos, siete defensas alcistas y siete bajistas; ninguna completó la regla congelada. 290 regresiones protegidas. [Cobertura, restricciones y recibos](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-r%C3%A9plica-de-cuatro-a%C3%B1os-en-nzdjpy). No se sincronizó GitLab, no se publicó OHLC y no se abrieron reservas.

### 19-dic-2026 — NZD/JPY: anatomía del deterioro H4

Base `683c76a`, protocolo `0cb266a`. 22 pérdidas confirmadas por cierre, 15 segundas referencias alcanzadas, ocho recobros y una asignación opuesta con protector distinto. 15 recorridos censurados a 12 H4. 308 prefijos y 22 espejos. No se equipara pérdida a giro. [Detalle y evidencia reproducible](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-deterioro-no-equivale-a-giro-externo).

### 19-dic-2026 — NZD/JPY +6 sin etiquetas de autoridad

Base `9c9519e`, protocolo `d7a6635`. Un candidato y siete controles (dos censurados). El cruce de la envolvente y el nuevo protector son observables; faltó una pierna previa independiente. Objetivo y pierna del motor disponibles en la apertura, no estrictamente antes. Se conserva transición independiente. 39 cortes en SQLite, cinco pasos del visor y 290 regresiones. [Informe y recibo](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#dictamen-el-cruce-existe-el-alcance-externo-no-queda-acreditado).

### 19-dic-2026 — Disponibilidad de referencias H4

Base `9e4607f`, protocolos `fdb7747` y `030ddb8`. 3.409 registros, incluidos 143 empates sobre 1.084 activaciones externas. 22 de 79 firmas muestran posterior cruce verificable en seis H4; no se retrofecha evidencia. 290 regresiones. Sin cambios de motor ni de arquitectura. [Recibos y decisión](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-el-empate-de-apertura-es-recurrente).

### 19-dic-2026 — Inspector temporal MSG V2

Base `f8b6fc1`. Anotación de sólo lectura por objetivo, tramo y protector; 1.084 casos proyectados y 143 empates/79 firmas reproducidos. 290 regresiones y paridad visual completa. [Capturas sintéticas y método](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditor%C3%ADa-de-disponibilidad-en-el-inspector-msg-v2). Sin modificación de motor, reservas o producción.

### 19-dic-2026 — CUSUM acumulado sobre reloj y deterioro H4

Base `bad3c62`, protocolo `c92a2f4`. Alarma congelada: cero avisos anticipados en 22 recruces, tres en 16 deterioros; no acredita autoridad. Se mantienen las hipótesis anteriores registradas como resultados, contextos o preguntas abiertas. 109 prefijos y 23.609 velas espejo. [Recibo](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-acumulativo-cusum-avisa-en-algunos-deterioros-no-anticipa-el-recruce).

### 19-dic-2026 — Seis contrastes metodológicos acumulativos H4

Base `45af3d8`, prerregistro `764c85b`, sensibilidad `0187007`. CUSUM y un cierre aislado no anticiparon los 22 recruces; escalas opuestas en 1.971/5.823 cortes definidos; 79 empates preservados por regiones; orden intravela ambiguo en 32 dobles toques de rango 10, pese a 18 cierres direccionales. 290 regresiones. [Método, resultados y recibos](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultados-de-los-seis-contrastes).
## 2026-12-19: genealogía causal entre escalas H4

Protocolo 33b5c4c. De 79 episodios, 63 resueltos y 16 censuradas; 11 anclas
compartidas, sólo 2 controles emparejables, cero testigos gruesos. Los 22
recruces eran cruces, no evidencia independiente de autoridad. Caso visual:
16 cortes SQLite, 3 prefijos y 4 pasos Chromium. Regresión 290/290. Sismic
1.7.0 se instaló y probó en el entorno virtual del laboratorio pero el
motor y el experimento no dependen de él. Sin revisión externa, sin
reservas, sin órdenes. [Resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-de-la-auditoría-causal-entre-escalas).

## 2026-12-19: barrido completo de frontera gruesa H4

Protocolo 08b7e57: 14.210 cortes, 40 cruces gruesos, 11 pérdidas de apoyo.
Un solo posible relevo cumplió el antecedente; censurado por hueco. Siete
pérdidas sin antecedente tuvieron seguimiento completo sin apoyo nuevo.
158 prefijos y 14.210 simetrías, sin reservas ni cambios de motor.
[Resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-barrido-de-rupturas-gruesas).

## 2026-12-19: reejecución H4 de censuras con 96 horas

Ventana recuperada en el caso NZD/JPY, sin relevo grueso acreditado.
Quince huecos resueltos en 79 seguimientos: cuatro recruces nuevos.
Retesteo, contactos, cadenas, deterioro, escalera y controles repetidos
sin imputación ni cambio de producción. [Informe y recibos](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultados-de-reejecución-h4-con-la-regla-de-96-horas).

## 2026-12-19: ensayo de relevo con segunda frontera H4

223 episodios deduplicados, 33 segundos cruces sin protector nuevo previo,
18 recobros posteriores y ningún relevo completo bajo la regla fijada.
442 prefijos, 442 reflejos y seis controles. [Resultados](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-segunda-frontera-y-protector-nuevo).

## 2026-12-19: reloj del protector en 33 segundas fronteras

31 sin candidato previo, 1 pendiente, 1 empate. Nueve protectores empezaron
a ser utilizables más tarde. Dos recruces ocurrieron con apoyo nuevo,
pero ambos devolvieron la frontera. [Diagnóstico y recibo](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-reloj-de-los-protectores).

## 2026-12-19: cierre nocturno, persistencia H4

Dos cierres en el lado de ruptura no separaron desenlaces. Cinco de nueve
devolvieron la frontera con su protector intacto, incluidos ambos
recruces respaldados. No hay evidencia para cambiar el motor. Verificados
108 prefijos, nueve reflejos, visor privado SQLite/Chromium y 290 pruebas.
[Resultado nocturno](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-nocturno-dos-hechos-que-deben-quedar-separados).

### 2026-12-20 · Contraste sellado de anclas H4 con ForexClub 2012–2018

**Estado: pendiente de cierre.** Rubén autorizó el tramo sólo para esta ampliación. Evidencia registrada hasta ahora, con sello previo a desenlaces: 58 comparaciones (27 alcistas y 31 bajistas). En esa muestra no hubo ventaja de extensión del ancla común: 12–12 al alza y 6–6 a la baja. Con ancla común hubo más devoluciones de frontera, sin demostrar relevo de autoridad. No se recalibró, modificó el motor ni abrió reservas. [Protocolo, huellas y resultado](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-con-forexclub-h4-20122018).

### 2026-12-20 · Auditoría acumulativa del ciclo de autoridad H4

Se distinguieron hechos reconstruibles, salvaguardas técnicas y supuestos
del clasificador. El primer alcance geométrico no es una prueba
independiente; se pueden seguir el protector, el recobro y la pérdida, pero
el relevo no se valida por persistencia o por un nuevo BOS que se justifique
a sí mismo. 290 regresiones offline aprobadas. Sin ajustes, apertura de
reservas, cambios de motor, D1, H1, producción ni revisión externa.
[Dictamen y controles V01–V10](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-acumulativa-del-ciclo-de-autoridad-h4).

**Contraste focal posterior del protector H4.** En tres cortes de desarrollo ya conocidos sobrevivieron cruce y apoyo previo, pero ninguno acreditó el vínculo con la frontera gruesa. Dos recobraron la frontera sin perder el apoyo. Tres prefijos y tres reflejos verificados; sin testigo nuevo ni comparación positiva admisible. Se conserva transición, resultados anteriores y visor privado. Sin cambios de motor, umbrales, reservas, D1/H1 ni producción. Recibo `ef7d6c074cfc15c262455c6360bd1da74ff99748e0d278e76635838630ecc409`.

### 2026-12-20 · Jerarquía reconstruida desde velas, seis hipótesis

36 casos sintéticos OHLC y 36 espejos; 17/18 pares preservaron una historia fina distinta con el mismo camino grueso. En seis episodios históricos, uno admitió cuatro caminos alternativos; no se acreditó ningún apoyo interior indispensable ni autoridad H4. El control GBP/USD de recuperación también dio un camino único. 290 regresiones offline y 68 cortes SQLite con verificación en visor MSG V2. [Resultados y límites](PLAN_DESARROLLO_ESTRUCTURAL_H4.md#auditoría-acumulativa-del-ciclo-de-autoridad-h4). Recibo `ca7cb1569fa0631a4dd9db80dea6a95bb7ad3ad86c56502709455b0820fa14bb`. Motor y reservas intactos.


### 2026-12-21 - Lectura intradia de D1 a M15

Replay EUR/USD ForexClub 2024-2025: 202 episodios de frontera sin solapamiento (28 perdidas solo H1, 11 en H1 y H4, 163 sin perdida nativa). Aviso M15: 469/2.844 ventanas, 282 tempranos y 99 sin confirmacion H1. La pausa se sostuvo hasta confirmar en 252 ventanas. Con cuatro contextos congelados D1/H4/H1: 3.860 ventanas y 318 pausas sostenidas de 600 avisos; mediana de 30 min. El reloj civil se uso con hipotesis UTC+2/UTC+3; el desfase historico sigue sin acreditar. [Metodo, cuatro escenarios y limites](ESTADO_PILOTO_INTRADIA_EURUSD.md#2026-12-21-lectura-d1-h4-h1-m15-y-pausa-intradia). Scripts y siete recibos en Eva, fuera de Git. Sin cambio de motor, produccion, reservas ni certificacion.


### 2026-12-21 - Hora UTC verificada para dos ventas del piloto

El contraste independiente con Dukascopy identificó UTC+3 el 16 de julio y UTC+2 el 5 de noviembre de 2025. Las dos ventas quedaron en ventana (08:00 y 08:30 de Nueva York). Reproducción con cotizaciones ForexClub: stop en julio (−1,02 R bruto), cierre horario en noviembre (−0,15 R bruto); extender esta última terminó en stop (−1,01 R bruto). A/B de pausa M15: cero cambios en 14 señales. [Método, controles y límites](ESTADO_PILOTO_INTRADIA_EURUSD.md#2026-12-21-reloj-utc-independiente-y-dos-ventas-del-piloto). Sin certificación de toda la serie, muestra inédita, comisión neta acreditada ni cambios al motor o las reservas. Recibos privados en Eva.
