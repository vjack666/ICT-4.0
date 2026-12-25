# Resumen saneado — Materialización v2 C-INTERVALOS-01 y decisión del Director

**Origen:** C24 / relevo Turing `t_0f0428ef` run132 (corrección v1.0.0, 2026-12-25T18:08:51Z).
**Decisiones:** `t_64e90202` y `t_0f0428ef` (comentarios 204/205, ~2026-12-25T18:15Z).
**Estado del resumen:** publicado en la rama documental `docs/plan-y-traspaso-ia` del repo `vjack666/ICT-4.0`.
**Alcance:** resumen agregado de la corrección de Turing y de la decisión del Director, más el estado de materialización v2 y preflight estático. No incluye manifiesto, datos de casos, rutas personales, crudos ni secretos.

---

## 1. Corrección de diseño de Turing (v1.0.0)

- El manifiesto `NIVELES_AB_ABERTURA_H4/v1` era una materialización de diseño, no una ejecución: 24 casos, `observado=null` en los 24, sin PASS H4 ni certificación.
- Se identificaron dos contradicciones de diseño:
  - **CD-01:** el preregistro decía 3 cobertura / 2 alineación / 3 agregación, mientras el contrato congelado y las ranuras del generador declaraban 3/3/2. Con 8 controles y 8 ranuras no había biyección sin reetiquetar o añadir una novena ranura.
  - **CD-02:** CTL-07 estaba declarado `defecto_agregacion` con esperado `EVIDENCIA_INSUFICIENTE`, pero el contrato asigna `defecto_agregacion` → `AMBOS_POSIBLES`.
- También se documentaron B1 (metadatos de barra ausentes), B4 (SHA del motor truncado: 63 caracteres reales vs 64, falta una `e` en el índice 58) y B5 (escala temporal no verificable; índices >16).
- La propuesta de Turing era adoptar 3/3/2 y reetiquetar CTL-07 a `defecto_alineacion` conservando el descriptor `ProcedenciaCoberturaNoDemostrada` y el esperado.

## 2. Decisión del Director

- **Opción A aprobada en distribución y en esperado:** 3 cobertura / 3 alineación / 2 agregación; CTL-07 en `AB-CTL-ALN-03` con esperado `EVIDENCIA_INSUFICIENTE` conservado.
- **No aceptado el reetiquetado tal como se entregó:** CTL-07 llevaba descriptor `ProcedenciaCoberturaNoDemostrada` (provenance/cobertura), no alineación/hueco; y como el contrato asigna agregación → `AMBOS_POSIBLES`, tampoco puede ser agregación. La clase real debe coincidir con la ranura según el detector.
- **Exigencia:** si la traza estática no muestra la rama alineación/hueco y la coincidencia de clase, la corrección causal es obligatoria antes de materializar v2 o ejecutar: (a) re-scope CTL-07 como defecto genuino de alineación/hueco preservando esperado, 4 pares de identidad y 8 controles; o (b) mover CTL-07 a cobertura con control compensatorio para mantener 3/3/2. Prohibido reetiquetar en silencio y prohibido cambiar el esperado. Opción B no aplica sin nuevo contrato; Opción C sólo si la corrección causal no se demuestra estáticamente (bloqueo científico exacto, sin forzar PASS).
- **Escala:** no se asume M15. v2 declara frame H4, rejilla M15, ventana `start_utc`/`end_utc`, `n_subvelas` y por barra los campos y flags exigidos. Los 20 índices 0–19 caben con ventana ≥2 H4 en rejilla M15 (32 disponibles). Si el contrato H4 admitiera una sola vela H4, `n_subvelas=16` y los índices 16–19 quedarían BLOQUEADOS (B5), sin renombrar ni re-indexar. H1→M15 no está autorizado salvo cláusula explícita (y su SHA); M1/M5 no productivo; sin datos históricos, reservas ni ticks reales.

## 3. Resolución aplicada en v2

