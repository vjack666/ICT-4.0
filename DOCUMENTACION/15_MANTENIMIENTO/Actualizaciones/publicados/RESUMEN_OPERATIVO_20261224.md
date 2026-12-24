# Resumen operativo de la primera sincronización — 24-dic-2026

**Estado:** documentación preparada para publicación en rama documental. No es una certificación global ni de H4.

## Qué se registra

- **Catálogo privado (Hermes, t_759ca6ad/run109):** 26 registros, de los cuales 22 se leen y 4 solo conservan la huella; 9/9 pruebas reales, 10/10 simulación y 13/14 de la suite con un caso no ejecutable. Las cinco originales siguen intactas. El catálogo es privado y no se publica.
- **Aceptación de Argos (t_404ef58d/run111):** PASS acotado sobre el catálogo: 26/26 huellas, 22 lecturas, 4 solo huella, 7 negativos denegados, 0 escrituras y 0 duplicados. El recálculo **documental** quedó completado con el cierre 56/56 (t_a3e659e2/run112); el **recálculo científico** sigue pendiente; no certifica H4 ni el objetivo global.
- **Cierre documental de Argos (t_a3e659e2/run112):** 56/56 controles PASS_DOCUMENTAL, 0 FAIL/INCONCLUSO; 22 documentos releídos y 6 huellas recalculadas MATCH. No hubo reejecución ni escrituras; no se certifica H4 ni el global. Las observaciones menores del recibo 161 no alteran los 56 controles, pero no autorizan certificar campos no consumidos.
- **Consolidación documental (Hermes, t_a112f98c):** verificación del recibo de consolidación con 56/56 documental, exit 0 y SHA `77cb41e5…`; es verificación del ejecutor, no independiente. Se derivaron remedios acotados para Argos y Arquímedes.
- **Arquímedes C (Hermes, t_c618e550/run108):** resumen agregado redactado publicado; 24/24 archivos con huella correcta, 31/31 huellas, 922 ticks y cinco precios solo como conteo; ventana única NO ADMIBLE para "primero real"; faltan secuencia nativa, manifiesto de inicio/continuidad, autorización documental y cobertura comparable; sin reejecución de 486 ni certificación de C/B/H4.
- **F (Hermes, t_e5af467e):** cierre documental verificado de forma independiente: payload de 11.384.796 B con SHA `ccf007a8…`, 59.712 eventos y 11 claves; 727 faltantes declarados. Sin reejecución; no es PASS de F ni de H4.
- **G (Jarvis, t_4e981897):** preparación 18/14 con 4 existentes y 14 faltantes explícitos; sin ejecución y sin PASS. Atlas registra G cerrado / abstención y t_653e398d sin cambios.
- **D–E (Jarvis, t_b73a35b7):** ablaciones sobre 1.013 entregadas; `payload.delta` verificado; el control de 234 EUR/USD no sustituye la vista tipada GBPUSD. Alcance acotado y sin reejecución.
- **Consolidación de t_653e398d:** la consolidación documental está completada, pero el objetivo no está certificado; tarjeta To Do/PENDIENTE. No se certifica H4, V01/V02/V08 ni C78.

## Qué no se afirma

- No se declara PASS global ni certificación parcial.
- No se declara aceptación de Argos más allá del alcance informado.
- No se publican catálogos privados, identificadores de catálogo, rutas internas, datos crudos, claves, reservas, órdenes ni material ciego.
- No se afirma la existencia de archivos que no estén en el material disponible. El H4 con 90 marcas y 6 subcontroles se registra como PENDIENTE con motivo exacto: no hay documentación activa verificada que acredite esas cifras (las únicas menciones son la nota de seguimiento; el checklist define 26 casillas y subcontroles sin ese conteo). No se inventa ni se repite revisión.

## Publicación

- Rama: `docs/plan-y-traspaso-ia`.
- Base: `ddcde58ba5039dd3f84e6f1142e39ad25a62e085`.
- Documentos del lote: este resumen, el índice operativo de agentes y el resumen agregado de Arquímedes C.
- Verificación remota: completada; commit final y libro de publicación se registran en la tarjeta y en el ledger. No se declara sincronizado sin commit y ruta comprobables en GitHub.
- Publicación no es certificación: no certifica C, B ni H4.

## Reversión

La publicación se hace por commit aditivo sobre la base indicada, sin `push --force`, sin fusionar `main` y sin modificar ramas de trabajo. Si la verificación remota falla, se conserva el estado local y se reporta el bloqueo antes de repetir.