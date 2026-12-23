# Matricial de faltantes — por par, período y experimento

Respuesta a la instrucción de Dot (22 dic.): contrastar el inventario con las velas M15 ya autorizadas y con las fronteras H4 del plan; indicar exactamente qué falta por par, período y experimento, separando **lo que no existe** de **lo que no está disponible en esta copia**.

Criterio de estados:
- **Existe y ejecutado** — hay insumo y se ejecutó.
- **Existe, control ejecutado** — hay insumo y se ejecutó un control técnico/procedimiento, no el experimento histórico.
- **Existe, no ejecutado** — hay insumo suficiente y falta ejecución (o una decisión de diseño previa).
- **No existe** — no hay dato ni objeto en ninguna fuente autorizada leída.
- **No está en esta copia** — el dato puede existir fuera, pero no en los almacenes/entregas leídas.
- **Reservado** — existe en el paquete pero está cerrado por protocolo (2019–2023 y 2026).
- **Abstención** — falta una condición de independencia o una decisión que no corresponde al ejecutor.

## 1. Lo que se corrigió con esta revisión

El OHLC intradía **existía**. El paquete `Auditoria_OHLCV/ICT4_ForexClub_3pares_OHLCV_c6d92cdaf1a0.zip` contiene las tres capturas selladas y el CSV por par/marco. Para GBPUSD es la misma captura que V1 (`fxc-eaf1ada546c7db2051d54950429232caa40a452092c65aac7d83524fa2814619`, `OBSERVE_ONLY_NO_ORDER`): 74.593 M15, 18.650 H1, 4.665 H4 y 777 D1, con **0 diferencias de cierre** contra V1 por `open_broker_epoch`. V1 solo guarda `close`/`momentum` en `CANDLE`; el OHLC está en la exportación. Por tanto, la causa del bloqueo «no hay OHLC M15» quedó resuelta para GBPUSD 2024-2025 y se ejecutó C con ese insumo (§3d de la matriz).

Fronteras H4: existe una lista versionada `H4_SWING_2024_2025` (727 niveles, selo `acfee051024bd96dad934e0c1cf5e9c2ace2bdce8bebd6af635918daf40e0516`), usada por el censo F. Lo que **no** está documentado es la congelación **antes de leer** el desenlace H4: la lista se derivó de SWING sobre el período completo. Es una versión, no una prueba de congelación previa.

E2 (casilla 13): el diseño v3 se selló antes de calcular desenlaces (`f543dd0a…`) y se ejecutó el 22 dic.: 2.376 variantes / 594 zonas únicas, 547 evaluables / 47 excluidos, 9 parejas y decisión INCONCLUSA_POR_TAMANO_PILOTO (global +11,11 pp; IC95 −37,59 a 59,81; p=1,0; 9 << 193). La comparación histórica de 10–13 sigue inconclusa por tamaño y por las 3 parejas de diseño/replica; no falta dato, falta tamaño y una réplica independiente.

## 2. Por par y período

| Par | 2024 | 2025 | 2023 | 2026 |
|---|---|---|---|---|
| GBPUSD | OHLC M15/H1/H4/D1 existe y se usó para C (censo) | OHLC existe y se usó para C; resto histórico sin ejecutar | Reservado: existe en el paquete, no se usó | Reservado: existe en el paquete, no se usó |
| EUR/USD | OHLC existe en el paquete (captura `fxc-f0a0b17b…`); el almacén 234 cubre feb–mar 2024 y se usó en controles | OHLC existe; no se ejecutó experimento histórico | Reservado | Reservado |
| USDJPY | OHLC existe en el paquete; no se usó | OHLC existe; no se usó | Reservado | Reservado |

Nota: el paquete OHLCV incluye 2023 (860 M15) y 2026 (23.967 M15) para GBPUSD; ambos están en reserva y se excluyeron antes de interpretar precios. El universo usado en C es 2024-01-16 → 2025-12-31.

## 3. Por experimento

