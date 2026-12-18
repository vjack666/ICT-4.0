# Ficha de oportunidad · Ejemplo del Analista Técnico

**Versión 1.0 · Simulación con datos inventados.** Este ejercicio enseña a leer la ficha. Los precios y las reglas solo sirven para este ejemplo.

> **SIM-AT-001 · EURUSD · M15 · ESPERANDO**
>
> El precio llegó a 1,1010, pero la vela cerró en 1,0990. Falta un cierre por encima de 1,1000. La idea se descarta si una vela cierra en 1,0950 o menos, o al llegar las 15:00 UTC (10:00 de Ecuador continental).

## Datos de la ficha

| Campo | Valor del ejercicio |
|---|---|
| ID de tarea y oportunidad | SIM-AT-001 |
| Responsable y destinatario | Analista → CEO |
| Pregunta | ¿Cerró una vela de 15 minutos por encima de 1,1000 antes del vencimiento? |
| Fuente | Serie ficticia de esta página. Sin conexión a MT5. |
| Símbolo y temporalidad | EURUSD simulado, M15 |
| Consulta | 17 de diciembre de 2026 a las 14:16 UTC (09:16 de Ecuador continental) |
| Último dato | Cierre del 17 de diciembre de 2026 a las 14:15 UTC. La vela siguiente sigue abierta. |
| Evidencia | Vela de 14:00 a 14:15 UTC. Abrió en 1,0980, marcó un máximo de 1,1010 y un mínimo de 1,0970, y cerró en 1,0990. |
| Estado y motivo | ESPERANDO. El máximo superó el nivel, pero el cierre quedó por debajo. |
| Confirmación | Cierre M15 estrictamente superior a 1,1000 mientras la idea siga vigente. |
| Invalidación | Cierre M15 igual o inferior a 1,0950. |
| Vencimiento | 17 de diciembre de 2026 a las 15:00 UTC. A esa hora la idea ya caducó. |
| Próxima revisión posible | Al cierre de las 14:30 UTC, si el CEO la solicita. |
| Permiso para operar | Ninguno, en todos los casos. |

## Prueba la regla sin mirar la gráfica

Parte de la ficha anterior para cada fila. Son alternativas independientes del mismo día, no una secuencia de precios. Todas las horas son UTC.

| Qué dato cambia | Resultado esperado | Motivo |
|---|---|---|
| La vela termina a las 14:30 y cierra exactamente en 1,1000. | ESPERANDO | Igualar el nivel no basta. |
| La vela termina a las 14:30 y cierra en 1,1005. | CONFIRMADO | Cerró por encima del nivel y dentro del plazo. |
| La vela termina a las 14:30 y cierra en 1,0950. | DESCARTADO | Alcanzó el límite de invalidación. |
| Llega el vencimiento a las 15:00 y el cierre es 1,1005. | DESCARTADO | El plazo ya terminó. |
| A las 14:31 falta el cierre de las 14:30. | Tarea BLOQUEADA | El Analista informa del dato faltante. La ficha de las 14:16 queda como antecedente. |

[Volver al contrato del Analista Técnico](CONTRATO.md)
