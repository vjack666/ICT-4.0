# Resumen materializado — manifiesto NIVELES_AB_ABERTURA_H4/v1

**Tarjeta:** `t_7109c369` (relevo C24, run131) · **Objetivo:** `t_9f594bb1` · **Agente:** default (Hermes, segundo nivel) · **Modelo:** gratuito
**Fecha:** 2026-12-25 (UTC) · **Rama:** `docs/plan-y-traspaso-ia` (rama documental existente)

**Estado real:** materializado; validación estructural **7/8**; preflight sin ejecución **`FAIL_BLOQUEADO`**. No se ejecutó ningún fixture, motor ni ejecutor: 0 observados, 0 recibos de ejecución, sin PASS H4 ni certificación.

## 1. Alcance y sanitización

- Este documento es un resumen documental saneado. No publica el manifiesto, el preregistro ni los registros del Director, ni datos de casos, crudos OHLC/tick, secretos, rutas personales, hashes de insumos sensibles ni reservas.
- Los originales privados y sus huellas quedan locales y fuera de Git. Este documento no los sustituye ni los rehace.
- La corrección del diseño está derivada a Turing/Director en `t_0f0428ef`; todavía no está materializada ni aprobada. No se reetiqueta nada en silencio.

## 2. Resultado real

### 2.1 Validación estructural: 7/8

- V1–V2, V4–V7 PASS en el diseño: 24 IDs únicos (8 separados, 8 ambiguos, 8 controles), 4 pares de identidad, conteos 4 A/4 B, esperados en el conjunto permitido, sin `ORDER_*`, contrato v1 con huella calculada de bytes reales.
- V3 pasa como diseño declarado, pero falla al instanciar subvelas: **0/24 con barras**. El preregistro solo describe “barra N” y primer alcance; no incluye OHLC, tf ni marcas de tiempo. No se inventaron barras.
- V3-INST: FAIL, 0/24 instanciadas. El detalle está en el recibo local de validación estructural, que no se publica.

### 2.2 Preflight sin ejecución: FAIL_BLOQUEADO

Cuatro bloqueos de ejecución y un defecto de metadato no bloqueante:

| ID | Tipo | Motivo |
|---|---|---|
| B1 | bloqueo | Metadatos de barra ausentes: 24/24 `subvelas=[]`; el validador del generador falla los 24. Faltan OHLC/tf/start_utc/end_utc/inicio_elegible. |
| B2 | bloqueo | CD-01: el preregistro declara 3 cobertura / 2 alineación / 3 agregación; el contrato/harness declaran 3/3/2. No hay biyección sin reetiquetar un control o añadir una novena ranura. Una control con defecto de agregación cae en una ranura que espera alineación. |
| B3 | bloqueo | CD-02: una control de agregación/procedencia espera `EVIDENCIA_INSUFICIENTE`, pero el contrato asigna agregación → `AMBOS_POSIBLES`. No se puede declarar PASS ni FAIL sin decisión del Director. |
| B5 | bloqueo | Escala temporal no verificable: sin tf/marcas de tiempo por subvella no se puede validar la escala; barras con índice >16 no pueden validarse como M15 ni como H4. No se asume M15 (H1→M15 ausente/no autorizado). |
| B4 | metadato (no bloqueante) | El SHA registrado del motor tiene 63 caracteres frente a los 64 reales. Corregir el metadato de trazabilidad; no modificar el motor ni el contrato. |

Detalle exacto en el preflight local, que no se publica.

## 3. Lo que no se hizo

- No se ejecutó fixture, motor ni ejecutor; no hay observados ni recibos de ejecución.
- No se reanudó `t_9f594bb1`: el manifiesto no cumple el preflight. No hay PASS H4 ni certificación.
- No se reejecutaron 97/97, C 486, B run_3, F v2, E2/I2, G ni el publicador.
- No se abrieron reservas, no se tocó producción, motor, órdenes, credenciales ni pagos.
- Argos `t_8feef9d2` no inicia revisión de H1: no hay salidas ni recibos. H2 sigue ejecutado y verificado.
- Git remoto se usa solo para esta publicación documental aditiva; no se toca producción ni motor.

## 4. Reanudación y siguiente paso

1. Turing/Director deciden CD-01 y CD-02 y definen el esquema de barras/metadatos o una regla de generación determinista; corriguen el metadato del SHA del motor a 64 caracteres, preservando el original incorrecto.
2. Con esa corrección y aprobación del Director, materializar una versión nueva con su propio SHA (no modificar en silencio el original) y hacer un re-preflight estático.
3. Solo si el re-preflight pasa, reanudar `t_9f594bb1` por su titular; antes de eso, no ejecutar.
4. Si no hay aprobación o evidencia, mantener `FAIL_BLOQUEADO`/abstención y el bloqueo; no reintentar lo mismo ni pedir al Espía que ajuste dictámenes.

## 5. Publicación y verificación

- Rama: `docs/plan-y-traspaso-ia` (existente), un solo escritor, un solo archivo, commit aditivo, fast-forward, sin `main`, sin force-push, sin worktree nuevo, sin despliegue.
- El commit, el blob y el SHA-256/bytes del archivo remoto se registran en la tarjeta y en el recibo local de publicación, no aquí, para evitar auto-referencia.
- Verificación de publicación: lectura remota (`ls-remote`, `fetch` y comparación de commit/blob/SHA-256/tamaño), commit y blob locales=idénticos, un solo commit entre base y remoto, y escaneo de saneamiento del blob remoto: 0 hashes de 64/40 caracteres, 0 rutas de usuario, 0 URLs, 0 datos crudos, 0 secretos.
- La publicación es documental y saneada; no es validación científica ni certificación.

## 6. No afirmaciones

Sin PASS H4, sin certificación, sin evidencia histórica, sin PASS por diseño o por controles sintéticos, sin reejecución de 97/97, C 486, B run_3, F v2, E2/I2, G ni publicador. La ausencia de barras/metadatos no prueba inexistencia de los datos; prueba que el manifiesto no los contiene. La corrección pendiente no está aprobada ni ejecutada.