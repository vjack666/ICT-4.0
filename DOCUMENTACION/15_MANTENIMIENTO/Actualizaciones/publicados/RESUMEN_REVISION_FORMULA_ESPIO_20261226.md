# Resumen saneado — revisión de la nueva fórmula causal del Espía (doble impulso y pivote dinámico)

**Tarjeta:** `t_22950a2b`  
**Fecha:** 2026-12-26  
**Alcance:** revisión crítica de la fórmula y del código original, sin ejecutar el motor ni tocar producción, D1, H1, reservas ni datos originales. Entrega un diseño falsable acotado para Director/Argos. No hay certificación H4/PASS/G.

## 1. Insumos y trazabilidad

Se revisó únicamente el complemento original nuevo de GPT-6.2 Astra medio (chat temporal), preservado en el laboratorio privado. No se repitió el piloto inicial `t_6da7330e/run147`, ni C24, ni H run146, ni el G formal.

| Archivo | Bytes | SHA-256 |
|---|---:|---|
| `PILOTO_REAL_DICTAMEN_COMPLEMENTARIO_FORMULA_20261226.md` | 44,404 | `be00242d88cf89c691c13839a248cdbf9ba9fab376b77d1e393242dc3ed03e04` |
| `dictamen_transferencia_causal.json` | 2,682,718 | `3d2912705002019d9b66185da5265fa727e88c541e1d5895962ca652dcae96ed` |
| `transferencia_causal.py` | 32,168 | `3f25f96a2830d02aa2318bfce9be1d371ec9fc900b759be4d717d0c0b13d12d9` |
| matriz de los 18 casos (CSV) | 17,109 | `1cf2c52dbc251ad8da8896ee11321b922b800f5abe7d36486bbcb7146416bd1f` |
| `sinteticos_OHLC.csv` | 30,577 | `2ba2a018855c6f5dfc911d8cc6d2082bd7e1c55f814d6a84d355bd5f21948125` |

Los ocho archivos del `RECIBO_SHA256_ORIGINAL.json` fueron verificados byte a byte. El JSON declara 18 casos reales × 97 velas = 1,746 velas reales; 3 sintéticos y 257 velas OHLC; 2,003 prefijos recomputados; 3 estados por prefijo = 6,009 productos.

## 2. Seguridad estática y reproducción

La herramienta compila y no contiene red, `subprocess`, `os.system`, `eval` ni `exec`; sus únicas escrituras son salidas bajo `--out`. Se ejecutó sobre copia con la entrada original: 2,003 prefijos recomputados, 0 transferencias externas robustas reales y SHA-256 de los tres productos idénticos a los originales (dictamen `3d291270…`, matriz `1cf2c52d…`, sintéticos `2ba2a018…`). La sensibilidad ya reportada (k4/k5/k6 y d1.5/d2/d3) dio las mismas bases y 0 transferencias. Esto es reproducción de la herramienta congelada sobre la misma entrada, no validación empírica ni ejecución de nuevas historias.

## 3. Resultados y sensibilidad al pivote

- 18 casos × 97 velas = 1,746 velas reales; **0/18** transferencias externas robustas en V97.
- 77 eventos donde el frontier elegido no es el extremo mismo-lado (k2 41, k5 20, dinámica 16).
- El caso sintético positivo (`S_POSITIVO`) es robusto en V107 con la regla de pivote último, pero **0 robustos** con selección extrema: las tres escalas terminan en `PERDIDA_SIN_REEMPLAZO` con autoridad 58 y pérdida 73. El evento de V73 usa un pivot menor que el extremo genealógico; el positivo depende del pivote último, no es robusto a la semántica genealógica.
- En el caso de autoridad interna alcista en V97: la regla original acredita autoridad en 97; la selección extrema la convierte en revalidación provisional (autoridad 53, candidata 75, pérdida 70). La autoridad de V97 usa un frontier menor que el máximo histórico relevante; el propio dictamen nota que falta superar ese máximo.
- En el caso de transferencia interna V83/pérdida V90, la transferencia y la pérdida son estables ante el diagnóstico extremo (autoridad 83/88, pérdida 90).
- Los casos de candidato provisional en k5 y en dinámica desaparecen en el diagnóstico extremo; el caso de candidato dinámico cambia de V70 a V77 manteniendo autoridad y pérdida. Estos resultados son sensibles al pivote.
- Los 18 casos reales tienen 0 robustos tanto en el original como en el diagnóstico extremo. El nulo 0/18 es robusto a esta semántica de pivote, pero no prueba ausencia de efecto ni se extrapola.