- **Corrección causal (a), demostrable estáticamente:** CTL-07 se re-scopúa como defecto genuino de alineación/hueco en `AB-CTL-ALN-03`, preservando esperado, 4 pares de identidad y 8 controles (3/3/2).
- **Base:** el contrato asigna agregación → `AMBOS_POSIBLES`, y CTL-07 espera `EVIDENCIA_INSUFICIENTE`, luego no puede ser agregación. Su S2 tiene coalescing 104→96 sin metadatos de emisión y `agregacion_valida=false`, luego no es una agregación válida; el efecto es un hueco no explicado, rama `alineacion_hueco` de la ranura `AB-CTL-ALN-03`. El descriptor preregistro se conserva como causa; el descriptor v2 registra el efecto operativo. No hubo reetiquetado silencioso ni cambio de esperado.
- **Por qué no (b):** mover CTL-07 a cobertura requeriría un control compensatorio; un noveno control rompería `fixtures.total=24` y `controles.total=8` del contrato congelado. (b) exigiría nueva versión de contrato o retirar una cobertura, ambas prohibidas por la decisión actual.
- **Escala v2:** frame H4, rejilla M15, ventana de 2 H4 (8 h), 32 subvelas (0–31), índices usados 0–19. El dossier usa índice 18 (4,5 h en M15), luego la ventana es ≥2 H4; la rama B5 de una sola vela H4 (16 velas, 16–19 bloqueados) se registra como contingencia y no se aplica.
- **Barras:** 24/24 fixtures con subvelas completas (40 subvelas en total), sin `subvelas: []`, incluidos los casos con índice 18 y la ventana declarada.
- **SHA:** se conservan los SHA reales del contrato, manifiesto v1, preregistro 193, registro 195 y generador; el motor real es de 64 hex (`9b0c232b…7ee5b9a7`) y el histórico de 63 se preserva sin borrar, anotando la corrección metadato. Los SHA de v2 se calculan sobre bytes reales.
- **Prueba de defectos estática:** 8/8 controles con clase y esperado coincidentes con la ranura; CTL-07 obligatorio en `alineacion_hueco` con coincidencia total; v2 válida. Si CTL-07 saliera provenance/agregación, v2 no sería válida.
- **Preflight estático:** `PASS_PREFLIGHT`, exit 0, 28/28 checks, 24/24 fixtures con subvelas, 0 ejecuciones, `observado=null` 24/24, 0 escrituras fuera del directorio de salida. No se ejecutó fixture, motor ni ejecutor.

## 4. Estado y límites

- v2 está congelado pre-evaluación con descriptor, reglas, barras completas, SHA y prueba de defectos; preflight estático PASS sin ejecución.
- **No es PASS H4, no es certificación y no es evidencia histórica.** `observado` es `null` en los 24.
- 0 reejecuciones y 0 cambios de criterio. No se reejecutaron 97/97, C 486, B run_3, F v2, E2/I2, G ni H2.
- No se tocó producción, reservas, órdenes, credenciales ni pagos; no se abrieron worktrees/ramas nuevas; no se consultó Atenea/Orion/Espía para forzar resultado; no Grok.
- `t_9f594bb1` sigue bloqueada hasta el PASS estático y la reanudación del titular; sólo tras PASS, el titular reanuda la ejecución. Argos `t_8feef9d2` después de salidas y recibos.

## 5. Publicación

- Publicado: este resumen agregado saneado, por el mismo escritor (default), en la rama documental existente `docs/plan-y-traspaso-ia`.
- No publicado: el manifiesto v2, fixtures, datos de casos, recibos técnicos detallados y rutas locales. Quedan con `PENDIENTE_PUBLICACION` explícito y respaldo privado/local.
- Dot valida el recibo remoto. No se declara sincronización del manifiesto, sólo del resumen publicado.

---

*Fin del resumen saneado. Sin manifiesto, sin datos de casos, sin rutas personales, sin crudos y sin secretos.*