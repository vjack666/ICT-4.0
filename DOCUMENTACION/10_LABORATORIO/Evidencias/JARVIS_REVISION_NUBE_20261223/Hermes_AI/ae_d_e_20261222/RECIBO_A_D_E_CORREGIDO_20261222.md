# Recibo — A/D/E corregido y recuento (2026-12-22) · JARVIS · t_d759e58d

**Estado:** corrección de identidad/extremos ejecutada y verificada; recuento pareado ejecutado sobre el
subcuadro reproducible de 594 zonas. **Ablación histórica D/E completa: BLOQUEADA POR INSUMO
(no ejecutada).** No se marca como hecho lo que no se probó.

## 1. Identidad — corregida

- Original: `ae_zonas_20261222.jsonl`, 1.884 filas, 594 ids base. El agrupamiento por
  `nodo_proyeccion` con sufijo `:fvg:<ts>` duplicaba la misma zona en 1.290 filas.
- Regla aplicada: base = id quitando `:fvg:\d+$` (o normalizado si ya termina en `:fvg`);
  deduplicar por `(base, method)` conservando la fila de menor `cut` (nacimiento).
- Resultado: **594 filas**, 594 ids base distintos, **1.290 duplicados descartados**,
  0 empates de `min cut`, todas method A. Los 594 keys corregidos existen en el original;
  1.290 filas originales no están en el corregido. Todos los corregidos son la fila de `min cut`.
- Originales conservados: `ae_zonas_20261222.jsonl` SHA `0debe18920e8030ff4357e6a80ea135d56eef7b74c00d6af310516742bd1bea6`.
  Corregido SHA `52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838` (617.122 B).

## 2. Extremos — corregidos

- Regla: objetivo = `to` si existe en el grafo acumulado; si no, `target_object_id`.
  Causa del defecto: el script anterior miraba `target_object_id` (base de vela, no nodo),
  por lo que los 1.884 salieron `not_stored` aunque las 3 aristas de anclaje existieran.
- Resultado sobre las 594 filas: **1.890 aristas**, **1.269 before**, **621 tie**,
  **0 after**, **0 no_almacenado**.
- Por relación: `h4_zone_candle` tie 594; `h4_zone_first` before 594;
  `h4_zone_middle` before 594; `h4_zone_bos` tie 27; `h4_zone_end`/`h4_zone_leg`/
  `h4_zone_start` before 27 cada una.
- Por zona: 567 filas con 3 aristas (las 3 anclas); 27 filas con 7 (3 anclas + bos/end/leg/start).
  `essential` = 3 en 594/594; `non_essential` = 0 en 567 y 4 en 27; `other` = 0 en todas.
- **≥1 arista de anclaje por zona: 594/594**; 0 zonas sin ancla; 0 `no_almacenado` tras resolución.

## 3. Recuento pareado — control E2 v3 sellado, sin re-ejecutar E2

- Emparejamiento 1:1 por `zone_id == id base`: **594/594**; 0 faltantes, 0 extras, 0 duplicados.
- Control E2 v3 (`E2-V2-M15-20261222-v3`, sello `f543dd0afc8ce6c0af3d8359a01bbf3a4fed10f70c98956672a7d9a67e9a1fb9`):
  594 episodios, **547 evaluables**, **47 excluidos**, **9 parejas**.
- Excluidos: IGUALDAD_BORDE 8, LADO_INCIERTO 27, SIN_VISITA_BLOQUE 11, CENSURADO_HUECO 1 = 47.
- Desenlaces: REACCION 408, TRAVESIA_INMEDIATA 57, TRAVESIA 42, PERMANENCIA 40,
  IGUALDAD_BORDE 8, LADO_INCIERTO 27, SIN_VISITA_BLOQUE 11, CENSURADO_HUECO 1.
- Diferencia frente al control: cohorte 0, duplicados 0, faltantes 0.
  Evaluables/excluidos/parejas **no se recalculan** (E2 no se repite); el control aporta 547/47/9.
  No se recalcularon desenlaces ni parejas.

