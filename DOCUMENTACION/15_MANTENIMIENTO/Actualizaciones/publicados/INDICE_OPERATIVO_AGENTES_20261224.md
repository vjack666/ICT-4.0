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
| Argos | t_404ef58d | 111 | Aceptación privada PASS acotado | 26/26 huellas; 22 lecturas; 4 solo huella; 7 negativos denegados; 0 escrituras y duplicados | Verificación de catálogo; recálculo documental completado (56/56); recálculo científico pendiente; no certifica H4 ni global | Privado, no publicado |
| Argos | t_a3e659e2 | 112 | Cierre 56/56 PASS_DOCUMENTAL | 22 documentos releídos; 6 huellas recalculadas MATCH; 0 FAIL/INCONCLUSO | Sin reejecución, sin escrituras y sin certificación H4/global; observaciones menores del recibo 161 no alteran los 56 controles; no certificar campos no consumidos | Privado, no publicado |
| Hermes | t_c618e550 | 108 | Cierre Arquímedes C — NO ADMIBLE para "primero real" | 24/24 archivos con huella correcta; 31/31 huellas; 922 ticks y 5 precios solo como conteo; 16/16 velas; sin reejecución de 486 | Ventana única; faltan secuencia nativa, manifiesto de inicio/continuidad, autorización documental y cobertura comparable; no certifica C/B/H4 | Publicado: RESUMEN_ARQUIMEDES_C_VENTANA_20261224.md |
| Hermes | t_a112f98c | 1 | Verificación independiente de consolidación | 56/56 documental; exit 0; SHA del documento `77cb41e5…` | Verificación del ejecutor, no independiente; delegó remedios acotados a Argos y Arquímedes | Privado, no publicado |
| Hermes | t_e5af467e | 1 | Cierre documental de F verificado | Payload 11.384.796 B con SHA `ccf007a8…`; 59.712 eventos y 11 claves; 727 faltantes declarados | Sin reejecución; no es PASS de F ni de H4; no certifica H4 ni global | Privado, no publicado |
| Jarvis | t_4e981897 | 1 | Preparación G 18/14 con faltantes explícitos | 18 requeridos; 4 existentes; 14 faltantes; `base18_completas=false`; ejecución=false; pass=false | No es ejecución ni PASS | Privado, no publicado |
| Jarvis | t_b73a35b7 | 1 | Ablaciones D–E sobre 1.013 entregadas | `payload.delta` verificado; el control de 234 EUR/USD no sustituye la vista tipada GBPUSD | Alcance acotado; sin reejecución | Privado, no publicado |
| Atlas | contrato G–I | — | G cerrado / abstención; t_653e398d sin cambios | — | No es ejecución ni PASS | Privado, no publicado |
| Director / Turing | — | — | Sin material verificable | — | No se publica por falta de documento o decisión verificable | Pendiente / no publicable |

## H4 — seguimiento indicado en la orden

La orden menciona 90 marcas y 6 subcontroles. Se buscó en todos los árboles existentes del repositorio (ramas y referencias, incluido el respaldo) y en recibos de aprobación previos, sin abrir reserva. **No hay documentación activa verificada que registre esas cifras**: las únicas menciones son esta nota de seguimiento, por lo que la referencia es circular. El checklist de medición define 26 casillas de aceptación y subcontroles de ejecución, pero no registra 90 marcas ni seis subcontroles con criterios y hashes; ningún recibo previo acredita el conteo.

**Motivo exacto:** falta documentación activa verificada que acredite el conteo y sus criterios.
**Estado:** PENDIENTE. No se inventa, no se repite revisión y no se publica una versión saneada porque no hay versión que verificar. No se sustituye por los subcontroles de ejecución ni por las 26 casillas de aceptación originales.

## Registro de publicación

- Rama documental de referencia: `docs/plan-y-traspaso-ia`.
- Base de contraste: `8316990237a94f9855330e3c8d5c33e9cf1b3d66`.
- Estado de la primera sincronización: publicado y verificado en la rama documental; el commit final y el libro de publicación se registran en la tarjeta y en el ledger.
- No se modifican `main`, producción, motor, reservas, órdenes ni credenciales.