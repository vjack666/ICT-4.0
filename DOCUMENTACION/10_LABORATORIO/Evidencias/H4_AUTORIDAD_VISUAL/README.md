# Cómo explicar la autoridad H4 con el replay

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../../../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

**Guía para Rubén y GPT.** Estos ejemplos salen del motor congelado en el visor MSG V2 con velas inventadas. Son evidencia técnica del comportamiento del software, no datos ForexClub, casos ciegos ni validación metodológica. Las fechas de 1970 son un eje ficticio, no fechas de mercado.

Empieza por **reemplazo**: la línea donde antes estaba el protector puede seguir intacta mientras otro nivel pasa a controlar la estructura. Luego muestra **CHoCH** y **nacimiento posterior** para explicar que perder un protector no significa girar en ese instante.

Al explicarlo, muestra la captura del cierre, y enlaza la anterior y la siguiente. Señala por separado: qué nivel se conocía a la apertura, qué hizo el cierre y qué autoridad quedó después. Si el ejemplo no acredita algo, dilo. No mostrar estos ejemplos comentados a un revisor ciego.

| Qué ver | Original: antes / cierre / después | Espejo: antes / cierre / después | Datos de replay |
| --- | --- | --- | --- |
| Nacimiento sin autoridad previa | [Antes](nacimiento_original_antes.png) · [Cierre](nacimiento_original_evento.png) · [Después](nacimiento_original_despues.png) | [Antes](nacimiento_espejo_antes.png) · [Cierre](nacimiento_espejo_evento.png) · [Después](nacimiento_espejo_despues.png) | [original](nacimiento_original.json) · [espejo](nacimiento_espejo.json) |
| Persistencia | [Antes](persiste_original_antes.png) · [Cierre](persiste_original_evento.png) · [Después](persiste_original_despues.png) | [Antes](persiste_espejo_antes.png) · [Cierre](persiste_espejo_evento.png) · [Después](persiste_espejo_despues.png) | [original](persiste_original.json) · [espejo](persiste_espejo.json) |
| El protector viejo sigue intacto, pero ya no manda | [Antes](reemplazo_intacto_original_antes.png) · [Cierre](reemplazo_intacto_original_evento.png) · [Después](reemplazo_intacto_original_despues.png) | [Antes](reemplazo_intacto_espejo_antes.png) · [Cierre](reemplazo_intacto_espejo_evento.png) · [Después](reemplazo_intacto_espejo_despues.png) | [original](reemplazo_intacto_original.json) · [espejo](reemplazo_intacto_espejo.json) |
| BOS interno, sin transferencia externa | [Antes](bos_interno_sin_traspaso_original_antes.png) · [Cierre](bos_interno_sin_traspaso_original_evento.png) · [Después](bos_interno_sin_traspaso_original_despues.png) | [Antes](bos_interno_sin_traspaso_espejo_antes.png) · [Cierre](bos_interno_sin_traspaso_espejo_evento.png) · [Después](bos_interno_sin_traspaso_espejo_despues.png) | [original](bos_interno_sin_traspaso_original.json) · [espejo](bos_interno_sin_traspaso_espejo.json) |
| CHoCH sin giro automático | [Antes](invalida_sin_giro_original_antes.png) · [Cierre](invalida_sin_giro_original_evento.png) · [Después](invalida_sin_giro_original_despues.png) | [Antes](invalida_sin_giro_espejo_antes.png) · [Cierre](invalida_sin_giro_espejo_evento.png) · [Después](invalida_sin_giro_espejo_despues.png) | [original](invalida_sin_giro_original.json) · [espejo](invalida_sin_giro_espejo.json) |
| Una autoridad opuesta nace después | [Antes](opuesta_posterior_original_antes.png) · [Cierre](opuesta_posterior_original_evento.png) · [Después](opuesta_posterior_original_despues.png) | [Antes](opuesta_posterior_espejo_antes.png) · [Cierre](opuesta_posterior_espejo_evento.png) · [Después](opuesta_posterior_espejo_despues.png) | [original](opuesta_posterior_original.json) · [espejo](opuesta_posterior_espejo.json) |
| Dos propuestas, sin ganador | [Antes](competencia_sin_eleccion_original_antes.png) · [Cierre](competencia_sin_eleccion_original_evento.png) · [Después](competencia_sin_eleccion_original_despues.png) | [Antes](competencia_sin_eleccion_espejo_antes.png) · [Cierre](competencia_sin_eleccion_espejo_evento.png) · [Después](competencia_sin_eleccion_espejo_despues.png) | [original](competencia_sin_eleccion_original.json) · [espejo](competencia_sin_eleccion_espejo.json) |

