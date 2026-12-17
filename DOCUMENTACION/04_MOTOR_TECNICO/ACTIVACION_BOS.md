# Activación gradual · BOS

**Estado:** herramienta local bajo demanda en ICT 4.0. No es una entrada ni un servicio automático.

El [detector](../../04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py) lee el mismo archivo sellado de ForexClub que el [piloto FVG y gráfica](../06_PRODUCCION/FLUJO_FOREXCLUB_DEMO.md). Reutiliza la idea causal de ICT 2.0: un máximo o mínimo no se conoce como pivote hasta que cierran las velas de confirmación. En este piloto se usan dos velas a cada lado, solo D1/H4/H1/M15, sin ATR.

- Un cierre que cruza un nivel previo en la misma dirección de la estructura se marca como **BOS observado**. Se exigen dos máximos y dos mínimos que se muevan en la misma dirección.
- Si la estructura está sin definir o el cruce va en contra, se marca **ruptura no clasificada**. No se etiqueta como CHoCH todavía.
- Ni la mecha ni tocar exactamente el nivel bastan. Cada pivote se cuenta una sola vez; un salto entre sesiones queda aparte.
- La herramienta no consulta MT5, no cambia las velas y no manda órdenes. Su salida de estructura es independiente de la gráfica FVG ya guardada; no se dibujan marcadores BOS aún.

Desde la raíz, indica la ruta al `velas.json` de un corte:

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Estructura\BOS\bos_observacion.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

El resultado se guarda localmente por captura y revisión del detector, fuera de Git. Antes de endurecer el filtro, conviene revisar en gráfico rupturas confirmadas, mechas y cruces no clasificados, y después añadir CHoCH como herramienta separada. No extrapolar resultados de EUR/USD al catálogo entero.
