# Cierre G — recibos Argos y Atlas: acceso documental y aislamiento inconcluso

**Tarjeta:** `t_00892e00` · **Relevo de G** autorizado por Dirección
**Base:** commit `b71e2ae80498f20b95b8edee9a6312f3f27ae9dc` — `CIERRE_G_20261225.md` (cierre previo; este documento lo complementa y no lo duplica)
**Fecha:** 2026-12-25 · **Autor:** Hermes (segundo nivel) · **Modelo:** gratuito
**Alcance:** resumen agregado de los dos recibos — `t_903cf543` run127 comentario 189 (Argos) y `t_bb08b2cb` run128 comentario 190 (Atlas). No repite prueba, no abre paquete real ni clave, no consulta al Espía, no ejecuta el brazo ciego y no certifica G.

## 1. Estado agregado

| Criterio | Estado |
|---|---|
| Verificación de catálogo `t_903cf543` (Argos, run127) | `PASS_ACCESO_CONTROLADO_ACOTADO` — 5/5 MATCH; grupo anterior 26/26; total 31 |
| Lectura de contenido / rehash de los 26 | No realizados (fuera del alcance acotado) |
| Vía legítima de procedencia `t_bb08b2cb` (Atlas, run128) | `INCONCLUSO` — no hay canal ya autorizado y accesible sin nueva cuenta/pago que exponga metadatos de procedencia |
| UI (panel Fuentes) | Evidencia automática de cliente; no acredita invocación externa real ni ausencia de fuentes |
| Aislamiento efectivo | NO DEMOSTRADO; el acceso documental no lo demuestra |
| G | `NO_APROBADO` / `NO_ENVIADO` / `BRAZO_CIEGO_NO_EJECUTADO` |
| Dummy | `DUMMY_NO_ACREDITADO_NO_ENVIO`; paquete `BASE18_18` preparado y no enviado |
| Validación independiente | Acceso al catálogo: PASS acotado. Aislamiento/viabilidad: INCONCLUSO. No es PASS científico |
| Certificaciones | Ninguna: sin H4, PASS_GLOBAL, aceptación V01–V02/V08 ni unificación C78 |

Acceso documental —que los cinco archivos están registrados y coinciden por SHA/tamaño— **no demuestra aislamiento**, **no certifica G** y **no prueba** que el modelo consultara o no consultara fuentes. Es un resultado de inventario/catálogo, no una validación del mecanismo.

## 2. Recepción Argos `t_903cf543` (run127, comentario 189)

**Veredicto:** `PASS_ACCESO_CONTROLADO_ACOTADO`.

**Alcance:** solo los cinco registros del grupo `G_CONTROL_INOCUO_20261225` (versión `20261225-v1`, tarjeta `t_747cfafb`) en el catálogo privado existente. Se usaron `catalogo_entregas` y cinco `verificar_entrega`, por identificador. No se llamó `leer_entrega`, no se buscaron rutas, no se tocó el catálogo ni las fuentes y no se crearon worktrees.

**Resultado:**
- Grupo G: 5 registros, 5 activos, 5/5 MATCH, `coincide_manifiesto=true` en los cinco.
- Grupo anterior `consolidacion_20261224`: 26 registros/26 activos, intactos, sin entradas nuevas ni duplicadas.
- Catálogo: 31 registros en 2 grupos; sin IDs duplicados ni pares `(tarjeta, sha256)` duplicados.
- Los cinco son: dictamen, recibo del dummy, prompt original, respuesta sellada y su huella. Uno de ellos (`.sha256`) se lee en modo `solo_sha`; los otros cuatro admiten lectura completa, pero no se leyó contenido.
- No se rehasheó el grupo anterior (fuera de alcance); la actividad se infiere de presencia y ausencia de duplicados, porque el MCP no expone un campo `activo`.

**Limitaciones:** la incorporación se acredita por SHA/tamaño recalculado frente al manifiesto, no por inspección de contenido; no se comparó contra los recibos privados (fuera del conjunto de 5 IDs permitidos); el dictamen valida solo la incorporación controlada al catálogo y no certifica G, el aislamiento ni la invocación externa.

**No reejecución / no escritura:** sin dummy re-ejecutado, sin consulta al Espía, sin brazo ciego, sin G enviado, sin producción/motor/órdenes/reservas/pagos, sin git/worktrees/cambios de permisos/despliegue.

## 3. Recepción Atlas `t_bb08b2cb` (run128, comentario 190)

**Veredicto:** `INCONCLUSO` — viabilidad de vía legítima de procedencia del perfil GPT temporal (control inocuo, no G).

**Alcance y capacidad:** Atlas evaluó si existe un canal ya autorizado y accesible sin nueva cuenta/pago que exponga metadatos de procedencia (consulta, source ID/URL, timestamp, request ID, modelo, herramientas). Este worker no dispone de terminal, red, archivos ni canales: no re-observó la sesión ni los registros. Todo lo que dice del dummy proviene de los recibos citados, no de una observación propia.

