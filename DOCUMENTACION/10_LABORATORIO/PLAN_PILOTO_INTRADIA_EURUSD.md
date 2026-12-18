# ICT 4.0 · Primer piloto intradía de EUR/USD

**Área** Laboratorio y Auditoría · **Actualizado** 2026-12-17 · **Estado** Borrador para revisión · **Reemplaza** Ningún contrato.

**Decisión pendiente.** ¿Merece la pena repetir en otra muestra una entrada simulada tras la secuencia de fase 8? El primer paso es acreditar el reloj y los precios ejecutables. Hasta entonces solo se puede auditar la estructura.

**Límite permanente del piloto.** Solo investigación offline. `OBSERVE_ONLY_NO_ORDER` y `entry_authorized=false` en todos los estados. Sin órdenes reales ni demo, conexiones de ejecución, despliegue, cambios de producción, cuentas ni automatizaciones. Los nombres de archivos de evidencia son propuestas para el laboratorio privado.

## 1. Punto de partida verificable

| Ya documentado en la revisión 720dc6e | Trabajo pendiente |
| --- | --- |
| [Replay y pruebas](https://github.com/vjack666/ICT-4.0/blob/720dc6ede40becb7fd5b8a8eb83695ecbedb02d4/DOCUMENTACION/10_LABORATORIO/REPRODUCIR_BACKTEST_PUBLICO.md) y [lista de fase 8](https://github.com/vjack666/ICT-4.0/blob/720dc6ede40becb7fd5b8a8eb83695ecbedb02d4/DOCUMENTACION/10_LABORATORIO/CHECKLIST_OPERATIVO_FASE8.md). EUR/USD suma 74.593 cierres M15 y 99 casos, con 26 confirmados, 40 invalidados y 33 sin evidencia. | Contar cuántos candidatos llegan a tener precio de entrada y salida. Ninguno de esos conteos mide ganancias, pérdidas o aciertos. |
| [Definiciones V1](https://github.com/vjack666/ICT-4.0/blob/720dc6ede40becb7fd5b8a8eb83695ecbedb02d4/DOCUMENTACION/10_LABORATORIO/DEFINICIONES_FASE8.md). Memoria D de solo lectura, identidad de zona, cierres causales, tres prefijos y reinicio tras H1 documentados. El visor representa el cursor. | Verificar en una copia aislada que la simulación conserva los eventos y que agregar datos futuros no cambia decisiones anteriores. |
| [Cierre histórico y prueba futura](https://github.com/vjack666/ICT-4.0/blob/720dc6ede40becb7fd5b8a8eb83695ecbedb02d4/DOCUMENTACION/10_LABORATORIO/CIERRE_HISTORICO_Y_PRUEBA_FUTURA.md). Los tres años ya fueron examinados. La demostración pública es sintética. Los OHLC originales requieren acceso autorizado. | Acreditar UTC por tramo, calendario, bid/ask y costes. Reservar fechas nuevas y medir rendimiento neto fuera de muestra (OOS). |

Estas cifras proceden de los documentos enlazados. Esta propuesta no reproduce la corrida privada. Los mínimos existentes para comprobar patrones (cinco fechas comunes, 32 M15 verificables por día y 30 casos resueltos) tienen otro propósito. No certifican una estrategia.

## 2. Una sola hipótesis y una sola receta propuesta

**Hipótesis.** En EUR/USD, la primera confirmación válida de fase 8 en la ventana de Nueva York, simulada en el sentido del BOS H4 con las reglas siguientes, tiene una media neta superior a 0 R por operación en fechas inéditas. Se evalúan compras y ventas juntas. La referencia es cero tras costes.

### Del contexto al candidato

1. **D1.** Guardar el último BOS o CHoCH cerrado, su dirección, extremos de swings confirmados y hora de conocimiento. Si falta contexto, marcarlo insuficiente. Ni la coincidencia de dirección ni la disponibilidad del contexto diario condicionan la entrada.
2. **H4.** Reutilizar el vínculo explícito del motor D entre BOS y FVG activo del mismo impulso y sentido. Conservar ID de BOS, ID de zona y bordes originales inferior L y superior U. Un CHoCH aislado no abre caso. Cada zona conserva su identidad, incluso tras mitigación. Sin sustitución ni caducidad arbitraria.
3. **H1.** Primer cierre estrictamente posterior al nacimiento H4 cuyo mínimo sea ≤ U y máximo ≥ L. Guardar los extremos completos de esa vela. Un nuevo toque no mueve el ancla.
4. **M15.** Exigir un BOS cerrado del mismo sentido, posterior al cierre del toque. Compra si cierra por encima de U, venta si cierra por debajo de L. Una mecha, igualdad o cierre simultáneo al toque no confirma. Desde el nacimiento, cierre por debajo de L en caso alcista o por encima de U en bajista invalida con prioridad. Procesar cierres coincidentes en orden D1 → H4 → H1 → M15. Un hueco causal impide resolver el caso.
5. **Selección.** Solo cuenta el primer cierre confirmatorio de cada caso. Elegir el primero del día en [08:00, 11:00) de Nueva York, de lunes a viernes. En empate elegir el menor ID estable en orden lexicográfico. Un intento diario como máximo, sin sustitución si falla. H4 y H1 pueden preceder a la sesión. No arrastrar confirmaciones de fuera de ventana.

### Londres, antes de Nueva York

Para cada fecha de Nueva York, usar las velas M15 completas desde las 08:00 de Londres hasta las 08:00 de Nueva York de esa fecha. Incluir la vela que termina al corte y excluir la que empieza allí. Congelar máximo, mínimo, amplitud y posición del cierre confirmatorio respecto del rango (debajo, dentro con bordes incluidos o encima). Si falta una vela del rango, informar contexto incompleto. No exigir barrido, ruptura, amplitud ni dirección. Cambiar u ocultar estas etiquetas debe dejar idénticas las operaciones. Un hueco que también afecte la cadena causal se trata por separado.

### Del candidato a la operación simulada

| Decisión | Compra | Venta |
| --- | --- | --- |
| Entrada E | Primer ask posterior al cierre M15 + 0,1 pip | Primer bid posterior al cierre M15 − 0,1 pip |
| Stop estructural S | Mínimo del H1 de toque − 1 pip | Máximo del H1 de toque + 1 pip |
| Riesgo inicial R en precio | E − S | S − E |
| Objetivo fijo | E + 2 R | E − 2 R |
| Activación de salida | Bid ≤ S o bid ≥ objetivo | Ask ≥ S o ask ≤ objetivo |
| Cierre por tiempo | Primer bid desde las 16:00 NY | Primer ask desde las 16:00 NY |

- Un pip equivale a 0,0001. Exigir cotizaciones históricas ordenadas de ambos lados. La entrada debe llegar en los 60 segundos posteriores al cierre y antes de las 11:00 NY. La hora debe ser estrictamente posterior. No usar el precio de cierre de la señal. Verificar precisión de 0,00001.
- Sin operación si falta la cadena, hay invalidación, no corresponde el turno, ya se consumió el intento, R ≤ 0 o el lado de salida ya alcanzó el stop al entrar. Registrar el motivo. Si faltan datos para decidir, clasificar como sin evidencia, nunca como pérdida cero.
- Tras entrar, recorrer cotizaciones en orden hasta el primer stop u objetivo antes de las 16:00. Desde las 16:00 prevalece el cierre horario, con máximo 60 segundos de espera. Stop y cierre horario usan el primer precio disponible con 0,1 pip adverso adicional por salida (restar al vender, sumar al comprar). Un salto de precio documentado puede perder más de 1 R. Objetivo limitado al precio pactado, sin mejora ni deslizamiento. Sin parciales, ajustes del stop ni reentradas.
- El spread observado ya figura en bid/ask. Guardarlo sin volver a restarlo. Descontar la comisión de ambos lados según tarifa fechada y convertida a precio por unidad. Cero requiere justificante. Resultado neto en R = [dirección × (salida efectiva − E) − comisión total por unidad] / R, con dirección +1 o −1. El deslizamiento es un supuesto fijo de simulación.
- Si una vela contiene stop y objetivo, reconstruir el orden con cotizaciones y secuencia del proveedor. Si persiste el empate, falta una cotización necesaria o se pierde continuidad durante la posición, marcar resultado indeterminado. Conservar escenarios stop primero y objetivo primero cuando sean calculables. No elegir el favorable ni eliminar silenciosamente la operación. Cualquier resultado abierto o ambiguo impide una conclusión positiva.
- **Control sintético.** Toque H1 a las 09:00 NY, BOS M15 simultáneo descartado, BOS válido a las 09:15. Con mínimo H1 de 1,09910 y primer ask posterior de 1,09999, E = 1,10000, S = 1,09900, R = 10 pips y objetivo = 1,10200. Si solo el ask toca el objetivo, la compra sigue abierta.

## 3. Plan de trabajo por fases

**Control de fábrica local · 17 dic 2026: 9/23 casillas verificadas (3 de referencia, 4 técnicas de laboratorio, 1 de revisión por casilla y 1 de privacidad).** Una marca acredita solo la entrega indicada. Los bloqueos y recibos se detallan en [Estado del piloto](ESTADO_PILOTO_INTRADIA_EURUSD.md).

Cada casilla exige evidencia. Un fallo devuelve a la fase afectada. Un bloqueo suspende la conclusión dependiente. Las tareas sin marcar mantienen los permisos y requisitos de su fase.

### Fase 0 · Recuperar la referencia

- [x] **F0.01** · Identificar revisión, entorno, manifiesto, permisos, proveedor, instrumentos y cortes ya vistos. Registrar como desarrollo todo lo inspeccionado. **Evidencia:** Inventario e identidad de la captura sellada acreditados; todos los datos revisados quedan en desarrollo.
- [x] **F0.02** · En una copia aislada, ejecutar las pruebas y la demostración EURUSD de la guía enlazada. Comparar huellas, tres prefijos, reinicio e IDs sin duplicados. **Evidencia:** Clon de 720dc6e: 89 pruebas, huellas sintéticas, tres prefijos y reanudación verificados.
- [x] **F0.03** · Con acceso autorizado, cotejar el recuento privado y sus hashes por separado. **Evidencia:** Eva: 74.593 M15 y 26/40/33; huella de estado 0c6c9f962d02 coincidente.

**Pasa** si coinciden las huellas de cada fuente y el recuento real 26/40/33. **Falla** ante divergencias o datos futuros. **Bloqueo** sin captura original solo se acredita la parte sintética. **Guardar** manifiesto, salida de pruebas, comparación y primer desacuerdo.

### Fase 1 · Verificar reloj y cobertura

- [ ] **F1.01** · Conservar hora original del bróker, servidor, marco, apertura/cierre, hora de disponibilidad, offset por tramo, fuente fechada y hash. Mantener UTC nulo hasta verificar la correspondencia con registros independientes del mismo servidor a ambos lados de cada transición. No extrapolar el desfase actual ni reinterpretar como UTC una etiqueta histórica. **Bloqueada:** falta correspondencia histórica documentada con UTC del mismo servidor. Las marcas originales se conservan. La guía pública del reloj MT5 solo describe la regla general; no acredita la captura histórica del servidor demo.
- [x] **F1.02** · Convertir por fecha desde UTC verificado con [IANA tzdb](https://www.iana.org/time-zones), versión fijada, a Europe/London y America/New_York de forma independiente. Mostrar America/Guayaquil solo para informes. Preservar las velas D1/H4 originales. Probar invierno, verano, semanas de desfase de marzo y octubre/noviembre, horas repetidas e inexistentes. Comprobar ida y vuelta y días con 20 o 16 M15 entre aperturas cuando correspondan cinco o cuatro horas. **Evidencia:** Reloj civil verificado en laboratorio: ida y vuelta UTC, DST, cuatro/cinco horas y 16/20 cierres. No acredita las marcas históricas del bróker.
- [ ] **F1.03** · Comparar con calendario histórico del servidor. Distinguir cierre documentado, hueco desconocido y salto de precio con flujo íntegro. Detectar duplicados, desorden y falta de M15 subyacentes. No rellenar. Un hueco H4/H1/M15 durante el caso da SIN_EVIDENCIA. Los casos independientes posteriores pueden continuar. **Bloqueada:** falta calendario histórico del servidor; siguen sin clasificar 166 bordes M15. Los huecos no se rellenan. Registro offline: 160 bordes coincidentes con otros dos pares, cuatro sin ticks devueltos y dos sin consulta disponible; ninguno queda clasificado como cierre sin un recibo fechado.

**Pasa** con conversiones inequívocas y cada intervalo clasificado. **Falla** si se inventa continuidad o se aplica una diferencia fija entre ciudades. **Bloqueo** sin UTC verificado no se asignan sesiones ni se calcula rendimiento de esos tramos. **Guardar** mapa temporal, pruebas de cambio horario, calendario y registro de huecos con límites y casos afectados.

### Fase 2 · Validar la separación entre señal y ejecución

- [x] **F2.01** · Diseñar en laboratorio un registro separado de candidatos, intentos, entradas y salidas, enlazado al caso original sin modificarlo. Probar compras y ventas, igualdad, mecha, simultaneidad, zonas competidoras, bordes horarios y confirmación sin entrada. **Evidencia:** Registro separado probado: conserva el caso y el toque, valida compras/ventas y bordes horarios, y no convierte confirmaciones en órdenes. Solo carril sintético para ejecuciones.
- [x] **F2.02** · Verificar manualmente el ejemplo y su inverso, spread variable, comisión, salto del stop, doble toque, empate sin secuencia y cierre horario sin precio. Repetir con D1 y Londres ocultos como etiquetas. **Evidencia:** Ejemplo e inverso, doble toque, deslizamiento, comisión y saltos probados. Se conservaron las salidas alternativas del empate sin elegir una. Ocultar D1 y Londres no cambia la decisión.
- [x] **F2.03** · Repetir prefijos, retroceso y reinicio con datos sintéticos y fechas de desarrollo. Verificar que cada decisión usa exclusivamente información disponible en su instante. **Evidencia:** Prefijo guardado, reanudado y rehecho en el carril sintético. Dos corridas de la cadena sobre el tramo de desarrollo dieron el mismo recibo, 464044b9d4a2. El ensayo histórico posterior conserva dos horas hipotéticas y no cuenta como certificación ni evaluación de muestra inédita. En una copia de las 74.593 velas M15 conocidas se retiró una vela: el caso afectado quedó sin evidencia, 25 posteriores se confirmaron y dos repeticiones coincidieron. Los originales se conservaron.

**Pasa** con todos los resultados esperados, cero duplicados y decisiones idénticas al ocultar contexto. **Falla** si se opera al confirmar, cambia el replay original o se usa información futura. **Bloqueo** sin bid/ask secuenciado, precisión compatible o tarifa acreditada solo cabe ensayo sintético. **Guardar** matriz de casos, cálculos manuales, trazas y hashes de dos corridas.

### Fase 3 · Congelar antes de abrir fechas inéditas

- [ ] **F3.01** · Firmar y fechar en UTC la receta, código futuro, configuración, calendario, versión de zonas, costes, desempates, exclusiones, métricas y decisión estadística. Guardar SHA-256 de cada entrada disponible y verificar que el prefijo histórico no cambió. **No se firma todavía:** falta cobertura verificada de hora, calendario, bid/ask y comisión aplicable. Se observaron $4 en otras fechas de la misma demo, sin probar la tarifa del tramo del 9 de octubre. No se abren fechas inéditas.
- [ ] **F3.02** · Registrar fechas exactas de inicio y fin antes de abrir la muestra. Prioridad: un bloque histórico ciego de 12 meses naturales completos de EUR/USD del mismo servidor demo, sin solapamiento con datos inspeccionados. Si no se acredita, la alternativa es un bloque prospectivo con la misma duración, desde el primer mes posterior a la firma y al último dato visto. No consultar resultados parciales ni prolongar la ventana según el rendimiento. **Pendiente:** aún no hay un bloque ciego elegible acreditado.
- [ ] **F3.03** · Usar el pasado únicamente para inicializar contexto y swings. Exigir nacimiento H4 dentro del bloque y resultado antes del final. Contabilizar casos de frontera y pendientes aparte. Sellar los datos nuevos al recibirlos sin mirar resultados.

Ver [bitácora de laboratorio](BITACORA_LABORATORIO_ICT4.md) para los hallazgos del 18 de diciembre.

**F3.03 · Checklist de laboratorio (sin abrir fechas reservadas)**

- [x] Una zona nacida antes del bloque queda fuera del libro de resultados; su historial puede usarse como contexto.
- [x] El nacimiento H4 justo al inicio es admisible; un nacimiento en el corte final o un resultado disponible en ese corte o después quedan fuera.
- [x] Los casos de frontera y los pendientes quedan separados. Cambiar sus retornos o costos ficticios no altera el total. Pasaron 149 pruebas; no se abrió ni se selló una muestra reservada.

**Ruta histórica sin esperar un año.** Antes de abrir precios, inventariar solo rangos, identidad del servidor, historial de acceso y comprobantes. Excluir todo rango conocido o de exposición incierta. Si hay varios bloques elegibles, reservar los 12 meses completos más recientes dentro de un solo tramo elegible, por fecha y no por rendimiento. Acreditar procedencia, UTC y calendario fechados, bid/ask y costos aplicables, y definir por separado el contexto previo y las fronteras. Un archivo nuevo no demuestra que sus fechas sean nuevas.

**Pasa** con acta firmada antes de abrir o evaluar la muestra, hashes y cero solapamiento de casos; en la ruta prospectiva, el acta también antecede al arranque del bloque. **Falla** si se recicla el replay, se ajusta la receta tras mirar o se cambia el histórico sin explicación. **Bloqueo** sin registro de fechas vistas, versión firmada o acceso a una muestra nueva no existe OOS. **Guardar** acta, hashes, inventario de exclusiones y fecha de apertura. Todo cambio de reglas posterior requiere una versión y unas fechas nuevas. No se reducen los mínimos de F5.01.

**F3.01–F3.02 · Acta de congelación y selección ciega (borrador sin firma)**

- [x] Preparar la ficha del acta: versión exacta del código y la receta, configuración y versión IANA, reglas de desempate, exclusiones, métricas, hashes SHA-256 y comprobación de que el prefijo de desarrollo no cambió. La firma UTC queda vacía hasta verificar los insumos.
- [x] Definir el inventario previo a elegir fechas: para cada archivo, usar solo proveedor, servidor demo, instrumento, intervalo de cobertura, precisión de hora, procedencia e historial de acceso. Excluir los tramos ya consultados, los que se solapen y los de acceso incierto. Aplicar la prioridad histórica descrita arriba; no abrir precios ni elegir por resultados. Si no hay candidato, conservar la ruta prospectiva sin fijar fecha de arranque.
- [ ] Acreditar para el tramo elegido los recibos de reloj, calendario, cotizaciones bid/ask y comisión aplicable. El $7 por lote ida y vuelta es solo un supuesto de laboratorio; no se usará como tarifa certificada.
- [ ] Registrar inicio inclusivo y fin exclusivo, equivalencias UTC para esos cortes y momento de firma. Documentar el tratamiento de semanas parciales en ambos extremos antes de firmar. Sellar archivos originales sin inspeccionar resultados y guardar las exclusiones junto al manifiesto privado.

La captura del 18 de diciembre es de desarrollo: puede acreditar sus propios cortes, pero no reemplaza el calendario ni la tarifa del tramo, no constituye un bloque ciego y no inicia la Fase 4. El preregistro de observación estructural de Fase 8 es otro ejercicio y no sustituye esta acta.

### Fase 4 · Ejecutar una evaluación ciega y reconciliar

- [ ] **F4.01** · Al finalizar el bloque, procesarlo cronológicamente con la versión sellada. Repetir exactamente la corrida como verificación, sin elegir entre variantes.
- [ ] **F4.02** · Por día guardar cobertura y contexto. Por caso guardar IDs, tiempos originales y UTC, bordes, toque, BOS, decisión y motivo. Por intento guardar bid/ask, spread, costes, E, S, objetivo, salida, duración y R neto.
- [ ] **F4.03** · Conciliar casos nacidos = confirmados + invalidados + sin evidencia + pendientes. Desglosar confirmados en fuera de ventana, no seleccionados y seleccionados. Conciliar seleccionados = sin entrada justificada + entrada incierta + entradas conocidas. Separar salidas resueltas e indeterminadas.
- [ ] **F4.04** · Informar días previstos, íntegros y afectados, operaciones por mes, media y mediana netas en R, suma en R, porcentaje ganador, peor caída acumulada en R desde un máximo y motivos de descarte. Mostrar meses vacíos y costes totales.

**Pasa** si los registros y hashes coinciden y los conteos cuadran, incluso con pérdidas. **Falla** ante diferencias, selección retrospectiva o costes duplicados. **Bloqueo** si falta parte del bloque, conservar el informe parcial sin certificar. **Guardar** diario, embudo, curva en R, recibos de repetición y lista de incertidumbres.

### Fase 5 · Decidir si hay evidencia suficiente

- [ ] **F5.01** · Exigir el bloque completo, al menos 30 operaciones resueltas distribuidas en seis o más meses distintos y cero incertidumbres que puedan cambiar la selección o el resultado. Los huecos exclusivamente descriptivos se informan aparte.
- [ ] **F5.02** · Calcular un intervalo del 95 % para la media neta por operación remuestreando semanas completas de Nueva York, incluidas las vacías. Usar 10.000 réplicas con reemplazo, igual número de semanas, semilla 4001 y percentiles 2,5 y 97,5. En cada réplica dividir suma neta entre operaciones. Si alguna queda sin operaciones, declarar precisión insuficiente.
- [ ] **F5.03** · Publicar una sola decisión con sus límites y el número de operaciones. No buscar después el subgrupo rentable.

| Resultado | Decisión |
| --- | --- |
| Falta cobertura relevante, hay resultados inciertos, no se alcanzan mínimos o el intervalo incluye cero | **Inconcluso.** Identificar la carencia. Cualquier repetición necesita un bloque nuevo preregistrado. |
| Límite superior menor que cero | **Desfavorable.** Descartar esta versión para avanzar. Conservar el resultado. |
| Límite inferior mayor que cero y todos los controles superados | **Favorable preliminar.** Solo justifica proponer una réplica independiente. |

**Pasa** si la decisión se reproduce con la regla firmada. **Falla** si se confunde una muestra pequeña o un promedio positivo aislado con validación. **Bloqueo** sin precisión suficiente no se puede afirmar ventaja. **Guardar** resumen, distribución semanal, método, semilla, intervalo y acta de decisión.

Los 30 resultados y seis meses son mínimos propuestos para este piloto, sin garantía de potencia estadística. Con solo 26 confirmaciones técnicas en los tres años ya vistos, incluso antes de limitar el horario, es plausible acabar el año sin muestra suficiente. Eso permite medir frecuencia y factibilidad, pero deja abierta la hipótesis económica.

## 4. Cierre y control de alcance

- [x] **C.01** · Revisar por separado reproducibilidad técnica, cobertura del dato y evidencia económica. Registrar responsable, fecha, versión, estado y enlace privado por casilla. **Evidencia:** matriz privada de 23 criterios, con responsable, revisión, fecha, estado, recibo y huella. Reproducción técnica demostrada en laboratorio, cobertura histórica no certificada y sin evaluación económica OOS.
- [x] **C.02** · Conservar fuera de Git las cotizaciones, capturas, bases y registros operativos. Compartir únicamente resúmenes autorizados. **Evidencia:** No hay datos o recibos del piloto rastreados en Git; el árbol y el historial del directorio privado se comprobaron. Solo se compartió contexto sin datos de mercado.
- [ ] **C.03** · Mantener fuera del caso base los order blocks, volumen, filtros adicionales, optimización, otros pares y temporalidades inferiores a M15. Medir primero la receta congelada.
- [ ] **C.04** · Cerrar con un informe, sin promoción automática. Ningún desenlace concede permiso para operar.
