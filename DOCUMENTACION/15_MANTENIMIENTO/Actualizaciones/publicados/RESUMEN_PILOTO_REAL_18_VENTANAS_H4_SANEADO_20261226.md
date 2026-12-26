# Resumen saneado — dictamen del Espía con 18 ventanas H4 reales (2026-12-26)

**Tarjeta de publicación:** `t_6da7330e` (relevo a Hermes/default)
**Origen:** dictamen original del Espía GPT-6.2 Astra, medio, chat temporal sin personalización; entrega DOT de 2026-12-26.
**Fecha:** 2026-12-26
**Autor:** Hermes (segundo nivel, perfil default), modelo gratuito, sin fallback pagado.
**Alcance:** resumen agregado saneado de una lectura ciega exploratoria sobre velas reales (no sintéticas). No publica velas, precios, símbolos/fechas originales, rutas privadas, IDs de sesión, mapas, claves, recibos brutos ni datos reconstructibles. No es G BASE18_18, no es certificación H4 y no es validación global.

## 1. Estado agregado

| Elemento | Estado |
|---|---|
| Casos / ventanas | 18 ventanas reales, 97 velas H4 por ventana, 1746 velas en total; datos de desarrollo 2012–2018; selección fija por calendario |
| Resultado del dictamen | 0/18 velas demuestran por sí mismas nueva autoridad externa bajo las convenciones simétricas elegidas (2/5) |
| Demarcación del resultado | No es prueba de ausencia de autoridad, no es ventaja, no es validación global y no es PASS G |
| Verificaciones de Dot | 18/18 IDs; 18/18 OHLC97 idénticos; 764/764 k=1, 433/433 k=2, 179/179 k=5 (1376 total); 0 diferencias |
| Estado del recibo DOT | `EXPLORATORIO_NO_CERTIFICACION` |
| Rechec local | 13 confirmaciones registradas por la vela 97 (5 k=1 + 8 k=2), todas en velas 95–96 y ninguna en la 97; 18/18 filas de la tabla resumen con `No`; 153 referencias H/L del texto: 144 en el inventario, 2 en el libro de confirmaciones de la 97 y 7 niveles provisionales/iguales no presentados como pivotes confirmados; 18/18 bloques OHLC97 citados coinciden con el JSON |
| Integridad de insumos | SHA-256 del JSON del dictamen, del texto, de las series neutras y del recibo DOT coinciden con los declarados; el SHA de las series coincide con el `payload_sha256` del mapa de custodia; el mapa tiene 18 ventanas, 18 selecciones y 97 barras por ventana |
| Límites de la consulta | Una sola consulta con las 97 barras; análisis retrospectivo; sin pre-registro independiente antes del cruce; aislamiento no acreditado por telemetría, solo modo temporal/no personalización observado y declaración de fuentes del revisor |
| PASS G / certificación H4 / validación global | No / No / No |

## 2. Lectura del resultado

El dictamen concluye que ninguna de las 18 velas de evaluación demuestra por sí sola una nueva transferencia inequívoca de autoridad externa bajo los criterios adoptados. No afirma que las estructuras externas hayan permanecido intactas desde el inicio de cada serie: en varios casos ya existían pérdidas de protección, rupturas relevantes y competencias abiertas antes de la vela 97. La tabla resumen tiene 18/18 filas con `No` en “Transferencia externa demostrada”.

Los cuatro ejemplos señalados son coherentes con los datos agregados: R06 muestra un máximo por mecha sin cierre consolidado; R11 una ruptura interna por cierre; R12 una discontinuidad de apertura; R15 mantiene por cierre una ruptura interna previa. No se re-deriva el inventario de pivotes para sostener la lectura.

La vela 97 confirmó 13 pivotes previos (5 k=1 y 8 k=2, todas en velas 95–96); no originó pivotes propios en la 97. Ese es un hecho agregado reproducible, no una acreditación de autoridad. Los empates de R07 (L97 = L96), R16 (L97 = L95) y R17 (H97 = H95) muestran por qué la igualdad impide la confirmación como pivote estricto.

