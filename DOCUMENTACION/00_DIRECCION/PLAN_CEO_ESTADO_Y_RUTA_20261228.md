# ICT 4.0 — decisión de Dirección y ruta de planificación
**Fecha:** 2026-12-28  
**Estado:** recomendación ejecutiva; no certifica H4 ni cambia producción.

## Decisión
Mantener el proyecto y estrechar el siguiente objetivo: resolver si existe evidencia independiente, anterior al evento, que permita distinguir autoridad externa de una recuperación local. Hasta entonces, la salida correcta para autoridad es **indeterminada/abstención**, no completar el estado por conveniencia.

Mi opinión es favorable a continuar ICT 4.0, pero no a ampliar ahora el número de filtros o barridos. La dificultad observada es de identificabilidad y procedencia, no solo de sensibilidad del detector. Encadenar más condiciones derivadas de la misma clasificación podría hacer más compleja la salida sin volverla independiente.

## Estado comprobable al corte
- El commit más reciente localizado en la rama de planificación es [2c87b634](https://github.com/vjack666/ICT-4.0/commit/2c87b634bef6a21561266ea56cd8e522d72b9a02), publicado el 2026-12-28 UTC en `docs/plan-y-traspaso-ia`. Publica un resumen saneado con dos gates **ACEPTADO_LIMITED/ACCEPTED_LIMITED** de documentación A-I. El mismo resumen registra tres brechas no probadas y excluye expresamente H4, PASS_GLOBAL y G. No es evidencia de cierre de autoridad.
- El último commit observado en `main` durante esta revisión es [31a08f41](https://github.com/vjack666/ICT-4.0/commit/31a08f41f3d1922d78ded2dd91624ca7365c66a6), del 2026-12-23 UTC, sobre agrupación de validación del laboratorio y calidad sin cambiar producción. `main` sigue siendo la referencia de desarrollo; las ramas de evidencia no se deben confundir con integración.
- El [plan estructural H4](https://github.com/vjack666/ICT-4.0/blob/main/DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md) conserva la autoridad sin acreditar. La memoria del proyecto informa 290 regresiones offline verificadas sin cambio del motor; esto apoya regresión técnica, no validez de una regla de autoridad.
- El bloqueo metodológico descrito es la falta de un testigo de escala externa con procedencia independiente, conocido estrictamente antes del evento candidato, y de un control comparable de mera recuperación local. Cruces, recobros, pérdida de apoyo y relevo siguen siendo resultados distintos.
- La [revisión pública Jarvis/Hermes del 23-dic](https://github.com/vjack666/ICT-4.0/tree/audit/jarvis-estado-20261223/DOCUMENTACION/10_LABORATORIO/Evidencias/JARVIS_REVISION_NUBE_20261223) separa controles técnicos, resultados históricos y límites de evidencia. Su autoría de resultado y estado de revisión deben conservarse; no convertir una entrega individual en cierre A-I/H4.

## Ruta priorizada
| Prioridad | Responsable | Objetivo y dependencia | Prueba de aceptación |
|---|---|---|---|
| P0 | Dirección + Analista, Riesgo, Ejecución y Auditoría | Recibir estado por rol y celebrar la revisión solicitada. Depende de respuestas de agentes; la cola no confirma asistencia. | Cada respuesta queda correlacionada por el ID de convocatoria, cita evidencia verificable y distingue ejecutado, pendiente y opinión. |
| P1 | Analista + Riesgo | Especificar una prueba estrecha de identificabilidad: testigo externo independiente y previo, frente a recuperación local comparable. No abrir resultados reservados. | Protocolo fechado antes de observar el resultado; define origen/reloj/versión del testigo, unidad de análisis, emparejamiento, abstenciones y falsadores. |
| P2 | Ejecución | Solo si P1 encuentra un testigo admisible, reproducir el contraste en una copia aislada con insumos autorizados, manteniendo separados nacimiento, persistencia, invalidación y transferencia. | Prefijos sin futuro, procedencia completa, repetibilidad y resultados negativos preservados; cambios de motor fuera de alcance. |
| P3 | Auditoría independiente | Revisar protocolo y evidencia sin depender de quien produjo el resultado. | Dictamen explícito: aceptado para el alcance limitado, rechazado o inconcluso; sin extrapolar a certificación H4. |

## Regla de parada
Si no aparece el testigo externo con procedencia y precedencia verificables, detener nuevos barridos de autoridad. Registrar la brecha y orientar el trabajo a capturar o definir esa evidencia, no a afinar umbrales sobre los mismos datos. Si aparece, abrir primero el prerregistro y el control de recuperación; solo después ejecutar el contraste puntual.

## Límites y siguiente decisión
No tocar motor, reglas operativas, producción, reservas, datos privados ni órdenes. No interpretar OHLC como orden intravela. No inferir independencia por espejo o por variar parámetros sobre una misma serie. Tras la reunión, Dirección actualizará esta ruta con respuestas citadas; cualquier cambio de alcance mayor queda para decisión del propietario.

## Evidencia de origen
- [PLAN_DESARROLLO_ESTRUCTURAL_H4.md, main, blob 33102564](https://github.com/vjack666/ICT-4.0/blob/main/DOCUMENTACION/10_LABORATORIO/PLAN_DESARROLLO_ESTRUCTURAL_H4.md)
- [ACTUALIZACION_B_20261223.md, rama audit/jarvis-estado-20261223](https://github.com/vjack666/ICT-4.0/blob/audit/jarvis-estado-20261223/DOCUMENTACION/10_LABORATORIO/Evidencias/JARVIS_REVISION_NUBE_20261223/ACTUALIZACION_B_20261223.md)
- [Resumen saneado A-I, rama docs/plan-y-traspaso-ia, commit 2c87b634](https://github.com/vjack666/ICT-4.0/blob/2c87b634bef6a21561266ea56cd8e522d72b9a02/resumen_saneado.md)

**Limitación de esta actualización:** es una lectura de planificación y evidencia publicada. No confirma el estado local de cada agente, no sustituye sus respuestas y no certifica H4.
