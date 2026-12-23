# ICT 4.0 · Checklist de medición del «crudo»

**Por dónde vamos:** leídas las partes 1–7 de la [respuesta del Plan estructural H4](REFERENCIA_PRIVADA_OMITIDA). Sigue la parte 8: diagnóstico del proyecto. Todas las casillas de abajo son pendientes de comprobar, no avances validados.

**Objetivo:** reconstruir una sola historia del precio en el mapa, visor y replay existentes. No diseñar entradas, trazar Fibonacci, ejecutar ensayos, cambiar el motor ni abrir reservas en esta revisión.

**Cantidad demostrativa por casilla:** antes de ejecutar, registrar (1) mínimo requerido y unidad de conteo, (2) válidos obtenidos, (3) excluidos o indeterminados y motivo, y (4) resultado que permite cerrar. Sin mínimo fijado no se marca. Las cifras narradas aquí corresponden a antecedentes; no se arrastran automáticamente a las pruebas nuevas.

- **Comprobación técnica y causal:** cubrir cada caso normal y límite pertinente al menos una vez, con resultado reproducible y sin fallos en controles obligatorios. La unidad es el escenario distinto, no el número de velas o de repeticiones.
- **Medición histórica:** contar episodios independientes, informar el denominador y separar exploración de réplica. Fijar el mínimo según el efecto que importa detectar y la incertidumbre esperada. Cinco por lado es piloto, no evidencia concluyente.
- **Autoridad de H4:** declarar mínimos separados para V01, V02 y V08 y controles de recuperación local. Ninguna cantidad de cruces sustituye una relación admisible y verificable antes del cruce.

| Bloque | Qué debe contarse para demostrarlo |
|---|---|
| 1. Grafo completo | Las tres transiciones D1→H4, H4→H1 y H1→M15; cubrir enlace válido, ausente y orden dudoso donde aplique. |
| 2. Liquidez | Casos por rol, origen y temporalidad; no contacto, toque, salto, barrido, cierre al otro lado y cobertura dudosa. Contar ventanas para cobertura y episodios para comparaciones. |
| 3. Aporte de herramientas | Pares comparables con y sin cada pieza, por escala y sentido; registrar pérdida o no de información verificable. |
| 3. FVG | Episodios por dentro, solapado y fuera; reportar primeros toques y zonas nunca visitadas por separado, con las anclas congeladas. |
| 4. Autoridad H4 | Testigos admisibles y controles locales por V01, V02 y V08. Casos ambiguos separados; no cuentan como positivos. |
| 5. Experimentos | Todos los cruces M15 elegibles del bloque fijado, con desenlaces y denominador; en sintéticos, casos con vínculo oculto, vínculo suministrado y ambigüedad. |
| 6. Replay continuo | Ventanas previstas y evaluables, cortes conciliados con el histórico continuo y discrepancias por causa. El posible grafo ligero requiere medición separada en su propio plan. |
| 7. Contexto estructural | Pares de episodios independientes por sentido y período; cuantificar diferencia e incertidumbre y exigir réplica sin reajuste. |

## 1. Grafo completo, sin saltos

**Explicación:** D1, H4, H1 y M15 cuentan la misma historia con distinto detalle. H4 puede cerrar sobre un máximo aunque M15 muestre que antes lo cruzó, volvió y lo cruzó otra vez.

**Objetivo:** seguir esa historia en MSG V2 por las cuatro temporalidades, sin saltarse H1 ni contar la misma vela como evidencia independiente.

**Estado actual:** existe memoria de niveles y eventos. En GBP/USD, el laboratorio reconstruyó 2.099 de 2.108 velas H4 desde M15 y registró recobros, pero eso no demuestra que el grafo guarde la cadena completa D1 → H4 → H1 → M15.

**Qué debe demostrar el cierre:** un replay que permita recorrer la cadena completa, identificar las velas y enlaces de cada paso, y obtener el mismo historial al repetirlo. Un enlace ausente o un orden no verificable debe quedar marcado como tal, no completarse por suposición.

- [ ] Auditar si MSG V2 ya conserva y enlaza la historia completa D1 → H4 → H1 → M15. Identificar qué enlaces existen, cuáles son sólo reconstruibles en replay y cuáles faltan. No crear otro grafo.
- [ ] Comprobar que el replay conserva el orden de visita, salto de apertura, barrido, recobro y cierre más allá del nivel. Si el orden dentro de una vela no es verificable, marcarlo indeterminado.

