# Plan de ejecución: replay de la memoria del mercado ICT 4.0

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

Objetivo: reconstruir qué sabía el sistema en cada cierre, qué objetos y expectativas seguían abiertos y por qué cambió la lectura. Alcance técnico: D1/H4/H1/M15, laboratorio aislado, sin órdenes, sin credenciales ni histórico de bróker subido a Sites.

Seguimiento de la fase 8: [checklist operativo](CHECKLIST_OPERATIVO_FASE8.md) y [definiciones](DEFINICIONES_FASE8.md).

## Contrato de historia

Cada evento conserva instrumento, marco, identidad, origen, primer cierre observable, ID del objeto padre cuando existe y apertura de la vela fuente. El manifiesto conserva revisión, hashes de las cuatro series y hash de los eventos en orden. Toda hora se etiqueta como reloj del bróker; no se reconstruye UTC histórico por suposición. El ID está versionado por proveedor, símbolo, marco, tipo y origen, sin depender del ordinal de visualización. Aun con ID estable, no se presume que dos cuentas o proveedores sean la misma serie.

SQLite almacena eventos anexables durante la construcción y bloquea altas, ediciones y bajas por las rutas normales una vez sellado. Los puntos de restauración están separados, con su propio hash. En cierres simultáneos se aplica D1 → H4 → H1 → M15, sin consumir cierres superiores que aún no estaban disponibles. El navegador recibe ventanas locales; nunca calcula las señales. [Event Sourcing de Microsoft](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) y la [documentación de TradingView sobre repintado](https://www.tradingview.com/pine-script-docs/concepts/repainting/) se usaron como referencias, no como dependencias.

La estructura observada se deriva de la variante D. El impulso es una descripción separada: media de hasta tres cambios porcentuales entre cierres consecutivos; no es un filtro de entrada ni se calcula atravesando huecos. Los FVG mantienen identidad en toque, mitad, llenado e invalidación; las zonas siguen en la bitácora aunque ya no estén activas. OB reutiliza en laboratorio la regla ICT2 de vela previa opuesta con cuerpo ≥60% y cierre fuera del extremo en la siguiente vela. Liquidez usa el último swing confirmado por lado (BSL/SSL), separa mecha con retorno de nivel tomado y clasifica saltos como no verificados. FVG y OB activos son POI del mismo objeto, no copias. El escenario BOS→FVG→retorno→resolución conserva su zona original una vez vinculada y el contexto superior conocido al nacer. No se declara una expectativa autónoma de entrada.

## Matriz de las 13 fases

| Fase | Estado de este alcance | Evidencia / siguiente criterio |
| --- | --- | --- |
| 1. Auditar anteriores | Verificado para las piezas usadas | ICT2: objeto causal, OB y liquidez. ICT3: cortes y recibos. SMC-SYSTEMS: un consumidor de la secuencia, sin duplicar motor ni reintroducir M5/M1. |
| 2. Certificar OHLC | Parcial | Tres capturas selladas ForexClub, hashes y velas cerradas. Los huecos no bloquean los pares en observación; quedan como avisos y no se certifican como calendario oficial. |
| 3. Geometría | Implementada en laboratorio | Punto para extremo; línea BOS/CHoCH/BSL/SSL; rectángulo FVG/OB. Misma escala de precios que la vela. |
| 4. Reglas | Implementadas en laboratorio | Reutiliza D y el verificador de secuencias; OB/BSL/SSL son reglas explícitas bajo observación, no aprobadas para estrategia. |
| 5. Registro | Implementado | Eventos sellados, hash de orden, identidad y procedencia. |
| 6. Memoria | Implementada | Estado individual por símbolo y marco, zonas activas separadas de historia permanente, instantáneas para restauración. |
| 7. Replay multitemporal | Implementado en ventanas | Reloj M15 y cuatro vistas cerradas al mismo corte; no simula velas superiores abiertas. El almacén conserva el histórico completo. |
| 8. Expectativas | Verificado en laboratorio (3 pares) | Zona H4 con identidad estable, toque H1 y resolución M15. Nueve prefijos, tres reinicios y ficha diaria local; sin promover a producción. |
| 9. Visualizador | Implementado en laboratorio | Pestaña Memoria, cuatro marcos, historia de cierre, objetos y Play/Pausa con 1×/2×/4×. |
| 10. Certificar replay | Parcial | Comprobaciones de causalidad, identidad y restauración en la cohorte del piloto. Queda la certificación integral de huecos, ventanas nuevas y revisión independiente. |
| 11. Laboratorio de estrategias | Diagnóstico versionado | Receta 1.0.0 que consume eventos sellados; compara resultados por marco y tramo histórico sin duplicar reglas ni simular operaciones. |
| 12. Certificar backtests | No certificado | No se declara P/L ni ventaja sin reglas congeladas, costos verificables y una muestra posterior no usada para diseñar. |
| 13. Fábrica de bots | Receta pasiva, no bot operativo | Empaque versionado de la hipótesis y recibo con revisión y sellos. El contrato declara capacidad de ejecución deshabilitada; no conecta órdenes. |

## Cómo abrirlo

`construir_memoria.py <velas.json> --desde 2025-06-05 --ventana 320` construye y verifica. Selecciona el `*-estacion.json` de `Backtesting/Local/Memoria` en la pestaña **Memoria**. Para otra ventana, usa `--almacen-existente <archivo.sqlite3>` con la misma captura y otra fecha. Los archivos de velas, la base y las estaciones se quedan en Eva.

## Receta de investigación

`investigar_escenarios.py <uno o más almacenes .sqlite3>` consume la misma secuencia sellada; no vuelve a detectar señales. Registra la receta, versión, revisión del código, sellos de entradas, reparto temporal y resultados por marco. Repite cada informe por segunda vez. Los resultados que empiezan antes de la separación y se resuelven después se excluyen del tramo inicial. La muestra posterior ya fue observada y **no es una prueba ciega**. El recibo es reproducible por conteos; no estima rentabilidad.

Verificación visual: la estación mostraba el FVG de EUR/USD de las 00:15 (reloj del bróker). Al volver a las 00:00, su historial quedó vacío. Al avanzar una vela volvió a aparecer, sin adelantar información.

## Evidencia de la corrida sellada

| Par | Eventos | Instantáneas de restauración | Cortes contra prefijo | Restauraciones verificadas |
| --- | ---: | ---: | ---: | ---: |
| EURUSD | 297097 | 145 | 3 | 4 |
| GBPUSD | 296315 | 145 | 3 | 4 |
| USDJPY | 300921 | 147 | 3 | 4 |
| Total | 894333 | 437 | 9 | 12 |

Motor de laboratorio revisado en `db0fff9`. Los eventos incluyen velas, objetos, cambios y escenarios; no equivalen a operaciones. El replay visual abre una ventana de 320 cierres M15 por archivo de estación. Para explorar otra fecha se exporta una nueva ventana del almacén sellado; la pestaña Película conserva el recorrido de velas de tres años.
