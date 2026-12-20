# ICT4-D1-FRACTAL-01: comparación estructural A–D

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

Responsable: Dot. Base: a0918a3 y grafo 87d2296. Alcance: laboratorio EURUSD,
D1/H4/H1/M15. Sin órdenes, despliegue, OOS reservado ni publicación de velas.

- [x] Identificar detector activo, adaptaciones y captura ya auditada.
- [x] Congelar métodos y escala de 2024 antes del ensayo 2025.
- [x] Comparar A exacto, B con continuidad de calendario, C por desplazamiento y D adaptativo.
- [x] Persistir entidades y estado por escala, con enlaces visibles al corte.
- [x] Verificar prefijos, reinicio de lectura, casos sintéticos y reproducibilidad.
- [x] Emitir métricas estructurales y comparación visual para el mismo periodo.
- [x] Registrar hallazgos en bitácora y Engram.
- [ ] Revisión independiente y OOS, solo después de fijar candidato.

A: motor activo sin cambios. B conserva sus cinco barras; solo mueve el reloj
analítico entre barras cuando la discontinuidad es un fin de semana esperado
bajo hipótesis explícita, no evidencia certificada del servidor. C: desplazamiento
logarítmico por escala fijado como mediana del rango logarítmico de 2024.
D: mismo método causal de cambio direccional; escala previa suavizada en tiempo
observado (EWMA de rangos, vida media de 5 días activos); acotada a 0.5–2 veces
la escala base, sin reajustes con los resultados de 2025. Un hueco no verificado
separa segmentos; no se insertan velas. El aviso Forex comercial consultado no
identifica de forma inequívoca el feed demo ni su reloj histórico y no se acepta
como prueba concluyente de sus cierres.

Métricas: extremos, tamaño relativo a escala común, latencia, cobertura,
persistencia, transiciones, coherencia con nivel probado, rechazos por calendario,
causalidad por prefijos, tamaño/resumen y tiempo. Lo pequeño no significa falso:
las etiquetas humanas ciegas son una puerta aparte.

## Protocolo de verificación

Ejecutar desde la raíz de ICT 4.0 en Eva con el Python del proyecto, en orden:

```powershell
& .\.venv\Scripts\python.exe -B -X utf8 10_LABORATORIO/Experimentos/ensayar_fractal_estructural.py
& .\.venv\Scripts\python.exe -B -X utf8 10_LABORATORIO/Experimentos/verificar_grafo_fractal.py <carpeta-de-la-corrida>
```

