# Prueba de pivotes por movimiento, sin conteo fijo

**Estado:** laboratorio. El motor activo sigue con su criterio original. La nueva regla no clasifica entradas ni introduce órdenes.

## Qué se reutilizó y qué se probó

El BOS activo de ICT 4.0 exige dos velas para confirmar el pivote. La [especificación ICT 2](Fuentes_ICT2/02_MSS_CHOCH.md.ref) conserva la causalidad y permite separar estructura y aviso. Se contrastó el método de [cambios direccionales de Glattfelder, Dupuis y Olsen](https://arxiv.org/abs/0809.1040) y el [Zig Zag de TradingView](https://www.tradingview.com/support/solutions/43000591664-zigzag-indicator/). El Zig Zag usa también pivotes y puede proyectar el extremo activo; no se importó. Se adaptó solo la idea de medir el giro por distancia recorrida.

Para el candidato, primero se registra un extremo observado. Después, queda confirmado cuando una vela cerrada retrocede al menos el porcentaje asignado al par y marco. Si una misma vela extiende el extremo y parece revertirlo, se espera otra vela para no adivinar el orden. No hay número fijo máximo ni mínimo adicional de velas: una vela posterior puede bastar si el precio ya recorrió la distancia. El porcentaje se deriva de la mediana logarítmica del rango de los primeros dos años de la cohorte y queda congelado para medir el último año; no se escoge mirando el resultado final. Una discontinuidad descarta el extremo que seguía pendiente en esta variante.

## Resultado del último año, tres pares

| Marco | Velas de evaluación | Pivotes con dos velas fijas | Pivotes por movimiento |
| --- | ---: | ---: | ---: |
| D1 | 777 | 42 | 93 |
| H4 | 4.674 | 1.092 | 779 |
| H1 | 18.696 | 4.861 | 3.301 |
| M15 | 74.771 | 18.828 | 13.291 |

204 cortes comparados por prefijo sin reescribir confirmaciones anteriores. En M15, la mediana pasó de dos a una vela en los tres pares, pero algunos candidatos tardaron hasta 29 velas. En D1 aumentaron los pivotes: no se presume que sean mejores. Los recuentos son de pivotes, **no** de BOS, CHoCH o entradas. El tratamiento de huecos y el estado único BOS/CHoCH quedan para un ensayo aparte, sin cambiar dos cosas a la vez.

[Experimento reproducible](../../10_LABORATORIO/Experimentos/pivote_por_movimiento.py) con las tres capturas de la cohorte, opción `--corte 2025-12-17`. Resultado local: `10_LABORATORIO/Backtesting/Local/pivote-por-movimiento.json`.
