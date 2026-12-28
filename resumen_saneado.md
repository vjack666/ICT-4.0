# Resumen saneado – cierre documental A-I (ICT4)

## Objetivo

Publicar un único resumen agregado y con límites, sin datos crudos ni reservas, para la tarea ICT4 | Cierre documental A-I + publicación con gate ACCEPTED_LIMITED.

## Hechos verificados

- **t_e5ad7464** (ACCEPTED_LIMITED): 12 documentos MATCH SHA/bytes. Núcleos: C 10072/743/12445/12447; D 9858/701/12124/12124; cortes 1/17/97/113/376; reanudación 3112; gaps 96/100h; no-state; futuros 0; SHA/0 escrituras.

- **Límites declarados**: C vs autoridad C 8/10/7; cross-method NO EXACTA; tie/jump C/D NO PROBADO.

- **t_a091c2ca** (ACEPTADO_LIMITED): auditoría independiente de tres salidas (t_b759730f, t_ccaa1ae4, t_74041780). Recibos/IDs/SHA verificados por canal autorizado. Descomposición coherente: 12430 exactos, 12437 intersección, 12445 paquete, 12447 autoridad, 12455 unión. 10/25 filas clasificadas a nivel identificador, 15 UNVERIFIED. 1 discrepancia documental explicada (M25 wording residual). Sin H4/PASS_GLOBAL/G.

## Brechas de evidencia (no probadas)

1. Salida `.out` de D tie/jump no incluido.
2. V97/300 no aparece en outputs.
3. Desglose “resto 12440/12447” no capturado.

## Estado del gate

- `t_a091c2ca` dictamina ACEPTADO_LIMITED (comentario Dot, run203, 19 documentos catalogados, 1 discrepancia M25).
- `t_e5ad7464` es ACCEPTED_LIMITED (auditoría del recibo C/D resume 20261227).

Por tanto, gate se satisface y se procede a publicación en rama `docs/plan-y-traspaso-ia`.

No se incluyen precios por caso, OHLC/tick crudos, IDs R01–R18, rutas personales, credenciales, material de terceros ni datos reservados.
