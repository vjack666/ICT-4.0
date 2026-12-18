# Estado de ejecución · Piloto intradía EUR/USD

Inicio de laboratorio: 17 de diciembre de 2026. Fuente de alcance: [plan original del PR #3](PLAN_PILOTO_INTRADIA_EURUSD.md). Este estado complementa el checklist del plan local. El original sin marcar está en el PR #3 y se conserva en el historial local. No se habilitaron órdenes ni se modificó producción.

| Fase | Estado | Evidencia o siguiente acción |
|---|---|---|
| 0 · Referencia | **Verificada** | Clon limpio del commit público `720dc6e`: 89 pruebas y demostración EUR/USD reproducida. Corrida privada: 74.593 M15, 26 confirmados, 40 invalidados y 33 sin evidencia; mismo hash de estado, tres prefijos reconstruidos, reanudación y retroceso. Todo el histórico usado es de desarrollo, no una muestra nueva. |
| 1 · Reloj y cobertura | **Parcial** | Reloj civil con DST y cuadrícula Londres–NY de 16/20 cierres probados. Las velas preservan las marcas originales del bróker. Hay 166 bordes M15 sin constancia de calendario del servidor; no se etiquetan como cierres de mercado o velas perdidas. El registro offline separa 160 bordes compartidos, cuatro sin ticks devueltos y dos con consulta no disponible. No son cierres acreditados. Hay cotizaciones verificadas para cinco ventanas de desarrollo y un supuesto de comisión de 7 USD; siguen faltando UTC histórico y calendario del servidor. |
| 2 · Simulación | **Parcial, solo sintética** | Se validó un simulador puro con cotizaciones inventadas: un candidato por día, entrada posterior al BOS, lados bid/ask, stop, objetivo, cierre horario, costo explícito, ambigüedad y preservación del prefijo. Las tres casillas técnicas de simulación están marcadas para el carril sintético. Todavía no hay una simulación ejecutada con cotizaciones históricas. |
| 3 · Congelado y selección ciega | **Preparación de laboratorio** | Borrador de acta e inventario por metadatos en el plan; F3.03 probada con datos sintéticos. No hay firma, fechas inscritas ni muestra abierta. |
| 4–5 · Evaluación ciega y decisión | **No iniciadas** | No procesar resultados fuera de muestra hasta resolver los bloqueos y firmar el acta. |

## Referencias recuperadas y cómo se usaron

- `session_schedule.py.ref` y `test_dst_conversion.py.ref`: conversión independiente por plaza y calendario civil. No reinstalan horarios de ICT 3.0.
- `test_phase_d_lineage.py.ref` y `test_no_lookahead.py.ref`: controles de identidad y causalidad que ya están adaptados en la suite. Se reutilizan, no se ejecutan ni se renombran los originales.
- `freshness.py.ref` y `test_manifest_sha256.py.ref`: criterios de corte, integridad y evidencia de origen. Se aplican a través de los comprobadores existentes de captura y memoria, no importando su lógica heredada de M5/M1 o publicación.
- Herramientas existentes: `auditar_replay.py`, `demo_publica.py`, `certificar_memoria.py`; se reutiliza el motor y la misma captura EUR/USD. Para bid/ask no se fabrican cotizaciones a partir del OHLC ni se convierten los diagnósticos de ticks en una fuente de ejecución.

Los recibos privados están bajo `10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/FASE0_1/` y no se publican. La cifra de 26 confirmaciones es técnica: no representa operaciones ni ganancias.

### Fuente que falta para desbloquear el tramo real

La [API de ticks de MetaQuotes](https://www.mql5.com/en/docs/python_metatrader5/mt5copyticksrange_py) documenta datos bid/ask y su convención de UTC, pero no acredita cómo se sellaron las etiquetas históricas de esta captura ni su cobertura. [El horario de sesiones de MetaQuotes](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade) está indexado por día de la semana, no por fecha histórica. Y la [guía general de Libertex](https://cs.libertex.org/en/articles/17172653-what-is-a-swap-and-how-is-it-charged) sobre el reloj de MT5 no identifica cada tramo de este servidor demo. El siguiente insumo es un recibo fechado del mismo servidor que permita comparar un tramo ya inspeccionado a ambos lados de un cambio de hora, junto con una serie bid/ask y su tarifa acreditada. No se reemplaza por la regla genérica.

## Cadena de laboratorio: entregas por estación

Cada estación entrega un resultado comprobable y una huella SHA-256 que se enlaza al siguiente paso. Esta línea de trabajo es **offline**; no es un despliegue de producción.

1. **Referencia:** reabre únicamente la captura EUR/USD previamente inspeccionada y compara la huella del replay sellado. Entrega un registro conciliado de casos y de las zonas originales con su toque H1.
2. **Recepción de datos:** conserva la hora original de cada candidato; exige los documentos del servidor sobre UTC y calendario, cotizaciones bid/ask ordenadas con cobertura y la comisión de ida y vuelta. Si solo llega una parte, se puede revisar sin desbloquear el conjunto. Un documento de otra cuenta, un archivo cambiado o un intervalo distinto se rechazan.
3. **Simulación:** el carril sintético puede avanzar sin abrir fechas reales. Entrega un registro de candidatos, intentos elegidos y resultados; no sustituye precios ni decide rentabilidad.
4. **Congelado:** espera a la aceptación de las dos entregas anteriores. No hay firma ni selección retrospectiva del período.
5. **Muestra inédita:** espera la receta congelada y la disponibilidad del bloque completo. No se abren resultados parciales.
6. **Decisión:** espera un recibo completo y reproducible de la muestra inédita. No confunde un resultado técnico con una autorización para operar.

### Ejecutar o revisar el último recibo

Activa para la consola el `PYTHONPATH` de dependencias aisladas descrito en [referencias](PILOTO_INTRADIA_REFERENCIAS.md) y ejecuta desde la raíz:

```powershell
python -B 10_LABORATORIO/Experimentos/Intradia/cadena_piloto.py "10_LABORATORIO/Backtesting/Local/Memoria/EURUSD-d445bf975bbf.sqlite3"
```

El resultado completo está en `10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Cadena/`. `ULTIMO.json` apunta al recibo de la última corrida completa. El recibo no contiene operaciones reales.

Cuando lleguen documentos legítimos, guardar el dossier y sus adjuntos solo en la carpeta local ignorada `10_LABORATORIO/Backtesting/Local/Piloto_EURUSD/Recepcion/`. Usar `--dossier` con un JSON de esquema `ict4.piloto.recepcion/1`: intervalo original `begin_broker_epoch` y `end_broker_epoch`, y lista `receipts`. Cada entrada contiene `kind` (`CLOCK`, `SESSION_CALENDAR`, `BID_ASK` o `ROUND_TRIP_FEE`), identidad exacta del proveedor/servidor/cuenta demo/símbolo/captura (`provider`, `server`, `account_mode`, `symbol`, `capture_id`), intervalo que cubre, `file` relativo, `sha256` y `origin` fechado identificable. No se registran números de cuenta. La revisión automatizada de archivos nunca certifica la semántica de un documento ni concede permiso de simulación histórica.

La comisión anunciada para otra plataforma o cuenta no es evidencia. El artículo del [soporte de Forex Club](https://help.fxclub.org/en/articles/11070368-how-is-commission-charged-in-metatrader) remite a la especificación y describe el registro al cierre; no se duplica sin conciliación. Tampoco se usa `TimeGMT` del [probador de MetaTrader](https://www.mql5.com/en/docs/dateandtime/timegmt) como prueba independiente del reloj.


### Corte checklist por checklist · 17 dic 2026

| Casillas | Estado | Evidencia |
|---|---|---|
| F0.01–F0.03 | Completadas | Referencia pública y privada reproducidas con la misma huella. |
| F1.02 | Completada en laboratorio | Conversión civil y retorno UTC sin ambigüedad para los casos válidos; ventanas de 16/20 cierres. |
| F2.01–F2.03 | Completadas en el carril sintético | Selección y trazabilidad separadas de la simulación; empate conserva alternativas; prefijo, reanudación y retroceso iguales. |
| F1.01 y F1.03 | Bloqueadas | Falta evidencia histórica emitida o atribuible al mismo servidor: correspondencia UTC y calendario. |
| F3, F4, F5, C | Sin marcar | No se congela ni se evalúa fuera de muestra hasta acreditar hora, ticks y costo; tampoco se promueve a producción. |

Pasaron 116 pruebas. El log detallado queda en `checklist-qa-20261217.txt` dentro de la carpeta privada de la cadena. Dos corridas produjeron `recibo-464044b9d4a2.json`. La lista suma **7 de 23 casillas**, no un porcentaje de rentabilidad ni certificación del piloto.

### Cotejo directo de la demo · 17 dic 2026

- **Bid/ask verificado para estos tramos de desarrollo:** 135.385 cotizaciones en cinco ventanas; cada ventana se repitió con los mismos registros en el mismo orden. Las 58 velas M15 se reconstruyeron con los precios bid y coinciden con las velas selladas y con la relectura de M15. No hubo cotizaciones distintas compartiendo el mismo milisegundo en la muestra. En la pasada inicial faltaron diez cotizaciones del último segundo de varias ventanas; al consultar el límite siguiente y excluirlo localmente quedó 58/58. Esto no certifica el resto del archivo.
- **Candidatos:** el 13 de noviembre tiene 22 velas completas antes del borde irregular; no acredita el cierre horario. El 9 de octubre tiene 27 velas completas y cotizaciones más allá del cierre supuesto con cualquiera de los dos desfases en estudio, por lo que es mejor para la comprobación integral, una vez acreditados reloj y tarifa. No se ejecutó ninguna simulación con estas cotizaciones.
- **Hora y calendario:** el [aviso oficial del cambio de noviembre](https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-30) y la [guía de reloj de MT4/MT5](https://help.fxclub.org/en/articles/11066951-what-is-a-swap-and-how-is-it-charged) orientan hacia UTC+3 antes y UTC+2 después. Los bordes del histórico son compatibles con ese cambio como hipótesis, pero los avisos no identifican explícitamente esta demo ni prueban todas sus excepciones. Los tiempos originales permanecen intactos: F1.01 y F1.03 siguen sin marcar.
- **Comisión:** no aparecieron operaciones de EUR/USD de esa cuenta demo en el período consultado. La [guía de comisiones de ForexClub](https://help.fxclub.org/en/articles/11070368-how-is-commission-charged-in-metatrader) explica el asiento al cerrar, no el importe de esta cuenta. No se asumió costo cero ni se abrió una operación de prueba.

El recibo consolidado y las cotizaciones quedan en la carpeta privada del laboratorio, sin subir datos. No se abrieron fechas reservadas.

### Costo elegido para el ensayo

Rubén fijó **7 USD por lote estándar completo** como supuesto de desarrollo, aplicado una sola vez a apertura y cierre juntos. Para EUR/USD y un lote de 100.000 EUR, equivale a **0,7 pip**. El spread se toma de bid/ask y no se deduce otra vez. La cadena registra el supuesto como no verificado por el proveedor. En el caso sintético ganador de 2R brutos, con 10 pips de riesgo inicial, quedan 1,93R después de esa comisión. No es una operación real ni un resultado histórico. El reloj histórico y el calendario del servidor siguen por acreditar, y no se contactó al proveedor.

### Reloj histórico sin contactar al bróker · 17 dic 2026

Los nueve recibos de captura del mismo servidor tienen dos cotizaciones frescas que concuerdan en **UTC+2 el 17 de diciembre**. Eso vale para sus instantes de captura, no para octubre o noviembre. Los diarios locales del terminal corresponden al 15–17 de diciembre; no contenían referencias útiles de desfase para las fechas históricas seleccionadas. Se revisaron únicamente registros de la demo y fechas de desarrollo.

| Borde | Comparación con el aviso público, usando el desfase hipotético | Resultado |
|---|---|---|
| 30 de octubre, cierre | Último tick 23:58:58 de servidor; con UTC+3 queda cerca de 20:59 UTC, frente a 21:00 del [horario general](https://www.fxclub.org/faq/kak-rabotaet-forex-club). | Compatible, no certificado. |
| 1 de noviembre, reapertura | Primer tick 00:00:03 de servidor (2 nov.); con UTC+2 queda cerca de 22:00 UTC, como el [aviso del proveedor](https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-30). | Compatible, no certificado. |
| 6 de noviembre, cierre | Último tick 22:58:59 de servidor; con UTC+2 queda cerca de 20:59 UTC. El aviso general indicaba 22:00 UTC. | No coincide: falta de cobertura o excepción aún no explicada. |
| 8 de noviembre, reapertura | Primer tick 00:00:02 de servidor (9 nov.); con UTC+2 queda cerca de 22:00 UTC. | Compatible, no certificado. |

La comparación admite 90 segundos alrededor del borde publicado para **corroboración**, no para certificar las velas. No hubo confirmación específica de calendario de la demo y no se cambió ningún sello. La comprobación independiente con [el archivo público de Dukascopy](https://www.dukascopy.com/api/data/get/historical-data-export) no devolvió datos utilizables (HTTP 429); no se mezclaron fuentes ni se rellenaron precios. Los recibos con bordes y equivalencias hipotéticas están bajo `Recepcion/Diagnosticos` en el laboratorio privado.

**Dictamen:** mantener F1.01 y F1.03 abiertas. No usar el aviso general para certificar todo el histórico. Para un ensayo etiquetado como hipotético, el candidato del 9 de octubre cae dentro de la ventana de Nueva York tanto con UTC+2 como con UTC+3, pero su hora cambia en una hora. El del 13 de noviembre también cae dentro bajo ambas hipótesis; con UTC+2 su tramo no alcanza el cierre horario. No se estimó rendimiento ni se abrieron fechas inéditas.


### Fase 1 · Registro reconciliado de cobertura (17 dic 2026)

**F1.02 verificada; F1.01 y F1.03 abiertas (1/3).** Se ejecutó una conciliación offline del inventario sellado con las relecturas de velas y ticks ya documentadas. Las 166 discontinuidades M15 de EUR/USD tienen un registro individual:

- **160** comparten borde con los otros dos símbolos. Coincidir no demuestra que el mercado estuviera cerrado.
- **4** persistieron al releer las velas y la consulta de ticks no devolvió cotizaciones en el hueco. No se infiere la causa.
- **2** persistieron al releer las velas, pero la consulta de ticks no estuvo disponible. Eso no equivale a confirmar que no hubo cotizaciones.

El registro conserva las marcas del servidor y UTC nulo. No corrige ni rellena velas, no sanciona los casos independientes y no valida fechas nuevas. La [guía oficial del reloj de ForexClub](https://help.fxclub.org/en/articles/11069985-what-time-is-displayed-in-metatrader-terminals), consultada el 17 de diciembre, indica UTC+2/+3 para el reloj mostrado por defecto. El aviso de noviembre no identifica EUR/USD ni el servidor demo exacto. Ninguno acredita por sí solo cómo se registró cada tramo de esta captura. El horario semanal de MetaQuotes tampoco incluye las excepciones fechadas.

**Qué falta para marcar las dos casillas:** un registro contemporáneo del mismo servidor que empareje sus marcas con UTC antes y después del cambio de hora, y evidencia fechada de sus sesiones y excepciones para distinguir cierre de ausencia de datos. Si llega para un tramo ya examinado, validar solo ese segmento y conservar el resto sin certificar. Si no aparece, la alternativa para un nuevo tramo es recoger el reloj y guardar la evidencia del horario aplicable cuando se captura, sin reclasificar el histórico anterior. No se contactó al bróker.

Reproducir offline desde la raíz: `python -B 10_LABORATORIO/Experimentos/Intradia/registro_cobertura_fase1.py`. El registro determinista se genera en `Backtesting/Local/Piloto_EURUSD/Fase1/`. Las pruebas verifican que un recibo de otra cuenta, duplicado, incompleto o con nueva evidencia no se acepte silenciosamente. **124 pruebas pasaron.** Sin órdenes ni cambios en producción.

### Ensayo integrado del replay y decisión de despliegue · 17 dic 2026

El ensayo conecta la misma muestra de desarrollo sellada con el registro privado de Fase 1 y la simulación sintética de Fase 2. La identidad de captura y los límites deben coincidir; un archivo de otra captura o que exceda el tramo se rechaza. La salida de la estación 1 conserva la huella del registro y los conteos, no sus filas. El visor no se modifica.

| Estación | Resultado en laboratorio |
|---|---|
| F0 · Replay | 74.593 cierres M15 reproducidos; mismos 26 casos confirmados, 40 invalidados y 33 sin evidencia. D1/H4/H1/M15 conservados. |
| F1 · Cobertura | Se enlazan los 166 bordes del mismo archivo. Los 26 candidatos quedan sin UTC verificado; no se rellenan huecos. |
| F2 · Simulación | Con cotizaciones sintéticas, un intento resuelto, un candidato no seleccionado y una salida indeterminada. Cero intentos históricos. |
| F3–F5 · Bloqueos | La cadena impide congelar reglas, abrir la muestra reservada o emitir un dictamen mientras falte la evidencia real. Probar que la puerta cierra no certifica esas fases. |

Reproducir con las dependencias de laboratorio y el mismo archivo de desarrollo:

```powershell
python -B 10_LABORATORIO/Experimentos/Intradia/cadena_piloto.py "10_LABORATORIO/Backtesting/Local/Memoria/EURUSD-d445bf975bbf.sqlite3" --cotejar-cobertura
```

La opción es explícita para preservar la reproducción de los recibos anteriores. Las dos ejecuciones integradas entregaron el mismo recibo `recibo-191f48d4e7d2.json`. Pasaron 125 pruebas, los controles del visor web en Node y el ensayo del visor EUR/USD enlazado en el menú local, en Chromium sin ventana. Edge en modo sin ventana no devolvió veredicto; no se acredita esa variante. **Sin promoción a producción:** el resultado demuestra el replay y los bloqueos, no la simulación con cotizaciones verificadas. La autorización de Rubén es condicional a demostrar las nuevas fases, verificar la revisión candidata y su prueba operativa con vuelta segura. Sin calendario y reloj históricos demostrados, no se cambia el servicio, no se abre la muestra reservada ni se envían órdenes.

### Replay offline con cotizaciones demo ya guardadas · 17 dic 2026

No hace falta esperar una apertura de Nueva York para probar estas reglas. Se reprodujo **solo el tramo de desarrollo conocido del 9 de octubre**, usando 48.051 cotizaciones bid/ask de la misma demo y 27 velas M15 conciliadas. Se usó la misma cadena D1/H4/H1/M15 y el mismo cálculo de ejecución del ensayo sintético, pero **sin marcar la cinta como sintética ni el reloj como verificado**. El adaptador rechaza cualquier otra captura o cinta, datos fuera del tramo, saltos de M15 o marcas simultáneas ambiguas. No abre fechas inéditas ni ejecuta órdenes.

| Hipótesis del reloj de MT5 | Confirmación en Nueva York | Salida simulada | R neto |
|---|---|---|---|
| UTC+2 | 10:45 | Cierre por horario a las 16:00 NY | −0,218 R |
| UTC+3 | 09:45 | Cierre por horario a las 16:00 NY | −0,182 R |

En ambas hipótesis se seleccionó el mismo y único caso del día; la diferencia es qué cotización corresponde al cierre de las 16:00. Se descontó el supuesto de 7 USD por lote completo. Estos resultados prueban el recorrido del simulador con datos archivados; no acreditan cuál era la hora real del servidor, ni la rentabilidad del sistema a partir de un solo caso.

Reproducir con las dependencias del laboratorio: `python -B 10_LABORATORIO/Experimentos/Intradia/replay_exploratorio.py`. El recibo privado queda en `Backtesting/Local/Piloto_EURUSD/Fase2_Exploratoria/`. No sustituye el recibo oficial del piloto ni cambia las casillas F1.01/F1.03. Sin producción, cotizaciones publicadas, muestra reservada ni órdenes.

### Dirección de fábrica · ICT4-EURUSD-01 · segundo corte del 17 dic 2026

Se contrastaron el plan de Biblioteca v2, la memoria maestra de Engram Cloud y los recibos locales. Se mantuvieron la receta, EUR/USD y D1/H4/H1/M15. Ninguna estación envió órdenes ni desplegó. **8/23 casillas:** la única nueva marca es C.02, verificada por inventario de Git y exclusiones locales. Las tareas que dependen de cotizaciones y reloj acreditados conservan su estado.

| Estación | Traspaso verificado o límite |
|---|---|
| 01 Escanear | Captura sellada y 74.593 cierres M15. Registro privado de los 166 bordes con sus marcas originales. |
| 02 Filtrar | Receta vigente intacta; D1 y Londres son contexto, no vetos. |
| 03 Seleccionar | 26 candidatos de desarrollo; un mismo candidato seleccionado en el ensayo del 9 de octubre bajo ambas hipótesis. |
| 04 Vigilar | Toque H1 e identidad de FVG por el mismo caso del replay. Los huecos justifican espera o falta de evidencia, no un precio inventado. |
| 05 Confirmar | 26 confirmados, 40 invalidados, 33 sin evidencia. Confirmar no abre una orden. |
| 06 Validar riesgo | Ancla H1, riesgo inicial, 2R y reglas de borde probadas offline. |
| 07 Preparar ejecución | Simulación de un caso archivado con 48.051 cotizaciones; comisión de 7 USD supuesta, no acreditada. |
| 08 Seguimiento | Secuencia bid/ask y 27 velas conciliadas en ese tramo; el reloj permanece hipotético. |
| 09 Finalizar | Cierre por horario en ambas hipótesis. No cuenta como operación de muestra inédita. |
| 10 Archivar | Recibos privados, alcance, errores y bloqueos separados; no se firma acta ni se abre el bloque reservado. |

**F1 / F3.01, insumos pendientes:** los recibos ya conservados del mismo servidor demo no traen una equivalencia UTC contemporánea a ambos lados del cambio ni una tarifa EUR/USD fechada. El [horario general](https://www.fxclub.org/faq/kak-rabotaet-forex-club) indica viernes 21:00 GMT, mientras que el [aviso del 1 de noviembre](https://www.fxclub.org/news/izmenenie-torgovogo-vremeni-po-ryadu-instrumentov-30) dice 22:00 GMT. Si el servidor estaba en UTC+2, el último tick del 6 de noviembre cae cerca del primer horario, pero no del segundo. Es evidencia de por qué no se puede usar un aviso general como calendario de la demo. Los tres recibos de cotizaciones revisados no incluyen una operación del mismo símbolo que acredite la comisión. No se contactó al proveedor ni se abrió otra fecha.

**F3–F5, preparación técnica independiente:** quedó listo el ensayo reproducible de fronteras, conciliación, días afectados, meses vacíos, curva en R y dictamen. La prueba remuestrea semanas de Nueva York, usa 10.000 réplicas y semilla 4001, conserva semanas vacías y no borra resultados indeterminados. Los tres escenarios inventados de 52 cierres produjeron respectivamente favorable preliminar, desfavorable e inconcluso cuando correspondía. Eso demuestra las reglas de cálculo, no los resultados económicos. Se mantienen sin marcar F3–F5 y sin abrir el bloque. Antes de firmar, dejar explícito el tratamiento de semanas parciales en los bordes del bloque de 12 meses.

```powershell
python -B 10_LABORATORIO/Experimentos/Intradia/auditoria_piloto_sintetica.py
```

Dos ejecuciones producen `ensayo-auditoria-3c5e55582433.json` local. **133 pruebas pasaron.** No se añadieron órdenes, métricas reales ni fuentes externas a la ejecución. Para avanzar en la firma se requieren comprobantes verificables de UTC, calendario y comisión de la misma fuente; luego se fija una única ventana futura sin mirar resultados. La evidencia de mercado y los recibos se mantienen exclusivamente en el laboratorio local.
## ICT4-EURUSD-01 · resolución de bloqueos y vía alternativa

**9/23 criterios verificados (39,13 %).** C.01 queda verificado como control de revisión: la matriz privada `checklist-23-bc43412f5943.json` identifica cada casilla, responsable, evidencia, huella y estado. Distingue reproducibilidad técnica, cobertura no certificada y ninguna evaluación económica OOS. C.01 no certifica las otras 14 casillas.

| Bloqueo y responsable | Qué se comprobó y por qué no se cierra |
| --- | --- |
| F1.01, Sistemas: UTC histórico | Contrasté el mismo servidor, recibos de la captura y diarios de terminal. Solo hay diarios del 15–17 de diciembre y no registran el cambio de octubre/noviembre; los avisos públicos no son un ancla de esa cuenta ni conservan la UTC de cada marca. Se conservan las dos hipótesis, sin extrapolar. |
| F1.03, Sistemas: calendario histórico | Se clasificaron uno por uno los 166 bordes: 156 incluyen un sábado según la etiqueta original del servidor, nueve son intradía y uno cruza día sin sábado. Es geometría, no prueba de un cierre. Se mantienen 0 cierres certificados y UTC nulo. Los avisos general y fechado de noviembre discrepan para el cierre semanal; ningún hueco se rellenó. |
| F3.01, Riesgo y Simulación: tarifa aplicable | Relectura del histórico demo autorizado. Se reconciliaron por posición 96 idas y vueltas simples: $4,00 por lote completo, con comisión y cargo, entre el 10 de enero de 2025 y el 3 de julio de 2026 (etiquetas originales). Se excluyó una posición no simple. No hubo operación conciliada en el tramo del 9 de octubre. La [guía oficial](https://help.fxclub.org/en/articles/11070368-how-is-commission-charged-in-metatrader) explica la anotación, no la tarifa histórica exacta. Los $4 observados no sustituyen los $7 pactados como supuesto base. |

### Resultado experimental y pruebas

La cuadrícula es fija y no optimiza: dos relojes, comisión de 0/4/7/14 USD por lote de ida y vuelta y deslizamiento adverso de 0/0,1/0,3 pip al entrar y al cerrar cuando corresponde. El spread observado sigue incluido en bid/ask. Los 24 escenarios reproducen el mismo caso ya inspeccionado y todos cierran por hora. Resultado neto: entre −0,238 y −0,201 R con UTC+2; entre −0,202 y −0,165 R con UTC+3. El caso base no cambió (−0,218 y −0,182 R). **No son 24 operaciones ni una prueba de rentabilidad.** No se abrieron fechas inéditas.

Reproducción desde la raíz, con el entorno de laboratorio y los recibos privados ya sellados:

```powershell
python -B 10_LABORATORIO/Experimentos/Intradia/clasificar_bordes_desarrollo.py
python -B 10_LABORATORIO/Experimentos/Intradia/sensibilidad_costos.py
python -B 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
```

El cotejo de costos se repite, solo si la demo autorizada ya está abierta, con `python -B 10_LABORATORIO/Experimentos/Intradia/auditar_comision_demo.py --solo-demo-ya-abierta`. No inicia MT5 ni envía órdenes. **138 pruebas aprobadas.** Los recibos de clasificación, costo, sensibilidad y matriz quedan bajo el directorio privado del piloto. La dirección conserva la receta sin aprobar OOS ni desplegar.

### Protocolo prospectivo preparado (no activado)

1. Sistemas registra un tramo **de desarrollo**, marcado de antemano, en EUR/USD de la misma demo. Separa proveedor, servidor, seudónimo de la cuenta y los cuatro marcos cerrados. Se excluyen fechas reservadas.

2. Registrar el mismo evento en hora original y en un reloj UTC independiente, con identificador y margen de medición, antes de apertura, al cierre y tras la pausa. Repetir a ambos lados de cualquier cambio horario; si cambia el reloj, partir el tramo. Guardar horario, excepción fechada y origen, sin asumir cierres de fin de semana.

3. Conservar ticks bid/ask en secuencia para el mismo tramo y su comprobante de tarifa vigente, con hash y vigencia. Si no hay tarifa, guardar la explicación; no generar órdenes para obtener un recibo.

4. `protocolo_prospectivo.py` verifica estructura, hashes, identidad y coherencia de anclas contra el expediente. Devuelve revisión requerida: no declara auténtico el comprobante y no abre ningún bloque reservado.

5. **Siguiente acción automática al recibir un adjunto válido:** ejecutar validación offline del expediente y confrontarlo por una vía independiente. Si el expediente cubre UTC, calendario y costo de un tramo de desarrollo, auditoría puede reconsiderar únicamente ese tramo. Solo después, con todos los insumos y la regla firmada, se podrá reservar el bloque futuro. No se activaron capturas, tareas ni horarios.

### Reloj propio de ICT 4.0 · captura de prueba

`reloj_propio.py` registra nuestro UTC y las marcas originales de dos ticks nuevos del mismo EUR/USD. Antes y después compara el reloj de Eva con referencias públicas de hora mediante `w32tm /stripchart` (solo lectura). Si los ticks no son nuevos, cambia el desfase, hay un salto del reloj o las referencias no concuerdan, no entrega un comprobante de hora. Admite identificar marcas que ya estén en UTC sin restarles horas por defecto.

Primera prueba de desarrollo del 17 dic: dos referencias y dos ticks nuevos de la demo concordaron con **UTC+2** en esa observación. Recibo privado `reloj-propio-747112b338a2.json`. No guarda precios, no cambia el reloj de Windows o del bróker, no certifica el UTC anterior, ni implica un calendario de mercado o una comisión confirmada. No se modificaron tareas programadas. No contar los datos de esta prueba como muestra reservada.

```powershell
.\.venv\Scripts\python.exe -B -X utf8 10_LABORATORIO/Experimentos/Intradia/reloj_propio.py --solo-demo-ya-abierta
```

Para acreditar un tramo nuevo, ejecutar la comprobación en cada corte relevante y a ambos lados de los cambios de hora. Incorporar el horario fechado y la comisión en el mismo expediente. Una sola comprobación de UTC+2 no se extrapola a otros cortes o fechas.

### Prueba de Nueva York del 18 de diciembre de 2026 (desarrollo)

- [x] **Apertura, 08:00 Ecuador (13:00 UTC).** Recibo privado guardado: el reloj de la demo coincidió con UTC+2 para este corte. No autoriza entradas ni prueba el desfase de velas antiguas.
- [ ] **Cierre, 16:01 Ecuador (21:01 UTC).** Comparar el reloj con la apertura y comprobar las 32 velas M15 cerradas esperadas entre 08:00 y 16:00, sus precios contra las cotizaciones y cualquier hueco. Conservar las velas válidas, sin rellenar faltantes ni sustituir fuentes.
- [ ] **Dictamen del tramo.** Verificar el recibo completo: cobertura, conciliación OHLC, calidad y orden de las cotizaciones y coincidencia de ambos relojes. Una fila en el minuto de cierre no demuestra un precio ejecutable. Esta prueba no acredita calendario histórico, comisión ni rentabilidad. El plan maestro no cambia por registrar la apertura.


### Alternativa OOS histórica, sin esperar doce meses de captura nueva

La casilla F3.02 permite ahora seleccionar un tramo histórico ciego sin acortar el bloque ni bajar sus requisitos. El inventario por metadatos de los dos archivos sellados de replay EUR/USD devolvió el mismo rango de etiquetas originales (18 de diciembre de 2023 a 17 de diciembre de 2026) y 297.097 eventos por archivo; no son dos bloques temporales independientes. El archivo de desarrollo ya inspeccionado no se reutiliza como muestra ciega. No se abrió un bloque nuevo ni se confirmó disponibilidad de otro tramo elegible del mismo servidor. La casilla sigue pendiente y el piloto permanece en 9/23. La captura de Nueva York ya agendada sigue siendo desarrollo.

La contraprueba técnica se anotó en F2.03: con una M15 retirada de una copia, dos repeticiones coinciden, el caso dependiente queda sin evidencia y el replay continúa con 25 confirmaciones posteriores. 125 pruebas unitarias pasaron con las dependencias de laboratorio. El recibo se conserva en el laboratorio privado; no contiene un resultado de rentabilidad.

### Auditoría de 12 meses conocidos de EUR/USD

Del 1 de diciembre de 2025 al corte exclusivo del 1 de diciembre de 2026, en etiquetas del bróker, no UTC certificado. Se eligieron por recencia antes de correr y se reutilizó el archivo sellado de desarrollo. Los 68 nacimientos anteriores solo aportaron contexto. Dos corridas coincidieron byte a byte.

- 259 cierres D1, 1.554 H4, 6.214 H1 y 24.853 M15.
- 29 escenarios nacidos dentro del bloque: 10 confirmados por BOS M15 después del toque H1, 7 invalidados por cierre del lado opuesto, 12 sin evidencia por huecos y 0 pendientes al corte. En mayo no nació ningún escenario; eso no equivale a un mes sin datos.
- 57 bordes M15 sin causa acreditada: 53 coinciden con los otros pares y 4 no devolvieron ticks en la consulta archivada. Ninguno se declaró cierre normal ni se rellenaron velas.
- Recibo privado: auditoria-12m-da9a5b5e484b.json. Incluye desglose mensual y causas. Sin prueba económica, sin órdenes y sin apertura de la muestra ciega. El plan sigue en 9/23.

### Aporte de cada herramienta al setup

**Alcance:** diagnóstico técnico sobre los mismos 29 casos de desarrollo. Coinciden identificadores, resultados, toques y estado final con la auditoría de 12 meses. Se midió el papel que tuvo cada herramienta con las reglas actuales, no su efecto marginal al quitarla o cambiarla.

| Herramienta | Aporte observado | Qué falta comprobar |
| --- | --- | --- |
| D1: swings, BOS y CHoCH | Contexto insuficiente en 29/29 nacimientos. En todos había dos extremos y un BOS previo, pero al menos un extremo era anterior al último salto D1 y el sistema no usó ese rango. En 27/29 la dirección estaba desconocida; en 2 era bajista, con un rango todavía insuficiente. No hubo referencia CHoCH D1 en los casos. | Separar el último contexto conocido del contexto vigente no verificable. Probar continuidad con cierres documentados y con huecos reales sin declarar vigentes niveles no acreditados. No usar aún como filtro. |
| H4: BOS y FVG | El BOS dio dirección y el FVG dio límites de la zona. Los 29 nacimientos tuvieron 29 BOS y 29 FVG distintos vinculados, en orden. El flujo registró 41 BOS y creó 305 FVG H4; no toda zona se convirtió en setup. En 13 casos los dos se conocieron en el mismo corte H4. | Medir qué se perdería sin el vínculo causal o con otra regla de zonas, usando los mismos casos y sin anticipación. |
| H1: toque de zona | 17 de 29 tocaron la zona antes de resolverse: 10 luego confirmados, 5 invalidados y 2 sin evidencia. El toque prueba regreso a la zona, no continuación. | Comparar primer toque actual con una segunda lectura de reacción, sin modificar la regla base. |
| M15: BOS y cierre opuesto | El flujo registró 943 BOS. Solo 10 casos terminaron con un BOS del lado correcto después del toque y cierre fuera del borde cercano: 9 bajistas y 1 alcista. Otros 7 se invalidaron al cerrar más allá del borde opuesto. | Examinar el momento de confirmación y los descartes al retirar una condición por vez; no inferir que los otros BOS fueran señales fallidas. |
| Control de huecos | Marcó 12 casos como sin evidencia por un hueco M15 que los afectó: 2 ya tenían toque y 10 todavía no. No rellenó velas ni invalidó esos casos por precio. | Revisar 57 bordes M15 del inventario sin imputar cierres. Los avisos del replay no se cuentan como huecos únicos. |
| CHoCH H4/H1/M15, liquidez y OB | Se registraron CHoCH fuera de D1 (2/59/304 en H4/H1/M15), niveles de liquidez (362/1574/6176) y OB (40/149/659); el motor registró estos objetos pero ninguno decidió la secuencia base. Premium/discount y volumen tampoco fueron criterios de esta evaluación. | Priorizar liquidez como anotación y medir qué contexto adicional ofrece; dejar OB, premium/discount y volumen fuera de la regla base hasta tener una comparación aislada. |

**Siguiente pasada recomendada:** reparar primero la lectura de D1 en laboratorio. Una regla que exigiera contexto suficiente descartaría mecánicamente los 29 casos actuales. Probar D1 como contexto, no como filtro, y revisar si sus rangos se mantienen solo cuando proceda. Después comparar una sola herramienta por pasada con las mismas velas, cortes y reglas: medir qué cambió en la construcción del setup, lo ambiguo y lo que no mejoró. No medir dinero en esta etapa. Recibo privado: aporte-herramientas-4d05844adc89.json.
