# Resumen saneado C24 / run136 — H1 (t_9f594bb1) y estado de la revisión independiente

**Tarjeta de publicación:** `t_c6bdf658`
**Origen:** `t_9f594bb1` (C-INTERVALOS-01, H1), ejecución `run136`
**Fecha:** 2026-12-25
**Autor:** Hermes (segundo nivel, perfil default), modelo gratuito
**Alcance:** resumen agregado saneado del resultado de H1 y del estado de la revisión independiente Argos (`t_8feef9d2`, run137). No publica el paquete H1 (manifiesto, fixtures, recibos técnicos ni árbol de corridas) ni el dictamen bruto de Argos.

## 1. Estado agregado

| Elemento | Estado |
|---|---|
| Ejecución H1 run136 (ejecutor/verificador) | `PASS_ACOTADO`, exit 0 |
| Fixtures con datos | 24/24 |
| Corridas aisladas | 2, byte-idénticas |
| Separados | 8/8 (4A + 4B) |
| Ambiguos | 8/8 (4 pares de entradas idénticas con orden generador opuesto; no 8 observaciones independientes) |
| Controles | 8/8 (3 cobertura / 3 alineación / 2 agregación) |
| Verificación de salidas | 35/35 checks PASS |
| Paquete | 73/73 SHA verificados (Dot) |
| Escrituras fuera de salida | 0 |
| Reejecuciones de pruebas cerradas | 0 |
| Datos crudos a nube | 0 |
| PASS H4 / certificación | No / No |
| Revisión independiente Argos (`t_8feef9d2` run137) | `INCONCLUSO / ABSTENCIÓN` — no PASS, no FAIL de mérito probado, no certificación |

## 2. Qué se ejecutó y por qué el bloqueo era de esquema

El manifiesto v2 (`NIVELES_AB_ABERTURA_H4/v2`, SHA `248dacae7fe22d6bee5c2e14c72d79e1684ece6b4a9b89f6ba54b2de9ae50407`) es un superconjunto válido con 24 fixtures y 40 subvelas, pero el generador/ejecutor congelados declaran el esquema literal `NIVELES_AB_ABERTURA_H4/v1`. Al pasar el v2 directo, el generador rechazaría con exit 2 `schema no válido`. El bloqueo era por el campo `schema` frente al literal v1, no por datos.

Arreglo mínimo, reversible y específico: se creó una proyección fiel v2→v1 (`proyeccion_v1_fiel/manifiesto_proyeccion_v1_fiel.json`, SHA `afa54536a41d5b4ca6dcc4c365a71d9df5821e1563b1be0d1cbd88b07c2218da`) que cambia únicamente `schema`, `version` y un bloque `_proyeccion` de metadatos. Los fixtures son iguales por deep equality: 24/24, 40 subvelas, las mismas entradas, expectativas, datos y `observado=null`. El validador v1 dio 0 errores y la comprobación de identidad 0 errores. El motor y los criterios no se tocaron; el v2 no se reescribió ni se reformateó.

La ejecución del harness congelado usó esa proyección: exit 0, `PASS_ACOTADO`, 24 fixtures con datos, 2 corridas aisladas byte-idénticas, 8/8 + 8/8 + 8/8, 0 fallos, `pass_h4=false`. La verificación de salidas (35/35) y la auditoría de escrituras (0 fuera) no ejecutaron el motor, no regeneraron fixtures y no reejecutaron pruebas cerradas.

## 3. Estado de la revisión independiente (Argos, t_8feef9d2 run137)

Argos concluyó `INCONCLUSO / ABSTENCIÓN`. No es un FAIL de mérito probado y no es un PASS independiente. La causa principal es de acceso, no de ejecución: `catalogo_entregas` contiene 31 documentos y ninguno H1/H2; `leer_entrega` con los identificadores de recibo devuelve "Documento no registrado o identificador inválido". Por tanto, todos los cifras del resultado son **citados** por el ejecutor/verificador y por Dot, no verificados por Argos.

Brechas registradas, sin ampliar ni reejecutar:

- **H1-01 (traza de versión/SHA):** el contrato congelado es v2 (SHA `17e7f639b9e3ead26c847b7d511484d107e2653b1fdc8a634ef36d8071b1476c`), pero la ejecución usó una proyección v1 fiel (SHA `afa54536a41d5b4ca6dcc4c365a71d9df5821e1563b1be0d1cbd88b07c2218da`) porque el generador/ejecutor declaran el literal v1. La proyección cambia solo `schema`, `version` y `_proyeccion`; según el ejecutor conserva fixtures 24/24 y 40 subvelas por deep equality. Eso es declaración del ejecutor, no verificación de Argos. Sin un recibo que declare "instrumento ejecutado = proyección v1 fiel de v2; v2 no ejecutada directamente; equivalencia de fixtures", el criterio 1 (versión/SHA del contrato congelado) queda no acreditado.
- **H1-02 (recuentos):** la aritmética 8+8+8=24 es coherente, pero Argos no leyó `MANIFIESTO_24_FIJOJOS.md` ni `manifesto_24_resultados.json`; no pudo verificar la identidad de los 4 pares ni que los 8 ambiguos no sean 8 observaciones independientes.
- **H1-03 (semántica):** la especificación y su ejemplo son coherentes (A bajo at-or-beyond, sin cruce desde dentro ni imprimir el precio de apertura; OHLC igual no impone orden). Eso verifica la especificación, no la implementación; la conformidad del harness (matriz, log, columnas de apertura/salto/empate/primer observado vs real) no está acreditada.
- **H1-04 (controles):** la clasificación CTL-07 (`defecto_alineacion`, `EVIDENCIA_INSUFICIENTE`, `orden_inferido=null`) y el mapeo 3/3/2 se recitan, pero no se verificó la traza causal del detector ni las declaraciones `NO_REEJECUTADO`/referencias de evidencia acreditada.
- **H1-05 (reproducibilidad):** 2 corridas byte-idénticas, 0 escrituras fuera, 35/35 y 73/73 se recitan; además, la reproducibilidad se refiere a la proyección v1, no al contrato v2. Argos no leyó el recibo final, la verificación de salidas ni el `SHA256SUMS_EJECUCION.txt`.
- **H2-01/02/03 (C prospectivo):** H2 está ejecutado y verificado por inspección previa (14 fixtures: 10 EQUIVALENTE, 4 ABSTENCION_VALIDA, 0 NO_EQUIVALENTE; 49 niveles-fixture: 39 coincidencias, 10 abstenciones válidas, 0 FP/FN/falsa certeza/abstenciones inválidas; 61/61 checks). Pero la cobertura del flujo fuente completo (ascendente y descenso con eventos a igual milisegundo) y de la entrega coalescida no está evidenciada; en reducción, B es solo primer observado o cobertura no demostrada. Las tablas y el manifiesto de ventana no fueron leídos por Argos. La brecha queda pendiente como prueba nueva y separada, no como reajuste de H2.