## 4. Ablación del subcuadro reproducible (594 zonas × 3 anclas)

- Completo: 594 zonas con ≥1 ancla.
- Quitar `h4_zone_candle`: 594 (quedan first+middle).
- Quitar `h4_zone_first`: 594 (quedan candle+middle).
- Quitar `h4_zone_middle`: 594 (quedan candle+first).
- Quitar cualquier dos: 594 (queda una).
- Quitar las tres: 0.
- No esenciales (`bos`/`end`/`leg`/`start`): 594 (no afectan la condición de ancla).
- Lectura: cada ancla individual es redundante si las otras dos existen; el conjunto de tres
  es necesario. **No es una ablación histórica de BOS/CHoCH/interacción/fractal.**

## 5. Bloqueo exacto de la ablación histórica D/E completa

No está en la copia:

1. Paquete congelado de extremos para la ablación histórica D/E.
2. Casos H4 con referencia para la ablación BOS/CHoCH (no locales con grafo).
3. Decisión escrita de responsable/Dot para el histórico (la proyección es dashboard, no resultado histórico).

El grafo sí es accesible: `delta.nodes` en las 12.448 filas y `delta.edges` en 10.755;
replay SHA `0b26333e4cf4ca344cc4281edc210c9d76d04ccdd2d599373dab05b1deb7100f`,
64.816.745 B. **El bloqueo no es el grafo**, sino el paquete congelado de extremos y los
casos H4 con referencia.

Referencias: `02_matriz_26_casillas.md` §4 casillas 7–8 y §13.1;
`11_d_vista_20261222.md` §5; `10_triage_hermes_20261222.md` §2.2/§3.

Control D-H4 sellado: `control_d_gbp_v2.json`, SHA `e87d36426b5d98e7610a0c7e948c4714f31bd3be1bdc7032edbd8786d1570721`,
**PASS 6/6** (BOS 342/342, CHoCH 127/127, FVG vela 7.536/7.536, FVG anterior/primera
7.536/7.536, FVG tramos 2.376/2.376, autoridad previa 501/501). Su ablación incluye
`h4_zone_candle/first/middle/previous/bos` y `h4_target/leg/crossing_candle`/protecciones.
Es control técnico sobre la proyección completa (7.536 nodos FVG / 2.376 zonas), **no** la
ablación histórica sobre las mismas velas.

## 6. Límites

- La proyección es dashboard, no un resultado histórico D/E; los vínculos se leen del corte de nacimiento.
- No se certifica H4 ni se aceptan V01/V02/V08; no se atribuye independencia.
- E2 no se re-ejecuta: 547/47 y 9 parejas son el control histórico ya sellado.
- Un empate temporal no prueba precedencia.
- El recuento es válido para el subcuadro reproducible; la ablación histórica D/E completa
  queda bloqueada por insumo, no por el grafo.

## 7. Archivos y huellas

- `ae_d_e_20261222/ae_zonas_20261222_corrigido.jsonl` — 594 filas, SHA `52fac2303652e79604b9e24ef2507927be92a85699da95c2e27cdf4bfcca6838`.
- `ae_d_e_20261222/ae_extremos_manifiesto_20261222_corrigido.json` — SHA `1621ae22a3d3ba338353a3ab0fde196d7fb555c599bfa37b1a4e17c518bd6149`.
- `Hermes_AI/scripts/ae_manifiesto_corrigido.py` — SHA `25bf3be06d09170be0e4581043b7973e30bdfd64bc668d8399bba42fde1de89e`.
- Originales sin tocar: `ae_zonas_20261222.jsonl` (SHA `0debe189…`), `ae_extremos_manifiesto_20261222.json`.

## 8. Reproducción

Desde `Hermes_AI/`: `python3 scripts/ae_manifiesto_corrigido.py`.
Verifica las SHAs de entrada, 1.884→594, 1.290 duplicados, 0 `no_almacenado`,
594/594/594 de las 3 relaciones, 594/547/47/9 en el pareado con el control E2 v3,
y el subcuadro de ablación (594 / 594 / 594 / 594 / 0 / 594).