## 2. Liquidez en el mapa existente

**Explicación:** un mismo máximo puede ser un pivote, una posible frontera y una referencia de liquidez. En el visor puede verse una sola línea; cada rol y cada evento conserva su origen y su momento. Dos máximos distintos no se fusionan sólo porque estén al mismo precio.

**Objetivo:** seguir qué nivel visitó primero el precio y cómo reaccionó, incluso si nunca hubo señal. Una referencia de liquidez es una lectura del gráfico, no evidencia de órdenes reales.

**Estado actual:** la memoria ya puede vincular la referencia de liquidez con el swing de origen y distingue barridos de rupturas por cierre. El contraste anterior partió de señales detectadas, así que no describe todas las sesiones.

**Qué debe demostrar el cierre:** una secuencia auditable, con niveles congelados antes de la ventana, hora conocida de cada rol y vela y escala de cada evento. Los resultados separan sin contacto, toque, salto, barrido, cierre al otro lado y orden o cobertura indeterminados. Un cierre M15 no se registra como cierre H4.

- [ ] Mostrar una sola vez un nivel de origen cuando tiene varios roles, manteniendo identidades y vínculos; no fusionar niveles distintos sólo por compartir precio.
- [ ] Medir desde cuándo se conocía cada rol: máximo o mínimo confirmado, referencia de liquidez, frontera candidata y protector. El replay no puede asignarlos hacia atrás.
- [ ] Registrar qué vela, hora y temporalidad confirmó cada evento. Un cierre M15 más allá de un nivel H4 no equivale a un cierre H4.
- [ ] Revisar la secuencia de contactos desde el mapa congelado antes de la ventana, incluyendo días sin contacto o sin señal; separar cobertura insuficiente. No llamar Londres o Nueva York a una ventana con reloj sin verificar.

## 3. Qué aporta cada herramienta

**Explicación:** un fractal marca el extremo; BOS y CHoCH describen un cruce en relación con la estructura de esa escala; un FVG añade una zona para seguir; y el protector indica qué apoyo estaba en juego. Un BOS y un FVG del mismo impulso pueden informar cosas distintas, pero no son dos testimonios independientes.

**Objetivo:** separar la información útil de las etiquetas repetidas y comprobar qué tramo queda afectado cuando pierde su apoyo.

**Estado actual:** los componentes registran eventos y zonas; M15 aclara orden y recobros. Queda por demostrar cuándo un vínculo añade información verificable y cuándo sólo redescribe lo que ya sabíamos.

**Qué debe demostrar el cierre:** con las mismas velas y niveles, una comparación con y sin cada vínculo mostraría qué información se pierde, si alguna. Un caso de pérdida en M15 debe poder distinguirse de uno donde también se pierde un apoyo H1 o H4.

- [ ] Vincular el BOS o CHoCH con su referencia y escala, el FVG con su impulso de origen y el protector con el tramo que supuestamente sostiene.
- [ ] Con las mismas velas y niveles, retirar una pieza a la vez para medir qué información verificable añade. No contar BOS, desplazamiento, FVG o barrido del mismo impulso como evidencias independientes.
- [ ] Comprobar qué tramo pierde apoyo en M15 y si la consecuencia alcanza H1 o H4, sin dar automáticamente por perdido el protector mayor.

### FVG: relevancia visual y calidad

**Explicación:** el FVG es una zona, no un punto. Puede quedar entero dentro de 0.61–1, solaparse o quedar fuera. La ubicación no dice por sí sola si el precio reaccionará al tocarlo.

**Objetivo:** saber qué FVG merece destacarse en el mapa y si la medida de profundidad aporta información, sin borrar FVG ni convertirlos en entradas.

**Estado actual:** el detector ya marca zonas. La franja 0.61–1 y la medición de calidad siguen siendo hipótesis; no se trazó Fibonacci ni se eligieron los extremos mirando resultados.

**Qué debe demostrar el cierre:** con anclas confirmadas antes del desenlace, comparar FVG similares dentro y fuera de la franja, registrar reacción, travesía o ausencia de toque, y decir si la franja mejora una referencia simple. No usar el resultado para nombrar al padre del impulso.

