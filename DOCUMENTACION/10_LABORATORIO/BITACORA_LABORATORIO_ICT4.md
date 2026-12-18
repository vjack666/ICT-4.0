# Bitácora de laboratorio ICT 4.0

## 18 de diciembre de 2026 · Piloto EUR/USD

**Propósito.** El laboratorio construye la estrategia: medir qué añade cada herramienta a la estructura y a la secuencia de un setup. Comparar una herramienta a la vez con los mismos cortes; dejar rentabilidad para cuando la receta esté definida.

| Trabajo | Evidencia de laboratorio | Pendiente |
| --- | --- | --- |
| F3.01–F3.03 | Borrador de acta e inventario de selección sin consultar precios reservados. El ensayo sintético separó nacimientos fuera del período, resultados al final o posteriores y casos pendientes. | Firmar el acta solo con evidencia del tramo elegible, registrar las fechas y sellar sin mirar resultados. Plan: 9/23. |
| Auditoría técnica de 12 meses conocidos | Desde diciembre de 2025 hasta noviembre de 2026: 24.853 cierres M15; dos corridas idénticas. 29 escenarios: 10 confirmados, 7 invalidados, 12 sin evidencia. | 57 bordes sin causa acreditada. No confundir un hueco compartido con un cierre documentado. |
| Aporte por herramienta | H4 vinculó 29 BOS a 29 FVG; H1 tocó 17 zonas; M15 confirmó 10. D1 no dio rango vigente en los 29 casos. La adaptación local recuperó las 29 referencias como no verificadas y no alteró los desenlaces. 152 pruebas Python y visor local en Chromium. | Mantener D1 como contexto compartido de H4/H1/M15, no como filtro. Revisar continuidad antes de declarar un rango vigente. |
| Foto 2024 y replay 2025 | Umbral de movimiento fijado con 259 cierres D1 de 2024, sin recalibrarlo en 2025. D1 actual: 1 BOS, 0 CHoCH. Variante estricta: 6 BOS, 1 CHoCH. Variante por orden de velas: 14 BOS y 7 CHoCH, 20 de los 21 con bordes sin verificar. Se probaron 260 prefijos por variante. | Revisar individualmente los siete eventos estrictos antes de cambiar el detector. No confundir más marcas con mejor calidad. |
| Evidencia de reloj de desarrollo | En la apertura de la prueba del 18 se observó UTC+2 en la demo. | No extrapolar al histórico. El segundo corte de la prueba está pendiente al redactar esta entrada. |

Los resultados nuevos son referencias de la rama local de laboratorio; **esta publicación actualiza documentación, no incorpora el código nuevo ni los datos originales**. No se abrió la muestra ciega, no se desplegó nada ni se enviaron órdenes.

**Reproducción con el script entregado:** [informe de foto 2024 y replay 2025](INFORME_REPLAY_CONTEXTO_2024_2025.md). Se preservaron la foto, el diario por fecha y cuatro verificaciones de corte en el laboratorio privado.

## 18 de diciembre de 2026 · Rastreo causal de C2

[Informe de auditoría de C2](INFORME_AUDITORIA_C2.md). Los tres cruces
discrepantes (dos H1, uno M15) comparten la reapertura del 7 de abril.
El filtro cambia el nivel protegido que sigue defendiendo cada detector;
el cruce de precio fue visible y no equivale automáticamente a un BOS.
Cuatro comparaciones por caso, 171 pruebas locales. C2 sigue en laboratorio:
no se abrió OOS ni se desplegó. Solo se publica documentación.

## 18 de diciembre de 2026 | Respuestas sobre fractales y sesgo D1

[Informe y checklist de seguimiento](RESPUESTAS_AUDITORIA_FRACTAL_D1.md) y [259 dictámenes por cierre](Evidencias/dictamen_d1_259_cierres.csv), resultados derivados. Revisión independiente pendiente. No incluye velas originales ni datos reservados.

## 18 de diciembre de 2026 | HSI-01 disponible para revisión

[Auditoría de fuentes, checklist y pruebas sintéticas](MINI_CHECKLIST_HSI_BOS_CHOCH.md).
ICT3 se apoya en ICT2; Enterprise no se conectó al replay. HSI-01
cierra la auditoría, no valida el clasificador. Sin datos de mercado
brutos en esta entrega; la siguiente casilla es HSI-02.
