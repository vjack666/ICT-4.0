# Resumen operativo de la primera sincronización — 24-dic-2026

- **Estado:** primera sincronización documental publicada y verificada en rama documental; este resumen no certifica H4 ni el objetivo global.

## Qué se registra

- **Catálogo privado (Hermes, t_759ca6ad/run109):** 26 registros, de los cuales 22 se leen y 4 solo conservan la huella; 9/9 pruebas reales, 10/10 simulación y 13/14 de la suite con un caso no ejecutable. Las cinco originales siguen intactas. El catálogo es privado y no se publica.
- **Aceptación de Argos (t_404ef58d/run111):** PASS acotado sobre el catálogo: 26/26 huellas, 22 lecturas, 4 solo huella, 7 negativos denegados, 0 escrituras y 0 duplicados. El recálculo **documental** quedó completado con el cierre 56/56 (t_a3e659e2/run112); la **investigación científica** sigue pendiente; no certifica H4 ni el objetivo global.
- **Cierre documental de Argos (t_a3e659e2/run112):** recálculo documental independiente 56/56 controles PASS_DOCUMENTAL, 0 FAIL/INCONCLUSO; 22 documentos releídos y 6 huellas recalculadas MATCH. No hubo reejecución ni escrituras; no se certifica H4 ni el global. Las observaciones menores del recibo 161 no alteran los 56 controles, pero no autorizan certificar campos no consumidos.
- **Consolidación documental (Hermes, t_a112f98c):** verificación del recibo de consolidación con 56/56 documental y exit 0; huella del documento verificada (no publicada); es verificación del ejecutor, no independiente. Se derivaron remedios acotados para Argos y Arquímedes.
- **Arquímedes C (Hermes, t_c618e550/run108):** resumen agregado redactado publicado; 24/24 archivos con huella correcta, 31/31 huellas, 922 ticks y cinco precios solo como conteo; ventana única NO ADMIBLE para "primero real"; faltan secuencia nativa, manifiesto de inicio/continuidad, autorización documental y cobertura comparable; sin reejecución de 486 ni certificación de C/B/H4.
- **F (Hermes, t_e5af467e):** cierre documental verificado de forma independiente: payload de 11.384.796 B con huella verificada (no publicada), 59.712 eventos y 11 claves; falta la lista original de 727 fronteras, no 727 eventos. Sin reejecución; no es PASS de F ni de H4.
- **G (Jarvis, t_4e981897):** preparación 18/14 con 4 existentes y 14 faltantes explícitos; sin ejecución y sin PASS. Atlas registra G cerrado / abstención y t_653e398d sin cambios.
- **D–E (Jarvis, t_b73a35b7):** ablaciones sobre 1013 filas (conteo) entregadas; `payload.delta` verificado; el control de 234 EUR/USD no sustituye la vista tipada GBPUSD. Alcance acotado y sin reejecución.
- **Consolidación de t_653e398d:** la consolidación documental está completada, pero el objetivo no está certificado; tarjeta To Do/PENDIENTE. No se certifica H4, V01/V02/V08 ni C78.

## Qué no se afirma

- No se declara PASS global ni certificación parcial.
- No se declara aceptación de Argos más allá del alcance informado.
- No se publican catálogos privados, identificadores de catálogo, rutas internas, datos crudos, claves, reservas, órdenes ni material ciego.
- No se afirma la existencia de archivos que no estén en el material disponible. Dot verificó físicamente el plan H4 (227/22, huella `393d14b7…`) y la checklist (26/26 de aceptación abiertas, 6/6 subcontroles marcados, 1 pendiente, huella `2bf97cd5…`). La acción pendiente es la publicación/decisión, no otra marca. No se inventa ni se repite revisión ni aplicación.

## Publicación

- Rama: `docs/plan-y-traspaso-ia`.
- **Base:** `ddcde58…`.
- Documentos del lote: este resumen, el índice operativo de agentes y el resumen agregado de Arquímedes C.
- Verificación remota: completada; commit final y libro de publicación se registran en la tarjeta y en el ledger. No se declara sincronizado sin commit y ruta comprobables en GitHub.
- Publicación no es certificación: no certifica C, B ni H4.

## Reversión

La publicación se hace por commit aditivo sobre la base indicada, sin `push --force`, sin fusionar `main` y sin modificar ramas de trabajo. Si la verificación remota falla, se conserva el estado local y se reporta el bloqueo antes de repetir.