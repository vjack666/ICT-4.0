# Lista saneada de criterios y estado — plan H4 y checklist de medición (24-dic-2026)

**Alcance:** lista pública saneada de criterios y estado del plan `DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md` y de la checklist `DOCUMENTACION/10_LABORATORIO/ICT4_Checklist_medicion_crudo.md`. No es una copia de los originales, no una certificación de H4, V01–V10 ni A–I, y no sustituye los recibos privados de aplicación.
**Estudios locales:** los originales siguen en el árbol documental existente, sin commitear ni publicar, con las huellas verificadas por Dot: plan `393d14b7…` (227 marcadas / 22 abiertas) y checklist `2bf97cd5…` (26 casillas de aceptación abiertas, 6 subcontroles técnicos marcados, 1 pendiente). Esta lista no modifica ni reaplica ninguna marca.
**Base de comparación:** plan `31a08f41…` (137 marcadas / 112 abiertas); checklist `877c250…` (26 abiertas / 0 marcadas). El plan incorpora 90 marcas nuevas y una nota de actualización; la checklist incorpora la actualización de 23-dic-2026 con 6 marcas y 1 pendiente.

---

## 1. Estado verificado y motivo de no publicación del original

| Documento | SHA-256 local (truncado) | Conteo | Base pública | Cambio verificado |
|---|---|---|---|---|
| Plan H4 | `393d14b7…` | 227 marcadas / 22 abiertas; 3.184 líneas | `31a08f41…`: 137 / 112; 3.181 líneas | 90 marcas nuevas (89 técnicas + 1 técnica con pendiente histórico) + 1 nota de actualización; 0 rechazadas |
| Checklist de medición | `2bf97cd5…` | 26 casillas de aceptación abiertas; 6 subcontroles técnicos marcados; 1 pendiente; 157 líneas | `877c250…`: 26 abiertas / 0 marcadas; 141 líneas | Actualización de 23-dic-2026: 6 marcas + 1 pendiente + notas; las 26 casillas de aceptación siguen intactas |

**Motivo exacto para no publicar los originales:** contienen información privada o reconstruible. El plan tiene 120 huellas de 64 hexadecimales, 23 rutas absolutas, 6 fechas ISO, 7 marcas de tiempo y 7 precios con cuatro decimales; la checklist tiene 6 huellas de 64 hexadecimales, 1 ruta absoluta y 2 marcas de tiempo. No se publican esos contenidos. Se conservan los originales locales y esta lista declara la diferencia.

**Verificación de las 90 marcas:** las 90 filas del listado privado `LISTA_90_CASILLAS_20261223.csv` (n 1–90) coinciden fila por fila con el plan: `antes = [ ]`, `despues = [x]`, texto aplicado igual, 0 errores, con el desplazamiento de 3 líneas causado por la nota de actualización. 89 son `MARCAR técnico` y 1 es `MARCAR técnico + PENDIENTE histórico` (J6). No se repitió la revisión ni la aplicación.

---

## 2. Plan H4 — 22 criterios abiertos

| Línea | Criterio (síntesis) | Estado |
|---|---|---|
| 754 | Incluir estado de validación. | Abierta |
| 791 | Incluir casos alcistas y bajistas. | Abierta |
| 792 | Incluir estructuras internas contrarias. | Abierta |
| 793 | Incluir cambios de protección. | Abierta |
| 794 | Incluir BOS y CHoCH ambiguos. | Abierta |
| 795 | Incluir casos sin dirección. | Abierta |
| 796 | Obtener revisión independiente elegible. | Abierta |
| 799 | Congelar candidato cuando cumpla los criterios. | Abierta |
| 800 | Actualizar Engram, bitácora y Graphify. | Abierta |
| 801 | Actualizar el checklist maestro. | Abierta |
| 1106 | Aceptación consolidada independiente del candidato H4. Dictamen recibido y conciliado; la aceptación metodológica sigue pendiente. | Abierta |
| 1142 | Aceptación metodológica independiente: fijar escala y alcance interno/externo. | Abierta |
| 1588 | V01. Nacimiento alcista sin autoridad anterior. | Abierta |
| 1589 | V02. Nacimiento bajista sin autoridad anterior. | Abierta |
| 1590 | V03. Persistencia de identidad y estado sin nueva concesión. | Abierta |
| 1591 | V04. Reemplazo alcista: nuevo BOS, protector anterior intacto. | Abierta |
| 1592 | V05. Reemplazo bajista: nuevo BOS, protector anterior intacto. | Abierta |
| 1593 | V06. BOS interno sin traspaso externo. | Abierta |
| 1594 | V07. CHoCH: invalidación sin reversión automática. | Abierta |
| 1595 | V08. Concesión opuesta posterior por evidencia nueva y fecha propia. | Abierta |
| 1596 | V09. Protector histórico intacto y sustituido, distinguible del vigente. | Abierta |
| 1597 | V10. Autoridades candidatas incompatibles y sin selección arbitraria. | Abierta |

