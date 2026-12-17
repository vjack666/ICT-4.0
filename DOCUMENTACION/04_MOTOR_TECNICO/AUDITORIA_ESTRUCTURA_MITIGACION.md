# Auditoría de estructura y mitigación: experimento D

Comparación voluntaria en laboratorio. Mantiene intacto el motor A, las capturas de ForexClub y el modo sin órdenes.

## Qué conservamos y qué cambiamos

| Herramienta | Defecto observado | Regla ensayada |
| --- | --- | --- |
| FVG | La zona tenía dos extremos reales, pero parecía intacta incluso después de volver a ella. | Se forma con tres velas cerradas y contiguas, como en A. Se registra primer toque, mitad y borde opuesto por rango de una vela posterior cerrada; no se registra contacto si una vela saltó todo el nivel. Después del borde opuesto, se oculta el rectángulo en D. Un cierre estricto al otro lado sigue siendo una invalidación separada. |
| BOS | Las lecturas independientes podían etiquetar dos rupturas en el mismo cierre. | Un único estado. BOS continúa el sesgo conocido protegiendo un extremo opuesto ya confirmado. Cuando viene después del aviso, requiere extremos nuevos de ambos lados antes de confirmar el giro. |
| CHoCH | El giro podía interpretarse como tendencia nueva sin una segunda ruptura. | Rompe por cierre el nivel protegido y avisa; no declara tendencia confirmada. Conserva la referencia visual hasta el siguiente CHoCH. Si faltan velas, no se acepta una ruptura atravesando ese hueco y no se rellena el histórico. |

Las mechas de FVG acreditan que el **rango de la vela cerrada** abarcó el nivel; no prueban la secuencia de ticks ni ejecución. Mitigación a mitad significa haber alcanzado el punto medio, no una estimación de rentabilidad. El rectángulo punteado conserva el tamaño original y el relleno marca la mitad pendiente. Las líneas de BOS y CHoCH nacen en el cierre conocido, no en el extremo antiguo.

## Ruta de búsqueda y reutilización

1. Buscar por nombre y por semántica (FVG/imbalance/mitigation, BOS/structure break, CHoCH/MSS/protected swing) en el código activo, pruebas, documentos y referencias migradas.
2. Contrastar con el respaldo ICT3 de integración, revisión histórica `ace2c180`: el informe EURUSD `reports/ict3_ai_analysis/instruments/EURUSD/chart_objects.json` guarda tipo, marco y dos precios de zona; se reutiliza el criterio visual, no sus precios ni su identidad de captura. El catálogo local y los recibos se preservan.
3. ICT2: `03_FVG.md.ref` y `fvg.py.ref` usan la primera y tercera vela y distinguen mitigación; `02_MSS_CHOCH.md.ref` separa continuación, aviso y confirmación; `bos.py.ref` confirma pivotes antes de usarlos. No se copiaron ATR, filtros de entrada, ni dependencias de pandas para este ensayo.
4. Leer primero fuentes oficiales o de sus autores: [TradingView sobre repintado](https://www.tradingview.com/pine-script-docs/concepts/repainting/), [LuxAlgo sobre estructura](https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/) y [LuxAlgo sobre FVG y mitigación](https://www.tradingview.com/script/jWY4Uiez-Fair-Value-Gap-LuxAlgo/). Comparar definiciones y momento de confirmación, no el dibujo final de un indicador. No instalar ni reutilizar código externo solo por parecerse.
5. Dejar un caso pequeño simétrico, repetir el replay desde cortes anteriores y auditar la misma vela entre motor, JSON y gráfico. Verificar todos los accesos afectados y documentar por separado resultados, huecos y opciones descartadas.

La variante D reutiliza los pivotes de A deliberadamente para aislar la nueva clasificación. El pivote por movimiento de C sigue siendo otro experimento: no se combinan dos cambios en la misma comparación. No hay simulación de entradas, stops, objetivos o P/L.

## Reproducción local

`exportar_pelicula.py <velas.json> --historial-completo --estructura-lab` genera `*-lab-d.json` en `Backtesting/Local/Peliculas`. Abre ese archivo mediante **Cargar película local**. Los archivos normales `*-historico.json` mantienen A. Ambos conjuntos de gráficas usan el mismo renderizador, pero los estados de mitigación y confirmación nuevos solo se muestran con D.

## Resultado y referencia visual

Tres pares × cuatro marcos: 296.040 velas, 36 prefijos reales repetidos, sin cambios en evidencias que ya se conocían en el corte. En M15 D emitió 2.838 avisos CHoCH frente a 2.175 en A, y D1 no emitió ninguno. D no se considera más preciso por tener una clasificación más clara. Antes de promoverlo hay que revisar desacuerdos en ejemplos etiquetados.

El HTML histórico que eligió Rubén conserva un tramo punteado del extremo al cierre que lo rompe, con punto en el nivel y aro en el cierre real. Se replica esa forma en ambas vistas sin abrir ni reescribir la copia histórica. El tramo puede alcanzar hacia el pasado al aparecer, pero nunca se muestra antes del cierre confirmatorio.
