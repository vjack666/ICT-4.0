# Criterios de cierre: histórico y observación futura ICT4

Resultado del piloto ForexClub demo: 296040 filas selladas de EURUSD, GBPUSD y USDJPY en D1, H4, H1 y M15. Se aceptaron **293974 para uso interno por tramos**. Las **2066 restantes** quedan apartadas: 1948 fronteras temporales sin calendario acreditado y 118 marcos superiores cuyo M15 subyacente falta o no cierra en el borde exacto. Cuando se reconstruyó completamente un OHLC superior con M15, no hubo diferencias de OHLC. Las filas apartadas no se corrigen, se rellenan ni se declaran inservibles para todos los usos; se preserva su fuente.

De las 1948 fronteras, 1926 coinciden exactamente en los tres pares (no son 1926 incidentes independientes: se cuentan por par y marco). La coincidencia apoya la hipótesis de cierre de mercado, pero **no lo demuestra**. Se reconsultaron por separado los otros 22 saltos M15 en la misma cuenta ForexClub demo. Coincidieron las velas de ambos bordes y ninguno devolvió velas intermedias. No se encontró evidencia de pérdida en el exportador local por esos saltos. El motivo sigue sin acreditarse.

## Qué falta y cómo se resuelve

| Puerta | Por qué no quedó cerrada | Próximo paso y criterio |
| --- | --- | --- |
| Calendario del histórico | [SymbolInfoSessionTrade](https://www.mql5.com/en/docs/marketinformation/symbolinfosessiontrade) recibe día de la semana, no fecha histórica. Un horario actual o un aviso de otra cuenta no prueba los bordes del archivo. | Conseguir registro fechado de sesiones y excepciones del mismo servidor ForexClub-MT5 Demo y de los símbolos, con evidencia enlazada por hash. Solo entonces atribuir cada salto a cierre documentado o datos faltantes. Si no existe, mantener esos intervalos fuera de certificación y continuar el replay con avisos. |
| Prueba futura del patrón observado | Los tres años se consultaron y se usaron al diseñar reglas; no son un conjunto ciego. | Congelar receta, archivos del motor, hashes de la historia y fecha de preregistro. Releer después del corte la misma fuente y validar que la historia previa siga idéntica. Al menos cinco fechas comunes con 32 velas M15 verificables por día y 30 casos resueltos en total, excluidos los que quedan sin evidencia. No ajustar reglas al mirar el resultado. |
| Certificación de estrategia y bots | La receta mide secuencias, no una operación; faltan criterios aprobados de ejecución simulada, costos y riesgo. | Definirlos y sellarlos antes de observar una nueva muestra; medir aunque el resultado sea desfavorable. Se mantiene OBSERVE_ONLY_NO_ORDER. |

## Excepción: usar los pares aunque haya huecos

El calendario condiciona la **certificación**, no el **replay de observación**. Se conservan y reproducen todas las velas que el proveedor sí entregó, incluidas las de borde, respetando cuándo se pudieron conocer. Un salto queda como aviso/error de cobertura con par, marco y límites del intervalo en reloj del bróker. Si no hay prueba de su causa, el aviso no acusa al bróker ni llama al salto un cierre de mercado. No se rellenan velas. Los casos que necesitan mirar a través del hueco no se confirman; los casos nuevos con velas suficientes se evalúan sin esperar la reparación.

`observar_con_avisos.py --par <velas.json> <almacén.sqlite3>` (repite `--par` para comparar los pares) verifica el replay contra todas las filas y el hash de su registro. Genera un recibo separado `replay-con-avisos-*.json` en `Local/Memoria/Certificacion`: velas observables, bordes sin acreditar, avisos, y resultados de los casos nuevos por marco. No cambia las fuentes, la lógica congelada ni la fecha del ensayo futuro.

## Herramientas

`certificar_memoria.py <tres velas.json> --congelar` guarda el inventario por tramo (IDs y hashes reproducibles) y el protocolo futuro. `releer_huecos_cortos.py <tramos...json>` consulta solo los saltos M15 no comunes, comprueba ambos extremos y guarda cualquier evento de recuperación aparte sin tocar la captura original. `certificar_memoria.py <velas futuras.json> --almacen <base nueva.sqlite3> --evaluar <congelado...json>` verifica receta, hashes, continuidad del tramo base, no mezclas de cuenta y que la vela de inicio sea posterior al preregistro. La guarda conservadora de +3 h evita convertir etiquetas del bróker en UTC histórico por suposición; se requiere la comparación exacta del mismo origen.

Sello de preregistro local: congelado-observacion-7ac6d3907b5c.json. Primera comprobación de datos futuros: 7 de enero de 2027 a las 10:05 Ecuador, una sola vez. No modifica el calendario operativo ni el archivo de velas.

### Ampliación de cinco pares sin abrir 2026

ForexClub demo confirmó los nombres exactos EURUSD, GBPUSD, USDJPY,
AUDUSD y EURGBP. Se verifica la vinculación demo ya autorizada; no se
cambia la cuenta, la visibilidad de los símbolos ni parámetros del
terminal. Los cuatro marcos se piden por separado hasta el 31-dic-2025
inclusive sobre el entero de tiempo devuelto por MT5. **No se consulta
la reserva de 2026.** No se impone una ventana de tres años ni se recorta
D1 para hacerla coincidir con M15.

El auditor existente `10_LABORATORIO/Backtesting/auditar_historico_forexclub.py`
admite `--ampliar-previo-reserva <PAR> --archivo-privado <carpeta ignorada>`.
Se ejecuta en Eva con el módulo de vinculación demo local previamente
aprobado; no se copia su archivo de cuenta al checkout de GitHub.
Las páginas retroceden con un límite fijo y verifican orden, duplicados
y contención temporal; si el cursor antiguo no se puede demostrar, la
salida queda como límite no verificado. `--cota-inicial` solo sella un
primer tramo de hasta 50.000 velas por serie y no acredita un máximo.
Conservar cada versión por separado. Solo se comparan agregados de
marcos cuando M15 cubre el intervalo sin huecos ni una frontera temporal
atípica. El último registro no recibe un cierre causal observado si
necesitaría ver la barra siguiente de 2026.

Los archivos privados guardan OHLC, volumen de ticks, volumen real y
spread, con SHA-256. Las aperturas, límites y huecos evidencian la captura,
no el calendario. [MetaQuotes documenta el límite del gráfico](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrom_py):
el terminal reportó 100.000, y no se cambió. Una consulta vacía o un
error del terminal no prueban retención del bróker. No se infirieron
UTC histórico, DST ni causas de huecos a partir del reloj actual.