Por qué un segundo impulso puede sobre-restringir: la regla exige pérdida de la autoridad anterior por cierre y un segundo impulso opuesto con frontier/protector mejorados; si la primera evidencia es válida y el protector ya está mejorado, el segundo impulso puede no aparecer y la regla rechaza una transferencia válida. Al contrario, el segundo impulso puede ser un swing menor que cumple las condiciones formales pero no es el nivel genealógicamente relevante. El diseño debe probar un impulso vs dos impulsos y la regla de pivote con pre-registro.

## 4. Sintético vs empírico; dos métodos, una OHLC

`S_POSITIVO` es una serie sintética de 107 velas: demuestra que la fórmula puede encenderse bajo condiciones controladas, no validación empírica. Los controles sintéticos no producen transferencia robusta. Los 18 casos reales son datos H4 empíricos, pero 0/18 robustos; la muestra es de desarrollo, no aleatoria, y 97 velas por caso no equivalen a un ensayo nuevo. La prueba de censura del anexo tercero (historia completa vs ventana, reinicio, inicio tardío, inicio tras establecimiento) usa la misma OHLC sintética con distintos puntos de inicio/memoria; reproduce efecto de censura/inicio, no evidencia histórica.

k5 y dinámica son dos algoritmos deterministas sobre la misma OHLC. Su coincidencia es consistencia interna, no evidencia externa independiente. La historia completa, la ventana, el reinicio y el inicio tardío comparten la misma OHLC; las diferencias son memoria/censura/inicio, no fuentes independientes. Solo datos independientes, pre-registro y evaluación ciega podrían aportar evidencia externa; aquí no la hay.

## 5. Comparación con MSG V2 / V01 / V02 / V08

- **MSG V2 (234 cortes EUR/USD H4):** SHA `fc9406ab49071be37ffca492a518d1f7b90b660edd32acd33409e826e4577da5`; 234 frames; 807 nodos; 1,630 ocurrencias de enlaces (1,389 únicas), todos H4→H4; 0 extremos faltantes, 0 unresolved, 11 null explícitos, 0 errores causales; 0 GBPUSD y 0 testigo H1; 57/57 PASS. La auditoría directa de Dot confirmó 61 fractales confirmados, 32 H4_READING, 11 H4_AUTHORITY, 31 `h4_state_previous`, 38 `h4_previous_authority`, 38 `h4_previous_protection`, 0 unresolved y 0 nodos futuros; reproducción independiente del fold H4_READING (no detector) 234/234 en lotes 1/17/97/113 con estado serializado. Es un grafo estructural EUR/USD 2024, no el histórico de los 18 casos; sus 11 autoridades son eventos estructurales, no transferencias externas.
- **MSG V1 (GBP/USD):** 296,315 eventos; 0 enlaces padre tipados entre marcos; 36,411 con parent_id intra-marco; contexto por snapshot, no aristas persistentes. La V2 GBP/USD es una proyección de dashboard de 12,448 frames con 0 nodos/enlaces. No hay cadena D1→H4→H1→M15 demostrada.
- **V01/V02/V08:** V01 nacimiento alcista sin autoridad anterior; V02 nacimiento bajista sin autoridad anterior; V08 concesión opuesta posterior por evidencia nueva y fecha propia. En el foco: la autoridad interna alcista V97 original es un nacimiento tipo V01, y el extremo la convierte en revalidación provisional; la transferencia interna V83 es tipo V08 y es estable ante el extremo, pero pierde en V90; los candidatos provisional de k5/dinámica no son concesiones V08 completas y son sensibles al pivote. No hay V02 completo ni V08 externo robusto.
- La comparación es conceptual/auditual, no numérica: la fórmula nueva no reemplaza MSG V2/V01/V02/V08. El grafo de 234 cortes sirve como testigo de reconstrucción/arquitectura, no como los datos de los 18 casos. No hay equivalencia numérica ni aceptación de V01/V02/V08.

