# ICT 4.0 · Reconstrucción del contexto 2024 y replay 2025

**18 de diciembre de 2026 · EUR/USD · Auditoría técnica de desarrollo.** Ejecución en Eva con el motor del PR #4 fijado en `15ebd52a72468c777a2df938a7f0ac976a4ca777`. Este ensayo reproduce el motor publicado, no el adaptador D1 experimental posterior de Eva. Se usaron etiquetas horarias del bróker, sin acreditarlas como UTC. No mide rentabilidad ni abre la muestra reservada.

## Qué se hizo

Se adaptó el script `replay_contexto_2024.py` entregado por Rubén para cotejar los 16 integrantes del manifiesto antes de usar el original sellado de EUR/USD. No se reconstruyó el original desde CSV. La foto contiene solo velas disponibles al terminar 2024. Desde el primer cierre disponible de 2025, el motor procesó una vela M15 a la vez y solo incorporó D1/H4/H1 que ya habían cerrado. Se reconstruyeron cuatro prefijos físicamente truncados (fin de 2024, primer cierre de 2025, mitad y fin de 2025). Coincidieron las huellas de eventos y estado en los cuatro.

## Qué devolvió

| Comprobación | Resultado |
| --- | ---: |
| Cierres D1 / H4 / H1 / M15 de 2025 | 259 / 1.554 / 6.214 / 24.855 |
| Fechas del diario con cierres / sin cierres | 259 / 106 |
| Escenarios heredados abiertos al inicio de 2025 | 0 |
| Escenarios nuevos de 2025 | 32 |
| Confirmados / invalidados / sin evidencia / pendientes al final | 7 / 19 / 6 / 0 |
| Días con referencia BOS D1 no verificada al último cierre | 43 de 259 |
| Días sin referencia BOS D1 al último cierre | 216 de 259 |
| Días con contexto D1 direccional vigente según la comprobación auxiliar | 0 de 259 |

La foto de 2024 inicializa la memoria: **cero escenarios abiertos no significa cero historia**. Los 32 casos y su desenlace coinciden con el conteo anterior por cursor sellado. Los 106 días sin cierres registrados no se declaran fallos ni cierres normales sin calendario. Los avisos del motor tampoco son un inventario de huecos únicos.

## Qué significa para el laboratorio

El replay ya puede contar el año día por día y mostrar exactamente qué sabía en cada corte. La parte débil es D1: recupera referencias, pero el control conservador no encuentra un día con dirección y rango vigentes a la vez. La próxima prueba debe separar rango, dirección, giro pendiente y continuidad; después comparar qué contexto adicional llega a H4/H1/M15, sin usar D1 como filtro.

En Eva quedaron la foto inicial, el registro vela a vela, el diario por fecha y el recibo de verificación. GitHub contiene este resumen, no OHLC, cotizaciones, datos de cuenta, archivos privados ni resultados de rentabilidad. Sin órdenes ni despliegues. El plan maestro sigue en 9/23.