Las 227 marcas restantes son marcadas técnicas (no casillas de aceptación ni certificación). No se reproducen aquí sus contenidos individuales por contener rutas, huellas o datos privados; su trazabilidad está en el original local y en el recibo de la aplicación.

---

## 3. Checklist de medición — 26 casillas de aceptación abiertas

| Sección | Casilla | Criterio (síntesis) | Estado |
|---|---|---|---|
| 1. Grafo completo | 1 | Auditar si MSG V2 conserva y enlaza la historia completa D1 → H4 → H1 → M15; identificar enlaces, reconstruibles y faltantes; no crear otro grafo. | Abierta |
| 1. Grafo completo | 2 | Comprobar que el replay conserva el orden de visita, salto de apertura, barrido, recobro y cierre más allá del nivel; si el orden intravela no es verificable, marcarlo indeterminado. | Abierta |
| 2. Liquidez | 3 | Mostrar una sola vez un nivel de origen con varios roles, manteniendo identidades y vínculos; no fusionar niveles distintos por precio. | Abierta |
| 2. Liquidez | 4 | Medir desde cuándo se conocía cada rol (máximo/mínimo, liquidez, frontera, protector); el replay no puede asignarlos hacia atrás. | Abierta |
| 2. Liquidez | 5 | Registrar qué vela, hora y temporalidad confirmó cada evento; un cierre M15 no es un cierre H4. | Abierta |
| 2. Liquidez | 6 | Revisar la secuencia de contactos desde el mapa congelado, incluyendo días sin contacto; separar cobertura insuficiente; no nombrar sesiones sin reloj verificado. | Abierta |
| 3. Aporte de herramientas | 7 | Vincular BOS/CHoCH con su referencia y escala, FVG con su impulso y protector con el tramo que sostiene. | Abierta |
| 3. Aporte de herramientas | 8 | Retirar una pieza a la vez con las mismas velas y medir qué información verificable añade; no contar evidencias del mismo impulso como independientes. | Abierta |
| 3. Aporte de herramientas | 9 | Comprobar qué tramo pierde apoyo en M15 y si la consecuencia alcanza H1/H4, sin dar por perdido el protector mayor. | Abierta |
| FVG | 10 | Conservar todos los FVG en el grafo; evaluar cuáles destacan en el visor sin usarlos como filtro de entrada. | Abierta |
| FVG | 11 | Fijar antes del resultado dos extremos confirmados y la convención de retroceso; no reajustarlos a posteriori. | Abierta |
| FVG | 12 | Clasificar FVG completos en 0.61–1, solapados y fuera; comparar reacciones al primer toque y anotar las no visitadas; ubicación no equivale a calidad. | Abierta |
| FVG | 13 | Obtener orígenes candidatos sin Fibonacci y medir qué cambia con cada ancla; comparar con recuperaciones locales; no elegir el origen por el trazo. | Abierta |
| 4. Hecho observado y autoridad | 14 | Mostrar por separado qué cruzó y cuándo, qué apoyo se reconstruyó y si hay evidencia para hablar de autoridad. | Abierta |
| 4. Hecho observado y autoridad | 15 | Comprobar si antes del cruce podía vincularse el protector al tramo mayor y su frontera, sin etiquetas del motor; contrastar con rebote local y conservar la abstención. | Abierta |
| 4. Hecho observado y autoridad | 16 | Mantener separados V01, V02 y V08; medir un impulso candidato no acredita autoridad. | Abierta |
| 5. Experimentos | 17 | En un período fijado, tomar todos los cruces M15 de fronteras H4 conocidas, sin seleccionar por desenlace; contar confirmaciones, regresos, no confirmaciones e indeterminados; separar ventanas sin cruce. | Abierta |
| 5. Experimentos | 18 | Repetir el control sintético sin el vínculo correcto ni etiquetas de autoridad; exigir abstención cuando el origen no sea distinguible; mantener un control con vínculo para separar usarlo de descubrirlo. | Abierta |
| 6. Replay continuo | 19 | Reproducir el histórico desde el punto inicial documentado y usar la apertura sólo como corte; conciliar la foto con el replay continuo; declarar cobertura y huecos; nombrar sesiones sólo con reloj verificado. | Abierta |
| 6. Replay continuo | 20 | Usar la ventana posterior para medir qué nivel se visita primero y qué ocurre después, sin seleccionar por señal ni reiniciar el estado; separar días sin contacto de datos insuficientes. | Abierta |
| Propuesta reservada | 21 | Dejar para un plan aparte, sin construir ni diseñar ahora, evaluar un grafo histórico ligero de eventos; compararlo con MSG V2 y demostrar trazabilidad con mejora medible. | Abierta (idea, sin análisis) |
| 7. Contexto estructural | 22 | Comparar dos lecturas sobre las mismas velas y niveles; la base usa distancia, lado y contacto; la otra añade una característica conocida antes del contacto; probar una característica a la vez. | Abierta |
| 7. Contexto estructural | 23 | Fijar el desenlace antes de mirar resultados (al cuarto cierre M15 posterior); separar toque sin cruce, empate, cobertura insuficiente y fin de ventana; medir recorrido posterior, no el nivel visitado. | Abierta |
| 7. Contexto estructural | 24 | Fijar de antemano tamaño y criterio de comparación; informar cobertura, denominadores y resultados por lado; cinco por sentido son piloto, no evidencia concluyente. | Abierta |
| 7. Contexto estructural | 25 | Agrupar cruces del mismo impulso o episodio antes de comparar; conservar cada evento en el grafo, pero no contarlo como evidencia independiente; fijar la regla de agrupación antes de ver resultados. | Abierta |
| 7. Contexto estructural | 26 | Repetir el contraste en otro período elegible y no usado para definirlo, con comparación congelada y sin abrir reservas; si sólo aparece en el primero, queda como pista; sin cobertura suficiente, inconcluso. | Abierta |