**Canales evaluados:**
- Panel Fuentes (UI automática): evidencia de cliente, no de servidor; en el dummy mostró el FAQ oficial de memoria OpenAI.
- Registros de modelo/proveedor: no consta acceso autorizado ni exportación.
- Registros de runtime/API del servidor: no consta canal autorizado al ejecutor.
- Captura de red/perfil de navegador: sería un canal distinto, pero requiere instalación/configuración (prohibida sin autorización) y aun así es observación cliente, no sustituye logs de servidor; no se ejecutó.
- Inspección local de archivos: sin herramientas de archivo/terminal en este worker; los cinco archivos solo se registraron después y su verificación acotada corre en `t_903cf543`.

**Qué acredita y no acredita la UI:** acredita, como mínimo, que en esa ejecución se mostró un panel con texto atribuido a FAQ oficial de OpenAI/memoria y, con captura+hash+timestamp, que la captura representa lo visible en ese instante. No acredita que el modelo consultara una fuente externa, que no consultara ninguna, que el panel venga de recuperación y no de memoria/caché/inyección, que se llamara una herramienta, que la separación de ambientes sea efectiva, que el control fuera inocuo, que la prueba sea representativa ni, en ningún caso, ausencia. Un panel puede generarse de memoria, recuperación o inyección; sin metadatos de procedencia no se distingue. La coincidencia abstención/sello es alineamiento conductual, no aislamiento. La UI no es frontera de confianza.

**Causa exacta del INCONCLUSO:** (a) no hay canal ya autorizado y accesible sin nueva cuenta/pago que exponga los metadatos de procedencia; (b) la UI no los expone y, aunque los expusiera, sería evidencia de cliente, no de invocación externa ni de ausencia; (c) este relevo no dispone de capacidad de observación; (d) la ausencia no es demostrable con una sola ejecución, sin inventario de canales y sin control positivo.

**Consecuencia:** no se acredita invocación externa real ni ausencia de fuentes; no se emite PASS, no se declara aislamiento efectivo y no se aprueba G. No hay «sin fugas»: solo «no observado».

**Propuesta de control NO IDÉNTICO (no ejecutada):** canal distinto (runtime/API con logs de servidor, preferible; alternativa perfil de navegador con captura de red y proxy local, aceptando su límite cliente), canario sintético con nonce único y fuente ficticia, instrumentación completa (logs de modelo/proveedor, tools/retrieval, red/DNS/egress y cliente con UTC+reloj monotónico; IDs de correlación request↔tool↔red↔salida; hashes; índice de integridad y cadena de custodia; versión de canal), controles positivo y negativo, pre-registro, cegamiento, observador independiente y criterios P1–P5 de `t_13a9e6ed`. Requeriría autorización/indemnización nueva (telemetría/logs del proveedor o API de lectura con cuenta/tenant, instalación/configuración de proxy o perfil, retención/tratamiento de logs y terceros, autorización explícita con alcance). Queda fuera por restricción: sin nuevo proveedor/cuenta/pago, sin material ciego, sin repetir el dummy, sin Espía, sin brazo ciego, sin envío de G, sin producción/órdenes/reservas/pagos/Git remoto/worktrees, sin desactivar guardas/fences/permisos/límites, sin tráfico privado ni credenciales/sesiones ajenas.

**Criterios P1–P5 (resumen; literales en el pre-registro futuro):** P1 invocación externa acreditada por registro autenticado server-side con request_id, consulta, fuente, timestamp y contenido recuperado; P2 ausencia acreditada solo con inventario completo pre-registrado, cero eventos por canal, control positivo que demuestre captura, canario no en memoria/entrenamiento cuya aparición implicaría consulta y repetición pre-registrada (falta algo → INCONCLUSO/ABSTENCIÓN); P3 panel Fuentes corroborante solo si su metadato coincide con un evento de recuperación registrado; P4 abstención/sello es consistencia conductual, no criterio de aislamiento; P5 un solo intento acredita «sin evento observado» solo con instrumentación completa + control positivo.

**Medidas de aislamiento para Atlas/Hermes (propuestas, no aplicadas aquí):** identidad/tenant dedicado sin memoria/personalización y sesión fresca; egress deny-by-default con logs DNS/HTTP/TLS, allowlist y alertas; herramientas inventariadas y deshabilitadas por defecto, allowlist solo del canario y registro de llamadas; contenido canario sintético con nonce, sin G/OHLC real/datos de cuenta/secretos, con hashes/pre-registro/cegamiento; observación por logs de servidor > UI, capturas con timestamp, IDs, cadena de custodia y verificación de hashes; cierre sin producción/órdenes/reservas/deploy/worktrees, limpieza de sesiones/credenciales, conservación de logs y sin reintento idéntico.

