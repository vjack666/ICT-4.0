# Contrato visual: herramientas del replay ICT 4.0

| Dato | Forma | Desde cuándo se muestra | Cuándo deja de mostrarse |
| --- | --- | --- | --- |
| FVG | Rectángulo entre precio inferior y superior | Tercer cierre que acredita la zona; nunca una marca puntual | El cierre cruza el borde contrario en el replay. Una mecha no basta. |
| BOS | Tramo horizontal dorado del extremo a la ruptura; aro en el cierre real | Cierre que rompe ese nivel. El tramo completo solo aparece después de confirmarse el cierre. | Se sustituye por la última referencia del mismo marco; no equivale a entrada. |
| CHoCH | Tramo horizontal violeta del extremo a la ruptura; aro en el cierre real | Cierre que acredita el aviso. El extremo previo sirve como evidencia. | Se sustituye por el siguiente CHoCH, no por cada vela. |

Comparte el [renderizador de geometría](../../04_MOTOR_TECNICO/Graficos/capas_geometricas.js) en la película del Site y los gráficos locales. Las capas reciben índices, precios y eventos comprobados; el navegador no vuelve a calcular señales. Mantén separados los datos del bróker, la decisión del motor y la presentación. Al cambiar la forma, verifica la escena antes de confirmarse, el momento en que nace y la escena posterior a la invalidación.

En la película, cada nivel confirmado tiene una tarjeta persistente con su precio. Cuando confirma el cierre se muestra el tramo histórico entre extremo y ruptura, sin anticiparlo en velas previas del replay. Si queda fuera de escala, la tarjeta lo indica y se puede ajustar la escala de precios; nunca se dibuja la línea a un precio ficticio. El botón de siguiente ruptura salta a un cierre registrado, sin mostrar etiquetas anticipadas durante la reproducción normal.

## Herramientas que conviene usar

- **Diseño del Site:** la skill existente Sites para estructura, navegación y publicación privada; [Frontend Design de Anthropic](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) como referencia opcional de diseño, no como fuente de semántica financiera.
- **Datos coherentes:** la skill existente Validate Data para revisar par, marco, corte y concordancia; las velas selladas de MT5 y el registro del motor siguen siendo la fuente. Context7, [MCP de documentación](https://github.com/upstash/context7), ya responde sobre `/tradingview/lightweight-charts` en la versión fijada; úsalo solo con preguntas sobre la biblioteca, no con velas, cuentas o credenciales.
- **Prueba visual:** [Playwright, comparaciones visuales](https://playwright.dev/docs/test-snapshots), más los casos geométricos del proyecto. Mantener una sola fuente de datos y evitar añadir dependencias de dibujo mientras estas formas se puedan mostrar con la biblioteca actual.

Este contrato no cambia ecuaciones, órdenes, invalidaciones del motor ni el acceso al Site.

La [variante D de laboratorio](AUDITORIA_ESTRUCTURA_MITIGACION.md) dibuja la mitad pendiente y diferencia aviso de giro frente a giro confirmado. El modo A conserva las reglas originales.
