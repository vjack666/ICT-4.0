# Cierre de Arquímedes C — resumen agregado redactado (24-dic-2026)

**Tarjeta de cierre:** `t_87f68a72` · **Tarjeta de origen:** `t_c618e550` · **Lote:** run108 · **Intento:** 1
**Rol:** Arquímedes (ejecutor auxiliar) · **Fecha:** 2026-12-24 · **Modelo:** `upstage/solar-mini-4-5:free` (gratuito)
**Alcance:** una sola ventana de las 486 ya identificadas. No se ejecutan las 486. No se abre MT5, no se descarga nada de un proveedor y no se tocan reservas, órdenes, credenciales, motor, producción ni Git remoto.
**Naturaleza de este documento:** resumen agregado redactado. No reproduce el recibo privado ni sus datos: sin fechas de caso, precios, ticks individuales, nombres de archivos privados, rutas, hashes de datos crudos ni secretos.

## 1. Veredicto

**NO ADMISIBLE** para la etiqueta **"primero real"** y para una afirmación BID-orden de primera visita en esa ventana.

La existencia y la huella de las particiones mensuales y de los recibos de C están verificadas, pero la secuencia nativa por ventana o el manifiesto de inicio/continuidad verificable por ventana no están, y tampoco consta autorización documental de la fuente. Por tanto no se acredita el primero real ni un orden BID de primera visita.

## 2. Conteos verificados (solo agregados)

- **24/24** archivos identificados y con huella correcta contra el manifiesto/ledger (existencia y SHA/bytes; no prueba de contenido, cobertura ni secuencia).
- **31/31** huellas registradas.
- **922 ticks observados** y **cinco precios distintos**, solo como conteo del log recuperado; no son evidencia de primer toque real ni de cotización BID por tick.
- **16/16** velas declaradas válidas para la ventana por el ledger (declarado; no acredita continuidad de ticks).
- **486** ventanas del cohorte: no se reejecutan ni se recalculan.
- Sin PASS/FAIL del replay C 486; sin certificación científica; sin certificación de C, B ni H4.

## 3. Qué falta (motivo exacto, en orden de bloqueo)

1. **Secuencia nativa por ventana o manifiesto de inicio/continuidad verificable por ventana** para la ventana (y para las 486 si se reanuda el cohorte). Es el faltante mínimo declarado por el manifiesto. Sin ella no se distingue primero observado de primero real; no hay contador de secuencia, primer/último tick, span, huecos >96 h ni reanudaciones.
2. **Autorización documental de la fuente** (ForexClub demo GBPUSD BID 2024–2025). Sin ella la procedencia queda sólo declarada: `coverage_verified=false`, `feed_independent=false`, `raw_exported=false`.
3. **Conteo archivado comparable / cobertura por ventana.** La presencia mensual no es una cobertura verificada ni un conteo comparable por ventana.
4. **Paquete OHLCV autorizado ausente** de la ruta permitida. La alternativa no listada no es el paquete autorizado y no sustituye ticks.

**Fuente autorizada necesaria:** export o caché nativa local con secuencia y manifiesto, con autorización escrita; y el paquete OHLCV autorizado o un export con SHA/manifiesto. No se sustituye la secuencia con OHLC ni con un toque posterior.

## 4. Qué se afirma y qué no

Se afirma: integridad de archivo de las particiones y recibos, y el orden del log recuperado como `strict_order` para la ventana.

No se afirma: "primero real", BID por tick, continuidad, cobertura, certificación científica, PASS/FAIL de C 486, ni certificación de B ni de H4.

## 5. Referencia al cierre documental de Argos 56/56 (ya publicado)

`t_a3e659e2/run112`: **56/56** controles `PASS_DOCUMENTAL`, 0 FAIL/INCONCLUSO; 22 documentos releídos y 6 huellas recalculadas MATCH; sin reejecución ni escrituras; no certifica H4 ni el objetivo global. Las observaciones menores del recibo 161 no alteran los 56 controles y no autorizan certificar campos no consumidos.