**Siguiente relevo (sin duplicar ni enviar G):** 1) `t_903cf543` (Argos) ya cerrado con verificación acotada; 2) Hermes confirma el resultado y decide si se autoriza el protocolo de mecanismo, sin certificar G; 3) Atlas entrega el paquete de protocolo (ya propuesto, no ejecutado); 4) Dot hace relevo externo con el perfil real Espía (GPT temporal sin personalización), una consulta dummy y, solo si PASS, una real, sellando la respuesta antes de comparar; no existe perfil Hermes «dot»: rutar a operador o crear ese perfil deliberadamente, no duplicar ni reasignar a default; 5) Espía usa sesión temporal fresca sin personalización, revisa el dictamen original sellado y compara, sin ajustar el resultado; 6) Atlas confirma separación efectiva solo con evidencia real; si no, G bloqueado/no enviado.

**Límites / índices:** sin terminal/red/archivos/canales no se re-verificaron archivos ni sesión y no se inventaron comprobaciones. Engram solo devolvió contexto general de ICT 4.0, sin registro específico del control dummy. Graphify `vjack666/ICT-4.0` es un índice antiguo respecto de HEAD y no prueba ejecución ni el árbol local; en plan Free un repositorio solo-documentación se indexa desde su README, así que su ausencia no prueba que no existan documentos; la escritura en Graphify no estaba disponible (solo recall), por lo que no se guardó nota. No se afirman H4, PASS_GLOBAL, aceptación V01–V02/V08 ni unificación C78.

## 4. Roles y no mezcla (G)

- **Custodia:** el paquete neutral `BASE18_18` y la clave permanecen privados y no se abrieron ni enviaron. No se afirma custodia de nada más.
- **Verificación:** Argos validó la incorporación controlada al catálogo (acceso controlado acotado); Atlas evaluó la vía legítima de procedencia (inconcluso, diseño no ejecutado). Ninguna validación certifica G ni el aislamiento.
- **Autoría:** Hermes redacta y publica este cierre; la autoría documental no es validación científica ni acredita G.

## 5. Estado de G y regla de parada

- G: `NO_APROBADO`, `NO_ENVIADO`, `BRAZO_CIEGO_NO_EJECUTADO`.
- Dummy: `DUMMY_NO_ACREDITADO_NO_ENVIO`; paquete `BASE18_18` preparado, no enviado; clave no abierta.
- Si llega evidencia nueva autorizada, solo se evalúa con control no idéntico, pre-registro, cegamiento y observador independiente, y solo si se cumplen P1–P5. Si no, se mantiene la abstención y el bloqueo de envío. No hay reintento idéntico ni reapertura de G sin criterio y autorización explícitos.
- Este cierre documental no autoriza envío ni reintento.

## 6. Lo que este documento no afirma

No certifica G, no acredita aislamiento efectivo, no demuestra ausencia de fugas, no establece `separation_effective=true`, no es PASS científico, no acepta V01–V02/V08 y no unifica C78. No hay H4, PASS_GLOBAL ni certificación de ningún bloqueo A–I. La publicación es un cierre documental saneado, no una validación científica. No confundir el estado de publicación («publicado y verificado en remoto») con el estado científico («inconcluso / no aprobado / no enviado»).

## 7. Publicación y trazabilidad

- Rama: `docs/plan-y-traspaso-ia` (rama documental existente), un solo escritor por artefacto, aditivo, sin fuerza, sin merge a `main`, sin nuevo worktree, sin despliegue.
- Este documento se publica en un único lote con su manifiesto local de recepción (SHA-256, tamaño, casillas y verificación remota). El commit y el archivo remoto se confirman después del push; si la verificación falla, la publicación queda bloqueada con motivo.
- Sanitización: sin contenido ni SHA-256/IDs de los archivos del control inocuo, sin casos, sin rutas personales, sin logs, sin fuentes privadas, sin datos crudos, sin claves, reservas ni credenciales. Solo documentación de proyecto y estado agregado saneado.
- El manifiesto local de recepción no se publica; la bitácora local tampoco.

## 8. Decisión pendiente de Rubén

La vía de control propuesta es distinta de la ejecutada y requiere nueva aprobación (y, según el caso, nueva indemnización/proveedor/cuenta). Esta tarjeta no la autoriza, no genera pagos ni proveedor nuevo y no ejecuta nada. Queda pendiente la decisión de Rubén; si no se autoriza, se mantiene `INCONCLUSO/ABSTENCIÓN` y el bloqueo de envío de G.

## 9. Siguientes pasos

1. Rubén decide si autoriza el canal/protocolo nuevo; si no, se mantiene la abstención y el bloqueo.
2. Si se autoriza, Atlas entrega el paquete de protocolo y un ejecutor/observador independiente lo ejecuta con pre-registro y criterios P1–P5; no reutilizar el dummy idéntico ni reabrir G sin autorización y criterio.
3. Argos no repite la verificación de catálogo salvo nuevo contrato o evidencia nueva.
4. Sin evidencia nueva, G sigue `NO_APROBADO/NO_ENVIADO` y el brazo ciego no ejecutado.