**Corrección documental necesaria:** el texto del dictamen dice “18 casos · 433 pivotes internos confirmados”. El JSON contiene 1376 pivotes en tres escalas: 764 k=1 auxiliar, 433 k=2 interno y 179 k=5 amplio. Los 433 son el subconjunto k=2, no el total. Esta publicación declara el desglose y no enumera los pivotes. No se modificó ningún dato.

## 3. Hallazgos de la revisión

- **F1 — Ambigüedad de alcance (no error de dato):** la frase “433 pivotes internos” se lee como subconjunto k=2 o como total; el total es 1376. La publicación debe precisarlo.
- **F2 — Omisión relevante de límites (no error de dato):** la tabla de limitaciones del texto no menciona la consulta única, el carácter retrospectivo, la ausencia de pre-registro antes del cruce ni el aislamiento no acreditado por telemetría. Esos hechos están en el recibo DOT y en el encargo; este resumen los incluye.
- **F3 — El JSON no tiene veredicto agregado:** tiene narrativa por caso (`hasta96`/`vela97`) y datos, pero no un campo `transferencia_demostrada` o `veredicto`; el 0/18 está en la tabla y la conclusión del texto. La publicación no debe presentar el JSON como si contuviera el veredicto agregado.
- **F4 — Las 13 confirmaciones de la 97 no están enumeradas en el texto:** el JSON las registra; este resumen declara el agregado para que se vea que la 97 confirmó estructura previa, no que originó estructura nueva.
- **F5 — Los ejemplos citados son consistentes:** R06, R11, R12 y R15 coinciden con los OHLC97 y los campos de momento del JSON, sin recalcular el inventario.
- **F6 — No se detectó sobreafirmación:** la conclusión es negativa y acotada, admite pérdidas/rupturas previas y no afirma ausencia de autoridad histórica, ventaja ni validación global.

## 4. Idea nueva reproducible (descriptiva, no una prueba de autoridad)

- **Retraso de confirmación:** 13/13 confirmaciones registradas por la vela 97 son de pivotes de las velas 95–96 (5 k=1 y 8 k=2); 0 pivotes se originan en la 97. En esta muestra, la 97 actuó principalmente como barra de confirmación de estructura previa. Es un agregado reproducible; no acredita autoridad, ventaja ni una ley general.
- **Manejo de empates:** pre-registrar la semántica de empate (estricto vs. no estricto) y reportar ambas, en lugar de dejar que la regla elegida decida el resultado.
- **Idea prospectiva:** pre-registrar una hipótesis de retraso de confirmación y manejo de empates, ejecutarla en una ventana futura no usada en el diseño, con datos pre-cruce sellados y adjudicación independiente. Es una idea, no un resultado; no se ejecutó.

## 5. Insumo faltante para una prueba prospectiva real

1. Pre-registro antes de la barra de evaluación: reglas de pivote (k=2/k=5, estricto/no estricto, empate), universo, ventanas, barra de decisión, resultado, criterios de abstención y semántica de empate, con hora y hash.
2. Respuesta sellada antes de comparar: una sola consulta con datos pre-cruce y prompt sellado; la barra de decisión se entrega después de sellar/hash la respuesta, sin reenvío idéntico.
3. Aislamiento probado por telemetría o atestación de plataforma: sesión nueva/aislada, sin personalización, sin herramientas/contexto previo; no basta el modo observado ni la declaración del revisor.
4. Ventana prospectiva no usada en el diseño, con datos posteriores al pre-registro y anteriores a la decisión; sin datos futuros después de la barra 97.
5. Adjudicación independiente (Argos/Atlas) con el original sellado y el catálogo agregado; una comparación, sin ajuste.
6. Regla de decisión y potencia: precisar qué cuenta como “autoridad externa nueva” frente a “evidencia insuficiente”; 18 ventanas es una muestra pequeña, sin validación global; si se generaliza, incluir control/placebo o corrección por comparaciones múltiples.
7. Ground truth: no existe; la prueba prospectiva no debe requerirlo, pero debe pre-registrar un resultado observable y una nula/alternativa.

