# Backtest reproducible de ICT 4.0 · Fase 8

La rama de auditoría incluye motor de laboratorio, generador de datos de ejemplo, pruebas, chequeo causal y visor local. No necesita MT5, credenciales ni conectar con un bróker. Solo observación: no ejecuta órdenes, no simula beneficio y no es una prueba OOS de estrategia.

## Auditoría desde un clon limpio

Requisito: Git y Python 3.11 o posterior. El replay técnico usa la biblioteca estándar y la librería de gráficos ya incluida en el repo. Ejecuta desde la raíz del clon.

```sh
git clone --branch audit/fase8-reproducible https://github.com/vjack666/ICT-4.0.git
cd ICT-4.0
python -B 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B 10_LABORATORIO/Experimentos/Fase8/demo_publica.py --auditar
```

Si el ejecutable se llama `python3`, usa ese nombre. Opcional: `--par EURUSD` para una sola serie, o `--browser /ruta/a/edge-o-chromium` para probar también los controles del visor sin interfaz. El comando devuelve un JSON por par y la ruta del HTML que se abre localmente.

Los rótulos EURUSD, GBPUSD y USDJPY del ejemplo **no son cotizaciones reales**. El generador usa semillas fijas y huecos intencionales, conserva el contrato de cuatro marcos y guarda los resultados bajo `10_LABORATORIO/Backtesting/Local/Auditoria_Sintetica_Fase8/`, separado de las capturas operativas. Los ejemplos no suplen ni reparan huecos del bróker.

### Qué comprobar

1. Confirma que todas las pruebas pasan. Con `--auditar` comprueba tres prefijos reconstruidos, reinicio tras el toque H1, la misma transición siguiente y cero cambios duplicados. El caso unitario de fase 8 cubre los tres desenlaces aunque la serie artificial no produzca de forma espontánea todos ellos.
2. Compara por par las huellas de las cuatro series, del replay y del estado con el [manifiesto sintético de prueba](../../10_LABORATORIO/Experimentos/Fase8/manifiesto_demo_publica.json). Si discrepan, informa versión de Python, revisión Git y primer campo que difiere.
3. Abre el HTML generado: revisa las cuatro temporalidades, los pasos de espera, confirmación e invalidez, y el retroceso. Las velas futuras no deben verse antes del corte. Un hueco no es una confirmación.

## Reproducir el histórico real, solo con una copia autorizada

Los OHLC de ForexClub **no están** en este repositorio. Para reproducir la corrida histórica exacta, no uses los sintéticos como sustitutos: necesitas las mismas capturas selladas y permiso para usarlas. Conserva cada archivo como `03_DATOS_MERCADO/Snapshots/Local/<id-captura>/velas.json` y verifica proveedor, ID, cortes y hashes de filas. En tu propio clon, sin añadir datos a Git:

```sh
python -B 10_LABORATORIO/Backtesting/construir_memoria.py "03_DATOS_MERCADO/Snapshots/Local/<id-captura>/velas.json"
python -B 10_LABORATORIO/Experimentos/Fase8/auditar.py "10_LABORATORIO/Backtesting/Local/Memoria/<almacen>.sqlite3"
python -B 10_LABORATORIO/Experimentos/Fase8/reproducir.py "10_LABORATORIO/Backtesting/Local/Memoria/<almacen>.sqlite3"
python -B 10_LABORATORIO/Experimentos/Fase8/visor.py "10_LABORATORIO/Backtesting/Local/Memoria/Fase8/<informe>.json"
```

El paquete permite una auditoría independiente del código y sus controles con datos reproducibles. La auditoría de los precios exactos de ForexClub requiere la fuente original autorizada. Una fuente diferente debe identificarse por separado y no reproduce las huellas del histórico original.

Evidencia histórica que se puede revisar sin precios: [rama de auditoría BOS/CHoCH](https://github.com/vjack666/ICT-4.0/tree/audit/bos-choch-20261217/10_LABORATORIO/Backtesting/Datos_Auditoria/BOS_CHoCH).
