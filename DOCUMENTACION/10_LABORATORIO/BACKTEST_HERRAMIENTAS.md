# Laboratorio de Backtest de ICT 4.0

El laboratorio reproduce las velas cerradas de una captura y llama a las funciones del motor actual. Sigue la [decisión de reutilizar un único motor](Migracion_ICT3/Fuentes_SMC_SYSTEMS/DECISION_BACKTEST_UNICO.md.ref), sin heredar M5/M1. No simula operaciones ni calcula rentabilidad.

## Primera prueba reproducible

Captura de ForexClub demo de EUR/USD, 17-dic-2026 11:32 Ecuador, con 100 velas por temporalidad. Se compararon 98 cortes por marco contra la misma muestra completa: 392 cortes, sin usar datos posteriores para recalificar un evento.

| Marco | Velas | FVG | BOS | CHoCH | Discontinuidades conservadas |
| --- | ---: | ---: | ---: | ---: | ---: |
| D1 | 100 | 10 | 1 | 0 | 20 |
| H4 | 100 | 27 | 4 | 0 | 3 |
| H1 | 100 | 19 | 3 | 1 | 1 |
| M15 | 100 | 18 | 1 | 0 | 0 |

El CHoCH H1 cruzó el nivel 1.07459. Un segundo corte de 12 velas por marco conserva esa referencia como histórica, aunque su vela ya no aparece. Los otros tres marcos no toman prestada la marca de H1. Esto verifica el comportamiento del programa en la muestra, no el calendario histórico completo del bróker ni una estrategia.

[Auditor reproducible](../../10_LABORATORIO/Backtesting/auditar_historico_forexclub.py), [prueba de los controles del Site](../../11_CALIDAD_AUDITORIA/Pruebas_Integracion/test_site_backtest.cjs) y [fuente de la vista](../../10_LABORATORIO/Backtesting/Site/index.html). El Site reproduce la secuencia comprobada de eventos con Reproducir, Pausar y Una vela. Publica conteos y números de vela, no precios ni OHLC. Si se muestran todos los marcos juntos, se avanza por número de vela en cada uno, no por una hora común. Un JSON adicional se lee de forma local en el navegador; no se suben velas ni archivos al sitio.

```powershell
.\.venv\Scripts\python.exe -B .\10_LABORATORIO\Backtesting\auditar_historico_forexclub.py "03_DATOS_MERCADO\Snapshots\Local\<captura>\velas.json" > "$env:TEMP\ict4-auditoria.json"
node .\11_CALIDAD_AUDITORIA\Pruebas_Integracion\test_site_backtest.cjs "$env:TEMP\ict4-auditoria.json"
```

Para ampliar el laboratorio, añadir una sola herramienta del motor por vez, comprobarla vela por vela y recién entonces mostrar sus resultados en el Site. No agregar filtros duplicados ni mezclar datos de otra cuenta como si fueran los originales.

## Usar todo el histórico accesible en MT5

```powershell
.\.venv\Scripts\python.exe -B .\10_LABORATORIO\Backtesting\auditar_historico_forexclub.py --maximo EURUSD
```

Consulta el límite actual del terminal y busca el último índice que la cuenta demo permite leer en cada marco. Lee por bloques, comprueba el borde, excluye la vela en curso y guarda captura e informe localmente. El límite configurado puede superar mucho lo que devuelve el servidor. Para muestras grandes, el motor analiza todas las velas y la prueba contra información futura toma cortes repartidos; no abre una gráfica gigante ni afirma haber probado cada prefijo. Las fechas de las barras antiguas conservan el reloj del proveedor. Un corte con error de conexión no se presenta como máximo verificado.

## Cohorte inicial: tres pares, tres años

Se solicita el mismo intervalo de calendario del bróker para EURUSD, GBPUSD y USDJPY. Se verifican D1, H4, H1 y M15. Un inicio retrasado no se presenta como cobertura completa. Los cortes del reloj de proveedor no se convierten retrospectivamente con el desfase de hoy.

```powershell
.\.venv\Scripts\python.exe -B .\10_LABORATORIO\Backtesting\auditar_historico_forexclub.py --desde EURUSD 2023-12-17
```

Repite con GBPUSD y USDJPY. El [diagnóstico de detectores](../../10_LABORATORIO/Backtesting/diagnosticar_cohorte.py) recibe los tres `velas.json` sellados. Divide los resultados al 17-dic-2025 y cuenta FVG estrechos, BOS cuyo cierre pasa poco el nivel y coincidencias BOS/CHoCH en la misma vela. Un pip es solo una referencia para describir esta muestra, no un filtro nuevo. Primero se mide y luego se decide qué regla cambiar.

