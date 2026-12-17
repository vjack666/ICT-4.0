# Diagnóstico de tres años · ICT 4.0

ForexClub demo, EURUSD, GBPUSD y USDJPY, desde el 18-dic-2023 (primera vela entregada) hasta el corte del 17-dic-2026, en el reloj de cada captura. Las velas en curso quedaron fuera. Se analizaron 296.040 velas y se cotejaron 396 cortes repartidos en el tiempo contra su lectura completa. No se certifica el calendario del bróker ni se rellenan discontinuidades.

| Par | Marco | Velas | FVG | BOS | CHoCH |
| --- | --- | ---: | ---: | ---: | ---: |
| EURUSD | D1 | 777 | 103 | 5 | 0 |
| EURUSD | H4 | 4665 | 915 | 138 | 14 |
| EURUSD | H1 | 18650 | 3685 | 485 | 151 |
| EURUSD | M15 | 74593 | 16144 | 2037 | 729 |
| GBPUSD | D1 | 777 | 100 | 5 | 0 |
| GBPUSD | H4 | 4665 | 905 | 133 | 17 |
| GBPUSD | H1 | 18650 | 3673 | 443 | 157 |
| GBPUSD | M15 | 74593 | 15696 | 2051 | 724 |
| USDJPY | D1 | 777 | 109 | 5 | 0 |
| USDJPY | H4 | 4665 | 921 | 125 | 16 |
| USDJPY | H1 | 18650 | 3743 | 576 | 157 |
| USDJPY | M15 | 74578 | 16156 | 2154 | 722 |

## Qué conviene investigar

- **Tamaño, no fuerza probada:** 14.756 de 47.996 FVG de M15 midieron como máximo un pip; 1.678 de 6.242 BOS cerraron como máximo un pip más allá del nivel. Separar por ancho y distancia de cierre para comparar la reacción posterior sin imponer todavía un umbral fijo.
- **Conteo doble:** en 212 velas hubo a la vez BOS y CHoCH, siempre en la misma dirección. Las etiquetas no se contradicen, pero un resumen no debe tratarlas como dos oportunidades independientes.
- **D1 sin CHoCH:** los tres pares marcaron 15 BOS y ningún CHoCH en 2.331 velas. El código actual reinicia el nivel que vigila al encontrar una discontinuidad. Conviene medir qué parte de la ausencia se explica por cierres normales de mercado, antes de cambiar esta regla. No se clasificaron los huecos en este diagnóstico.

El corte cronológico del diagnóstico está en 17-dic-2025. Todavía no se ajustan ecuaciones ni se prueba rentabilidad. Se recomienda comparar en el tramo de desarrollo y no ajustar sobre el tramo de evaluación. No se simularon entradas o salidas ni se enviaron órdenes.

Los tres informes individuales y `cohorte-20231217-20261217.json` están en `10_LABORATORIO/Backtesting/Local`. [Auditor y uso del laboratorio](BACKTEST_HERRAMIENTAS.md).
