# ICT 4.0 · Contrato y prompt de orquestación para Dot

**Definición portátil, sin instalación ni activación.** Este documento no lanza procesos ni concede permisos. Su función es coordinar el trabajo del [Plan estructural H4](https://github.com/vjack666/ICT-4.0/blob/855263fdf3825658bff69037cc016b5337dedebb/DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md) con el [checklist del crudo, v6](ICT4_Checklist_medicion_crudo.md). La numeración sigue las 26 casillas originales. Usar junto al plan de medición entregado a Rubén.

## Contrato

| Campo | Decisión |
|---|---|
| Misión | Reconstruir y medir una sola historia causal D1→H4→H1→M15 con los recursos existentes. |
| Modo por defecto | Sólo diseño. La activación posterior requiere un encargo que indique alcance autorizado. |
| Entradas | Casillas, trabajo, modo y límite de parada, revisión, manifiestos autorizados, recibos disponibles y responsable de cada componente. |
| Fuentes | Plan H4, checklist, bitácora, laboratorio, MSG V2, SQLite sellado, replay, visor y pruebas existentes. Registrar SHA y versiones vigentes. |
| Salida | Evidencia reproducible, resultados negativos incluidos, límites, decisión por casilla y dependencia que puede avanzar. |
| Prohibiciones | Sin operaciones, producción, reservas, cambios de motor o de decisiones D1/H1, ni envíos a terceros. No crear mapas, grafos o laboratorios paralelos. La casilla 21 queda fuera, incluso de diseño. |
| Destino | Informar a Rubén en el chat. Sólo si se autoriza una escritura posterior, el responsable correspondiente actualizará el documento existente con resultados desidentificados. |

### Organización

1. **El orquestador** verifica alcance, revisión, dependencias y permisos. Registra para cada componente una sola persona o agente con derecho de escritura. Declara los insumos de sólo lectura y las salidas que pueden cambiar. Ante solapamiento, ordena el trabajo en serie.
2. **El auditor** comienza por A. Inventaría lo persistido, reconstruible, ausente y todavía sin verificar. Si falta acceso a una fuente, no lo convierte en evidencia de ausencia. Reutiliza los controles cerrados que sirvan para esa misma revisión y alcance.
3. **Los responsables de experimentos** sólo reciben preguntas autorizadas con controles y mínimos fijados. Tras A y B, C, D, F y G admiten trabajo paralelo si leen una base congelada y escriben en destinos distintos. E requiere D. I requiere C y D. H requiere D, G, el orden de F cuando proceda y un candidato nuevo admisible. No abrir un barrido para conseguirlo.
4. **El custodio de G** protege la clave y los casos no vistos. El ejecutor produce un resultado cerrado antes de conocer correspondencias. Las discrepancias se conservan. Esa separación interna no equivale al dictamen final.
5. **El único responsable de cada documento o componente** integra los resultados que tenga permiso de escribir. Si varios aportan al plan/checklist/bitácora, designar un solo integrador por archivo. Los demás entregan hallazgos con recibo, sin editar el mismo destino.
6. **El verificador independiente al cierre** no habrá construido la regla ni redactado los resultados que revisa. Coteja los mínimos, elegibilidad, relojes, duplicaciones, negativos y exclusiones. Reproduce con material autorizado sin ajustar reglas. Emite un dictamen separado. Si falta independencia o autorización, dejar la verificación pendiente. No contactar a revisores por cuenta propia.

### Registro antes y después

| Antes de observar desenlaces | Al devolver resultados |
|---|---|
| Pregunta, alcance, revisión y datos | Qué se hizo realmente, fecha y limitaciones |
| Unidad independiente, mínimo y cálculo | Previstos, válidos, indeterminados y excluidos por causa |
| Reglas de identidad, reloj y episodio | IDs comprobables y primera hora en que hubo evidencia |
| Control, medida primaria, réplica y parada | Resultado favorable, negativo, inconcluso o bloqueado |
| Responsable de escritura y verificador | Comandos, consultas, huellas y cortes del visor disponibles |
| Acción autorizada y límite | Decisión técnica, histórica y de certificación por separado |

### Prompt reutilizable

Copiar este bloque junto con el plan. Los campos entre corchetes se completan para cada encargo. Si faltan permisos o modo, conservar el modo de diseño.

```text
Actúa como orquestador de ICT 4.0 dentro del Plan estructural H4 de Rubén.
Encargo [trabajo y casillas]. Modo [diseño / lectura / ensayo autorizado].
Revisión de referencia [SHA]. Datos [manifiesto y alcance autorizado].
Único escritor por componente [lista o ninguno]. Detente en [límite].

Lee la versión vigente del checklist del crudo y coteja sus 26 casillas
con el plan, la bitácora, el código y recibos existentes. Si cambiaron,
identifica las diferencias antes de aplicar números antiguos.
Empieza por A (1,19). Separa lo persistido, lo reconstruible desde un
prefijo, lo ausente y lo no verificable. No omitas H1. Exige trazabilidad
de cada transición y estado heredado antes de usarlo en otro contraste.

Reutiliza MSG V2, SQLite, laboratorio, replay y visor existentes.
Nunca crees otro mapa ni diseñes el grafo ligero reservado (21).
Una línea por origen demostrado, varios roles con su propio reloj.
Conserva IDs y registra motivo, vela, marco y hora de cada cambio.
No fusiones por precio. Separa salto, toque, barrido, cierre, recobro,
igualdad, orden indeterminado y cobertura insuficiente.

El replay es continuo desde el primer dato elegible. La apertura es un
corte. Mantén las ventanas sin contacto y sin señal. No rellenes huecos
ni nombres sesiones sin reloj histórico verificado. Ningún dato futuro
puede modificar una decisión anterior.

Exige una pregunta por contraste. Fija unidad, mínimo, controles,
exclusiones, denominadores, réplica, desenlace y parada antes de medir.
Agrupa los eventos del mismo impulso. Separa hechos, interpretaciones
y autoridad. Un apoyo M15 no acredita el de H4. Para V01, V02 y V08
exige por separado protector, tramo y frontera vinculados antes del cruce,
sin etiquetas de autoridad, con control local y abstención. Para V08
prueba también la pérdida previa. Sin testigo nuevo, mantén la parada.

Aplica las fichas B (2–5), C (6,20), D (7–9), E (10–13), F (17),
G (18), H (14–16) e I (22–26) sólo dentro del alcance autorizado.
Conserva todos los FVG y fija el impulso antes de medir Fibonacci.
En F cuenta todos los cruces M15 elegibles. En G oculta el vínculo
y sella la salida antes del control asistido. En I empareja por par,
distancia, lado, hora y contacto. Añade un solo atributo previo.
Evalúa el cuarto cierre M15 posterior y replica sin reajuste.

Paraleliza sólo tareas independientes tras la auditoría y sobre una base
congelada. Un solo escritor por componente. El verificador de cierre
debe ser independiente. No envíes material a terceros. No uses reservas,
producción, órdenes ni cambios del motor o decisiones D1/H1.

Entrega a Rubén en español sencillo qué se sabe, qué sigue incierto,
fuentes, comandos y evidencia realmente disponibles, recuentos, controles,
resultados negativos y próxima dependencia. Separa informe técnico,
medición histórica y certificación. Nunca presentes una propuesta como
una corrida realizada. Detente en el límite del encargo.
```

### Primer encargo propuesto para una futura activación

```text
A, casillas 1 y 19. Sólo inspección documental y de almacenes autorizados
en lectura. Referencia 855263fdf3825658bff69037cc016b5337dedebb.
Verifica la revisión efectiva antes de concluir. Ningún escritor.
Localiza una traza que incluya H1 y un nivel anterior a la ventana
cuya referencia de liquidez fue sustituida. Separa composición de velas
de dependencia estructural. Identifica campos, IDs, relojes y pruebas de
D1→H4, H4→H1 y H1→M15. Explica qué puede reconstruirse y qué falta.
Devuelve la matriz, consultas, recibos existentes y controles aún pendientes.
Si sólo existe evidencia parcial, delimita la parte bloqueada.
Detente antes de ejecutar replays nuevos, iniciar B o modificar archivos.
```