[Resultado de la primera cohorte de tres años](RESULTADO_TRES_PARES_20261217.md). La descarga de intervalos grandes se hace por bloques, sin cambiar la lista de símbolos visibles de MT5.

## Ver una corrida mientras se ejecuta

El auditor escribe el estado en `10_LABORATORIO/Backtesting/Local/Progreso/progreso.json` desde que abre o consulta una captura hasta que termina. En el Site, abre **Vincular progreso en vivo** desde Edge o Chrome en Eva y elige únicamente la carpeta `Progreso`. No se sube el archivo ni se obtiene acceso remoto al PC. Si la vista no se actualiza, muestra el último estado como antiguo, no como corrida en curso. El panel publicado también conserva por separado los resultados de los tres pares; no es una simulación del progreso.

## Película visual del Site

**Película** abre primero. **Datos** conserva la matriz y el seguimiento de las corridas. La escena preinstalada es sintética, construida y reproducida por los detectores de ICT 4.0. Toca Reproducir o avanza una vela. La banda FVG nace tras confirmarse la tercera vela y sale cuando un cierre cruza su borde contrario (regla visual del laboratorio, no regla de entrada). Una mecha sola no la retira. BOS/CHoCH aparecen en la vela en que se conocieron y su última línea queda como referencia hasta el siguiente evento del mismo tipo; no se convierten en zonas ni señales. El extremo del que nació el nivel queda en el JSON para auditoría, nunca se adelanta la marca al pasado.

[Exportador de película](../../10_LABORATORIO/Backtesting/exportar_pelicula.py): recibe una captura sellada y escribe una ventana visual en `10_LABORATORIO/Backtesting/Local/Peliculas`. La vista abre el JSON mediante **Cargar película local**, en el navegador, sin enviarlo al Site. Se generaron ejemplos privados de EUR/USD, GBP/USD y USD/JPY. Solo se muestran velas/eventos de la ventana incluida; la película no reemplaza la auditoría de los tres años.

La [gramática de zonas y líneas](../04_MOTOR_TECNICO/CONTRATO_VISUAL_GRAFICOS.md) distingue FVG rectangular frente a niveles BOS y CHoCH. El Site no usa flechas para estas herramientas.

### Comparación histórica por secciones

La [prueba A/B/C](COMPARACION_ESTRUCTURA_POR_SECCIONES.md) usa la cohorte acordada de tres años: calibración en los dos primeros y evaluación en el último. Esta cohorte reemplaza la búsqueda abierta del máximo de MT5 para la primera fase. El máximo absoluto del proveedor no quedó certificado y no es requisito de la corrida.

En **Película**, carga el JSON comparativo desde la carpeta local `Backtesting/Local/Peliculas/Comparaciones`. **Mismo momento** conserva el corte M15 al cambiar de marco; **Ejemplo propio del marco** enseña una ruptura histórica de esa temporalidad si existe.

### Recorrer los tres años en la gráfica

Genera un `*-historico.json` por par con `exportar_pelicula.py <velas.json> --historial-completo`. Guarda las cuatro series de la captura larga y sus eventos del motor A, incluidos los hashes. El Site lo abre en **Cargar película local** sin subirlo. El control **Ir a fecha** recorre el historial completo y **Reproducir** avanza vela a vela; el gráfico dibuja por ventanas para no saturar el navegador. Si no hay vela en la fecha escogida, salta a la primera posterior disponible en ese marco. No se rellenan huecos. La película A/B/C sigue siendo una comparación de escenas, no el archivo de tres años.

### Controles estilo Bar Replay

**Elegir vela inicial** pausa, distingue la vista previa del replay y oculta las herramientas mientras se selecciona. Haz clic sobre una vela para fijar su cierre como inicio; el replay vuelve a ocultar todas las posteriores. **Volver al inicio elegido** restaura ese corte, no el comienzo del archivo. Al pasar entre D1/H4/H1/M15 se conserva el instante máximo de información y se dibuja solo el último cierre efectivamente disponible de cada marco. Si no hay cierre previo no se dibuja ninguno. Debajo de la gráfica, **Reproducir / Pausar** reemplaza la barra y el botón **Velocidad** alterna 1×, 2× y 4× sin saltar velas. En la gráfica, espacio y flechas controlan la reproducción. El flujo se inspira en [Bar Replay de TradingView](https://www.tradingview.com/support/solutions/43000474024-how-do-i-turn-bar-replay-on/), sin entregar datos en vivo ni simulación de órdenes.
