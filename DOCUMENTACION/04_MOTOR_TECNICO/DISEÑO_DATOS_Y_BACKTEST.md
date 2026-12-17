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
| Backtesting externo | [Backtrader MCP](https://github.com/cloudQuant/backtrader-mcp) y [Backtester MCP](https://github.com/bcosm/backtester-mcp) se quedan como candidatos no instalados. Antes de integrar uno hace falta probar qué consume, qué ejecuta y cómo conserva nuestra lógica causal y el aislamiento local. El replay actual usa las mismas funciones sin simular entradas. |

Siguiente etapa de ingeniería: comparar opciones **A/B/C** en M15 con las mismas velas; A motor actual, B clasificación única con pivotes antiguos, C misma clasificación de B con pivotes por retroceso. Conservar cruces brutos, comparar el tiempo de extremos emparejados y respetar la evidencia ya revisada. Walk-forward, Monte Carlo, nuevos paneles y simulación no quedan acreditados por la publicación del diseño.