**Subcontrol técnico abierto (1):** B, aceptación independiente de run_3 y cumplimiento protocolario. Argos `t_1b6f50d3` está Done con PASS acotado documental (comentario 106; sin terminal ni inspección directa) y Dot verificó en solo lectura 4/4 bytes idénticos a run_2, huellas canónicas y cero extras. Queda pendiente sólo el cumplimiento estricto del protocolo congelado (incidencia exit 2/MSYS) y la independencia metodológica; no se marca B completo ni se solicita otra revisión al Espía.

**Subcontroles técnicos marcados (6):** B identidad y censo por escala; B ejecución efectiva run_3; D/E controles aislados; D/E preparación del insumo; E piloto y preregistro; G/I inventario de insumos. Son subcontroles de las mismas tareas ya planificadas, no nuevas casillas de aceptación; no sustituyen las 26 casillas abiertas.

---

## 4. Marcas técnicas 227/90 y límites

- Plan: 227 marcadas / 22 abiertas. De las 227, 137 ya estaban en la base pública y 90 son marcas nuevas de la aplicación de 23-dic-2026. De las 90, 89 son técnicas y 1 es técnica con pendiente histórico (J6). 0 rechazadas.
- Checklist: 6 subcontroles técnicos marcados y 1 pendiente (B, cumplimiento estricto/independencia). Las 26 casillas de aceptación originales siguen abiertas e intactas; no se sustituyen por los subcontroles.
- Ninguna marca equivale a certificación de H4, V01–V10, A–I global ni aceptación metodológica. Las marcas técnicas documentan trabajo de laboratorio ya descrito; no son ensayos nuevos ni pruebas de aceptación.
- No se reejecutaron pruebas, no se modificaron originales congelados, no se abrieron reservas y no se tocó producción, motor, datos ni órdenes.

---

## 5. Diferencia, alcance y publicación

- **Local:** originales del plan y la checklist en el árbol documental existente, sin commitear ni publicar, con las huellas verificadas por Dot. Los originales conservan su contenido y sus concesos; esta lista no los reescribe.
- **Remoto:** esta lista saneada y el resumen agregado de bloqueos, publicados en la rama documental `docs/plan-y-traspaso-ia` sobre la base `1053cb9…`. Los originales del plan y la checklist **no** se suben al repositorio público.
- **Diferencia declarada:** se omiten rutas personales, huellas completas de datos, precios, timestamps de casos y registros reconstructibles. Se conservan los originales y sus huellas en el recibo privado. Esta lista es un resumen de criterios y estado, no una copia ni una versión sustitutiva.
- **Cierre documental vs certificado:** el cierre documental verifica conteos, marcas y trazabilidad; no certifica H4, V01–V10, A–I global ni aceptación metodológica. No hay certificado de este entregable.

---

## 6. Recibo y reanudación

**Recibo:** verificación local de rutas, SHA-256 y conteos contra Dot (plan `393d14b7…`, 227/22; checklist `2bf97cd5…`, 26/26 abiertas, 6/6 marcadas, 1 pendiente); cruce de las 90 filas del listado privado con el plan, 0 errores; diff contra las bases públicas `31a08f41…` y `877c250…`. El SHA-256 de esta lista se registra en el manifiesto de publicación.

**Punto de reanudación:** si llega documentación activa verificada que acredite criterios y huellas adicionales, actualizar esta lista sólo con la diferencia comprobada; si llega el cumplimiento estricto y la independencia metodológica del subcontrol B, marcarlo y actualizar el conteo; si no, el estado abierto y este reporte de diferencia permanecen. No se repite la revisión ni se reaplica la aplicación ya hecha.