- [ ] Conservar todos los FVG en el grafo; evaluar cuáles destacar en el visor sin usarlos como filtro de entrada.
- [ ] Fijar antes del resultado dos extremos confirmados y la convención de retroceso para cada impulso candidato. No reajustarlos a posteriori.
- [ ] Clasificar zonas FVG completas dentro de 0.61–1, solapadas y fuera. Comparar reacciones al primer toque en casos similares; anotar también las no visitadas. Ubicación no equivale a calidad.
- [ ] Obtener orígenes candidatos con el grafo sin Fibonacci. Después medir qué cambia con cada ancla y si la profundidad o ubicación aporta algo más que la geometría básica. Comparar con recuperaciones locales; no elegir el origen por cómo queda el trazo.

## 4. Hecho observado, contexto y autoridad

**Explicación:** cruzar una frontera es un hecho. Reconstruir el impulso que la cruzó y su apoyo es una lectura. Afirmar que ese apoyo ahora protege el tramo mayor de H4 exige otra evidencia.

**Objetivo:** distinguir un nacimiento o relevo de autoridad de una recuperación local, al alza y a la baja.

**Estado actual:** se reconstruyen cruces y apoyos candidatos, incluso con vínculos de M15, pero se observaron vínculos parecidos con desenlaces diferentes. V01, V02 y V08 siguen abiertos.

**Qué debe demostrar el cierre:** evidencia verificable previa a la vela del cruce que ligue protector, tramo mayor y frontera, sin depender de etiquetas de autoridad. El mismo criterio no debe dar un relevo en el control local. Para V08, también hay que demostrar qué protección anterior se perdió. Si no se distingue, el resultado es abstención, no autoridad certificada.

- [ ] Mostrar por separado qué cruzó y cuándo, qué apoyo se reconstruyó como candidato y si hay evidencia para hablar de autoridad.
- [ ] Comprobar si antes del cruce podía vincularse el protector al tramo mayor y a su frontera, sin etiquetas del motor. Contrastar con un rebote local y conservar la abstención si son indistinguibles.
- [ ] Mantener separados V01 (nacimiento alcista), V02 (nacimiento bajista) y V08 (relevo). Medir un impulso candidato no acredita autoridad.

## 5. Qué demostraron los experimentos y qué controles faltan

**Explicación:** «M15 lo mostró antes» y «M15 nos anticipa qué confirmará H4» no son lo mismo. Tampoco es lo mismo que el grafo use correctamente una relación que le dimos a que pueda descubrirla con las velas.

**Objetivo:** medir cuánto aporta M15 al reconstruir y anticipar cruces, y comprobar si MSG V2 puede inferir un vínculo estructural sin recibir la respuesta ni mirar el futuro.

**Estado actual y por qué no se trató antes:** los 135 casos reales fueron elegidos porque ya se conocía el cruce H4. En 125 se vio antes en M15 (mediana de 120 minutos) y hubo 39 recobros dentro de H4. Ese diseño reconstruía cruces conocidos; no contaba todos los cruces M15 que H4 nunca confirmó. Las 40 simulaciones anteriores probaban si la regla utilizaba bien un vínculo suministrado; no si el grafo podía descubrirlo a ciegas.

- [ ] En un período fijado de antemano, tomar todos los cruces M15 de fronteras H4 conocidas, sin seleccionar por desenlace. Contar cuántos confirma H4, cuántos regresan, cuántos no confirman en el plazo y cuántos quedan indeterminados por cobertura. Mantener por separado las ventanas sin cruce.
- [ ] Repetir el control sintético sin proporcionar el vínculo correcto ni etiquetas de autoridad. Cortar la información antes del cruce, comparar la inferencia contra el caso conocido y exigir abstención cuando el origen no sea distinguible. Mantener un control que sí reciba el vínculo para separar usarlo de descubrirlo.

**Qué debe demostrar el cierre:** un recuento reproducible sobre todos los cruces M15 elegibles y un contraste ciego que deje claro qué relaciones se recuperan, cuáles se confunden y en cuáles procede abstenerse. Resolver estos controles no certifica autoridad H4.

## 6. Replay continuo y foto de apertura

