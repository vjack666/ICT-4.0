# ICT 4.0 · Auditoría de las tres rupturas discrepantes de C2

**18 de diciembre de 2026 · EUR/USD · laboratorio.** Seguimiento de la
[bitácora](BITACORA_LABORATORIO_ICT4.md) y del
[replay de desarrollo 2024–2025](https://github.com/vjack666/ICT-4.0/blob/15738c1b1770444b59ad49ba874c4fe98add3d3c/DOCUMENTACION/10_LABORATORIO/INFORME_REPLAY_CONTEXTO_2024_2025.md).

## Qué pasó

Tres velas de la revisión inicial sí cruzaron un nivel al cierre: dos en H1
y una en M15. C las marcó como ruptura estructural (BOS), pero C2 no.
Las dos variantes tenían ese mismo nivel en memoria y no lo habían dado por
consumido. La diferencia fue **cuál era el nivel protegido que defendía la
estructura anterior**, no el umbral, una vela faltante dentro del caso
ni una señal que se hubiera perdido por error de cálculo.

| Caso | Lectura de C al corte | Lectura de C2 al corte |
| --- | --- | --- |
| H1, primer cruce del 8 de abril de 2025 | BOS bajista: confirma un giro previo | Conserva sesgo alcista; el cierre no rompe el mínimo protegido de C2 |
| H1, segundo cruce del 8 de abril de 2025 | BOS de continuación bajista | Conserva sesgo alcista por el mismo mínimo protegido |
| M15, cruce del 7 de abril de 2025 | BOS alcista: confirma un giro previo | Conserva sesgo bajista; el cierre no rompe el máximo protegido de C2 |

Las fechas pertenecen al eje horario del archivo, no son una certificación del
reloj ni del calendario del bróker. Un cruce de precio puede existir sin un BOS
de la estructura vigente. Estos resultados explican la diferencia entre los
detectores, pero **no prueban por sí solos cuál lectura representó mejor el mercado**.

## Prueba causal

Se reconstruyó cada caso solo hasta su propio cierre, con los mismos datos,
extremos y parámetros. Se cambió exclusivamente a qué reaperturas se aplicaba el
filtro de C2. Las cuatro comparaciones dieron el mismo patrón en los tres casos:

| Variante del ensayo | ¿Registró los tres BOS? |
| --- | --- |
| C original: no aplica el filtro | Sí |
| C2: filtro en todas las reaperturas identificadas | No |
| C2: filtro en todas excepto la reapertura del 7 de abril | Sí |
| C: filtro aplicado únicamente el 7 de abril | No |

Eso aísla una sola raíz común en esta muestra. No son tres fallos
independientes. El rastreo también verificó que mirar el estado interno
no cambia el resultado del detector. **171 pruebas locales aprobadas**.
Se repitió el rastreo sobre el insumo sellado; no se abrieron datos reservados.

## Estado y siguiente prueba

La mecánica de C2 está explicada, pero el criterio de estructura aún no
queda adjudicado. La próxima prueba debe separar **cruce observado** de
**BOS aceptado** y revisar reaperturas independientes en ambos sentidos,
incluyendo controles sin salto. No ajustar la regla para recuperar tres
marcas de un solo episodio. C2 sigue en laboratorio, sin órdenes, sin
producción y sin cambios en el motor.

Se publican métodos y resultados agregados. Las velas, los niveles de precio,
la hoja ciega y el recibo de trazas quedan en el laboratorio privado.
