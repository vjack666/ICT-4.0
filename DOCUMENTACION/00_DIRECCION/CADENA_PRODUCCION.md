# ICT 4.0 · Fábrica local
Decisión de migración: 17 de diciembre de 2026. ICT 4.0 es el destino de la actualización; ICT 3.0 conserva su historial y alimenta el piloto hasta que exista un reemplazo verificado. Sin delegación a agentes, buzón como dependencia, llamadas a modelos o gasto en créditos. Las funciones son etapas de software, no puestos que abrirán chats. Los informes y las excepciones se pueden revisar manualmente.

## Cadena y fichas
1. **Recepción → calidad.** Importar un snapshot existente, comprobar su manifiesto, hashes, fuentes, corte UTC y vela M15 exacta. Aislar solo los instrumentos afectados. Salida: recibo `ict4.factory.intake/v1` con ID del snapshot, SHA-256, cobertura y razón por instrumento.
2. **Técnico + macro → selección → vigilancia.** Reutilizar reglas del motor para D1/H4/H1/M15. Macro con su propio sello de tiempo. Guardar ficha por escenario con ID estable, instrumento, corte, origen, regla, estado, evidencia y razón. Sin datos verificados no se inventa un escenario. Cero oportunidades es un resultado válido.
3. **Riesgo → viabilidad → simulación de papel → seguimiento.** Límites y tamaños meramente teóricos, registro de hipótesis e invalidaciones; sin envío de órdenes, tampoco a la demo. Distinguir un escenario visto de un resultado simulado. El terminal no necesita abrirse para revisar un snapshot.
4. **Auditoría → mejora.** Mantener una bitácora de incidencias y decisiones. Separar pruebas históricas de la fábrica operativa. Cambios de reglas solo se promueven con evidencia, revisión y capacidad de volver a la versión anterior.

## Piloto implementado
El comando solo lee los archivos del corte, no abre MT5, no consulta el buzón y no cambia tareas de captura. El catálogo esperado es de 33 instrumentos: 31 MT5 y Brent/WTI de Dukascopy. No se sustituyen velas ni proveedores. FULL significa que pasó la puerta de admisión del piloto; nunca otorga certificación de ICT 3.0 ni acredita que los gráficos utilicen el mismo OHLC.

```powershell
.\.venv\Scripts\python.exe -B .\03_DATOS_MERCADO\Validacion\fabrica.py "ruta-al-directorio-del-snapshot"
.\.venv\Scripts\python.exe -B .\11_CALIDAD_AUDITORIA\ejecutar_pruebas.py
```

La ficha inicial incluye la lectura técnica ya emitida por ICT 3.0 para el mismo corte, solo si está en el manifiesto y coincide el último cierre M15. No vuelve a ejecutar el motor ni afirma paridad con las velas dibujadas.

## Próximo corte de migración
Ampliar la ficha con macro, estados de seguimiento y auditoría. Probar primero un instrumento con una sola captura y los cuatro marcos. Validar en paralelo la coincidencia entre insumo del motor, OHLC exportado y gráfico dibujado. Al cambiar el productor, ejecutar el flujo nuevo en sombra, conciliar evidencias y asegurar un procedimiento de regreso antes de retirar los horarios que hoy alimenta ICT 3.0. No se programa todavía un nuevo proceso de fondo, y la operación final deberá ser de una sola instancia, sin consola visible.
## Continuidad y devolución de fallos

Para cada bloqueo, Dirección abre un registro con ID, versión, síntomas, hipótesis de causa, fuente, restricción, responsable, alternativa, prueba, evidencia y siguiente condición. Estar bloqueado no detiene las estaciones que no dependen del insumo.

| Entrega devuelta | Responsable de corregir | Nueva verificación |
| --- | --- | --- |
| Captura, reloj, calendario, identidad, cobertura o integridad | Sistemas | Comparar el mismo origen y tramo con un comprobante independiente; no inferir el pasado del desfase actual. Registrar cada hueco y conservar los desconocidos. |
| Ficha causal o contexto que cambia una decisión sin estar en la receta | Técnico y Macro | Repetir el mismo prefijo sin información futura, conservar IDs y comprobar que ocultar etiquetas no cambia decisiones. |
| Riesgo, bid/ask, costos o salida ambigua | Riesgo, Simulación y Operaciones | Conciliar la posición y la tarifa fechada; separar escenarios ambiguos, volver a probar compras, ventas y cierre horario. No enviar órdenes. |
| Entrega inconsistente, prueba incompleta o promoción propuesta | JARVIS, Auditoría y Dirección | Congelar la evidencia original, repetir el caso y la regresión, comparar por una vía separada y documentar dictamen. Una corrección no acredita producción. |

Toda estación devuelve un fallo a su responsable para corregir, repetir la prueba afectada y verificar la regresión. Auditoría contrasta la evidencia sin aprovechar resultados para ajustar reglas; Dirección solo reabre la puerta dependiente cuando el criterio se demuestra. No repetir intentos idénticos. Sin una vía legítima, registrar la dependencia y avanzar por el carril experimental separado, sin firmar, abrir OOS o desplegar. Las funciones son responsabilidades de la fábrica: esto no activa agentes ni tareas, no contrata servicios ni autoriza comunicaciones u órdenes.