Los valores de tiempo son del eje sellado del bróker, no UTC histórico acreditado.
La API de sesiones de [MetaQuotes](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade)
trabaja por día de la semana. Hay un [aviso de Libertex de diciembre 2025](https://libertex.org/news/trading-hours-change-19)
sobre Forex el 25 de diciembre, pero no se extrapoló al feed demo ni a otros días.
El cambio direccional por desplazamiento tiene precedente en la
[literatura de tiempo intrínseco](https://arxiv.org/abs/0809.1040).
El umbral adaptativo del ensayo no es una recomendación de ese estudio.

El grafo SQLite enlaza extremo, cierre que lo confirmó, fractal, ruptura, nivel
protegido, FVG, barrido de liquidez y estado de sesgo. El estado incluye la causa
y referencia al corte anterior. Cada escala conserva su propio estado y solo
consulta el último contexto superior disponible al corte, sin alterar señales
inferiores. El horizonte transversal de un fin de semana **sigue provisional**.
Los FVG usan la geometría existente, no una separación de sesión; un hueco no
verificado impide dar seguimiento a zonas afectadas. **CHoCH es una alerta**,
no un cambio automático de dirección. Una invalidación es un cierre al otro lado
del nivel protegido, no una mecha. El resultado se puede reabrir y consultar
históricamente; no se afirma que la detección pueda reanudar a mitad de ejecución
desde un checkpoint del algoritmo. Las fichas tienen costo medido en bytes,
no en tokens de un modelo; el replay invoca cero llamadas a LLM.
Como corroboración general, [Forex Club publica su pausa habitual entre viernes y domingo](https://www.fxclub.org/faq/kak-rabotaet-forex-club); no identifica cada borde del archivo ni sus horarios extraordinarios. No se imputaron velas.

## Resultado D1 (EUR/USD, 259 cierres en 2025)

| Variante | Extremos | BOS locales / CHoCH locales | Direccional | Neutral | En transición | Sin evidencia | Latencia mediana |
|---|---:|---:|---:|---:|---:|---:|---:|
| A: actual | 14 | 0 / 0 | 0 | 0 | 0 | 259 | 2 velas / 96 h |
| B: continuidad provisional | 63 | 6 / 3 | 96 | 81 | 69 | 13 | 2 velas / 48 h |
| C: distancia fija | 70 | 8 / 4 | 89 | 67 | 96 | 7 | 1 vela / 24 h |
| D: distancia adaptativa | 58 | 6 / 2 | 76 | 62 | 114 | 7 | 1 vela / 48 h |

Los relojes sirven para comparar al interior de la misma captura, no para
certificar sesiones. Hubo 52 fines de semana compatibles con la hipótesis y
2 saltos sin causa acreditada en D1. Los rechazos de ventanas bajaron de
209 a 8 al cambiar solo esa política. De los extremos detectados se enlazaron
61/68/56 movimientos en B/C/D; ninguno quedó debajo del umbral común D1.
Esto no demuestra que no haya falsos positivos: falta un etiquetado ciego
de relevancia y falsos/omitidos. Los cambios de estado fueron 0/8/10/7 en
A/B/C/D; la estabilidad de A se debe a que no salió de UNKNOWN.

B es el control para aislar cuánto aporta el calendario. C merece la primera
revisión manual comparada porque reduce la latencia sin imponer una cantidad
de velas; D detecta menos y pasa más días en transición. No se elige un
ganador por cobertura. Para aislar el aporte de una ruptura real, revisar
primero los bordes con fin de semana y los dos saltos sin acreditar, y comparar
marcas discrepantes con el precio, usando su fecha de confirmación. Mantener
después una ventana intacta con reglas congeladas, fuera de 2024–2025.

### Incidencia controlada

El primer ensayo abortó al verificar el primer prefijo: el comprobador
reemplazaba el hash del inicio del mismo cierre por el de un evento intermedio.
Se corrigió para capturar un único límite por cierre. Se cerró explícitamente
la conexión SQLite al abortar en Windows. No se relajaron las comparaciones
del detector ni se alteraron las velas.

Los dos saltos D1 que el ensayo dejó sin acreditar son 31-dic-2024 → 2-ene-2025
y 24-dic-2025 → 26-dic-2025. Coinciden respectivamente con los avisos oficiales
de Libertex para [Año Nuevo 2025](https://libertex.org/news/trading-hours-change-due-upcoming-holidays-46)
y [Navidad 2025](https://libertex.org/news/trading-hours-change-19). Quedan
como **compatibles con feriado**, sin demostrar el calendario histórico del
servidor demo ni aplicar retrospectivamente esa hipótesis a la corrida congelada.

## Resultado multitemporal y evidencia

| Variante | H4: extremos / BOS | H1: extremos / BOS | M15: extremos / BOS |
|---|---:|---:|---:|
| A | 359 / 32 | 1.577 / 225 | 6.264 / 986 |
| B | 415 / 67 | 1.634 / 268 | 6.332 / 1.038 |
| C | 418 / 67 | 1.690 / 290 | 6.808 / 1.152 |
| D | 308 / 51 | 1.158 / 217 | 4.711 / 837 |

C y D confirmaron con mediana de una vela en las cuatro escalas, frente a dos
en A y B. Solo cuentan como comparables las piernas entre extremos opuestos
del mismo segmento. C y D filtran por amplitud: un conteo bajo de movimientos
diminutos no mide exactitud por sí solo. Se usaron 1.554 H4, 6.214 H1 y 24.855 M15;
no se abrió el OOS reservado.

- Recibo local fractal-A-D-a60357832aed/recibo.json. Las velas y el grafo quedan en Eva.
- 1.148 reconstrucciones por hash de nodos, estado y relaciones intratemporales
  (todos los prefijos D1, nueve por variante en cada escala menor). 48 consultas
  al reabrir la base, con pruebas de retroceso.
- 814.150 nodos, 2.812.804 relaciones, cero aristas futuras o sin destino.
  Cada escala recibe el último estado ya observable de las superiores.
- SQLite: 497.688.576 bytes, incluyendo índices. Ficha final por escala y
  variante: 366–1.052 bytes; cero llamadas a un LLM. Los tiempos por bloque
  quedan separados del hash y no son un benchmark industrial.
- 159 pruebas de regresión aprobadas. Cambios exclusivamente en laboratorio.

### Auditoría del grafo y aperturas

El comprobador SQL independiente del detector encontró cero inconsistencias
de causalidad, cero sesgos direccionales sin BOS aceptado y ninguna orden
habilitada. Se reconstruyó un corte histórico H4 de C con 4.967 nodos
visibles y cero futuros. La comparación HTML tiene cuatro bandas y 1.036 marcas.

Hallazgo para la siguiente iteración: de 47 BOS aceptados en el primer cierre
tras un fin de semana provisional, 32 ya habían abierto al otro lado del
nivel (B 10, C 15, D 7). Ninguno de esos 32 fue D1. No dar esos casos por
ruptura respaldada por el movimiento de la vela: separar salto de reapertura
y cruce durante una sesión, y medir cuánto cambia la estructura en los mismos
cortes. Los números originales quedan como evidencia exploratoria, no se
reescriben. El control SQL no sustituye revisión ciega de las marcas ni OOS.

## Iteración C2: salto de reapertura versus ruptura

Responsable: Dot. Control: C original en 7217e81, misma captura, períodos,
desplazamiento y regla de calendario. Solo laboratorio; no consultar OOS.
- [x] Distinguir un salto ya al abrir de un cruce confirmado por cierre.
- [x] Comparar el efecto sobre BOS, CHoCH y sesgo en los 4 marcos.
- [x] Verificar causalidad, no mutación del control y abrir la revisión ciega.
- [x] Registrar el resultado en bitácora y Engram.

C2 no confirma BOS/CHoCH cuando la primera vela tras un fin de semana
provisional abre estrictamente más allá del nivel y cierra del mismo lado.
El salto se registra por separado. Si cruza un nivel protegido, la estructura
pasa a transición, nunca a reversión confirmada. No se declara que un
intervalo provisional sea un cierre histórico certificado.

Cómo reproducir: usar ensayar_fractal_estructural.py --methods C C2, verificar
el SQLite con verificar_grafo_fractal.py, comparar contra el recibo original con
comparar_reapertura.py y preparar la hoja con revision_ciega_reapertura.py.
Las cuatro herramientas quedan en 10_LABORATORIO/Experimentos. La hoja ciega
es local (contiene precios del proveedor): revisar primero revision_ciega.csv
sin abrir la clave. Clasificar cruces continuos, saltos ya fuera al abrir y
casos insuficientes. No inferir que el fin de semana explica un hueco real
sin evidencia del servidor. Los pivotes siguen congelados; esta iteración
solo separa qué clase de movimiento puede confirmar la estructura.

### Resultado C frente a C2 (año 2025, mismos cortes)

| Escala | BOS C → C2 | CHoCH C → C2 | Estados de sesgo distintos |
|---|---:|---:|---:|
| D1 | 8 → 8 | 4 → 4 | 0/259 |
| H4 | 67 → 66 | 29 → 29 | 0/1.554 |
| H1 | 290 → 282 | 100 → 97 | 155/6.214 |
| M15 | 1.152 → 1.145 | 409 → 406 | 22/24.855 |

Se conservaron los extremos detectados y los FVG de cada escala. D1 conserva
sus 89 cierres con sesgo en ambos métodos. No se entrenó de nuevo el umbral.
Se registraron 23 saltos por nivel en C2 (2 niveles protegidos), no 23
rupturas falsas: varios eran observaciones no aceptadas como BOS previamente.
Un nivel no se da por consumido solo por saltar sobre él y puede confirmarse
después si el precio vuelve y lo cruza al cierre. C original coincide por
hash con los cuatro flujos congelados del ensayo anterior.

Recibo local fractal-C-reapertura-dbcd92b5cd05. 574 prefijos, 163 pruebas,
411.294 nodos y 1.422.641 aristas sin referencias futuras ni ausentes.
Se prepararon 30 casos privados de revisión ciega (controles continuos,
primeros cierres tras pausa, saltos y efectos posteriores). Falta el
etiquetado independiente; no se abrió el OOS ni se promovió C2.

## Ruta de C2 a producción: requisitos de paso

Estado: **C2 probada en laboratorio** en el SHA local 5a20a8b. Detector actual
y variante C quedan congelados como referencias. La ruta describe criterios
internos propuestos, no una autorización para desplegar. Primer alcance:
EUR/USD, D1/H4/H1/M15, OBSERVE_ONLY_NO_ORDER, entry_authorized=false.

| Paso | Qué investigar o probar | Evidencia para avanzar |
| --- | --- | --- |
| [ ] 1. Auditar las marcas | Revisar los 30 casos ya preparados sin nombres de detector ni clave. Etiquetar cruce al cierre, salto de apertura, caso inválido o evidencia insuficiente; verificar nivel y estado antes y después. | Etiquetas fechadas antes de revelar la clave; discrepancias explicadas. Cero saltos verificados aceptados como ruptura y cero rupturas válidas perdidas **por el filtro de reapertura** en la muestra adjudicada. Si hay dudas, no contarlas como aciertos y añadir casos dirigidos. |
| [ ] 2. Endurecer la regla | Estudiar cierre viernes/reapertura domingo, feriados, cambio de hora, nivel igual a la apertura, vuelta y nuevo cruce, nivel protegido, duplicados, huecos y reinicio. Usar metadatos locales o fuentes públicas; no contactar al bróker. | En datos sin continuidad comprobable mantener referencia/estado no verificado, no simular la vela. Cero confirmaciones con marcas futuras o duplicadas. Repetición idéntica con mismos datos y configuración. |
| [ ] 3. Validar en datos nuevos | Sellar versión, umbrales, universo y colección antes de mirar resultados. Auditar cada clase reunida antes de abrir datos reservados. Si el histórico elegible no existe, recoger datos prospectivamente en solo lectura; desarrollo 2024/2025 no se recicla como prueba nueva. | C y C2 consumen las mismas velas. Medir por marco falsos positivos, rupturas válidas perdidas, latencia y porcentaje sin evidencia, con denominadores. Los umbrales de muestra/cobertura se fijan antes de abrir datos, no después. Si se ajusta C2, se reserva otra muestra. |
| [ ] 4. Probar la integración aislada | Inventariar rutas del detector actual, grafo, exportación y reportes/vistas. Incorporar C2 como opción desactivada; correr la suite sobre el SHA candidato con insumos idénticos al laboratorio. Ensayar restauración. | Modo actual idéntico con C2 apagada; C2 coincide con su replay en las cuatro escalas. Validar formato, reloj, tiempos de proceso, reinicio sin duplicados y que las órdenes sigan deshabilitadas. Ensayo de vuelta a la revisión anterior aprobado. |
| [ ] 5. Ejecutar en paralelo | Tras aprobar los pasos anteriores y con autorización para usar el entorno, ejecutar C2 en observación separada, sin dirigir el flujo vigente. Umbral operativo propuesto: 10 sesiones comparables con el detector actual y al menos una reapertura semanal observada. | Mismos cortes/símbolo/hash de entrada. Cada diferencia queda atribuida a regla, datos o fallo. Cero órdenes, velas futuras, referencias cruzadas entre capturas o interrupciones causadas por C2. Si no llega la reapertura, no declarar completa la prueba. |
| [ ] 6. Activar con vuelta probada | Preparar manifiesto SHA, configuración, revisión previa sana, responsable, ventana y plan de vuelta según el [contrato del Versionador](../15_MANTENIMIENTO/Actualizaciones/CONTRATO_VERSIONADOR.md). Solo una vez autorizado, activar en EUR/USD como detector de observación, sin cambiar las órdenes ni ampliar universo. | SHA instalado verificado, primera salida coherente y reinicio comprobado. Ante fallo de cálculo, desfase de velas o inestabilidad, detener C2 y volver a la revisión conocida mediante el procedimiento ya probado; dejar evidencia. |

No se mide rentabilidad para promover esta herramienta: su finalidad es
clasificar rupturas y contexto con datos verificables sin interrumpir la
operación. Los pasos 1 y 2 son trabajo de laboratorio inmediato; los pasos 4
y la preparación de la vuelta se pueden adelantar en paralelo, sin tocar
producción. La prueba ciega preparada aún no está adjudicada.

### Ejecución del checklist: preparación sin despliegue

Responsable: Dot. Base documental e9e580d; candidato congelado 5a20a8b.
Se preservan los 30 IDs, el recibo y la clave existente. No se consultará
OOS ni producción. La revisión de referencia automatizada es un control
adicional y no sustituye el dictamen independiente. En paralelo, probar
la integridad de los artefactos y restauración en una carpeta aislada.
Si falta evidencia o autorización, conservar el bloqueo exacto.

### Recibo de ejecución: revisión inicial y preintegración

- Paso 1 **EN REVISIÓN**. Se conservaron los 30 casos, se reconstruyeron sus
  velas disponibles al corte y se selló el paquete sin nombres del detector
  ni resultados. Control mecánico OHLC independiente del código detector,
  sellado antes de cruzar con la clave: 5 saltos descartados a favor de C2,
  14 aciertos de ambas versiones, 8 sin evidencia suficiente y 3 cruces
  continuos marcados por C y no por C2. En esos tres cierres (dos H1 y uno M15)
  cambió el estado estructural después de **la misma reapertura del 7 de abril
  de 2025** en el eje del archivo. El control prueba el lado de apertura y
  cierre, no que el BOS completo de C fuera correcto. No se presume que sean
  tres fallos independientes ni se ajustó el candidato sobre esos casos.
  Pendiente: adjudicación separada y verificar qué ancla/nivel seguía válido.
- Paso 2 **PARCIAL**. Cobertura adicional sintética: igualdad de cierre, mecha,
  salto sin recruce, posible recruce sin continuidad acreditada, nivel aún
  desconocido, hueco y ambos sentidos. Ninguna de estas pruebas certifica el
  calendario histórico del servidor.
- Paso 3 **SIN ABRIR**. Propuesta para registrar antes de la primera lectura:
  mínimo 12 sesiones distintas, 3 reaperturas y 20 casos adjudicados con las
  clases de decisión cubiertas; no sumar dos escalas de una misma reapertura
  como observaciones independientes. Cero fallos de causalidad, cierres
  duplicados, saltos adjudicados dados por ruptura o pérdidas atribuibles al
  cambio en cruces estructurales válidos. Para cruces comunes, informar
  latencia y exigir que la mediana de C2 no empeore más de una vela cerrada de
  su escala. No contar `SIN_EVIDENCIA` como aprobado ni cambiar umbrales
  después de ver el tramo. Estos mínimos son una puerta interna, no una
  garantía estadística ni un calendario confirmado.
- Paso 4 **PARCIAL**. Copia SQLite restaurada con el SHA original e integridad
  validada; los 30 casos volvieron idénticos. Observador exclusivamente de
  laboratorio, apagado por defecto; compara cierres idénticos en D1/H4/H1/M15,
  no usa red ni publica, y dos procesos separados emitieron el mismo recibo
  al mismo corte. No es instalación del motor ni prueba de la vuelta del
  runtime. Pasaron 170 pruebas. Los recibos están bajo `Revision_Ciega`
  en la corrida local C2.
- Pasos 5 y 6 **NO INICIADOS**. Sigue pendiente la revisión de estructura, el
  tramo reservado, la verificación operativa y la autorización correspondiente.

**Rastreo de las tres discrepancias:** ver [informe de auditoría C2](INFORME_AUDITORIA_C2.md).
La reapertura común explica el cambio del nivel protegido. Se probó con y sin
ese cambio manteniendo cada prefijo. Sigue pendiente adjudicar la estructura
en controles independientes antes de abrir OOS.

## Ciclo de investigación causal multisesión

Propietario: Dot. Rama de laboratorio separada desde c5f7ded; no tocar main.
Entrada: el grafo sellado C/C2 de desarrollo, 2024 para calibración y
2025 para replay. No incluir la muestra reservada ni el runtime.
- [x] Contrastar las reaperturas por grupos independientes, no por número de marcas.
- [x] Verificar causalidad y vigencia de los niveles protegidos en cada alcance.
- [x] Añadir una vista de clasificación estructural y explicar todos los cierres D1.
- [ ] Separar controles automáticos, revisión ciega y validación externa.
- [x] Guardar evidencia, sostener continuidad de investigación y documentar límites.

## Objetivo 01 · Lectura estructural fiable del mercado

Reconstruir y explicar la estructura acumulada de EUR/USD en D1/H4/H1/M15
usando fractales dinámicos y un grafo causal. La herramienta debe distinguir
cruce de precio y ruptura estructural, identificar niveles protegidos,
retrocesos, continuaciones, giros y rangos, y explicar por qué conserva o
invalida un sesgo. Debe poder reconstruir cualquier corte del replay sin
velas posteriores. No se exige porcentaje de días con sesgo: primero
calidad y evidencia; cobertura y precisión se miden, no se fuerzan.

Cierre solo con replay reproducible, revisión ciega y validación estructural
independiente, más datos reservados. Si queda un límite insuperable,
documentar lo que se probó y qué conclusión no puede sostenerse.
El laboratorio no modifica main ni producción y no ejecuta órdenes.


Hipótesis experimental C3 (no aprobada): un cruce bruto fallido no consume el
objetivo para siempre. Marcar por separado nivel cruzado y nivel consumido por
BOS/CHoCH. Un nivel previamente cruzado sigue inhabilitado como protección
opuesta. Nunca aceptar un salto de reapertura, un cruce sin cierre, ni
continuidad a través de hueco no acreditado. Primero estudiar solo D1 y
los mismos 259 cierres, sin abrir fechas reservadas.

### Ciclo verificado: reaperturas, protección y explicación D1

- **Reaperturas:** 52 semanas distintas, 208 bordes observados en cuatro
  marcos, no 208 repeticiones independientes. C marcó 15 BOS en 11 semanas
  con apertura ya al otro lado del nivel. C2 no marcó ninguno de esa clase
  y conservó los seis BOS en los que la apertura no estaba ya al otro lado
  (cinco semanas). Registró 23 saltos en 15 semanas como observaciones,
  no como rupturas. Panel local ciego: 17 reaperturas distintas, sin
  incluir la del 7 de abril ya investigada. Aún sin etiquetas independientes;
  hay que añadir controles sin marcas antes de estimar errores generales.
- **Niveles:** auditoría SQL independiente del algoritmo detector:
  3.018 BOS aceptados entre C y C2 con pivote y protección opuesta
  conocidos al abrir la vela de prueba. En 40.064 cierres direccionales
  de las cuatro escalas, no hubo cierres más allá del nivel protegido
  que siguieran marcados activos. Esto prueba coherencia y causalidad
  dentro del modelo, no cuál nivel representa mejor el mercado.
- **Los 259 cierres D1** quedaron clasificados con motivos, sin cambiar
  el sesgo original: 67 en rango sin dirección confirmada; 49 retrocesos
  con protección intacta; 32 de tendencia vigente sin BOS nuevo; 4 de
  continuación con BOS; 3 de giro confirmado; 1 de primera estructura
  confirmada; 4 de alerta de giro; 92 de transición todavía sin confirmar;
  y 7 inciertos. Los 7 son 2 bordes sin acreditar, 3 sin extremos nuevos y
  2 con solo un lado confirmado. Rango medible no implica consolidación
  predictiva. Se compararon los 259 prefijos por método sin información futura.
- **Las 96 transiciones D1:** 4 fueron el propio cierre de alerta;
  40 esperaban una nueva pareja de giros; 31 tenían pareja y esperaban
  una ruptura al cierre; 21 tenían niveles frescos ya cruzados y consumidos.
  Duraciones por episodio: 28, 35, 17 y 16 cierres. Los 96 motivos se
  reprodujeron cierre por cierre con su prefijo, sin usar el día posterior.
- **Prueba de corrección C3:** separar un cruce observado de consumir un nivel
  por un BOS o CHoCH confirmado sí permite un recruce legítimo en pruebas
  sintéticas. Sin embargo, **no cambia ninguno de los 259 estados D1**
  ni los conteos estructurales sobre este desarrollo. Pasaron 259 prefijos
  por variante y C2 se reprodujo con su hash original. No promover C3
  ni relajar la confirmación por estos resultados.
- **Fractales sin conteo fijo:** conservar C2 (0,520003 % D1 calibrado
  solo en 2024) como candidata y D como referencia adaptativa. Con
  los mismos cierres D1, C2 dio 70 extremos y D dio 58, ambas con una
  vela de latencia mediana. Menos extremos o más días con sesgo no
  establecen validez superior. No se recalibró con 2025.
- **Evidencia:** 178 pruebas. Recibos privados de metodología,
  transiciones y C3; las salidas se guardan por hash. Grafo causal de
  mercado ampliado con una vista D1 enlazada por cierre y con evidencia
  anterior; [grafo de conocimiento de este ciclo](GRAFO_CONOCIMIENTO_METODOLOGIA_C2.json)
  separado y versionado. Las velas y las claves ciegas no se publican.

**Dirección recomendada para la investigación:** conservar C2 como candidato
de laboratorio y añadir la clasificación de movimiento como capa descriptiva,
no como otro filtro de entrada. Una ruptura de precio y un BOS ya no se
deben presentar como si fueran lo mismo. Siguiente ciclo: adjudicar
reaperturas independientes y días de transición prolongada, añadir controles
sin evento y cerrar criterios antes de acceder a datos reservados.
El reloj/calendario del servidor y la calidad comparativa externa siguen
sin acreditar. Ni main, ni producción, ni órdenes.

### Revisión ciega de 17 reaperturas + 10 controles

La anotación geométrica se selló antes de consultar las marcas C/C2,
con un solo episodio por semana. Se añadieron 10 reaperturas distintas
sin marcas de ambos detectores, para comprobar también casos negativos.

| Lectura de velas sin ver la variante | Casos | BOS/CHoCH aceptados C | BOS/CHoCH aceptados C2 |
| --- | ---: | ---: | ---: |
| Abrió más allá del nivel y no volvió a cruzarlo | 10 | 6 | 0 |
| Abrió más allá, volvió al otro lado y cerró más allá | 3 | 3 | 0 |
| Abrió del lado previo y cruzó al cierre | 4 | 4 | 4 |
| Controles sin cierre más allá | 10 | 0 | 0 |

El punto débil de C2 es **no distinguir tres recruces observables
de un salto sin regreso**. OHLC prueba que volvió a visitar el otro lado
antes de cerrar, pero no da precio ejecutable ni prueba por sí sola un
BOS con el nivel protegido correcto. Se anotan esos tres como
**candidatos de recruce**, no como falsos negativos estructurales ya probados.
Siguiente hipótesis: una marca separada de recruce de reapertura y un
ensayo de continuidad/protección, sin volver a activar los saltos puros.
Se trata de una revisión geométrica ciega, no una validación externa
estructural y no estima una tasa general de aciertos. OOS cerrado.

En los tres recruces, el estado anterior coincidía entre las variantes:
dos eran continuaciones bajistas con protección intacta (H4 y H1) y el tercero
empezaba en transición (H1). C emitió dos continuaciones y un giro; C2 los
conservó como saltos. Esta diferencia orienta una hipótesis comprobable:
separar y estudiar los recruces que refuerzan una estructura ya vigente
antes de permitir que un recruce confirme un giro. No se aplicó el cambio.

Resultados sellados reproducidos: 181 pruebas y recibo privado
revision-ciega-17/recibo_geometria_ciega.json. Ni main ni OOS cambiaron.

### Ajuste C4 del Objetivo 01
Hipótesis: guardar el recruce visible al cierre como observación causal
separada, sin cambiar el detector, el sesgo ni el significado de BOS.
- [x] Recomprobar casos sellados y bordes negativos (igualdad, falta de retorno).
- [x] Comparar todos los saltos registrados por C2 y verificar cortes de visibilidad.
- [x] Vincular el nuevo diagnóstico a vela, nivel, estado previo y supuesto de continuidad.

Resultado C4: 23 saltos de reapertura de C2 en el replay 2025 (EUR/USD):
20 sin recruce, 3 con recruce observable (2 H1, 1 H4, tres semanas).
El ajuste deja una arista al cierre, nivel conocido, estado anterior y
calendario provisional. Reprodujo los 3 casos ciegos por nivel exacto
y no etiquetó erróneamente los otros 24. Hubo 88 cortes antes/después
del evento sin exposición prematura y 185 pruebas aprobadas.
No se añadió ningún BOS ni se cambió el sesgo: es un observador sobre el
grafo C2 inmutable. Se requiere adjudicar qué protección estaba vigente
antes de usarlo como confirmación estructural. Sigue sin certificar el
calendario, simular fills, tocar main, desplegar o abrir OOS.

Evidencia local: ciclo-recruce-c4-sellado/recibo_c4.json y control ciego;
grafo fuente sellado y recibo verificados. Nota: los dos estados bajistas
previos y el estado en transición no se usan para decidir el recruce,
sino para revisarlo posteriormente.

### Adjudicación causal del nivel protegido
- [x] Reconstruir la estructura previa de C/C2 en el mismo cierre verificable.
- [x] Distinguir continuación con mismo nivel, cambio de anclaje y transición.
- [x] Medir contacto de mecha y temporalidad de la evidencia sin promover señales.

Resultado en los tres recruces. C y C2 coinciden en vela previa y régimen;
la evidencia del nivel se exigió antes de abrir cada vela.

| Caso | Protección al corte previo | Lectura del recruce |
| --- | --- | --- |
| 10-feb, H4 bajista | Mismo máximo protegido en ambas versiones; ni la mecha lo tocó | Continuación candidata sin cambiar el ancla |
| 16-jun, H1 bajista | Máximo vigente intacto, incluso para la mecha | C elegiría un máximo más alto, ampliando el rango protegido; no darlo por equivalente al caso H4 |
| 24-feb, H1 alcista | Estado previo en transición, sin nivel protegido activo que permita hablar de continuación | C marcó giro, pero aquí queda pendiente de confirmación estructural |

Fechas del eje del archivo. Los 20 saltos sin recruce quedan excluidos de esta
adjudicación. Los tres análisis se repitieron con el mismo recibo, junto a 188
pruebas. Resultado local: ciclo-proteccion-c4/recibo_proteccion.json.
No se cambió el sesgo ni se adjudicó un BOS nuevo. Próximo ensayo conservador:
observar la continuación que conserva el ancla (caso H4) en otros episodios
antes de estudiar ascensos de ancla o giros; no reajustar sobre estos tres.
La revisión externa y los datos reservados siguen abiertos como requisitos,
no como permisos para desplegar.

### Replicación de continuación sin mover la protección
- [x] Aplicar el mismo criterio a EUR/USD, GBP/USD y USD/JPY ya usados
  en desarrollo: calibración por símbolo 2024, replay 2025.
- [x] Separar candidatos con la misma protección de reanclajes,
  transiciones y controles negativos, sin pasar ninguna marca a BOS.
- [x] Cotejar prefijos, contar semanas distintas y dejar OOS cerrado.

Criterio previo al ensayo: el recruce del precio solo se clasifica
como candidato si hubo recruce visible, el precio va con el régimen
vigente, la mecha ni siquiera toca el nivel protegido conocido al abrir,
ambos controles ven la misma protección anterior, y la continuación de
referencia coincide en el nivel roto y conserva exactamente ese mismo
anclaje. Aun así no se certifica el calendario ni se habilita ruptura.

Resultado (calibración por símbolo 2024, replay de desarrollo de 2025):
68 observaciones de reapertura en D1/H4/H1/M15. 52 saltos sin recruce,
7 recruces sin continuación del régimen vigente, 4 exigirían cambiar
el ancla, 3 venían de una transición y **2** conservaron la protección.

| Símbolo | Candidatos con el mismo nivel | Nota |
| --- | ---: | --- |
| EUR/USD | 1 | H4 bajista, semana del 10-feb (caso ya conocido) |
| GBP/USD | 1 | M15 alcista, semana del 27-oct (caso adicional) |
| USD/JPY | 0 | Ningún caso satisface las mismas condiciones |

Dos semanas distintas y ambos sentidos, pero **no hay una segunda
réplica en H4**. Los cruces de divisas comparten mercado y no son una
estimación de precisión general ni una validación reservada. Se comprobaron
9 prefijos incluido cada candidato y controles negativos; 191 pruebas.
Conservar como observación, no como confirmación estructural ni señal.
Recibo local ciclo-replicacion-ancla/recibo_replicacion.json.
Próximo control: buscar casos en semanas nuevas, predefinir la etiqueta
con protección previa y no compensar poca muestra con más marcos del mismo
episodio. Ninguna ampliación operativa ni acceso al OOS en este ciclo.

### Vía paralela: lectura estructural y construcción de setups

Los casos de reapertura no son el denominador de oportunidades. Separar
E01–E08 del armado del setup. En este ciclo conservar ambos motores:
C2 para recuentos estructurales; el replay Fase 8 para el embudo del setup.
No mezclar sus eventos ni cambiar sus reglas. Hacer E05 (funnel con motivos)
y E06 (quitar solo los eventos D1 y comparar resultados) en EUR/USD 2025.
Probar qué efecto tendría interpretar D1 como filtro obligatorio, sin
implementarlo en el motor. No publicar velas ni desbloquear OOS.

E04: sensibilidad exploratoria EUR/USD con multiplicadores 0,75 / 1 / 1,25
sobre la escala de 2024, decididos antes de ejecutar; 2025 se mira solo
como desarrollo. No seleccionar el factor por cantidad de marcas o sesgo.

#### Resultado del embudo y de la prueba sin D1 (desarrollo 2025)

| Medida | Resultado |
| --- | --- |
| Reaperturas/recruces bajo condición estricta, tres pares | 2 de 68: no equivale a oportunidades totales |
| BOS observados por C2, EUR/USD | H4 66, H1 282, M15 1.145 |
| Embudo separado del replay Fase 8, EUR/USD | 42 BOS H4 y 309 FVG H4; 32 escenarios compuestos; 22 alcanzaron toque H1; 7 confirmados, 19 invalidados, 6 sin evidencia por hueco M15 |
| Quitar eventos D1 en Fase 8 | 24.855 cortes M15; cero cambios en transiciones |
| Exigir D1 de C2 alineado al nacimiento (contrafactual) | 7 de 32 seguían disponibles, 3 de 7 confirmados se conservarían; 4 confirmados se perderían (1 con D1 neutral, 3 en transición) |

En el código observado, el setup nace de BOS H4 y FVG H4 vinculados, espera
toque H1 y confirmación M15. D1 se registra como contexto, no interviene
en esa admisión. La prueba no acredita otros flujos ni la rentabilidad.
Las cifras de BOS C2 y Fase 8 no se suman ni se usan indistintamente.

E04: al multiplicar el umbral C2 por 0,75 / 1 / 1,25 los días D1 con
dirección fueron 168 / 89 / 71; los BOS H4 fueron 84 / 66 / 51.
El umbral mueve la cobertura, no nos dice qué marca es correcta.
No se eligió una variante por cantidad. Mantener D1 informativo; el siguiente
control ciego debe distinguir continuación interna, reversión externa y
no-eventos en cortes iguales. Vincular esa investigación con el setup sin
cambiar la regla de admisión ni abrir datos reservados.

- [x] E01: recuento estructural de referencia; pendiente juzgar aciertos y omisiones.
- [x] E04: sensibilidad de desarrollo, sin elegir ganador.
- [x] E05: embudo con descartes de escenarios y huecos.
- [x] E06: prueba de independencia de D1 en el replay Fase 8.
- [ ] E02/E07: comparar a ciegas la estructura interna y la externa, con controles de no-evento.
- [ ] E03/E08: validar persistencia y diferencias por régimen en evidencia independiente.

Evidencia privada: embudo-e05-e06, recibos de embudo y sensibilidad; 192
pruebas. Los tipos de cambio de referencia del BCE son orientación diaria,
no OHLC H4, ni un indicador del calendario del bróker. ZIP existente en Eva:
no se publicó ni se trasladó. main, producción y OOS intactos.

### E02: inventario de contexto entre M15 y H4 (lectura preliminar)

- [x] Confirmar el alcance en el codigo local y contar casos candidatos sin tocar el motor.
- [x] Preparar 12 láminas ciegas con controles de no-evento, mecha, hueco y cierre propio.
- [ ] Contrastar con revision visual independiente antes de etiquetar pivotes internos o externos.

El motor activo ejecuta cada marco por separado, pero mantiene una sola
tendencia, aviso y ancla por marco. C2 tambien expone un solo estado y
estructura activa por marco y corte; `EXTERNAL_CANDIDATE` es una etiqueta por
magnitud, no demuestra jerarquia estructural. No cambiar la admision del setup.

En EUR/USD 2025, de 1.145 BOS M15 aceptados por C2: 304 fueron en sentido
contrario a H4 con ancla intacta incluso en la mecha, 272 alineados con
ancla intacta, 4 pasaron el ancla solo con mecha, 17 cerraron del otro lado
sin cambio H4 al mismo corte, 1 coincidió con un cambio H4 y 547 no tenian
H4 direccional con proteccion identificable al abrir M15. Por separado,
29 CHoCH H4 cerraron del otro lado de su propia proteccion anterior y
pasaron a transicion, no confirmaron giro en ese corte.

Reproduccion: usar solo la SQLite C2 sellada de desarrollo, SHA-256
`2b92626724726812481fcf2effcc33eae93e6fe266586bc5671321d7178c3425`.
Para cada BOS M15 aceptado, tomar la vela del mismo cierre y el ultimo
`BIAS` H4 disponible en la apertura M15; seguir su arista `active_structure`
hasta el BOS protegido. Buscar el estado/ancla H4 en el cierre M15 para
distinguir coincidencias de corte, luego comparar cierre y extremo M15
con el nivel en direccion invalidadora. Para los CHoCH H4 aceptados,
seguir `break_close` y repetir el contraste con su propio H4 previo.
Intervalo: [2025-01-01, 2026-01-01), reloj del replay, no UTC certificado.

Los 304 son ejemplos de coexistencia entre marcos, no oportunidades
ni validacion de dos estructuras simultaneas dentro del mismo marco.
No se abrio la reserva ni se modificaron detector, admision o produccion.

### Contraste independiente de la lectura estructural (E02/E07)

- [x] Cotejar los cuatro recuentos declarados con el manifiesto EUR/USD local.
- [x] Comparar los cuatro CSV adjuntados al otro laboratorio con los originales de Eva: 4/4 idénticos byte a byte por SHA-256.
- [x] Sellar las fichas ciegas, la plantilla común y la clave por separado.
- [ ] Intercambiar solo respuestas independientes ya congeladas; juzgar diferencias de pivote y protección.
- [ ] Congelar la regla aceptada y auditar qué tramos de 2026 permanecen realmente intactos antes de abrirlos.

Recuentos y huellas cotejados: los cuatro archivos adjuntos coinciden con los CSV de EUR/USD del ZIP original y su manifiesto.

| Marco | Filas | SHA-256 del CSV declarado por el manifiesto local |
| --- | ---: | --- |
| D1 | 777 | `22e8e7977033c173f3d1faf16b65fdd41be247ae6893eb6e9da63ef6c0e62e67` |
| H4 | 4665 | `3acec85ac68fd9476fbeaacebd043e12a1abcbf33d3926550d676d95a8faaed6` |
| H1 | 18650 | `b9cdc1dc6e3c7fb4658665aebfc778d8880c899a558b4894d1d36ec06d575a08` |
| M15 | 74593 | `8f97bc26ed0c3ecbe0a6c85e090bd38b8e56f1081ae3d00c9525cbf03b5f427c` |

2024 es contexto/calibración y 2025 desarrollo en orden cronológico. El
paquete local `e07-contraste-ciego-v1` se regenera con
`10_LABORATORIO/Experimentos/preparar_contraste_e07.py <carpeta-grafo-C2> <salida-local>`.
Son 12 cortes de desarrollo en seis grupos de control, visibles en
`laminas_ciegas.html`, sin dictamen del motor; cada eje usa tiempo
del bróker y solo muestra velas cerradas hasta el corte. La plantilla JSON,
equivalente al registro YAML propuesto, recoge sesgo previo/actual, estructuras,
fase, nivel protegido, marco y hora en que se conoció, origen, invalidación
y motivo. No confundir el muestreo por controles con una estimación de
frecuencias. La clave analítica queda local; no equivale a una revisión
independiente. Las series se conservan privadas. No se ha abierto la reserva,
cambiado la admisión del setup ni promovido reglas.


#### Coherencia del histórico de desarrollo: 18 de diciembre de 2026

Para cada vela madre con duración nominal, se exigió la cuadrícula
completa de aperturas hijas y que cada hija cerrara en su límite nominal.
Se reconstruyó apertura de la primera, máximo y mínimo del conjunto y
cierre de la última, con decimales exactos. Solo se usaron velas con
apertura y cierre en 2025 según el reloj del bróker. Es un criterio más
estrecho que los 259 cierres D1 y 24.855 cortes M15 del replay anterior,
que se filtraron por cierre. Las huellas se comprobaron sobre los archivos
completos sin usar precios de 2026 para calibrar ni evaluar.

| Reconstrucción | Madres en 2025 | OHLC idénticos / comparables | No comparables |
| --- | ---: | ---: | --- |
| D1 desde H4 | 258 | 205/205 | 53 de duración no nominal |
| H4 desde H1 | 1553 | 1499/1499 | 53 de duración no nominal, 1 cuadrícula incompleta |
| H1 desde M15 | 6213 | 6158/6158 | 53 de duración no nominal, 1 cuadrícula incompleta, 1 cierre hijo no nominal |

Total: 7862 reconstrucciones comparables, cero diferencias OHLC. Los
casos no comparables no son necesariamente velas perdidas; no se
rellenaron y esto no certifica el calendario histórico ni el UTC.
Evidencia local: `contraste-csv-library-20261218/recibo_coherencia_desarrollo_2025.json`.
Sigue abierto el contraste de dictámenes ciegos; identidad de datos no
equivale a validación de la interpretación estructural.


### Seguimiento de las preguntas de GPT

[Respuestas trazables y ficha de 259 cierres](RESPUESTAS_AUDITORIA_FRACTAL_D1.md).
Estos ítems amplían los experimentos abiertos; no son otro plan ni
autorizan despliegue.

- [x] Conciliar el cero del adaptador antiguo con los 89 de C2 y separar los 170 cierres sin dirección por motivo.
- [x] Medir qué sobrevivió al corte de 2024 y auditar las reaperturas direccionales D1 sin imputar cierres.
- [ ] F-01 (E01/E04) Auditar igualdad, repetición y doble extremo: comparar la base contra la regla asimétrica ICT3 y contra desplazamiento, una sola decisión a la vez, con ID, origen, confirmación y motivo por evento. No asumir el orden de dos extremos en la misma vela.
- [ ] F-02 (E02/E05) Registrar el motivo de cada nivel consumido sin BOS (24 en el corte D1), distinguir aviso válido de omisión y comparar con niveles no consumidos; auditar eventos positivos, negativos y huecos.
- [ ] F-03 (E02/E07) Contrastar a ciegas las 12 fichas ya selladas, luego probar jerarquía interna/externa y ciclo de vida por marco: activo, consumido, reemplazado, invalidado o suspendido. Exigir reconstrucción por corte sin reescribir el pasado.
- [ ] F-04 (E03/E08) Revisar una muestra por régimen de los 67 rangos, 96 transiciones y siete incertidumbres; medir etiquetas correctas y estructura omitida, no maximizar cobertura. No usar 2026 para ajustar.
- [ ] F-05 (paridad de laboratorio) Emitir la misma evidencia del motor a ficha y gráfica: última dirección histórica, estado vigente, ID de ancla, marco, hora conocida y motivo. Probar paridad por prefijo e invalidación visible antes de integrar el replay candidato.


### Revisión externa: autoridad de cada ruptura (INV-01 a INV-10)

La opinión externa confirma que pudo leer la auditoría y el CSV en GitHub.
Sus hipótesis no son todavía un replay independiente. Los siguientes
subchecks se añaden a F-01…F-05 para evitar repetir planes o experimentos.

- [ ] **F-01a · INV-01/02/03.** Comparar en el mismo prefijo cinco velas estrictas, continuidad por sesiones compatibles y desplazamiento. Etiquetar por separado cierre acreditado, pausa compatible y hueco sin explicar; no inferir que toda pausa es normal. No reiniciar ni conservar autoridad por costumbre: probarlo con controles.
- [x] **F-02a · INV-05.** Conciliar 32 niveles consumidos D1: 8 con BOS y 24 sin BOS. Para cada uno registrar nivel, hora desde la que se conoce, dirección, cierre, hueco, estado/ancla antes y después y condición exacta que lo admitió o no. Registrar mecha, salto y cierre como fenómenos distintos, sin asumir que las tres geometrías consumen niveles.
- [ ] **F-02b · INV-05/06.** Separar la causa mecánica de la decisión correcta. Contrastar los 24 sin BOS con ocho BOS y controles de no consumo; en las 96 transiciones, probar si una ancla externa previa seguía justificadamente vigente y medir omisiones, avisos válidos y casos indeterminados.
- [ ] **F-03a · INV-04/09.** Probar en D1, H4, H1 y M15 memoria interna y externa simultánea, con IDs, relación padre-hijo, niveles ancla y ciclo de vida. Un quiebre interno no cambia la protección externa; una infracción solo cambia el alcance que la pudo conocer. Auditar cierres, mechas y huecos con láminas y sin reescribir el pasado.
- [ ] **F-04a · INV-06/07/08.** Cotejar dictámenes independientes congelados contra los 259 registros; medir desacuerdos por régimen, incluyendo los 67 rangos y las 96 transiciones. Reportar por separado acuerdo, falso cambio de sesgo, estructura omitida y falta de evidencia; los recuentos del propio motor no son referencia independiente.
- [ ] **F-05a · INV-09.** Emitir cuatro campos separados a ficha y gráfica: sesgo estructural, momentum, fase y estado de protección. Comparar IDs, valores, vigencia e invalidaciones al mismo corte; D1 sigue como contexto, sin añadir filtros.
- [ ] **Validación reservada · INV-10.** Congelar criterios, código, parámetros y fechas realmente no vistas antes de leer la reserva. Repetir prefijos y replay base, incluido el efecto en los 32 escenarios, sin retocar por cobertura. No afirmar que todo 2026 es muestra nueva si un tramo ya fue usado.

**Orden aprobado para el laboratorio:** F-02a primero; los 12 casos de
F-03 se pueden revisar en paralelo. Ninguna variante cambia el motor antes
de conocer los resultados del control. Órdenes y producción quedan fuera.


#### Resultado F-02a: causas mecánicas conciliadas

De los 24 niveles D1 consumidos sin BOS: 12 no eran el objetivo de la
dirección vigente/propuesta; 4 emitieron CHoCH de aviso; 3 se consumieron
en el mismo cierre que un aviso sobre otro nivel; 3 no tenían dirección
clasificable; 1 pertenecía a un par anterior al aviso y 1 se consumió
al cruzarse en un hueco sin verificar. Los otros ocho sí originaron BOS.
Son causas del código, no el juicio de que las 24 decisiones sean correctas.

El 3 de enero de 2025, en el eje del bróker, el clasificador marcó un
nivel como consumido al atravesarlo entre cierres con discontinuidad.
No produjo BOS y ambos estados diarios quedaron UNKNOWN. Se ensayó
prohibir *solo* ese consumo por hueco: cero cambios en 259 sesgos y
misma huella del grafo emitido en 2025. No promover esa variante por
este caso. El ledger privado guarda la protección y la dirección antes
y después, tiempo de conocimiento de cada nivel y razón exacta.
C2 congelado reproducido en 29 cortes del ledger; contrafactual en 259
prefijos. Siguiente: F-02b, controlar si el descarte fue correcto y no
solo explicar por qué ocurrió. No se abrió la reserva.

#### F-02b y F-04a: contraste preparado, dictamen pendiente

- [x] Congelar paquete ciego F-02b: 24 descartes sin BOS, 8 BOS y 32
  controles con nivel aún disponible. El salto o continuidad coincide
  en 32/32 comparaciones; el sesgo previo coincide en 31/32; 16
  controles muestran mecha y cierre de vuelta. No se ocultó el
  desacuerdo de emparejamiento.
- [x] Localizar los episodios para F-04a, sin confundirlos con dictámenes:
  67 cierres RANGO forman una sola racha de etiqueta (8 ene–10 abr);
  96 cierres TRANSITION forman cuatro (28/35/17/16). Separamos inicio,
  punto medio, último cierre y primer cierre fuera: 20 fichas.
- [ ] Congelar dictámenes independientes antes de revelar la clave
  mecánica. Contrastar las 84 fichas; los 20 cortes centinela no
  sustituyen el cotejo de los 259 cierres requerido por F-04a.

**Hallazgo reproducible:** los 21 cierres de espera por nivel consumido
forman seis rachas, cada una con un solo pivote culpable distinto.
En 3–9 jun el máximo con origen 26 may, conocido desde el 28 may, se
agotó el 3 jun; el 10 jun entró un máximo nuevo en el par de referencia.
En 30 jul–5 ago ocurrió lo mismo con el mínimo originado el 17 jul,
conocido desde el 21 jul y agotado el 30 jul; el mínimo se renovó para el
cierre 6 ago. En ambos casos volvió a **esperar una ruptura al cierre**,
no a confirmar un sesgo. Los seis pivotes se agotaron por no ser el
objetivo direccional en ese cierre. Fechas en el eje del bróker.
Esto no decide si el motor debió conservar esos niveles, ni establece
que el mercado estuviera realmente en rango durante 67 cierres.

El control OHLC separado vio cruce al cierre en 20 de 24 descartes
(y en 6 de 8 BOS). De los 32 controles sin consumo, 31 no mostraron
ruptura y uno quedó sin evidencia suficiente. El control no puede
decidir si esos 20 cruces eran internos o externos. Queda el detalle
en `control_geometria.json`, fuera del paquete ciego.

**Evidencia local:** ejecutable
`10_LABORATORIO/Experimentos/preparar_contraste_f02b.py` sobre
grafo sellado, recibo F-02a y tabla de 259 cierres. Produce paquete,
plantilla y clave separada en
`10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/f02b-contraste-v1`.
84 fichas sin salida del motor; 85 cortes iguales al recomputar solo
hasta cada cierre. SHA-256 del paquete:
`5e83985f7d75146368b535ffaac302a5f52fa795179109109e23e0d27003cdaa`.
Sin 2026 reservado, órdenes, cambios al motor ni publicación.

### Rescate del clasificador BOS: control ICT 2.0 (18-dic-2026)

- [x] **F-03a, preparación.** Auditar el `bos.py.ref` ya rescatado,
  contrastar los contratos anteriores y ejecutar un control en EUR/USD.
  `bos.py.ref` marca cruces de cierre de un pivote confirmado, pero no
  sabe si es interno o externo. Se adaptó al laboratorio solo su
  geometría, conservando la ventana antigua para usarla como control,
  no como requisito de ICT 4.0. No se usa ATR ni volumen en este control.
- [ ] Comparar la hipótesis de jerarquía con dictamen ciego y luego
  probar dos memorias independientes por temporalidad. No reactivar
  el detector antiguo como reemplazo.

| Marco | Cruces control ICT2 | BOS candidatos C2 | Mismo cierre, lado y nivel |
| --- | ---: | ---: | ---: |
| D1 | 16 | 8 | 2 |
| H4 | 105 | 66 | 21 |
| H1 | 401 | 282 | 73 |
| M15 | 1722 | 1145 | 255 |

El control ICT2 detectó 6/24 descartes D1 con el mismo cierre, lado y
nivel; en otros 4 detectó otro nivel o lado y en 14 no detectó cruce.
Marcó cuatro D1 sobre cortes no continuos; esto no demuestra cuatro
errores, y tampoco que más cruces signifiquen mejor estructura. La
corrida reprodujo 259 prefijos D1 y tres por cada marco restante.

Prueba sombra sobre los mismos 24 descartes, sin reetiquetar BOS:
3 candidatos a ruptura interna con protección intacta, 4 avisos de
ruptura del propio nivel protegido, 3 cierres que atraviesan la
protección al cruzar otro pivote y 14 sin base suficiente para
clasificar (4 geometría, 10 protección previa). No son dictámenes
independientes. No cambia ningún sesgo ni activa entradas.

Referencias: `04_MOTOR_TECNICO/Estructura/BOS/Fuentes_ICT2/bos.py.ref`
y su documento `02_MSS_CHOCH.md.ref`; [jerarquía ICT2](https://github.com/vjack666/ict2.0/blob/f453bf2a9d35997cec774048a7ead25237399ac9/.hermes/plans/2026-08-16_1345_JERARQUIA_SWING_HTF.md);
[contrato SMC-SYSTEMS](https://github.com/vjack666/SMC-SYSTEMS/blob/a546fc218dde32689910abb7584c6964a37bf15f/docs/plan/CONTRATO_BOS_CHOCH_CANONICO.md).
Del contrato se rescata distinguir cruce por cierre, ciclo de vida por
evento y aviso de giro, no la ventana fija ni exigir dos cierres a todo.
El motor ICT2 mantiene una protección operativa, no dos memorias
dentro del mismo marco; su tabla histórica además puede reescribir
estados anteriores. ICT3 y Enterprise v6 aportan referencias históricas
pero no se importan como clasificador. Sentinel no estuvo accesible en
la consulta al árbol fijado. Sin 2026 reservado, publicación ni producción.

Reproducción: `10_LABORATORIO/Experimentos/comparar_bos_ict2_ref.py`
sobre grafo sellado, ledger F-02a y el .ref. Recibo local en
`10_LABORATORIO/Backtesting/Local/Metodologia_Causal_C2/rescate-bos-ict2-v2`.

### Mini-checklist HSI (F-02b a F-05a)

Ver [clasificador jerárquico BOS / CHoCH](MINI_CHECKLIST_HSI_BOS_CHOCH.md).
Es una lista operativa hija; los criterios de cierre del plan padre no cambian.

HSI-01 cerrado como auditoría de fuentes y controles temporales, no como
validación estructural. El mini-checklist conserva la matriz y los
límites de reutilización. F-03a sigue abierto.
### Continuidad en GitHub

La rama main de GitHub es la fuente de desarrollo. La consolidacion
toma del PR #4 (a2db477) experimentos, pruebas, documentacion y evidencia
derivada publica. Deja fuera los cambios de conexion del escaner y la
grafica de produccion, y su prueba de integracion especifica. El
componente estructural de referencia se conserva para el laboratorio,
sin conectarlo al escaner o a la grafica operativa. El trabajo HSI
continua a partir de HSI-01 (a2b6b7b) y no reactiva componentes.
Los dos historiales de GitLab y GitHub se conservan; se trasladan
archivos revisados, no el historial privado. Los datos originales y
reservados quedan fuera de GitHub.

HSI-02 cerrado como capa observacional. F-03a, F-04a y F-05a siguen
pendientes; la clasificación de un cruce no determina su autoridad.

**HSI-03 (prototipo de F-03a):** dos memorias causales probadas. 175 cortes internos a contramano no alteraron la memoria principal. D1 no formó un par de estructura suficiente en el corredor; no se da la jerarquía por validada sin el contraste ciego.

**HSI-04/05/06:** HSI-04 preparado, sin dictamen blindado. HSI-05
acredita la paridad de 101 cortes en Chromium local sin activar el
motor. F-05a se limita al visor experimental; no se da por hecha
la integración de todos los visores. El candidato de desarrollo se
puede congelar, pero la reserva sigue cerrada. Ver mini-checklist.

### Continuación SLA: autoridad antes de promoción

El seguimiento se mantiene en [el checklist HSI, sección SLA](MINI_CHECKLIST_HSI_BOS_CHOCH.md#sla--autoridad-causal-de-niveles-estructurales-d1-primero).
El primer contraste separa el pivote que se cruzó del que protege el
movimiento. Aunque cuatro BOS cruzaron el mismo precio en ambos métodos,
ninguno eligió la misma protección. La fase siguiente prueba la
procedencia del nivel y su autoridad sin modificar el candidato HSI.
Conservar la opción de no atribuir autoridad y el registro a fecha de corte.

**Resultado SLA-04/05:** el linaje al corte y el alcance candidato se
pueden reconstruir sin ascender automáticamente un BOS de escala
estrecha. El grafo de SLA-09 se alimentará del primer BOS que asigna
el ancla, del padre que esa asignación identifica y de los cambios
posteriores por separado. Ver la evidencia y los límites en el
[checklist HSI](MINI_CHECKLIST_HSI_BOS_CHOCH.md).

**MSG D1:** el [checklist HSI](MINI_CHECKLIST_HSI_BOS_CHOCH.md) contiene
las 18 tareas y los comandos reproducibles. El historial y el visor
D1 no cambian el candidato de HSI. No se expanden temporalidades
ni se certifica una regla de autoridad sin validación independiente.

**MSG V2:** se añade una proyección causal tipada sin sustituir el
diario D1 ni el linaje SLA. El [checklist HSI](MINI_CHECKLIST_HSI_BOS_CHOCH.md)
registra diferencias de protección, límites de autoridad y pruebas
de reconstrucción. La evidencia sigue siendo de desarrollo, no reserva.

### Continuidad del laboratorio existente

Punto de partida: MSG V2 sobre `dbb1ac1`. Publicar solo destinos de
GitHub confirmados explícitamente, desde `Desarrollo_GitHub`; la raíz
GitLab se mantiene separada. El archivo C2 es referencia, no origen
para una fusión general. El [checklist HSI/SLA](MINI_CHECKLIST_HSI_BOS_CHOCH.md)
registra los dos controles recuperados, sin reabrir lo ya verificado.
Continuar con comparaciones descriptivas de SLA-10/11 sobre D1
desarrollo y 84 observaciones exploratorias; conservar abstención,
métodos y evidencia por separado. Sin tocar reserva, producción ni
operación de MT5.

**Avance después de la recuperación C2:** el contraste SLA-10/11 de
desarrollo está documentado en el checklist HSI/SLA. La falta de
autoridad interna no equivale a ausencia de estructura: cinco BOS
anidados quedaron bloqueados por protección principal suspendida.
Usar este resultado como hipótesis para examinar reaperturas en el
mismo diario MSG V2, no para elegir método, relajar automáticamente
la pausa o certificar por cobertura.

**Recuperación de autoridad D1.** Continuar dentro del mismo laboratorio
y del [checklist HSI/SLA/MSG](MINI_CHECKLIST_HSI_BOS_CHOCH.md).
SLA-10/11 conservan su verificación de desarrollo y amplían la aceptación:
repetir los 259 cierres con ambos métodos, distinguir pausas esperadas no
verificadas de huecos desconocidos y contrastar los cinco BOS y las 84
fichas con controles simétricos. SLA-13 exige paridad de transiciones y
regresiones sobre MSG V2; SLA-14 exige dictamen independiente. La
confirmación posterior de un pivote anterior a la pausa no prueba
continuidad. No abrir reserva, alterar el candidato ni promover a producción.

El primer contraste de recuperación ya elimina una reanudación
dudosa en ventanas fijas sin cambiar el diario vigente. No acredita
recuperación afirmativa ni desbloquea los cinco BOS internos. El paso
siguiente es verificar trayectos completamente observados y pruebas
de falsas invalidaciones antes de integrar estados al visor.

La prueba afirmativa posterior a la reapertura ya se ejecutó: controles
sintéticos en ambas direcciones, sin un caso real positivo en la muestra
de desarrollo. Dos cruces continuos en desplazamiento invalidaron el
mismo pivote suspendido que cruzaron. Conservar la regla vigente; buscar
validación independiente de evidencia positiva y negativa sin usar reserva
ni extrapolar a otras temporalidades.

**Resultado de calendario.** Las 52 pausas semanales muestran el
mismo hueco M15 de 48 horas; los dos cortes restantes tienen respaldo
público por fecha como festivos, no por hora de servidor. La comparación
condicional demuestra que el tratamiento de fines de semana cambia la
elegibilidad D1 y el estado de los cinco padres candidatos. No prueba
que se deban conservar de verdad. Mantener la regla actual y exigir
evidencia fechada del servidor demo y revisión independiente antes
de sumar autoridad o abrir otras temporalidades.

El cotejo por D1/H4/H1/M15 y las hipótesis de marzo/noviembre se
registran en el checklist SLA-10/11. El calendario sigue sin acreditar
a nivel de servidor; MSG V2 conserva la política de comparación en
diarios privados separados. Las fichas sin dictamen están preparadas,
no se reveló su clave ni se asume que han sido adjudicadas.

**Simetría.** Los 142 cierres fijos acreditados condicionalmente
provienen de tres pivotes; en la muestra original ya faltaban
rupturas externas bajistas en ventanas fijas. La prueba recíproca
confirma simetría del cálculo sobre esta muestra, no exactitud
de mercado. Paquete privado de cinco casos históricos y diez
controles emparejados sin dictamen, pendiente de revisión independiente.

**Linaje de desacuerdos D1.** Los 95 cierres con protección externa
distinta se reducen a siete pares de pivotes y adquisiciones. En
63 cierres los métodos comparten sesgo alcista; en 32 discrepan
hasta en la dirección. Cinco cierres ofrecen la coincidencia exacta
externa/interna entre métodos y se mantienen para revisión, no para
ajustar el motor. Auditar autoridad y elegir geometría requieren
evidencia independiente; no se trata el acuerdo como criterio de verdad.

Revisión causal de los siete pares: los dos prioritarios coinciden
en origen, objetivo y corte del BOS, pero difieren en el alcance
que le otorgan. El padre fijo estaba activo antes de abrir y no fue
invalidado al cierre. Los otros cinco son dos encajes geométricos
sin coincidencia completa, dos trayectos que no encajan y un padre
no disponible a tiempo. Esto no justifica reclasificar automáticamente;
se mantiene pendiente el dictamen independiente.

**Adquisición progresiva, hipótesis exploratoria:** el antecedente
interno de un pivote no se reetiqueta. En un caso ventanas fijas
otorgó autoridad externa tras el cruce de un objetivo mayor, pero
el nivel no estaba activo como interno inmediatamente antes. No
se trata como promoción automática: falta evidencia repetida e
independiente antes de cambiar la regla.


### Puerta de decisión D1: evidencia del corredor y continuidad

Para validar autoridad anidada no basta con que el movimiento entre en
el rango del padre: exigir identidad de pivote, objetivo y corte, y que
el padre estuviera vigente antes y después de la ruptura. En los dos
casos D1 prioritarios, quitar fronteras de calendario cambia la autoridad,
no la geometría. Conservar la política estricta hasta demostrar la cadena
o validar una reactivación nueva frente a controles negativos; el archivo
ampliado de ForexClub no reemplaza la fuente de desarrollo ya sellada.

### Protocolo prerregistrado: D1 en cinco instrumentos (18-dic-2026)

- Universo fijo: EURUSD, GBPUSD, USDJPY, AUDUSD y EURGBP de ForexClub demo.
- 2011: año completo de contexto inicial por instrumento. Calibrar escala solo
  con velas conocidas en ese año. No puntuarlo ni reconstruirlo con datos posteriores.
- 2012–2018: desarrollo cronológico. 2019–2023: validación cronológica, no abrir
  para el replay hasta fijar reglas, parámetros y criterios de éxito. No certificar
  independencia si no se demuestra que los cortes no informaron el diseño previo.
- 2024–2025: diagnósticos anteriores y control sellado de EURUSD por separado;
  no tratarlos como validación nueva. 2026 no se abre. Las fechas se aplican en el
  mismo eje temporal del archivo, sin certificar conversión UTC histórica.
- Tramos anteriores a 1999 de series con EUR: preservados y excluidos por
  procedencia no documentada. Resto anterior a 2011 queda fuera de este protocolo.
- Comparar misma geometría, escalas congeladas y cortes entre políticas. Exigir
  paridad causal por prefijos, trazabilidad de autoridad, controles simétricos y
  corroboración independiente de un ascenso interno→externo, sin convertir una
  coincidencia de precio ni un otorgamiento nuevo en ascenso. No ajustar para
  forzar direccionalidad. Si la evidencia M15 falta, no autorizar la excepción de calendario.
- Un archivo MSG V2 por símbolo, con IDs de eventos propios y referencia al
  manifiesto de origen; conservar los IDs y recibos históricos del EURUSD sellado.
  Ninguna autoridad se extiende a H4/H1/M15 durante esta etapa.

### Continuidad D1 de hasta 96 horas

Candidato de laboratorio sobre el mismo replay prerregistrado. El límite
se mide como apertura siguiente menos fin nominal anterior. Mantener
autoridad al reabrir si el nivel resiste; suspender si la apertura o el
cierre lo comprometen. Mecha aislada no basta. No promover señales sobre
el borde, no inventar velas y separar lo que supere 96 h. Comparar
contra el conservador congelado antes de validar o extender autoridad.

### Puerta previa a la validación de autoridad D1 (18-dic-2026)

1. Congelar versión, hashes de entrada, parámetros, corpus de episodios
   por par y los criterios de abajo. El comparador conservador y la
   regla de 96 h siguen disponibles. Cero referencias futuras, rupturas
   fabricadas en reapertura o reactivaciones sin un nuevo BOS causal.
2. Retroceso compatible: movimiento interno contrario y anidado con
   autoridad externa vigente e indemne. Confirmar continuación solo
   después de BOS de retorno; no confundirlo con reversión.
3. Consolidación: techo y piso causales observados, rechazos en ambos
   extremos, sin cierre válido que salga. Un rango compatible o
   indeterminado no acredita consolidación.
4. Reversión: CHoCH externo válido, transición, nuevos pivotes causales
   del lado contrario y BOS externo al cierre, con nueva protección.
   Reconfirmar el lado previo es una hipótesis distinta y no resucita
   una protección invalidada.
5. Revisión independiente sobre episodios de cada par: incluir ambos
   sentidos, casos admitidos y controles negativos (mecha, reapertura,
   autoridad suspendida y pivote viejo), dictamen sellado antes de mostrar
   veredictos. Exigir 100 % en controles duros de causalidad y seguridad.
   Documentar los desacuerdos estructurales; no resolverlos con cobertura.
   Si no hay casos positivos verificables para una etiqueta, no promoverla.
6. Solo después de resolver ese control, abrir 2019–2023 una vez bajo
   la metodología congelada, sin calibrar con esas fechas. 2026 sigue sellado.

### Regla de acreditación y prueba de ascenso

Dirección recordada es contexto, no sesgo. Acreditar solo si el último
nivel significativo mantiene autoridad externa, tiene un BOS causal
enlazado, no contradice el sentido de la memoria y sigue respetado al
cierre. Una mecha no confirma ruptura, pero puede descartar el origen
de un impulso particular bajo el contrato actual. En ascensos comparar
identidad, estado activo, padre y objetivos al abrir; guardar además
el objetivo original para la revisión. No aplicar la prueba de
reactivación pospausa a un nivel interno que nunca perdió autoridad.

### Evidencia de barrido en una revisión de ascenso

Clasificar cada nivel al corte por separado: mecha que cruza y cierra
de vuelta, cruce confirmado al cierre o salto de apertura. Si solo
barre el límite original del padre, no usarlo como ruptura de ese nivel.
Mantener barridos como contexto descriptivo, sin exigirlos en la regla
de ascenso ni inferir órdenes o ejecución. Esperar revisión independiente
antes de elegir entre el límite vigente y el original.

### Preparación del congelamiento D1 (no aprobado)

- Referencia candidata de desarrollo: `ac5ac534820abdf2dbd2d0ae58f8c4a8ccae98b0`.
  Evaluar la variante de 96 h contra la conservadora; no activar en producción.
  Mantener 2011 como contexto, 2012–2018 para desarrollo, 2019–2023 cerrado
  hasta aprobar esta puerta y 2026 sellado.
- Hipótesis que se propone congelar después del dictamen: una promoción
  requiere el mismo pivote interno activo, padre activo y causal, BOS continuo
  al cierre, objetivo superior y cierre más allá del límite original del
  padre. Una mecha, salto o recuperación de precio no bastan. El barrido es
  descriptivo, no requisito de la señal. Mantener separado sesgo acreditado
  de dirección recordada y no forzar direccionalidad.
- Usar los dos paquetes emitidos sin modificar (27 fases y 8 jerarquía);
  fijar el dictamen antes de comparar. El candado verifica paquete,
  rúbrica, casos y causalidad de la entrega. Una firma declarada no reemplaza
  la verificación de independencia; la lectura ciega interna es auxiliar.
- Para aprobar: resolver toda discrepancia de seguridad causal
  (pivote futuro, ruptura en reapertura, autoridad sin BOS o resurrección
  de nivel invalidado), documentar las discrepancias de interpretación
  y exigir ejemplos independientes de ambos sentidos para cualquier regla
  que se promueva. Sin evidencia suficiente, conservar el estado pendiente.
- Al aprobar: anotar versión exacta, hashes de paquetes y dictámenes,
  hipótesis y controles, tomar un congelamiento inmutable y recién ahí
  correr la validación fijada, sin reajustar con esos resultados.


## Contraste de las dos discrepancias D1
La auditoría focalizada de la base 601a9fa separa un cambio de escala por política (GBPUSD) de un protector intermedio sin autoridad externa probada (EURGBP). No promueve fractales ni sustituye el dictamen ciego. Ver controles y reproducción en [checklist HSI/SLA/MSG](MINI_CHECKLIST_HSI_BOS_CHOCH.md#adjudicación-focalizada-d1-base-601a9fa).


## Vigencia de la autoridad externa D1
El contraste dirigido discrimina sustitución en continuidad de un cambio de sentido con protección intacta. El primero aparece en desarrollo; el segundo no queda acreditado. No se introduce expiración ni se modifica el motor. Ver el [checklist HSI/SLA/MSG](MINI_CHECKLIST_HSI_BOS_CHOCH.md#transferencia-de-autoridad-d1-contraste-acotado-base-dce418f).


## Aceptación D1 · revisión externa
Unificado el paquete neutro de desarrollo. La recepción externa requiere un revisor no expuesto; solo tras bloquear su dictamen corresponde comparar la clave, dirimir discrepancias y decidir si procede el congelamiento. No se abren validación ni reserva.


## Aceptación D1 tras el primer dictamen
Recepción y contraste técnico completados. Las confirmaciones anticipadas y el uso de reversión sin protección nueva impiden congelar. Ver checklist HSI. No se modifica el candidato.


## Aceptación tras aclaración externa
Resuelta la causalidad de los fechados y normalizada la terminología. Falta adjudicar de modo independiente y específico el vínculo entre pivote interno y autoridad externa; el criterio de cruce aislado no se admite. Contraste de cuatro fichas preparado en el checklist HSI. No se cambia el motor.


## Cierre experimental: ascenso D1
Se cierra el contraste de cuatro fichas como investigación, con testigos de laboratorio y sin certificar el ascenso. D1 no puede congelarse bajo su alcance vigente sin aceptación independiente de la jerarquía. Revisar el checklist existente.


### 2026-12-19: evidencia auxiliar para la revisión focal D1

Evidencia neutral preparada y verificada. La metodología D1 no se congela hasta resolver de forma independiente la identidad del pivote, el alcance y el cierre decisivo. Sin replay general, órdenes ni producción.


### 2026-12-19: preparación técnica D1 → H4

- [x] Reutilización: `fractal_estructural.detect/run_frame` recibe cadencia y escala; comprobado con D1 (86.400 s) y H4 (14.400 s) en 32 prefijos sintéticos. El grafo anterior registra escalas separadas por marco; no constituyen parámetros H4 aprobados.
- [x] En el grafo multitemporal existente de EUR/USD 2024–2025, cotejado con su recibo, se verificaron 3.107 enlaces H4→D1 por variante C/C2 (6.214). Ninguna referencia futura u obsoleta al cierre. En 518 casos por variante ambos marcos cierran juntos: la nueva foto D1 está disponible al cerrar H4, no al abrir esa vela. No usar el enlace de cierre para simular decisiones al abrir.
- [x] Ruta del simulador identificada: reutilizar `Fase8/expectativas.contexto_diario` para diferenciar referencia y sesgo acreditado, y `replay_paridad_hsi05.projection` para mostrar solo marcas conocidas al corte. No trasplantar etiquetas ni recalcular el sesgo en el visor.
- [ ] MSG V2 actual: `audit()` carga D1 y `persist_frames` separa por método y corte, no por temporalidad. Antes de juntar las dos historias en un visor, separar la identidad por símbolo, marco, método y corte, y demostrar convivencia en un corte compartido sin mezclar estados. El grafo histórico multitemporal no certifica esta función de MSG V2.
- [ ] En laboratorio, integrar un punto de consulta explícito (apertura o cierre) y un contrato con sesgo acreditado, impulso, protección, objetivo, BOS/CHoCH, transición y referencias causales; estado sin evidencia cuando falte un campo. No usar el contexto D1 para forzar la dirección de H4.
- [ ] Activación y certificación H4: fuera de alcance. No promover la metodología D1 ni usar su autoridad como requisito operativo mientras falte la aceptación independiente. Reservas 2019–2023 y 2026 selladas. Sin órdenes ni producción.