| Exp. | GBPUSD 2024-2025 | EUR/USD 2024-2025 | Estado / qué falta |
|---|---|---|---|
| C — primeras visitas | **Ejecutado como censo** (512 ventanas, 507 con primera visita, 486 empates, 11.226 entradas, 216.429 verificaciones) | Sin ejecutar (el almacén 234 es un control de continuidad, no primeras visitas) | Foto/orden intravela y replay continuo con foto: no ejecutados. No es falta de dato. |
| D — aporte de herramientas | V2 GBPUSD tiene nodos/enlaces de BOS/CHoCH/FVG/autoridad/interacción; controles D-H4 6/6 y E1 5/5 ejecutados | Almacén 234 con BOS/CHoCH/protecciones y FVG 0/0; control D 30/30 ejecutado | La vista del laboratorio con enlaces tipados y la ablación sobre las mismas velas no están en esta copia (0/12.448 filas V2 con grafo top-level). **No está en esta copia**, no «no existe». |
| E — FVG/Fibonacci | E1 5/5 ejecutado sobre V2 (2.376 zonas: 380 dentro, 884 solapada, 1.112 fuera). **E2 ejecutado como piloto** (v3 sellada antes de calcular desenlaces): 594 zonas / 547 evaluables / 9 parejas, INCONCLUSA_POR_TAMANO_PILOTO | E 16/16 ejecutado sobre EUR/USD H4; E2 con M15 real no ejecutado | E2 histórico: falta tamaño (193 por sentido y periodo) y una réplica independiente; con 9 parejas y 3 en diseño/replica no es concluyente. No falta dato. |
| F — censo M15→H4 | Censo operativo 24/24 (v1) y 32/32 (v2 con OHLC y selo de selección antes de desenlaces): 59.712 cruces, 37.236 confirmaciones, 22.111 regresos, 365 igualdades, recorrido OHLC 56.984/1.898/830, 29.223 episodios | Censo no ejecutado sobre EUR/USD | Para el histórico: F2 ya sella la selección antes de desenlaces y usa fronteras point-in-time, pero falta la terna H4 del plan y tick/foto. La lista existe y la congelación documentada sí existe en v2. |
| G — descubrimiento ciego | Paquete neutral de 10 casos (4 base + 6 espejos) existe, preflight PASS. **18 base no existen**; custodio independiente **no existe** | — | **No existe** la terna base 18 y **no existe** custodio con independencia efectiva. Abstención/pendiente. |
| H — autoridad H4 | V2 GBPUSD tiene 69 nacimientos, 114 extensiones, 157 V08; control H 14/14 y revisión focal ejecutada. **Candidato nuevo de desarrollo con procedencia: no existe** | Almacén 234 tiene 11 autoridades/5 episodios; control H 17/17 | **No existe** el candidato nuevo con procedencia documentada antes del seguimiento. Abstención; no se abre barrido masivo. |
| I — utilidad del contexto | Control I 4/4 técnico ejecutado sobre cierres V1 (3.082 parejas; réplica 2025 diff 2,83 pp; INCONCLUSO por magnitud) + I2 6/6 con OHLC M15 y pares congelados (recorrido 56.984/1.898/830; selo `55c88c23…`) | No ejecutado | El experimento histórico con OHLC y pares congelados está ejecutado como I2, pero la conclusión histórica sigue INCONCLUSO <20 pp y falta una réplica sin tocar para diseñar |

## 4. Separación explícita

- **No existe:** 18 escenarios base de G; custodio de claves independiente; candidato nuevo de desarrollo H con procedencia; terna H4 del plan y tick/foto para F (no el dato de fronteras; F2 sella la selección antes de desenlaces).
- **No está en esta copia:** la vista del laboratorio con enlaces tipados para la ablación de D; la foto de apertura/orden intravela para C y 20 (el OHLC sí está; la foto no).
- **Reservado:** 2019–2023 y 2026 en el paquete OHLCV y en el snapshot privado de D1 2012-2018.
- **Ejecutado sin permisos adicionales:** C (censo con OHLC), E2 (piloto emparejado con diseño v3 sellado) y F v2 (censo con OHLC y selo de selección antes de desenlaces). **Ejecutable con re-congelación/decisión:** F con la terna H4 del plan y tick/foto; I con OHLC y pares congelados.

## 5. Límites

Esta matriz describe insumos y ejecución, no resultados. No certifica H4, no acepta V01/V02/V08 y no abre reservas. La verificación de independencia sigue pendiente por no haber verificador ajeno a la construcción.