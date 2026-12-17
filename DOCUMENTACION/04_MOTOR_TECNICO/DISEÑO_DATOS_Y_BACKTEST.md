# Diseño, integridad de datos y backtest · ICT 4.0

## Regla de fábrica

Un solo motor para detectar, un solo contrato de velas para representar el corte y un visualizador común. La identidad completa no es solo el símbolo: captura, marco, proveedor, corte y hashes. Una publicación de resultados no es acreditación de órdenes, rentabilidad o capacidad operativa.

La película local exporta tipo y geometría, momento en que se conoció el cierre, extremo original para estructura y hash de filas del marco. El motor se ejecuta sobre la captura sellada completa antes de recortar la pantalla: no recalcula un BOS mirando solo el fragmento visible. La última referencia anterior se rotula como tal; los rectángulos FVG de la película se limitan a los que nacen dentro del fragmento. La vela pasada no muestra disponibilidad futura.

## Catálogo de geometría

Las formas activas están en el [contrato visual verificado](CONTRATO_VISUAL_GRAFICOS.md). Para nuevos detectores, zonificación propuesta **sin activar reglas**:

| Categoría | Ejemplos futuros | Forma |
| --- | --- | --- |
| Punto | Swing high/low | Punto identificado al momento en que se conoce |
| Nivel | MSS, BSL/SSL, máximo/mínimo diario, equilibrio, stop y objetivo solo de práctica | Línea horizontal |
| Zona | IFVG, OB, breaker, premium/discount | Rectángulo entre precios |
| POI | Depende del origen | Hereda línea o rectángulo del objeto que lo creó |
| Evento de simulación | Entrada o salida de una simulación autorizada | Marcador puntual, separado de la estructura |
| Intervalo de sesión | Asia, Londres, Nueva York | Sombra temporal; no rectángulo de oferta/demanda |

## Herramientas y etapas

| Elemento | Estado y decisión |
| --- | --- |
| TradingView Lightweight Charts y Python | Activos. Se conservan las velas selladas y los eventos del motor. El pintado no dispara cálculos de estructura ni órdenes. |
| Context7 y prueba visual | Context7 existente comprobado con documentación de Lightweight Charts; usar solo consultas técnicas sin datos privados. El navegador actual y las pruebas geométricas ya cubren el Site; [Playwright MCP oficial](https://github.com/microsoft/playwright-mcp) queda como opción adicional, no instalado. |
| Diseño | Skill propia [ict-market-geometry](Skills/ict-market-geometry/SKILL.md) aplicable al repo; Sites para publicación y Validate Data para coherencia. Frontend Design/UI/UX Pro Max, DevTools y Figma son opcionales, no necesarios para este cambio. |
| SMC externos | [SMC Toolkit](https://github.com/Louisjzhao/smc-toolkit) se considera referencia de dibujo, no motor. La biblioteca [Smart Money Concepts](https://github.com/joshyattridge/smart-money-concepts) no debe sustituir al detector causal; compara momentos de confirmación, no solo marcas al final. |
| Datos persistentes | DuckDB, Parquet, Polars, Pandera, Pydantic y ECharts se evalúan cuando un volumen o contrato lo necesite. No se instala un segundo sistema para resolver un problema ya cubierto. |
| Backtesting externo | [Backtrader MCP](https://github.com/cloudQuant/backtrader-mcp) y [Backtester MCP](https://github.com/bcosm/backtester-mcp) se evaluaron. Se incorporaron solo las métricas de Backtester MCP 0.2.0 a un comparador de laboratorio; ninguno de los servidores externos reemplaza al replay ni ejecuta estrategias de ICT4. |

## Estado de la comparación

La [comparación A/B/C por secciones](../10_LABORATORIO/COMPARACION_ESTRUCTURA_POR_SECCIONES.md) ya se ejecutó en D1, H4, H1 y M15 para EURUSD, GBPUSD y USDJPY: 12 secciones y 156 cortes de causalidad. Se conservaron los cruces brutos, la comparación de extremos emparejados y las películas que muestran el mismo corte entre marcos. A sigue siendo el motor activo; B y C son variantes de laboratorio.

El alcance cerrado es la primera fase visual y de estructura. Walk-forward, Monte Carlo, nuevos detectores, simulación de entradas y otros paneles siguen fuera de esta fase. No hace falta instalar un MCP, cambiar el motor o repetir esta corrida para cerrarla.
### Comparador MCP de laboratorio

El servidor local `ict4_backtest` expone tres herramientas de solo lectura por stdio: `estado_piloto` (casillas del corte sellado), `sensibilidad_existente` (rangos por hipótesis, sin precios) y `comparar_metricas_sinteticas` (cinco resultados inventados). No acepta rutas ni estrategias del usuario, no inicia procesos de trading, no accede a la muestra reservada ni publica resultados. Los recibos se comprueban por huella antes de leerlos; avanzar el corte requiere revisar y fijar el nuevo recibo.

Reutiliza el [SDK oficial MCP para Python](https://github.com/modelcontextprotocol/python-sdk) instalado en el laboratorio (1.30.0) y únicamente el módulo de métricas de [Backtester MCP](https://github.com/bcosm/backtester-mcp) 0.2.0, verificado contra su distribución PyPI. La copia de métricas y su licencia quedan en `Backtesting/Local/MCP_Comparador/`, fuera de Git. No se activa el servidor completo de Backtester MCP ni se instala Backtrader MCP como dependencia de ejecución. El cálculo de resultados bid/ask y la receta siguen en el motor ICT4.

Control de aceptación con cinco resultados resueltos (dos ganadores, dos perdedores y uno exactamente cero): ICT4 devuelve 40 % porque incluye el cero en el denominador; la métrica externa devuelve 50 % porque lo excluye. El factor de beneficio externo es 1,0. Son datos sintéticos y métricas distintas: no cambiar la definición del piloto para hacerlas coincidir.

En Codex, la entrada está limitada a este proyecto y a esas tres herramientas. Una sesión ya abierta debe recargar el proyecto para descubrir el MCP. Se verificó el arranque con su configuración real, la lectura, el bloqueo de una acción fuera de alcance y la comparación sintética. No cambia el avance del plan.