## 6. Límites y lo que no se afirma

- No es PASS G, no es certificación H4, no es evidencia histórica y no es validación global.
- No es prueba de ausencia de autoridad, no de ventaja y no de ausencia de autoridad histórica.
- No se comparó con un ground truth inexistente ni se marcó PASS G.
- No se reejecutó el ensayo, no se re-derivaron los 1376 pivotes, no se contactó al Espía y no se abrió la clave ni se usó el mapa más allá del recuento indicado.
- No se publican velas, precios, símbolos/fechas originales, rutas privadas, IDs de sesión, mapas, claves, recibos brutos ni datos reconstructibles; el original íntegro no se publica.
- La publicación documental no es validación científica; la autoría documental no sustituye la verificación de Argos ni el resultado del ejecutor/verificador.

## 7. Entrega a Argos y publicación

- **Catálogo autorizado:** grupo `PILOTO_REAL_20261226` con este resumen y la revisión documental, como documentos agregados de lectura completa; sin datos crudos ni mapa. Argos los consulta por identificador, solo lectura. El registro y el preflight quedan en el manifiesto local de recepción; si Argos no tiene acceso, se documenta como acceso pendiente, no se relaja el catálogo.
- **Publicación:** rama existente `docs/plan-y-traspaso-ia` de `vjack666/ICT-4.0`, archivo `DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/publicados/RESUMEN_PILOTO_REAL_18_VENTANAS_H4_SANEADO_20261226.md`. Un solo escritor, `git add` selectivo, sin `-A`, sin force, sin merge a `main`, sin worktrees, sin producción. Commit, blob SHA-256 y lectura remota se registran en el manifiesto local de recepción después del push; si la verificación remota falla, la publicación queda bloqueada con motivo. Si no hay acceso autorizado de publicación, el estado es `PENDIENTE_PUBLICACION` con relevo, sin declarar sincronización.
- **Evidencia privada:** la revisión, el manifiesto local y los recibos permanecen en el laboratorio; no se publican ni se guardan temporales como historia pública.

## 8. Huellas de integridad de insumos (sin contenido ni nombres de archivo)

- Insumo A (dictamen JSON): SHA-256 `f536bb4fbf186dc5e3e091ccad985c353728577fa0709cdae78b67432f133ec8` (660107 bytes).
- Insumo B (dictamen texto): SHA-256 `6d63f713c6a307f5807be266c7686428fea928c70b33c33f251ad7eedff8ce87` (25774 bytes).
- Insumo C (series neutras): SHA-256 `e671860bb66227e61a92e283ba68192134ac1343d83425ff83762547fd815101`.
- Insumo D (recibo DOT): SHA-256 `54b1612a113116ca08285c1de830cb75327a1d5fa4fbaa87779457c0aeb3e814`.

Los nombres de archivo y rutas de los insumos, el mapa de custodia privado y la clave privada no se incluyen y no se publican.

## 9. Siguientes pasos (sin duplicar ni reejecutar)

1. Ninguna reanudación para este cierre: el resumen saneado queda publicado y verificado si la lectura remota coincide. No se reejecuta el ensayo ni se recalculan los pivotes.
2. Si se requiere una prueba prospectiva real, va por pre-registro, respuesta sellada, aislamiento probado y ventana no usada; esta tarjeta no la ejecuta ni la certifica.
3. Si Dot/Hermes requiere publicar el paquete o los manifiestos, va por una publicación separada y privada (`PENDIENTE_PUBLICACION`), con un solo escritor y recibo remoto; esta tarjeta no publica el paquete ni certifica H4.
4. Si una futura re-verificación la requiere, usar los extractos/evidencia ya existentes, no reejecutar ni ampliar la ventana.
5. Mantener el mapa de custodia y la clave privados; no publicar recibos crudos ni datos OHLC.