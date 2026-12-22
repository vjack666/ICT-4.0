# ICT 4.0 · Plan estructural H4
## Cómo medir el crudo y conservar la historia del mercado

**Para Rubén · 22 de diciembre de 2026 · Propuesta para el laboratorio existente**

El primer resultado que necesitamos es poder abrir cualquier corte histórico, señalar un nivel y explicar de dónde salió, qué función tenía entonces, qué vela lo visitó y qué seguía intacto. La primera tarea será verificar si eso ya se puede hacer con MSG V2, SQLite y el visor. Las 26 casillas siguen pendientes. Este documento desarrolla el plan H4 sin reemplazar el checklist ni autorizar ejecuciones.

## 1. Qué cambia respecto del diagnóstico anterior

| Antecedente disponible | Consecuencia para el plan |
|---|---|
| Se reconstruyeron 2.099 de 2.108 velas H4 de GBP/USD desde M15. | La coincidencia de precios no demuestra que se guarden los enlaces D1→H4→H1→M15. Hay que explicar también las nueve restantes y la procedencia de H1. |
| El código de memoria enlaza LIQUIDEZ con SWING y mantiene una referencia pendiente por lado. La anterior puede quedar SUSTITUIDA. | Comprobar si el nivel anterior y sus otros roles siguen siendo consultables. Sustituir la referencia activa no demuestra que el precio la haya roto. |
| El proyector MSG V2 declara referencias tipadas de H4 a velas, fractales, tramos y zonas. | Comprobar registros concretos, enlaces vacíos y restauración. Que el esquema admita un enlace no prueba que cada archivo lo contenga. |
| El estudio de liquidez partió de señales. La ventana propuesta antes era de 08:00 a 12:00 del bróker. | Empezar en el primer dato elegible y conservar el estado. Inspeccionar todas las ventanas previstas, incluidas las que no muestran señal ni contacto. |
| En 125 de 135 cruces H4 ya conocidos hubo cruce M15 anterior. Se observaron 39 recobros y una mediana de 120 minutos de anticipación entre los anteriores. | El denominador que falta contiene todos los cruces M15 elegibles, incluidos los que H4 no confirmó. |
| En 40 sintéticos se entregó el vínculo. En otra prueba, 36 sintéticos y sus espejos estudiaron caminos geométricos. Hubo un camino único en 5 de 6 casos históricos, incluido un recobro. | Separar usar un vínculo, descubrirlo y comprobar su alcance externo. Una ruta única sirve para describir la geometría. |
| De 40 cruces históricos, 18 devolvieron la frontera y en 12 de ellos el apoyo siguió intacto. El contraste focal de tres casos dio cero testigos admisibles. | Registrar cada pérdida por separado. V01, V02 y V08 siguen abiertos. Se mantiene la parada de búsquedas amplias para autoridad. |

Estas cifras son antecedentes. Cada contraste nuevo tendrá su propio recuento de válidos, exclusiones y episodios independientes.

## 2. Referencias congeladas y correspondencia

