# Auditoría de bases históricas para ICT 4.0

**Fecha:** 17 de diciembre de 2026 · **Estado:** selección descargada como referencia inactiva.

## Qué se revisó

Se contrastó el inventario accesible de repositorios de GitHub del propietario, y se auditaron las cinco familias directamente ligadas a ICT. El [inventario](INVENTARIO_GITHUB_ICT4.json) registra, para cada rama encontrada, SHA, fecha, puntas por delante/detrás de main y relación con main. La clasificación cubre las ramas visibles y los árboles de las ramas principales; la lectura detallada se concentró en los contratos, componentes y ramas con aporte concreto a esta migración. No certifica que cada rama funcione ni que GitHub conserve ramas borradas o cambios que solo existían en otra máquina.

**Resultado del inventario:** 5 repositorios, 93 ramas visibles y 9.209 rutas versionadas en sus ramas principales. Se descargaron 55 archivos seleccionados.

| Repositorio | Ramas | Rutas en main | Revisión main |
| --- | ---: | ---: | --- |
| SMC3.0 | 39 | 6950 | [`e170b53f3c`](https://github.com/vjack666/SMC3.0/tree/e170b53f3cdef8b172b8459d78844b4636304152) |
| ict2.0 | 42 | 483 | [`f453bf2a9d`](https://github.com/vjack666/ict2.0/tree/f453bf2a9d35997cec774048a7ead25237399ac9) |
| SMC-SYSTEMS | 9 | 819 | [`a546fc218d`](https://github.com/vjack666/SMC-SYSTEMS/tree/a546fc218dde32689910abb7584c6964a37bf15f) |
| SENTINEL_ICT_ANALYZER | 2 | 368 | [`2e49f72cdb`](https://github.com/vjack666/SENTINEL_ICT_ANALYZER/tree/2e49f72cdbb3959ef0fb2c1f681c107bb68f7d61) |
| ict-engine-v6.0-enterprise-sic | 1 | 589 | [`e3b6555bc6`](https://github.com/vjack666/ict-engine-v6.0-enterprise-sic/tree/e3b6555bc643bc25f8fe85fc9375fb66e7853c3c) |

Los [originales descargados](CATALOGO_FUENTES_MIGRADAS.md) conservan el blob exacto. El [manifiesto](MANIFIESTO_BASE_ICT4.json) guarda origen, SHA completo, blob, tamaño, hash SHA-256, destino e importaciones conocidas. Los archivos `.ref` no se importan, no se cargan y no se ejecutan. Las referencias que mencionan M5/M1 están marcadas para no trasladar esos caminos a ICT 4.0.

## Secuencia de incorporación

| Paso de la estructura actual | Qué se rescató | Condición para promoverlo |
| --- | --- | --- |
| 00 Dirección / 02 Infraestructura | Criterios históricos de preservación, integración y certificación; no lanzadores antiguos. | Mantener `main`, ejecución local y modo sin órdenes. No adoptar tareas, servicios ni cuentas antiguos. |
| 03 Datos de mercado | Rutas por proveedor, catálogo, lectura, reloj UTC, cortes/DST y validación de ICT 3.0. | Probar la vela exacta y el mismo origen: 31 MT5, Brent/WTI Dukascopy. Si un instrumento falla, aislarlo y conservar el parcial. |
| 04 Motor técnico | BOS, CHoCH, FVG, bloques de órdenes, liquidez, POI, invalidación y rango de ICT 2.0; diccionario de ICT 3.0. | Pasar causalidad por prefijo y D1/H4/H1/M15 sin información futura. Ninguna etiqueta del motor equivale a una entrada ejecutada. |
| 04 Gráficos / 03 Snapshots | Exportador y renderizador OHLC del candidato de ICT 3.0, no el exportador compacto de main como prueba visual. | EUR/USD, una captura y cuatro marcos: conservar mismo ID, corte, proveedor y huella de filas que recibió el motor, que exportó el snapshot y que dibujó el gráfico. Si falta un insumo, queda pendiente. |
| 05 Macro / 06 Producción | No se trasplantó un calendario pasado ni un motor que ejecute órdenes. La ficha técnica que ya tiene ICT 4.0 sigue como base. | Integrar únicamente noticias de fuente oficial a su hora real, sin contaminar el corte técnico. |
| 07–09 Estrategias, riesgo y ejecución | Se conservan conceptos observacionales de contexto e invalidación. No se copió ejecución, grid, asesores de MT5, cuentas, API de agentes ni operación demo. | Simulación de papel aislada; toda promoción exige sus propios contratos y pruebas. |
| 10–11 Laboratorio y calidad | Casos sintéticos y método de replay causal de SMC-SYSTEMS, pruebas de los módulos principales y criterios de Sentinel/V6. | Comparar ejecución incremental con lectura por prefijo; no importar históricos pesados, P&L ni resultados antiguos como si fueran pruebas del 4.0. |
| 12–15 Memoria, reportes, panel y mantenimiento | Índice, manifiesto, reglas de versión y mapa de trazabilidad. | Solo avanzar el estado con evidencia de esta versión. No reactivar paneles, servidores ni horarios de ICT 3.0. |

## Decisiones y exclusiones

- **Primera base:** ICT 3.0 main para entrada y control de calidad, ICT 2.0 main para reglas. El complemento PDH/PDL y el candidato OHLC están en ramas aparte y se mantienen como referencias, no como cambios fusionados.
- **SMC-SYSTEMS** aporta método de prueba, no un segundo motor operativo. **Sentinel** y **Enterprise V6** aportan criterios de calidad y observabilidad, no el runtime. **grid-v2.0** y **grid-avanzado** se descartaron por su propósito de ejecución automática; **SENTINEL_GRID_SYSTEM** quedó fuera por alcance Grid, sin acreditarle una base ICT (la ruta README consultada no estaba disponible). Quotex, Pocket, DICOM y el scanner social permanecen separados.
- **No trasladado:** datasets, credenciales, archivos de cuenta, logs crudos, resultados de operaciones, binarios, modelos, infraestructura de pago y datos rescatados sin procedencia. Los SHA de las ramas se registran como inventario; no se reconstituyen ramas borradas.
- **Puerta de entrada:** empezar por EUR/USD con velas cerradas y una identidad de captura. No hace falta que lleguen los 33 para probar esa paridad de un instrumento, y el caso no acredita la certificación de sesiones ni la operación del resto.

## Pruebas reproducidas en Eva, sin arrancar ICT 3.0

- **ICT 4.0:** pasaron 24 pruebas, incluidas ubicación documental, links, identidad Git y SHA-256 de las 55 referencias.
- **ICT 2.0 en laboratorio:** pasaron 19 casos sintéticos de FVG, bloques de órdenes, relaciones e identidad causal. Se montó temporalmente solo el conjunto requerido, desde los blobs registrados. Reproducción explícita: `.\.venv\Scripts\python.exe -I -B .\11_CALIDAD_AUDITORIA\Pruebas_Integracion\reproducir_ict2_puro.py` desde la raíz.
- **Compatibilidad de admisión:** el piloto de ICT 4.0 releyó los archivos locales existentes de Londres y Nueva York del 17-dic: 31/33 y 206 archivos verificados en cada corte, sin órdenes ni captura nueva.
- **Todavía no verificado:** una comparación en vivo de filas OHLC entre motor, exportación y gráfico. No se ha activado ninguna fuente descargada, ni se ha publicado o desplegado este paquete.