**Explicación:** reproducir toda la historia disponible y consultar cómo llega a una apertura son dos cosas distintas. Si Londres ya barrió el mínimo de ayer, la foto previa a Nueva York debe mostrar ese mínimo con su historial, no como intacto.

**Objetivo:** reconstruir la historia D1 → H4 → H1 → M15 sin reinicios artificiales y auditar el estado justo antes de la ventana de interés.

**Estado actual y por qué no se trató antes:** la propuesta inicial del Plan H4 fijaba una ventana de observación, pero no exigía comprobar de extremo a extremo qué eventos anteriores habían quedado registrados. La ventana de prueba de 08:00–12:00 del bróker tampoco equivale a Nueva York sin verificar el reloj.

- [ ] Reproducir el histórico disponible desde el punto inicial documentado y usar la apertura sólo como corte de inspección. Conciliar la foto previa con el replay continuo: niveles heredados, origen, toques, barridos, recobros y rupturas, sin velas futuras. Declarar cobertura y huecos; nombrar sesiones sólo con reloj verificado.
- [ ] Usar la ventana posterior para medir qué nivel se visita primero y qué ocurre después, sin seleccionar por señal ni reiniciar el estado. Separar días sin contacto de días con datos insuficientes.

**Qué debe demostrar el cierre:** que cada nivel de la foto puede seguirse hacia atrás hasta su origen o hasta un límite de cobertura explícito, que sus cambios previos se reproducen y que el resultado posterior no reescribe la foto de apertura.

### Propuesta reservada: grafo histórico ligero de eventos

- [ ] **Dejar para un plan aparte, sin construir ni diseñar ahora:** evaluar un grafo dedicado a guardar la historia de rupturas, BOS y otros eventos estructurales a lo largo de todo el histórico, de forma más ligera. Objetivo: poder reconstruir cada evento y su secuencia sin sobrecargar la lectura activa. Estado: idea propuesta por responsable, todavía sin análisis. Para decidir si vale la pena, ese plan deberá comparar contra MSG V2 existente y demostrar que preserva la trazabilidad con una mejora medible de almacenamiento o consulta.

## 7. Medir qué aporta el contexto estructural

**Explicación:** dos máximos pueden estar igual de cerca y recibir el mismo tipo de contacto. Uno es local; el otro, una frontera H4. La pregunta es si saber esa diferencia ayuda a distinguir lo que pasa después.

**Objetivo:** medir si temporalidad, procedencia y vínculo con el impulso o protector añaden información por encima de la geometría básica. No es una prueba de entradas ni de autoridad.

**Estado actual y por qué falta medirlo:** los replays ya reconstruyen los contactos y los recobros. Eso no aísla el aporte del contexto si comparamos casos con distancias, horarios o contactos diferentes. Aún no se ejecutó esta comparación.

- [ ] Comparar dos lecturas sobre las mismas velas y niveles. La base usa distancia, lado y tipo de contacto; la otra añade una característica estructural conocida antes del contacto. Emparejar por par, distancia similar, lado, horario y tipo de contacto; probar una característica a la vez.
- [ ] Fijar el desenlace antes de mirar resultados: al cuarto cierre M15 posterior al contacto, ¿el precio sigue del otro lado o volvió? Separar toque sin cruce, empate, cobertura insuficiente y fin de ventana; medir recorrido posterior, no qué nivel fue visitado primero.
- [ ] Fijar de antemano tamaño y criterio de comparación; informar cobertura, denominadores y resultados por lado. Cinco comparaciones por sentido sólo sirven como piloto. Con muestra insuficiente queda inconcluso; con cobertura suficiente y sin mejora repetible frente a la base, no asignar peso adicional.

- [ ] Agrupar los cruces del mismo impulso o episodio antes de comparar. Conservar cada evento en el grafo, pero no contarlo como evidencia independiente; fijar la regla de agrupación antes de ver los resultados.

- [ ] Repetir el contraste en otro período elegible y no usado para definirlo, con la comparación congelada y sin abrir reservas. Si sólo aparece en el primer período, queda como pista; si la réplica no tiene cobertura suficiente, queda inconcluso.

**Qué debe demostrar el cierre:** si el origen o rol del nivel añade información reproducible que la distancia, el lado y el contacto no daban, o si el contraste no lo demuestra. Dejar para el final cómo repartir estas comprobaciones entre experimentos.
