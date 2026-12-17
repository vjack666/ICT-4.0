# Comparación de estructura por secciones

Laboratorio, sin órdenes, sin cambios al motor. Primero D1 en los tres pares, después H4, H1 y M15 con EURUSD, GBPUSD y USDJPY. Las capturas selladas ForexClub demo previamente usadas se validan antes de correr. El último año comienza en la fecha de bróker 2025-12-17; se usa como muestra diagnóstica, no conjunto final ciego. C calibra la magnitud de giro con la mediana del rango logarítmico de los dos años anteriores, por símbolo y marco. No se usa ATR ni un número fijo de velas para confirmar el giro de C.

- A: lector existente, pivotes de ventana fija y lecturas BOS/CHoCH separadas.
- B: mismos pivotes que A, un solo estado para decidir continuación (BOS) o ruptura del nivel protegido (CHoCH). Si coinciden, manda CHoCH. No confirmar en un salto: B conserva niveles conocidos pero pierde el sesgo y la protección operativa hasta adquirir nuevos datos suficientes.
- C: mismo estado que B, pivotes por distancia recorrida sin ventana fija; se reutiliza el experimento direccional anterior. El detector de pivotes reinicia el tramo al saltar velas, no certifica qué huecos corresponden al calendario del bróker.

En una película comparativa, las tres versiones comparten exactamente las mismas velas. **Mismo momento** muestra el último cierre disponible en cada marco al corte M15 elegido; **Ejemplo propio del marco** enfoca una ruptura histórica de esa temporalidad si existe. En ambas escenas el replay empieza antes del caso para ver los eventos aparecer. Los marcos superiores se consultan al tiempo de cierre de la vela visible; son referencias de última ruptura, no filtros de entrada. FVG usa el detector existente sobre el recorte visible; no se dibujan zonas nacidas antes del recorte. Son escenas educativas de estructura, no un backtest de entradas, stops/TP o rentabilidad.

La comparación registró 98.918 velas de evaluación y 156 cortes de causalidad. A etiquetó dos eventos en un cierre 64 veces (5 H1 y 59 M15), B/C nunca. En D1 los tres métodos marcaron cero CHoCH; los saltos frecuentes y el pequeño número de rupturas hacen que esta muestra no sea una prueba de calidad para giros diarios. No elegir una estrategia por conteos: el paso siguiente es revisar visualmente detecciones y omisiones con casos etiquetados, sin reutilizar esta muestra como prueba ciega tras ajustar reglas.

La película, resumen, cruces brutos/eventos y sus identificadores se generan en `10_LABORATORIO/Backtesting/Local/Peliculas/Comparaciones`. No se suben velas ni los archivos de comparación. Abre el archivo `estructura-…-pelicula.json` en el Site privado con **Cargar película local**.

Fuentes revisadas: las referencias internas ICT2 de BOS/CHoCH, comparador y pivote por movimiento de ICT4, [trabajo sobre cambio direccional](https://arxiv.org/abs/0809.1040) y [documentación del Zig Zag](https://www.tradingview.com/support/solutions/43000591664-zigzag-indicator/). No se copió código externo ni se instalaron dependencias.