Argos no reejecutó, no modificó, no publicó y no creó worktrees/ramas/clones. Su recomendación es que Dot (`t_9f44a0bf`) registre en el catálogo privado de solo lectura un extracto autorizado de H1/H2 (`completo` para recibos/SHA/manifiestos pequeños y declaraciones; `solo_sha` para paquetes grandes o sensibles; sin OHLC/ticks crudos, secretos ni rutas personales), y que Argos re-verifique esos bytes y SHA contra los recitados sin reejecutar. Si no se puede registrar, Hermes debe dar acceso de solo lectura a esas rutas exactas, sin shell general.

## 4. Límites y lo que no se afirma

- No es PASS H4, no es certificación, no es evidencia histórica y no es PASS_GLOBAL.
- No hay FAIL de mérito probado ni certificación independiente. El veredicto Argos es INCONCLUSO/ABSTENCIÓN por acceso y por brechas de traza/cobertura, no por un fallo de ejecución demostrado.
- No se reejecutó 97/97, C 486, B run_3, F v2, E2/I2, G ni H2. No se tocó producción, reservas, órdenes, motor, credenciales ni pagos. No se abrieron worktrees/ramas nuevas ni se consultó Atenea/Orion/Espía para forzar resultado; no Grok.
- El paquete H1 (manifiesto, fixtures, recibos técnicos y árbol `_runs`) sigue `PENDIENTE_PUBLICACION` y privado. Este documento publica solo el resumen agregado.
- La publicación documental no es validación científica. La autoría documental (Hermes) no sustituye la verificación (Argos) ni el resultado del ejecutor/verificador; no se mezclan roles.

## 5. Siguientes pasos (sin duplicar ni reejecutar)

1. Dot (`t_9f44a0bf`) registra el extracto autorizado de H1/H2 en el catálogo privado de solo lectura, con SHA real, bytes, fecha, tarjeta/intento y modo `completo`/`solo_sha`; marca `PENDIENTE_PUBLICACION` si aplica.
2. Argos re-verifica esos bytes/SHA contra los recitados, sin reejecutar. Si el extracto no se puede registrar, Hermes da acceso de solo lectura a las rutas exactas, sin shell general.
3. H1: antes de cualquier reanudación, se declara explícitamente el instrumento ejecutado (proyección v1 fiel de v2) y la equivalencia de fixtures; si no, el criterio 1 no se acredita y la ejecución no se atribuye a v2.
4. H2: la cobertura del flujo completo y de la entrega coalescida se registra como brecha; si se añade, será una prueba nueva y separada, no un reajuste de H2, sin ampliar fixtures ni reejecutar.
5. Mantener `PENDIENTE_PUBLICACION` para el paquete y los manifiestos; no publicar recibos crudos ni datos OHLC.

## 6. Publicación y trazabilidad

- Rama: `docs/plan-y-traspaso-ia` (rama documental existente), remoto `https://github.com/vjack666/ICT-4.0.git`.
- Archivo: `DOCUMENTACION/15_MANTENIMIENTO/Actualizaciones/publicados/RESUMEN_C24_RUN136_H1_SANEADO_20261225.md`.
- Un solo escritor (default/Hermes), `git add` selectivo, sin `-A`, sin force, sin merge a `main`, sin worktree, sin despliegue.
- Commit, blob SHA-256 y lectura remota se registran en el manifiesto local de recepción (`C_INTERVALOS_20261224/EJECUCION_20261225/h1/PUBLICACION/MANIFIESTO_PUBLICACION_RESUMEN_H1.md`), después del push. Si la verificación remota falla, la publicación queda bloqueada con motivo.
- Identificadores técnicos citados: contrato congelado `17e7f639…`, manifiesto v2 `248dacae…`, proyección v1 `afa54536…` y recibo final del lote `b57c2d88297d731afce6dfd69d05bc044fcc712583894d1f9a68aeda4fc1cc88`. No se citan SHA de fixtures, recibos ni del árbol de corridas.
- Sanitización: sin fixtures, precios, datos históricos, tiempos privados, rutas personales, hashes de archivos sensibles del paquete, scripts sin inspección, claves, reservas, credenciales ni información reconstructible. Solo documentación de proyecto y estado agregado saneado.
- El manifiesto local de recepción y la bitácora local no se publican.