La base documental consultada es [vjack666/ICT-4.0, revisión 855263f](https://github.com/vjack666/ICT-4.0/commit/855263fdf3825658bff69037cc016b5337dedebb). Los nombres breves de la tabla siguiente remiten a esa revisión, salvo los materiales privados. Fijar el SHA efectivo y registrar cualquier diferencia antes de trabajar. Los paquetes privados deben identificarse por su versión y huella propias, sin atribuirles automáticamente el SHA del repositorio.

- [Checklist de Rubén, versión 6, 141 líneas](ICT4_Checklist_medicion_crudo.md). Las casillas se numeran según el orden de aparición.
- [Memoria](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/DOCUMENTACION/10_LABORATORIO/PLAN_MEMORIA_ESTRUCTURAL.md) y [código de memoria](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/04_MOTOR_TECNICO/Memoria/estado_mercado.py#L80-L133).
- [Proyección MSG V2](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/10_LABORATORIO/Experimentos/proyectar_msg_v2.py#L15-L69) y [replay determinista](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/DOCUMENTACION/10_LABORATORIO/PLAN_REPLAY_DETERMINISTA.md).
- [Plan H4 y resultados](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md#L3150-L3190) y [aceptación pendiente](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/DOCUMENTACION/10_LABORATORIO/MINI_CHECKLIST_HSI_BOS_CHOCH.md#L1863-L1880).
- Paquete privado de reconstrucción M15–H4 (evidencia conservada en la Biblioteca privada) y ejemplo de dos desenlaces (evidencia conservada en la Biblioteca privada). Reutilizar los recibos en el ámbito privado. No publicar velas.

| Trabajo | Casillas | Reutilización y dependencia |
|---|---|---|
| A · Memoria y continuidad | 1, 19 | Memoria, MSG V2 y replay. Primero. |
| B · Nivel, rol y evento | 2–5 | Código de memoria, proyección y visor. Requiere A. |
| C · Primera visita | 6, 20 | Replay y niveles de A y B. |
| D · Qué explica cada vínculo | 7–9 | Proyección y casos H4. Requiere A y B. |
| E · FVG | 10–13 | Memoria, proyección y tramos de D. |
| F · Todos los cruces M15 | 17 | Paquete M15–H4 y replay. Requiere A y B. |
| G · Vínculo oculto | 18 | Sintéticos H4. Requiere el contrato de identidad y reloj de A y B. |
| H · Autoridad | 14–16 | Plan H4, D y G. Usar F para el orden intradía cuando corresponda. Requiere un testigo nuevo admisible. |
| I · Aporte del contexto | 22–26 | Casos de C y vínculos de D. |
| Reserva de alcance | 21 | Grafo histórico ligero de rupturas. Queda para otro plan, sin diseñarlo ni construirlo aquí. |

## 3. Reglas comunes para todas las fichas

**Reloj y origen.** Distinguir hora del extremo, cierre que confirma el objeto, disponibilidad de cada vínculo y momento del evento. Para afirmar que algo se conocía antes de abrir, exigir disponibilidad estrictamente anterior. Una coincidencia horaria queda como empate si el archivo no prueba el orden. Al cerrar, conservar el orden lógico D1→H4→H1→M15 del replay. Ese orden lógico no prueba llegada anterior a la apertura. Evaluar todos los hechos simultáneos sobre la misma foto previa.

**Cobertura.** Seleccionar por manifiesto antes de consultar desenlaces. Para C, E, F e I se propone GBP/USD de ForexClub del 1 de enero al 9 de mayo de 2025, si las series elegibles lo permiten. Mantener el contexto autorizado previo desde el primer registro documentado. Conservar el reloj original. No empezar una historia nueva cada día. No asumir que toda jornada contiene seis H4 o que D1 se puede inferir sin conciliar el calendario. No mezclar proveedores. Registrar huecos y no fabricar velas. La tolerancia de hasta 96 horas permite continuar la memoria conforme al protocolo vigente. Si falta el recorrido, marcarlo sin evidencia. Un hueco mayor exige revisar continuidad. Si una serie no está autorizada o no se puede conciliar, declarar el límite y suspender sólo lo que depende de ella.

**Tres capas.** El evento observado identifica la vela y qué nivel atravesó. La interpretación explica el tramo o zona que pudo quedar afectado. La autoridad H4 exige evidencia independiente para cada nacimiento o relevo. El mismo movimiento visto en varias escalas, variantes o espejos no suma votos independientes.

**Episodio.** Antes de ver resultados agrupar por proveedor, par e identidad del impulso de origen. Unir también registros de la misma referencia con seguimientos solapados y eventos que reutilicen las mismas velas de seguimiento. Conservar todos los eventos en la memoria. Para la comparación primaria elegir el primero elegible de cada grupo por tiempo, con empates sin resolver aparte. Si el origen es ambiguo, agrupar conservadoramente los posibles duplicados o dejarlos fuera del análisis independiente e informar cuántos. No reutilizar un episodio en dos parejas ni en la réplica.

**Recibo común.** Cada entrega incluirá revisión, fuente y huella del manifiesto, permisos, período, definición y mínimo congelados, unidad, universo, válidos, excluidos por causa, indeterminados, consultas y comandos exactos, IDs de ejemplo, cortes de visor y resultado técnico, histórico y metodológico separados. Usar los formatos del laboratorio y la bitácora existentes. Conservar resultados negativos y límites. Ninguna cifra previa sustituye un mínimo nuevo.

## 4. Fichas de trabajo

### A · ¿Podemos seguir una historia sin saltarnos H1?

Una vela H4 puede coincidir con sus precios M15 aunque falte el vínculo que explica qué ocurrió en H1. Hay que distinguir ambas cosas.

- **Punto de partida y datos.** Ver las 2.099 coincidencias del paquete privado y las referencias admitidas por el esquema. Sobre la revisión citada, inspeccionar en lectura los manifiestos, archivos SQLite sellados, consultas existentes y cortes del visor. No depender de otro experimento.
- **Unidad y control.** Una relación de objetos por corte y transición. Separar composición de velas, referencia de un evento e interpretación estructural. Auditar D1→H4, H4→H1 y H1→M15 por separado. Después de la inspección documental, cuando se autorice la reproducción, conciliar la historia continua con un prefijo truncado, una restauración y la misma consulta de visor.
- **Mínimo.** Inventario de todos los tipos de enlace pertinentes. Para cada transición, al menos un escenario válido, uno con enlace ausente y uno con orden dudoso, nueve controles donde sean aplicables. Añadir un nivel heredado que ya sufrió una interacción antes del corte y un hueco. Identificar los casos que faltan sin contarlos como aprobados.
- **Admisión.** Misma fuente, serie autorizada y reloj conciliable. Cuando el origen preceda al archivo, señalar el límite. Un ID vacío, una referencia huérfana o una discrepancia son hallazgos y permanecen en el inventario.
- **Entregable y decisión.** Matriz por transición con objeto, padre, hora, prueba, recuento y uno de tres estados. Persistido cuando una consulta devuelve el hecho y su origen. Reconstruible cuando una receta causal lo reproduce desde el prefijo. Ausente cuando falta evidencia. Añadir incertidumbre temporal en columna separada. El diagnóstico se cierra al clasificar todas las relaciones y anomalías. La continuidad sólo se acredita en el dominio donde los controles coinciden y cada nivel llega a un origen o límite explícito. Un límite conocido impide anunciar cobertura completa más allá de él.

### B · ¿Qué le ocurrió realmente a cada nivel?

Una misma línea puede representar un máximo, liquidez compradora y una frontera. Dejar de destacar el máximo en pantalla no significa que el precio lo atravesó.

- **Punto de partida y datos.** Tras A, reutilizar SWING, LIQUIDEZ, objetos de MSG V2 y visor. Contrastar la sustitución de la referencia activa con la vida de sus otros roles.
- **Unidad.** Origen físico, rol y acontecimiento. Conservar IDs originales, proveedor, par, extremo, lado, base de precio, vela fuente, temporalidad, motivo, disponibilidad y fin de cada rol. Mostrar una línea por origen demostrado. Si dos escalas comparten extremo, exigir trazabilidad de la agregación y mantener relojes separados. Mismo precio con distinto origen conserva ambas identidades, aunque se dibujen superpuestas.
- **Control mínimo.** Cubrir cada tipo de evento en ambos sentidos, los cuatro roles de máximo/mínimo, liquidez, frontera y protector, y al menos un caso de cada límite pertinente por escala. Incluir sustitución sin cruce, igualdad exacta, coincidencia de precio con distinto origen, doble visita sin orden, apertura con salto, hueco y dos roles conocidos en horas diferentes. Invertir el orden de procesamiento sin cambiar el resultado.
- **Regla.** Sin contacto exige cobertura. Toque alcanza el nivel sin rebasarlo. Salto cambia de lado en la apertura sin acreditar recorrido. Barrido excede y vuelve por cierre en la misma vela desde el lado inicial. Cierre al otro lado exige desigualdad estricta y continuidad. Igualdad no rompe. Recobro exige volver por cierre en una vela posterior a un cierre al otro lado. Un salto y un hecho posterior pueden coexistir. Si varias visitas no se pueden ordenar, conservar el conjunto. Un cierre M15 sobre un nivel H4 sigue siendo M15.
- **Entregable y cierre.** Historial de roles consultable, secuencia y cortes antes/después. Cero fusiones por precio, anticipaciones, dobles conteos o secuencias inventadas. Las lagunas se informan y bloquean sólo la conclusión afectada. BSL/SSL son referencias gráficas y no prueban órdenes pendientes.

### C · ¿Qué nivel se visita primero y qué pasa después?

El precio puede llegar a la ventana después de haber barrido un mínimo. Esa historia ya forma parte de la foto inicial.

- **Punto de partida y datos.** El estudio anterior seleccionó señales. Usar A y B sobre el replay continuo del bloque de desarrollo. Fijar por adelantado todos los días laborables del bloque y una ventana de inspección de 08:00 a 12:00 del reloj del bróker. Son 16 posiciones M15 previstas, con aperturas desde las 08:00 hasta las 11:45. Denominarla por horario mientras no se verifique la conversión histórica del bróker, incluidos los cambios estacionales. Si llega a verificarse Nueva York, será un corte del replay.
- **Unidad y mínimo.** Censo de todas las ventanas previstas, con y sin señales. Una primera visita por ventana o conjunto empatado. Conciliar el total previsto. Verificar al menos un ejemplo por estado presente y cubrir los estados ausentes mediante controles técnicos separados, nunca con velas históricas ficticias.
- **Control.** Congelar antes de abrir los niveles puntuales confirmados con al menos un rol vigente, incluidos los heredados. Registrar si fueron visitados antes. Conservar las zonas FVG como zonas en su propia columna de contactos. Un nivel nuevo durante la ventana sólo entra en la historia dinámica. Una referencia saltada en la apertura no se computa como visita negociada. Un toque posterior observable sí se registra.
- **Validez.** Si una interrupción anterior impide saber cuál fue la primera visita, el orden queda indeterminado. Si el hueco es posterior, conservar la primera visita válida y censurar sólo el recorrido afectado. Separar sin niveles elegibles, sin contacto, contacto único, empate y cobertura insuficiente. Registrar presencia o ausencia de señal como campo separado.
- **Entregable y cierre.** Calendario conciliado, foto previa, primer contacto y secuencia posterior hasta el fin de ventana. Verificar por prefijo que el desenlace no modifica la foto. Si el orden no está sustentado, devolver las alternativas. Este censo describe visitas. La comparación al cuarto cierre pertenece a I.

### D · ¿Qué información aporta cada vínculo y qué tramo pierde apoyo?

Si desaparece un mínimo local, queremos identificar el movimiento que lo utilizaba sin dar por perdido el apoyo de una escala superior.

- **Punto de partida y datos.** A y B, referencias de MSG V2, casos de pérdidas parciales, doble apoyo y escalera del plan H4. Los antecedentes separaron deterioro local y pérdida del origen.
- **Pregunta de trazabilidad.** Enlazar BOS y CHoCH con referencia, estado previo, escala y vela de cruce. Relacionar FVG con tres velas, zona y tramos candidatos. Vincular protector con extremo, tramo y hora en que la dependencia se pudo conocer. Registrar el desplazamiento o momentum del mismo impulso sin contarlo de nuevo.
- **Control y unidad.** Mismo episodio y mismas velas. Ocultar en la lectura una relación cada vez, sin borrar el archivo ni cambiar el motor. Preguntar si aún se recuperan correctamente la referencia, el tramo afectado y el momento, cotejados con origen verificable. Registrar pérdida de información, redundancia, error o imposibilidad de evaluar. Una etiqueta sola no sirve como clave independiente.
- **Mínimo y admisión.** Por relación, escala aplicable y sentido, cubrir enlace útil, redundante y ausente o ambiguo al menos una vez en controles. Incluir pérdida sólo M15, extensión comprobada a H1 y pérdida comprobada en H4. Exigir evidencia propia de cada escala. Censurar los tramos cuya protección sólo se conoce después. Si no hay testigos históricos, indicar el vacío.
- **Entregable y cierre.** Tabla por episodio con lectura completa, lectura sin el vínculo y comprobación desde OHLC. Sólo atribuir utilidad descriptiva donde se recupere un dato verificable que antes faltaba. Si el nivel mayor sigue intacto o su alcance es dudoso, informarlo así. Para afirmar frecuencia o mejora histórica aplicar el criterio del apartado 5.

### E · ¿Qué FVG merece destacarse?

Conservar todas las zonas. Separar dos preguntas que se pueden resolver de manera distinta.

**E1. ¿Dónde está el FVG?** Tras D, usar los objetos FVG y los tramos del grafo. El detector ya identifica zonas. Obtener los posibles orígenes sin Fibonacci. Fijar dos extremos confirmados por cada candidato y dejar constancia de su disponibilidad. Medir 0 en el extremo final y 1 en el origen, simétricamente al alza y a la baja. Para un precio p, usar (p − final) / (origen − final). Ordenar las dos coordenadas de los bordes de la zona. Si los extremos coinciden, la medida queda indefinida.

- **Unidad y mínimo técnico.** Zona por ancla admisible. Cubrir en ambos sentidos las tres clases, los límites 0,61 y 1, dos anclas competidoras, amplitud cero y toque antes de confirmar el ancla. Las anclas alternativas no multiplican las observaciones.
- **Control y cierre.** Dentro si la zona entera cae entre 0,61 y 1, extremos incluidos. Solapada si intersecta parcialmente la banda. Señalar el contacto de un solo borde con amplitud de intersección cero por separado dentro de solapadas. Fuera si no hay intersección. Entregar ambas coordenadas, clase y cambios según el ancla. Si la clase depende de un origen no resuelto, conservar las versiones y abstenerse de clasificarla de forma única. Exigir cero ajustes retroactivos.

**E2. ¿Qué ocurrió en su primera visita?** La ubicación todavía no tiene calidad demostrada. Usar E1 y el mismo historial M15. Registrar el primer contacto observable después de formarse la zona. Si ocurrió antes de conocerse las anclas, conservarlo como visita temprana y excluirlo del contraste causal. Nunca sustituirlo por un segundo toque favorable.

- **Unidad y control.** Un episodio de impulso. Comparación primaria de zonas enteras dentro frente a fuera. Solapadas, desacuerdos entre anclas y recuperaciones locales se informan por separado. Emparejar como en I y además por escala, anchura y amplitud del impulso. Propuesta de tolerancia relativa del 10 % en las dos últimas medidas frente al valor mayor. La base ya conoce geometría y distancia, la comparación añade sólo la clase.
- **Medida propuesta.** Desde el primer contacto por el lado de aproximación conocido, observar hasta cuatro cierres M15 posteriores consecutivos. Reacción si primero cierra fuera por el borde de llegada. Travesía si primero cierra al otro lado del borde opuesto. Si el cierre del propio toque ya atravesó la zona, registrar travesía inmediata. Si no sale hasta el cuarto cierre, registrar permanencia. Separar visita por salto, lado incierto, igualdad en el borde y censura por hueco o fin del bloque. Distinguir zonas sin visita en el bloque completo de zonas sin suficiente observación. Informar tiempo expuesto y tasa de visita sobre todas las zonas antes de analizar sólo las tocadas.
- **Mínimo, entrega y decisión.** Censo de zonas y casos por clase, sentido, primer toque y no visita. Aplicar el mínimo comparativo del apartado 5 a la tasa de reacción de los episodios evaluables. Conservar el inventario y entregar la comparación emparejada, incertidumbre y réplica. Si la franja no mejora la referencia de forma repetible, no justificar destacado por esa razón. Ningún resultado elige retrospectivamente el origen ni otorga autoridad.

### F · De todos los cruces M15, ¿cuántos termina confirmando H4?

El estudio de los 135 casos comenzó por el resultado H4. Ahora la lista debe cerrarse desde M15, antes de consultar el cierre H4.

- **Dependencia y datos.** A y B, fronteras H4 geométricas con versión congelada, histórico común autorizado y paquete privado para controles. Incluir todo el período, no sólo la ventana de C.
- **Unidad y mínimo.** Censo de cada cruce M15 elegible con referencia, lado y hora. Para el cociente por episodio usar el primer cruce anticipado por grupo de impulso y declarar el número de recruces. Reportar ambos denominadores. Mantener aparte bloques H4 sin cruce y bloques sin frontera conocida.
- **Control.** Confirmar que la frontera era conocida antes de abrir la M15, que se llegó por cierre continuo desde el otro lado y que se puede identificar la H4 que contiene esa vela. Congelar la lista sin leer el desenlace H4. Registrar saltos, empates, igualdad y cobertura dudosa fuera del conjunto de anticipaciones. Si coincide con el cierre H4, informar simultaneidad por separado.
- **Plazo y recuento.** Usar el cierre de la misma H4. Marcar confirmación si termina estrictamente del lado del cruce, regreso si termina del lado inicial, igualdad si termina sobre la frontera e indeterminado si el seguimiento no se puede verificar. Informar el total sin confirmación verificable desglosado, sin contar faltantes como fallos. Registrar aparte si hubo recobro M15 intermedio, incluso donde H4 finalmente confirmó.
- **Entregable y cierre.** Tabla por evento y episodio, proporción confirmada entre anticipaciones evaluables, cobertura sobre todos los candidatos, tiempo al cierre y ejemplos opuestos en el visor. Reconciliar totales y verificar lista por prefijo. Si el denominador es cero, la tasa es indefinida. El censo no certifica capacidad predictiva ni autoridad.

### G · ¿Descubre el vínculo cuando nadie se lo dice?

Los 40 ejemplos construidos mostraron que la regla usaba el vínculo cuando se entregaba. Los 36 ensayos geométricos posteriores permiten revisar ambigüedad, pero una ruta única tampoco resuelve la pregunta.

- **Dependencia y datos.** Contrato de A y B, familias sintéticas de H4 y sus recetas. Un custodio distinto del ejecutor retendrá la clave. Reservar variantes no vistas si las respuestas anteriores ya son conocidas. Si no hay separación efectiva, informar control abierto y dejar pendiente el ciego.
- **Control.** En el brazo ciego entregar sólo velas anteriores a la apertura del cruce, con identificadores neutros. Ocultar la clave, aristas, nombres de casos, etiquetas y futuro. Sellar propuesta, alternativas o abstención antes de comparar. Repetir como control con el vínculo suministrado, sin contaminar el brazo ciego.
- **Unidad y mínimo propuesto.** Tres escenarios base distintos por clase (identificable, negativo y ambiguo) y por sentido, 18 en total. Añadir espejos y recortes como pruebas de consistencia, sin inflar el tamaño. Incluir dos historias con el mismo prefijo observable y desenlaces diferentes. Si la clave exige distinguir orígenes observacionalmente idénticos, la respuesta correcta será abstenerse.
- **Entregable y cierre.** Matriz de aciertos, errores y abstenciones por brazo, clave sellada y procedencia de cada escenario. Para superar el control técnico exigir recuperación exacta de todos los identificables, cero atribuciones en negativos o ambiguos y simetría. Si funciona únicamente el brazo asistido, archivar ese resultado y no atribuir descubrimiento. Esta prueba no es el dictamen metodológico final.

### H · ¿Qué apoyo sostenía la estructura mayor?

Una frontera devuelta puede coexistir con un protector intacto. El caso GBP/USD con ruta única y los tres cortes focales sin testigo siguen siendo controles útiles.

- **Dependencia y datos.** D, G y el orden de F si se invoca M15. Reutilizar el protocolo H4, las escalas geométricas congeladas 1×/4× y los controles previamente registrados, sin abrir una búsqueda masiva. Reanudar sólo ante un candidato de desarrollo con procedencia nueva documentada antes de mirar el seguimiento.
- **Prueba común.** Fijar al abrir la identidad de protector P, tramo mayor y frontera F, sus horas de confirmación, la evidencia independiente que conecta los tres y los competidores. Reconstruir desde las velas anteriores usando la receta geométrica congelada, ocultando BOS, CHoCH, H4_AUTHORITY y aristas que contienen la respuesta. Requerir que el vínculo distinga ese tramo mayor de una explicación local compatible y que P siga intacto al corte. Verificar por separado el cierre H4 continuo sobre F. Ni compartir el origen, ni el tamaño, ni la coincidencia M15, ni el avance posterior resuelven esa dependencia.
- **Control local.** Fijar un episodio comparable por proveedor, instrumento, sentido, escala, clase de cruce y contexto previo. Exigir evidencia de recuperación de una referencia local con la estructura superior previa identificable e intacta. No definirlo sólo porque luego volvió el precio. Si no se puede distinguir la escala del control, dejarlo como ambiguo. Exigir que el criterio no promueva ese control.
- **Unidad, mínimo y límites.** Un episodio independiente. Mínimos propuestos para abrir una revisión focal, sin valor de certificación:

| Decisión | Requisito adicional | Mínimo focal independiente |
|---|---|---|
| V01 · nacimiento alcista | Ausencia previa acreditable de autoridad vigente, mínimo P y frontera superior | 1 testigo alcista y 1 control local alcista |
| V02 · nacimiento bajista | Ausencia previa acreditable de autoridad vigente, máximo P y frontera inferior | 1 testigo bajista y 1 control local bajista |
| V08 · relevo | Identificar autoridad anterior, su protección, cuándo se perdió y el nuevo vínculo opuesto | 1 testigo y 1 control por cada sentido del relevo, contabilizados por separado |

Una falta de historia no demuestra ausencia de autoridad previa. Una pérdida sin sucesor acreditado queda en transición. El espejo no sustituye el sentido ausente. Ante empate de reloj, salto dudoso, origen indistinguible o falta de control, abstenerse. Si la regla asciende también el control, falla la especificidad en ese par. No retocar la definición para el caso ya visto.

**Entregable y cierre.** Una ficha por decisión con tres apartados separados, hecho de cruce, interpretación candidata y evidencia de autoridad. Adjuntar el prefijo, trazado de dependencias, alternativa local, instante de decisión y motivo de abstención. Un par admisible permite solicitar revisión del testigo, sin certificar la casilla. Para cualquier aceptación general se exige fijar por separado, antes de una muestra nueva, límites tolerables de falsas altas y omisiones para V01, V02 y V08, calcular tamaños para esos límites y obtener verificación independiente. Hasta entonces siguen pendientes.

### I · ¿Qué añade el contexto al cuarto cierre M15?

Dos niveles igual de cercanos pueden recibir el mismo tipo de visita. Queremos saber si conocer su papel previo cambia lo que se observa cuatro cierres después. La selección de la primera visita corresponde a C.

- **Dependencia y datos.** A, B, C y D. Mismas velas y niveles en las dos lecturas. Reutilizar el bloque de desarrollo y fijar otro bloque elegible no usado para diseñar la comparación. Si no hay réplica disponible se informa el bloqueo, sin abrir reservas.
- **Unidad.** Una pareja de episodios independientes, sin reemplazo. Registrar todos los cruces del episodio pero elegir el primer contacto elegible según el apartado 3. Para el contraste principal requerir cruce por cierre M15 continuo en ese contacto y cuatro cierres siguientes dentro de la ventana. Informar por separado toques sin cruce, barridos, saltos, empate de orden, fin de ventana y cobertura insuficiente.
- **Base.** Antes de mirar el cuarto cierre, emparejar por proveedor y par exactos, mismo lado de aproximación, clase de contacto y hora del reloj registrado en bloques de 60 minutos. Comparar distancia absoluta desde el último cierre conocido estrictamente antes de la ventana, con tolerancia propuesta de un pip para GBP/USD. Recorrer cronológicamente el grupo con el atributo y buscar en el otro grupo la menor diferencia entre las parejas libres. Desempatar por fecha e ID. Fijar algoritmo y orden de procesamiento antes del recuento. Informar casos sin pareja y desequilibrios residuales.
- **Contexto.** Primera característica propuesta, frontera geométrica H4 conocida antes de la visita frente a nivel exclusivamente local con cobertura superior comprobada. Excluir los de rol desconocido. Probar procedencia, temporalidad o relación con protector en contrastes secundarios separados. Comparar a igualdad de hechos, sin usar la etiqueta de autoridad.
- **Desenlace.** Excluir la propia vela del contacto. Al cuarto cierre M15 consecutivo, clasificar más allá, de vuelta al lado inicial o exactamente sobre el nivel. Registrar igualdad aparte del contraste binario y mostrar su peso. No extender el plazo por huecos. Un recobro intermedio y la posición final son variables distintas.
- **Entregable y decisión.** Lista de parejas sellada antes del seguimiento, tasa de permanencia más allá del nivel por grupo, diferencia emparejada, intervalo, cobertura y resultados separados por sentido y período. Conservar la misma característica y el mismo sentido del efecto en la réplica. Aplicar las reglas siguientes. La utilidad contextual no concede autoridad.

## 5. Cuánta evidencia basta y cuándo parar

Son propuestas para congelar antes de estudiar resultados. Los valores de relevancia y tolerancias no están calibrados ni aprobados como parámetros del sistema.

1. **Técnica.** Exigir al menos un escenario distinto por condición normal o límite obligatoria y cero fallos de causalidad, identidad o reproducción en ese dominio. Un caso obligatorio sin cubrir queda pendiente. Los espejos y repeticiones son controles.
2. **Censo histórico.** Reconciliar todas las unidades previstas del bloque con válidos, excluidos e indeterminados. Reportar las tasas con sus denominadores. Un censo completo puede dar muy pocos casos comparables.
3. **Contrastes emparejados E2 e I.** Cinco parejas por sentido sirven para probar el procedimiento. Como decisión de diseño se propone una diferencia relevante de 20 puntos porcentuales, potencia de 80 % y contraste bilateral al 5 % para una comparación primaria por experimento. Antes de ver desenlaces fijar el porcentaje esperado de parejas discordantes con un piloto separado o usar el peor caso admisible. Calcular el menor número de pares por sentido y período que alcanza esa potencia con McNemar exacto. Para discordancia q y diferencia d, las probabilidades de las dos direcciones discordantes son (q+d)/2 y (q−d)/2. La distribución de discordantes entre n parejas es binomial con parámetros n y q. Entre las discordantes, la probabilidad en el sentido de la hipótesis es (q+d)/(2q). Ponderar por esa distribución la probabilidad de rechazo del contraste exacto. Si se usan varios q, elegir el mayor tamaño requerido. Guardar supuestos y resultado antes de formar la cohorte definitiva. Elevar el mínimo si hace falta para alcanzar una semiamplitud objetivo de 10 puntos en el intervalo del 95 % de la diferencia emparejada. No fijar 200 parejas por rutina. Si se pretenden varias conclusiones confirmatorias, ajustar multiplicidad y recalcular el mínimo de antemano.
4. **Decisión histórica.** Para la hipótesis primaria propuesta de mayor reacción en E2 o mayor permanencia en I, exigir diferencia estimada de al menos +20 puntos y límite inferior del intervalo por encima de cero en ambos sentidos y en la réplica, con cobertura y precisión suficientes. Con límite superior menor de +20 en ambos bloques y sentidos, descartar esa ventaja relevante en el dominio estudiado. Una diferencia inversa se informa sin convertirla en regla nueva. Si sólo aparece en desarrollo, queda como pista. Si los intervalos aún admiten interpretaciones opuestas o la réplica es insuficiente, queda inconcluso. No asignar peso adicional sin reproducción.
5. **Autoridad.** Los mínimos focales de H son aparte. Para planificar un futuro límite de falsas altas por casilla, si se exigieran cero errores y un máximo tolerable t con confianza unilateral del 95 %, exigir al menos el entero superior de log(0,05) / log(1−t) controles independientes por casilla. Hacer el cálculo análogo para omisiones en positivos con su propio límite, fijando previamente el tratamiento de abstenciones. Es sólo una regla de planificación si existe una referencia independiente defendible. Ninguna cantidad sustituye el vínculo previo ni la aceptación metodológica de V01–V10.

## 6. Primer encargo y paso a la siguiente fase

**A, primera parte, auditoría documental y de archivos en lectura.** Identificar qué existe en los tres enlaces, incluido el paso H1, antes de preparar mediciones que dependan de ellos. Pedir al auditor la revisión exacta, inventario de cobertura autorizada, referencias a tablas y campos, consultas de lectura, estado de cada relación y una traza de un nivel heredado. Separar controles ya documentados de los que requerirían una reproducción posterior. Si no tiene el SQLite o una serie, dejar el estado sin verificar, sin concluir que el vínculo no existe.

**Para avanzar a B** debe conocerse qué objeto usar, cómo probar su origen y qué reloj habilita cada rol. Deben estar conciliadas las rutas relevantes mediante evidencia existente o reproducción autorizada, sin discrepancias causales pendientes en esa ruta. Si una ruta falta, se informa qué afirmaciones quedan bloqueadas. No duplicar infraestructura ni alterar el motor. El contrato del orquestador define la asignación de responsabilidades.

**Alcance actual.** Sólo planificación. No se autoriza experimentar, cambiar el motor, modificar D1/H1, activar operaciones, acceder a producción, abrir reservas, remitir material a revisores ni construir el grafo histórico ligero.
