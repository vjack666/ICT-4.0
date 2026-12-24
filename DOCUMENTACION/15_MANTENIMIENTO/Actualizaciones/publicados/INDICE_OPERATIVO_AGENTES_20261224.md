# Índice operativo de cierres — 24-dic-2026

**Alcance:** inventario saneado de cierres documentales disponibles para la primera sincronización. No es certificación de H4, de V01/V02/V08 ni de C78. No incluye rutas locales, catálogos privados, identificadores de catálogo, datos crudos, claves, reservas ni material ciego.

**Reglas de lectura:**
- Un `PASS acotado` no es un `PASS global`.
- `Sin ejecución` significa que no se reejecutó el experimento; no implica que haya fallado.
- Los conteos son lo informado por el agente o el operador. La verificación independiente se indica cuando existe; si no existe, se declara como verificación del ejecutor.
- Un cierre documental no certifica una ejecución ni una aceptación metodológica.

## Índice por agente

| Agente | Tarjeta | Intento | Estado | Conteos | Alcance y límites | Publicación |
|---|---|---|---|---|---|---|
| Hermes | t_759ca6ad | 109 | Implementación de catálogo privado | 26 registros: 22 lectura y 4 solo huella; 9/9 pruebas reales, 10/10 simulación, 13/14 suite con 1 caso no ejecutable; 5 originales intactos | Catálogo privado; preflight y herramientas de solo lectura; no publicado | Privado, no publicado |
| Argos | t_404ef58d | 111 | Aceptación privada PASS acotado | 26/26 huellas; 22 lecturas; 4 solo huella; 7 negativos denegados; 0 escrituras y duplicados | Verificación de catálogo; recálculo documental completado (56/56); investigación científica pendiente; no certifica H4 ni global | Privado, no publicado |
| Argos | t_a3e659e2 | 112 | Recálculo documental independiente 56/56 PASS_DOCUMENTAL | 22 documentos releídos; 6 huellas recalculadas MATCH; 0 FAIL/INCONCLUSO | Sin reejecución, sin escrituras y sin certificación H4/global; observaciones menores del recibo 161 no alteran los 56 controles; no certificar campos no consumidos | Privado, no publicado |
| Hermes | t_c618e550 | 108 | Cierre Arquímedes C — NO ADMIBLE para "primero real" | 24/24 archivos con huella correcta; 31/31 huellas; 922 ticks y 5 precios solo como conteo; 16/16 velas; sin reejecución de 486 | Ventana única; faltan secuencia nativa, manifiesto de inicio/continuidad, autorización documental y cobertura comparable; no certifica C/B/H4 | Publicado: RESUMEN_ARQUIMEDES_C_VENTANA_20261224.md |
| Hermes | t_a112f98c | 1 | Coordinación y verificación de consolidación (del ejecutor), no independiente | 56/56 documental; exit 0; huella del documento verificada (no publicada) | Coordinó la derivación de remedios acotados a Argos y Arquímedes; es verificación del ejecutor, no independiente | Privado, no publicado |
| Hermes | t_e5af467e | 1 | Cierre documental de F verificado | Payload 11.384.796 B con huella verificada (no publicada); 59.712 eventos y 11 claves; falta la LISTA ORIGINAL de 727 fronteras (no 727 eventos) | Sin reejecución; no es PASS de F ni de H4; no certifica H4 ni global | Privado, no publicado |

| Jarvis | t_4e981897 | 1 | Preparación G 18/14 con faltantes explícitos | 18 requeridos; 4 existentes; 14 faltantes; `base18_completas=false`; ejecución=false; pass=false | No es ejecución ni PASS | Privado, no publicado |
| Jarvis | t_b73a35b7 | 1 | Ablaciones D–E sobre 1013 filas (conteo) entregadas | `payload.delta` verificado; el control de 234 EUR/USD no sustituye la vista tipada GBPUSD | Alcance acotado; sin reejecución | Privado, no publicado |
| Atlas | contrato G–I | — | G cerrado / abstención; t_653e398d sin cambios | — | No es ejecución ni PASS | Privado, no publicado |
| Director / Turing | — | — | Sin material verificable | — | No se publica por falta de documento o decisión verificable | Pendiente / no publicable |

**Originales y publicación:** los originales del plan H4 y de la checklist de medición son privados y no se publican; sólo se publican esta lista saneada de criterios y estado y el resumen agregado de bloqueos. Huellas verificadas por Dot: plan `393d14b7…` (227/22), checklist `2bf97cd5…` (26/26 aceptación abiertas, 6/6 subcontroles marcados, 1 pendiente).

## H4 — seguimiento indicado en la orden

La orden menciona 90 marcas y 6 subcontroles. Dot verificó físicamente el plan H4 y la checklist en el árbol documental existente: plan `393d14b7…` con 227 marcadas / 22 abiertas; checklist `2bf97cd5…` con 26 casillas de aceptación abiertas, 6 subcontroles técnicos marcados y 1 pendiente. Las 90 marcas nuevas corresponden al listado privado de 90 casillas, con 0 rechazadas; la actualización de 23-dic-2026 añade las 6 marcas y el pendiente al checklist, sin tocar las 26 casillas de aceptación.

**Motivo exacto de la no publicación del original:** el plan y la checklist contienen información privada o reconstruible (huellas, rutas absolutas, fechas, marcas de tiempo y precios), por lo que se publica la lista saneada de criterios y estado, no los originales.

**Estado:** verificado localmente y publicado sólo como lista saneada; no se repite la revisión ni la aplicación. No equivale a certificación de H4, V01–V10 ni A–I global.

## Registro de publicación

- Rama documental de referencia: `docs/plan-y-traspaso-ia`.
- Base de contraste: `8316990…`.
- Estado de la primera sincronización: publicado y verificado en la rama documental; el commit final y el libro de publicación se registran en la tarjeta y en el ledger.
- No se modifican `main`, producción, motor, reservas, órdenes ni credenciales.