## 6. Memoria y replay: contratos reutilizables

Se reutiliza el grafo MSG V2 existente y `proyectar_msg_v2.py` L581–623 (`persist_frames`, `reconstruct`, `fold_h4_readings`), el esquema `MSG_V2`, el ciclo de vida `ACQUIRED/AUTHORITY_UNKNOWN/SUSPENDED/RESUMED/REPLACED/INVALIDATED` y las relaciones de leg/protector/frontera/causa/estado. La auditoría de Dot encontró: `proyectar_msg_v2.py` L581–623 reconstruye y dobla H4_READING en lotes; `grafo_estructural_msg.py` L178–218 persiste eventos/`as_of` pero rechaza historiales entrantes distintos del original; `replay_fractal_h4.py` L19–27 inicializa `pending/recent/previous` al invocar `trajectory` y no recibe checkpoint, por lo que no demuestra reanudación del detector con solo velas nuevas. Hasta acreditar equivalencia, se procesa historia continua y solo se dividen las vistas, no el detector.

Adaptación mínima, si el grafo no almacena un dato necesario: metadatos opcionales y una tabla de checkpoints dentro del mismo almacén MSG V2 (`stream_id`, `case_id`, `n_global`, tiempos de apertura/cierre, `gap_kind`, `data_role`, `price_basis`, SHA de fuente, `known_at/available_at`, `checkpoint_id`, `schema_version`; y estado completo: IDs, candidatos pendientes, buffer/umbral, barra anterior, protector/frontera, impulso/autoridad, tiempos, huellas). No se inventan historias ni se modifican IDs/enlaces existentes; si un dato no se puede almacenar, se marca indisponible y se abstiene. La prueba es continua vs lotes/reinicio/checkpoint y empate negativo de disponibilidad exactamente en apertura. No se crea otro grafo/motor/base; Graphify es índice, no almacen de mercado; Engram no es estado de mercado.

## 7. Diseño falsable acotado (detalle en diseño privado)

Se propone un ensayo de 18 casos con 500 velas previas y 300 posteriores (897 por R; 16,146 filas máx), identidades estables, precio relativo común, reloj, metadatos de disponibilidad y gaps, y brazos A (prefijo original), B (contexto previo, con B(t)=C(t) en pasado común), C (seguimiento continuo) y D (sin historia). Incluye checkpoints equivalentes, lotes 1/17/97/113 y 500/300, reinicio, empate negativo en apertura y sensibilidad 97/200/500/1000/2000. La fórmula queda congelada; no se ejecutan historias adicionales ni se abren reservas; no se toca motor, D1, H1, producción ni datos originales. El resultado se reporta por brazo/caso, sintético vs empírico, con abstención si falta metadata/disponibilidad; ningún resultado equivale a certificación H4/PASS/G.

## 8. Límites y no-afirmaciones

No hay H4, PASS_GLOBAL, certificación G, aceptación de V01/V02/V08 ni unificación C78. La auditoría del grafo verifica reconstrucción persistida, no autoridad real. Las 6,009 comparaciones de prefijos reportadas por el dictamen no están verificadas independientemente por Dot; la reproducción aquí confirma la herramienta congelada sobre la misma entrada, no la validación de las 6,009. El positivo sintético no es evidencia empírica y depende del pivote último. Los 0/18 reales no prueban ausencia de efecto ni se extrapolan a producción, otros símbolos/temporalidades o datos futuros. No se abrieron reservas, no se ejecutaron historias adicionales, no se modificaron datos originales, motor, D1, H1 ni producción, y no se creó otro grafo/motor/base de memoria.

**Estado:** revisión y diseño privados; resumen público saneado. Verificación independiente pendiente en relevo Argos, sin repetir la auditoría H ni reejecutar el motor. No se declara certificación.