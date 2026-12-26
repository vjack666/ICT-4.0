# Resumen saneado recuperación de ticks C — Arquímedes run142 (t_d443cb53)

**Tarjeta de publicación:** `t_a93bcc8a`
**Origen:** `t_d443cb53` — Arquímedes, ejecución `run142`
**Fecha:** 2026-12-25
**Autor:** Hermes (segundo nivel, perfil default), modelo gratuito
**Alcance:** resumen agregado saneado del cierre de recuperación de ticks nativos para los dos toques de C en 60 ventanas GBPUSD 2024-25. No publica ticks, OHLC, precios, manifiestos por ventana, JSONL crudos, rutas personales, datos de cuenta ni material reconstructible.

## 1. Estado agregado

| Elemento | Estado |
|---|---|
| Símbolo / periodo / criterio | GBPUSD / 2024-25 / primer empate de dos toques |
| Ejecución `t_d443cb53` / `run142` (Arquímedes) | Cierre local concluido; publicación documental en esta tarjeta |
| Ventanas planificadas / recuperadas y verificadas | 60 / 60 |
| Fallidas o no disponibles | 0 / 0 |
| Ventanas ledger / receipt-only | 58 / 2 |
| Orden nativo igual al recibo | 60/60 |
| Primer empate clasificado `same_update` | 60/60 |
| Simultaneidad observada | 60/60; no se acredita orden temporal |
| OHLC bid nativo = fila autorizada | 60/60 |
| Checks técnicos OK | 60/60 |
| Problemas de verificación | 0 |
| Ticks nativos `COPY_TICKS_ALL` | 89.134 |
| Ticks del recibo `COPY_TICKS_INFO` | 66.902 |
| Delta ALL − INFO | 22.232 (por modo de consulta, no pérdida de datos) |
| Ventanas con delta 0 / >0 | 27 / 33 |
| Huecos >5 s | 55/60 |
| Huecos >30 s | 2/60 |
| Máximo hueco | 35.002 ms |
| Grupos de mismo `time_msc` | 6/60 ventanas; 0 duplicados exactos |
| Deduplicación / continuidad | No se deduplicó; no se afirma continuidad |
| Discrepancias no descargadas | 3 receipt-only y 5 ledger-only |
| Contrato H4 previo | Ausente (`sha256: null`) |
| PASS H4 / certificación | No / No |

## 2. Lectura de los dos toques

Las 60 ventanas tienen dos o más toques con el mismo primer `time_msc` del recibo. Con ticks nativos `COPY_TICKS_ALL`, todas se resuelven como `same_update`: los toques empatados comparten la misma actualización de cotización (una fila nativa única), no dos ticks con timestamps distintos. Por tanto, no hay orden temporal real entre esos dos toques; el orden del recibo dentro del empate es una regla de ordenamiento, no temporal. No se ordenó artificialmente ningún timestamp igual y no se imputaron ticks.

## 3. Huecos y duplicados

- 55/60 ventanas tienen al menos un hueco >5 s; 2/60 tienen >30 s; el máximo es 35.002 ms. Los mayores huecos ocurren después del primer empate en las 60 ventanas, pero no se rellenan ni se imputan.
- 6/60 ventanas tienen grupos de mismo `time_msc`; todas son cotizaciones distintas del proveedor y hay 0 duplicados exactos. No se fusionaron; se conservaron en orden.
- No se declara continuidad ni secuencia nativa completa.

## 4. Reconciliación de conteos

El recibo de C usó `COPY_TICKS_INFO`; esta entrega usa `COPY_TICKS_ALL`. El delta total es 22.232 ticks (89.134 − 66.902). El delta es por modo de consulta, no por pérdida de datos. El `tick_volume` autorizado de la OHLCV es una métrica agregada de otra fuente/corte y no se fuerza igual al conteo nativo.

## 5. Población e inventario

- La población C de 486 tiene 5 ventanas receipt-only y 5 ledger-only desplazadas 15/30/60 min; 2 de las receipt-only son primer empate y están en las 60; las otras 3 receipt-only y las 5 ledger-only quedan identificadas y no se descargaron porque no son primer empate.
- Inventario TKC: 36 `.tkc` en GBPUSD; 24/24 para 2024-2025 (autorizado) y 12 de 2026 presentes pero fuera de alcance/no autorizados. Las 60 usan 20 meses. La presencia del `.tkc` no acredita secuencia, inicio ni continuidad; la recuperación nativa cubre solo las 60 ventanas.
- Motivo exacto de no disponibles: 0 fallos y 0 ventanas sin ticks. Las únicas no recuperadas son ventanas fuera del alcance de primer empate (3 receipt-only no primer empate y 5 ledger-only) y los `.tkc` de 2026, no autorizados.

## 6. Contrato H4 y estado

- El contrato de apertura H4 está ausente (`sha256: null`); por eso la verificación de procedencia contra ese contrato no puede completarse.
- No se emite PASS H4 ni certificación. No se declara continuidad ni secuencia nativa completa. No se publican datos crudos.
- No se tocan reservas, órdenes, credenciales, producción ni se modifica H4, C, C24, Reloj, B ni G.

## 7. Límites y lo que no se afirma

- No es PASS H4, no es certificación, no es evidencia histórica y no es PASS_GLOBAL.
- No hay continuidad, secuencia nativa completa ni cobertura fuera de las 60 ventanas.
- No se deduplicó, no se imputaron ticks y no se rellenaron huecos.
- No se incluyen ticks, OHLC, precios, ventanas concretas, epochs, rutas personales, datos de cuenta ni material reconstructible.
- No se ejecutaron nuevas pruebas ni se descargó ni reejecutó C, C24, Reloj, B, G ni H4. No se tocó motor, producción, cuenta, reservas ni la descarga directa Dukascopy de Dot (separada y activa).
- No se modificaron otros documentos.