## Nacimiento sin autoridad previa

Antes se conoce una referencia, pero aún no manda. En el cierre aparece el BOS externo y el primer protector activo, sin enlace a autoridad anterior. La versión espejo muestra el sentido contrario.

![Nacimiento sin autoridad previa: captura sintética del cierre](nacimiento_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 16 | 113 → 110 | `ACTIVE` | 115.25 |
| espejo | 16 | 87 → 90 | `ACTIVE` | 84.75 |

## Persistencia

Avanza una vela: el protector mantiene la misma identidad. No hace falta otorgarle autoridad de nuevo. Observa el nivel activo en el panel, no sólo la dirección de la vela.

![Persistencia: captura sintética del cierre](persiste_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 17 | 110 → 106 | `ACTIVE` | 115.25 |
| espejo | 17 | 90 → 94 | `ACTIVE` | 84.75 |

## El protector viejo sigue intacto, pero ya no manda

El nuevo BOS del mismo sentido habilita un protector diferente. La vela no toca el nivel anterior. En el grafo, abre el nodo de autoridad y sigue los enlaces a la autoridad y protección anteriores: sustituido no significa invalidado.

![El protector viejo sigue intacto, pero ya no manda: captura sintética del cierre](reemplazo_intacto_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 59 | 129 → 132 | `ACTIVE` | 121.75 |
| espejo | 59 | 71 → 68 | `ACTIVE` | 78.25 |

## BOS interno, sin transferencia externa

El cruce se acredita en la estructura interna. Compara las tres capturas: la autoridad externa no cambia sólo porque se rompió un nivel local.

![BOS interno, sin transferencia externa: captura sintética del cierre](bos_interno_sin_traspaso_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 45 | 123 → 118 | `INTERNAL_BOS` | 120.75 |
| espejo | 45 | 77 → 82 | `INTERNAL_BOS` | 79.25 |

## CHoCH sin giro automático

El cierre atraviesa el protector que estaba activo. La autoridad anterior se invalida; en esta vela no se acredita otra en sentido contrario.

![CHoCH sin giro automático: captura sintética del cierre](invalida_sin_giro_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 21 | 114 → 119 | `INVALIDATED` | 115.25 |
| espejo | 21 | 86 → 81 | `INVALIDATED` | 84.75 |

## Una autoridad opuesta nace después

Es la misma serie del ejemplo de invalidación. El nuevo protector aparece en otro cierre, con su propia causa estructural. No se retrotrae al primer CHoCH.

![Una autoridad opuesta nace después: captura sintética del cierre](opuesta_posterior_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 33 | 115 → 120 | `ACTIVE` | 106.75 |
| espejo | 33 | 85 → 80 | `ACTIVE` | 93.25 |

## Dos propuestas, sin ganador

Este control usa A con evaluación atómica E01. El mismo lote propone dos piernas incompatibles; se registran como no clasificadas y ninguna recibe autoridad externa en ese cierre. No resolver por orden de llegada.

![Dos propuestas, sin ganador: captura sintética del cierre](competencia_sin_eleccion_original_evento.png)

| Ejecución | Cierre de ejemplo (índice desde 1) | Apertura → cierre | Nodo | Precio del nodo |
| --- | ---: | ---: | --- | ---: |
| original | 13 | 113 → 117 | `UNCLASSIFIED` | 97.75 |
| espejo | 13 | 87 → 83 | `UNCLASSIFIED` | 72.75 |

## Reproducción sin datos privados

Desde la raíz del repositorio, con Python y Chromium local:

```powershell
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/capturar_autoridad_h4_didactica.py SALIDA_NUEVA
python -B -X utf8 10_LABORATORIO/Experimentos/MSG_V2/autoprueba_paridad_h4.py SALIDA_PARIDAD_NUEVA --complete
```

Abre `visor_msg_v2.html` en la salida y carga el JSON de la ficha. Usa «−1 vela» y «+1 vela» o el selector de corte. El recibo incluye método, semilla, nodo, aristas, tiempos y SHA-256; la imagen PNG puede variar con la versión de Chromium o las fuentes instaladas.

**Verificado:** 42 capturas en navegador, 42 prefijos contra repetición desde cero y 42 reconstrucciones SQLite en los mismos cortes. La prueba de navegador existente hizo 88 visitas hacia adelante/atrás y 352 cambios-visitas de variante. El visor usa sus estilos actuales; el color no sustituye el estado documentado en el grafo.

**Pendiente:** validar en casos históricos de desarrollo de cinco pares, adjudicar las discrepancias de autoridad y aplicar una rúbrica neutral a un paquete distinto. No se abrió 2019–2023 ni 2026. No se tocaron D1, el detector H4, H1 ni producción. No hay órdenes.

[Recibo de capturas y replay](recibo.json) · [Recibo de la prueba de navegador](recibo_paridad_replay_h4_completo.json)

**Continuación de la investigación:** el [contraste histórico de cinco pares](../../PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-histórico-y-conciliación-del-ciclo-h4) distingue lo que estas gráficas ilustran de lo que se reprodujo en desarrollo. Las capturas históricas no se publican.

## Orden de pivotes y saltos

Estos ejemplos son sintéticos. No muestran que el segundo orden otorgue autoridad ni que convenga suspender siempre. El replay muestra la conducta observada del motor congelado; las políticas hipotéticas se explican aparte en el plan.

| Caso | Antes | En la vela | Después | Espejo en la vela | Replay |
| --- | --- | --- | --- | --- | --- |
| Protector antes que objetivo | [Antes](ORDEN_Y_SALTOS/protector_antes_original_antes.png) | [Cierre](ORDEN_Y_SALTOS/protector_antes_original_evento.png) | [Después](ORDEN_Y_SALTOS/protector_antes_original_despues.png) | [Espejo](ORDEN_Y_SALTOS/protector_antes_espejo_evento.png) | [OHLC sintético](ORDEN_Y_SALTOS/protector_antes_original.json) |
| Objetivo antes que protector | [Antes](ORDEN_Y_SALTOS/objetivo_antes_original_antes.png) | [Cierre](ORDEN_Y_SALTOS/objetivo_antes_original_evento.png) | [Después](ORDEN_Y_SALTOS/objetivo_antes_original_despues.png) | [Espejo](ORDEN_Y_SALTOS/objetivo_antes_espejo_evento.png) | [OHLC sintético](ORDEN_Y_SALTOS/objetivo_antes_original.json) |
| Salto y recuperación posterior | [Antes](ORDEN_Y_SALTOS/salto_recupera_original_antes.png) | [Cierre](ORDEN_Y_SALTOS/salto_recupera_original_evento.png) | [Después](ORDEN_Y_SALTOS/salto_recupera_original_despues.png) | [Espejo](ORDEN_Y_SALTOS/salto_recupera_espejo_evento.png) | [OHLC sintético](ORDEN_Y_SALTOS/salto_recupera_original.json) |
| Salto y precio todavía comprometido | [Antes](ORDEN_Y_SALTOS/salto_sigue_comprometido_original_antes.png) | [Cierre](ORDEN_Y_SALTOS/salto_sigue_comprometido_original_evento.png) | [Después](ORDEN_Y_SALTOS/salto_sigue_comprometido_original_despues.png) | [Espejo](ORDEN_Y_SALTOS/salto_sigue_comprometido_espejo_evento.png) | [OHLC sintético](ORDEN_Y_SALTOS/salto_sigue_comprometido_original.json) |

Para explicarlo a Rubén, comparar sólo dos capturas a la vez y señalar qué pivote se conocía primero, qué pasó en la vela y qué **no** demuestra ese cierre. El [recibo de replay](ORDEN_Y_SALTOS/recibo_orden_saltos.json) incluye las identidades y los tres cortes, sin datos de mercado.

### Dos cruces no siempre hacen nacer una autoridad

Control construido: primer cierre más allá de la referencia, retroceso confirmado y segundo cierre más allá de la extensión. El visor conserva el grafo congelado; el criterio experimental no añade una autoridad dibujada. [Antes](doble_cruce_original_antes.png) · [Segundo cruce](doble_cruce_original_evento.png) · [Después](doble_cruce_original_despues.png). Como contraste, [invalidación sin giro](invalida_sin_giro_original_evento.png): una secuencia de precios que satisface la prueba de dos pasos no acredita por sí sola una nueva estructura principal. [Hallazgos y límites](../../PLAN_DESARROLLO_ESTRUCTURAL_H4.md#resultado-del-nacimiento-de-autoridad-sin-padre).

### Auditoría de disponibilidad al abrir

Demostración **sintética**, sin cotizaciones históricas. El inspector sólo comenta cuándo estaban disponibles el objetivo, el tramo y el protector; no cambia la autoridad que trae el replay.

1. [Antes](reloj-h4-antes.png): no aparece una asignación futura.
2. [Empate](reloj-h4-empate.png): objetivo y tramo coinciden con la apertura; el protector sí era previo.
3. [Control previo](reloj-h4-previo.png): las tres referencias se conocen antes de abrir; esto aprueba sólo tiempo, no autoridad.
4. [Recruce posterior](reloj-h4-recruce.png): aparece como evento propio y al retroceder no cambia la anotación anterior.