**Corrección de estado anterior:** el estado publicado decía "recálculo científico/documental pendiente" para la aceptación de Argos. Corrección: el recálculo **documental** quedó completado con ese cierre 56/56; lo que sigue pendiente es el **recálculo científico** del replay C 486 y la aceptación B. No se cambia el veredicto científico: C no admite "primero real" y no se certifica H4.

## 6. Pendientes de 90 marcas H4 y seis subcontroles

Se buscaron en todos los árboles existentes del repositorio (ramas y referencias, incluido el respaldo) y en recibos de aprobación previos, sin abrir reserva.

**Resultado:** no existe documentación activa verificada que registre esas dos cifras. Las únicas menciones son esta nota de seguimiento, por lo que la referencia es circular. El checklist de medición define 26 casillas de aceptación y subcontroles de ejecución, pero no registra 90 marcas ni seis subcontroles con criterios y hashes; ningún recibo previo acredita el conteo.

**Motivo exacto:** falta documentación activa verificada que acredite el conteo y sus criterios.
**Estado:** **PENDIENTE**. No se inventa, no se repite revisión y no se publica una versión saneada porque no hay versión que verificar.

## 7. Verificación de integridad del recibo

El recibo en MD y su JSON coinciden con las dos huellas locales indicadas en la orden (verificación exitosa, antes y después de escribir). Esas huellas corresponden a documentación privada y no se publican aquí. La verificación es de sólo lectura sobre los insumos y no modificó originales.

## 8. Registro de publicación

- Rama: `docs/plan-y-traspaso-ia`.
- Base: `ddcde58ba5039dd3f84e6f1142e39ad25a62e085`.
- Documentos del lote: este resumen, el resumen operativo y el índice operativo (actualizados).
- Verificación remota: completada; el commit final y el libro de publicación se registran en la tarjeta y en el ledger. No se declara sincronizado sin commit y ruta comprobables en GitHub.
- **Publicación no es certificación:** no certifica C, B ni H4.

## 9. Límites

- "Primer evento observado del log recuperado", no "primero real".
- BID declarado en la fuente, no verificación de lado por tick.
- El OHLC M15 no ordena actualizaciones intravela; sólo valida offset y high/low de la vela.
- No se fijan sesiones; el reloj histórico del bróker no está verificado.
- No se certifica H4, no se aceptan V01/V02/V08, no se ejecutan las 486 ni el replay C 486.
- La verificación del recibo de 486 es documental por el ejecutor, no independiente; no se re-ejecuta ni se recalcula.
- La alternativa no listada no es autorizada y no sustituye el paquete; sus barras son OHLC, no ticks.
- La coincidencia SHA/bytes es integridad de archivo, no prueba de contenido, cobertura ni secuencia.

## 10. Punto de reanudación

Si llega secuencia nativa por ventana o manifiesto de inicio/continuidad para la ventana (y para las 486 si se reanuda el cohorte) **más** autorización documental escrita: reanudar con el prefijo mínimo que conserva el OHLC, recalcular primer toque/orden y actualizar la etiqueta a "primero real" sólo si el prefijo completo lo acredita; si cambia, actualizar el recibo; si no, mantener "observado". Si llega sólo el paquete OHLCV autorizado: completar el rango de la vela; el orden BID/ticks sigue pendiente. Si no llega nada: este resumen y la abstención previa de `t_5be32004` cierran esta entrega; B queda `PENDIENTE_ACCEPTACION`; no se recalculan las 486 ni se re-ejecuta B/27/27/39/39.

## 11. No repetición e integridad

No se recalculan las 486; no se repite la abstención de `t_5be32004`; no se invoca el replay; no se re-ejecuta el censo B ni 27/27/39/39; no se abre MT5; no se descarga de un proveedor; no se abren reservas; no se tocan órdenes, credenciales, motor, producción, Git remoto ni worktrees. 0 escrituras en originales. La única escritura es esta carpeta de entrega. Los SHA de los insumos se releen después de escribir y coinciden con los del recibo privado.