## 8. Publicación y trazabilidad

- Rama: `docs/plan-y-traspaso-ia` (rama documental existente); remoto `https://github.com/vjack666/ICT-4.0.git`.
- Archivo: `DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/publicados/RESUMEN_ARQUIMEDES_RUN142_TICKS_C_SANEADO_20261225.md`.
- Un solo escritor (default/Hermes), `git add` selectivo de este archivo, sin `-A`, sin force, sin merge a `main`, sin worktree, sin despliegue.
- Base remota verificada antes de la publicación; commit, blob SHA-256 y lectura remota se registran en el manifiesto local de recepción después del push. Si la verificación remota falla, la publicación queda bloqueada con motivo.
- Evidencia local no publicada: carpeta `recuperacion_ticks_C_20261225` (recibo, manifiestos, verificación agregada y `SHA256SUMS_60.txt`). Solo este MD saneado se publica.
- Identificadores verificados: SHA-256 de `SHA256SUMS_60.txt` = `893ebeec2e8bca014db98526e0a769c10456185a6ed16cbeba783a9faaeb338f`; SHA-256 de `manifiesto_60.json` = `09f04a9e86d716890be693896d2b435cfe30d147c5845287ecb16f9b040ae92a`; SHA-256 de `verificacion_60.json` = `5a90a645bc36f6ff97750e524593598f48ec965b0f6f075e5c804388728cc74f`. Dot recalculó 131/131 huellas; la comprobación local también devolvió 131/131 MATCH.
- El recibo local `RECIBO_RECUPERACION_C_20261225.md` y los manifiestos no se publican; este MD es el único entregable documental de este cierre.
- El commit y el enlace exacto se entregan en el recibo de cierre de esta tarjeta (Kanban), no se citan aquí para evitar autorreferencia.

## 9. Siguientes pasos (sin duplicar ni reejecutar)

1. Ninguna reanudación para este cierre: el resumen saneado queda publicado y verificado si la lectura remota coincide. No se reejecuta C, C24, Reloj, B, G ni H4.
2. Si Dot/Hermes requiere publicar el paquete o los manifiestos, va por una publicación separada y privada (`PENDIENTE_PUBLICACION`), con un solo escritor y recibo remoto; esta tarjeta no publica el paquete ni certifica H4.
3. Si una futura re-verificación la requiere, usar los extractos/evidencia ya existentes, no reejecutar ni ampliar la ventana.
4. Mantener la carpeta local de evidencia y el recibo privados; no publicar recibos crudos ni datos OHLC.

## Reverificación técnica directa de Dot — 2026-12-26

**Decisión de alcance:** VALIDACION_TECNICA_ACOTADA. No CERTIFICACION_GLOBAL del histórico, no PASS H4 ni aceptación de autoridad. Verificación solicitada por Rubén y realizada directamente por Dot, sin delegación a Hermes, sin reabrir reservas ni modificar datos, motor o criterios.

- ForexClub, muestra seleccionada de 60 ventanas GBP/USD 2024–2025: 131/131 SHA-256 coincidentes; 89.134 filas originales leídas; 60/60 dentro de la ventana, orden no decreciente, índices de fila coherentes, bid/ask finitos y spread no negativo; 0 duplicados exactos. Reconstrucción directa de OHLC Bid: 60/60 coincidencias con la referencia existente.
- Recalculados los primeros cruces por Bid (precio entero a 1e-5, intervalo entre cotizaciones consecutivas, conservando fila y reloj del archivo): 60/60 coincidencias con el recibo, todos los niveles del primer empate aparecen en una única fila entregada. Distribución: 49 ventanas con 2 niveles empatados, 6 con 3 y 5 con 4. En 17 ventanas todos los niveles empatados están estrictamente entre dos cotizaciones. No se acredita contacto individual, simultaneidad real del mercado ni orden entre niveles.
- Continuidad: 55/60 ventanas con alguna separación mayor a 5.000 ms; máxima 35.002 ms, separación máxima al comienzo 2.172 ms y al final 8.416 ms. Una pausa de cotización no demuestra ausencia de datos; integridad de archivo y coincidencia OHLC no aseguran cobertura absoluta ni reloj del bróker certificado.
- Dukascopy, fuente separada: recuento puntual de descarga 33.764.050 ticks guardados, 10.477 archivos horarios válidos, 4.150 respuestas vacías, 64 solicitudes en error. Muestra no aleatoria de los tres primeros archivos válidos por cada par y mes (cinco pares, enero–mayo 2012): 75/75 SHA-256, descompresión, conteo, tiempo dentro de la hora y orden no decreciente, precios positivos y spread válido; 151.505 ticks en la muestra. Descarga activa, sin paquetes mensuales cerrados. No extrapolar a todo el histórico, no equiparar Dukascopy con ForexClub, ni considerar respuesta vacía prueba de cierre de mercado.
- Siguiente paso propuesto: utilizar únicamente datos de desarrollo verificados para un caso focal de autoridad H4: congelar antes de abrir la vela de cruce el protector, impulso, frontera e identidad de las estructuras competidoras; contrastar con control local comparable y comprobar independencia temporal. Si falta evidencia previa, abstenerse. No reejecutar C24/Reloj ni declarar certificado H4; G conserva su puerta de aislamiento independiente.

Resultado: apto para pruebas acotadas bajo los límites anteriores. No se realizó una nueva prueba de autoridad ni se autorizó producción.
