# Activación gradual · BOS

**Estado:** herramienta local bajo demanda en ICT 4.0. No es una entrada ni un servicio automático.

El [detector](../../04_MOTOR_TECNICO/Estructura/BOS/bos_observacion.py) lee el mismo archivo sellado de ForexClub que el [piloto FVG y gráfica](../06_PRODUCCION/FLUJO_FOREXCLUB_DEMO.md). Reutiliza la idea causal de ICT 2.0: un máximo o mínimo no se conoce como pivote hasta que cierran las velas de confirmación. En este piloto se usan dos velas a cada lado, solo D1/H4/H1/M15, sin ATR.

- Un cierre que cruza un nivel previo en la misma dirección de la estructura se marca como **BOS observado**. Se exigen dos máximos y dos mínimos que se muevan en la misma dirección.
- Si la estructura está sin definir o el cruce va en contra, se marca **ruptura no clasificada**. No se etiqueta como CHoCH todavía.
- Ni la mecha ni tocar exactamente el nivel bastan. Cada pivote se cuenta una sola vez; un salto entre sesiones queda aparte.
- La herramienta no consulta MT5, no cambia las velas y no manda órdenes. Su salida de estructura es independiente de la gráfica FVG ya guardada; el gráfico de estructura se genera aparte y no reemplaza el de FVG.

Desde la raíz, indica la ruta al `velas.json` de un corte:

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Estructura\BOS\bos_observacion.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

El resultado se guarda localmente por captura y revisión del detector, fuera de Git. Antes de endurecer el filtro, conviene revisar en gráfico rupturas confirmadas, mechas y cruces no clasificados, y después añadir CHoCH como herramienta separada. No extrapolar resultados de EUR/USD al catálogo entero.

## Ver la ruptura sin abrir MT5

```powershell
.\.venv\Scripts\python.exe -B .\04_MOTOR_TECNICO\Graficos\ver_bos.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json"
```

Abre el `estructura.html` de la ruta impresa. La línea dorada muestra el nivel previo; el punto lleno marca dónde nació y el círculo señala la vela que cerró del otro lado. La frase bajo cada temporalidad explica el último BOS o dice que no hubo ninguno. Los demás cruces se cuentan aparte y no se dibujan como BOS. El archivo usa las mismas velas selladas y no vuelve a descargarlas.

Lectura simple: mira el nivel y el cierre. El detector no añade condiciones de entrada ni autoriza operar; un BOS no equivale a una entrada.
