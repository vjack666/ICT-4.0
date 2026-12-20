# Backtest reproducible de ICT 4.0 · Fase 8

> **Continuidad histórica (D1/H4/H1/M15):** aplica la [regla transversal de huecos de hasta 96 horas](../03_DATOS_MERCADO/README.md#continuidad-histórica-de-hasta-96-horas) en laboratorio y replay; la prueba estricta queda como control y no se cambia producción.

La rama de auditoría incluye motor de laboratorio, generador de datos de ejemplo, pruebas, chequeo causal y visor local. No necesita MT5, credenciales ni conectar con un bróker. Solo observación: no ejecuta órdenes, no simula beneficio y no es una prueba OOS de estrategia.

## Auditoría desde un clon limpio

Requisito: Git y Python 3.11 o posterior. El replay técnico usa la biblioteca estándar y la librería de gráficos ya incluida en el repo. Ejecuta desde la raíz del clon.

```sh
git clone --branch review/laboratorio-ict4-20261217 https://github.com/vjack666/ICT-4.0.git
cd ICT-4.0
python -m pip install --require-hashes -r 10_LABORATORIO/Experimentos/Intradia/requirements-lab.txt
python -B 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
python -B 10_LABORATORIO/Experimentos/Fase8/demo_publica.py --auditar
```

Si el ejecutable se llama `python3`, usa ese nombre. Opcional: `--par EURUSD` para una sola serie, o `--browser /ruta/a/edge-o-chromium` para probar también los controles del visor sin interfaz. El comando devuelve un JSON por par y la ruta del HTML que se abre localmente. El bloque `deterministic_viewer` identifica la huella del cursor que alimenta la gráfica. El manifiesto original sigue verificando las cuatro series y la comparación de referencia.

Los rótulos EURUSD, GBPUSD y USDJPY del ejemplo **no son cotizaciones reales**. El generador usa semillas fijas y huecos intencionales, conserva el contrato de cuatro marcos y guarda los resultados bajo `10_LABORATORIO/Backtesting/Local/Auditoria_Sintetica_Fase8/`, separado de las capturas operativas. Los ejemplos no suplen ni reparan huecos del bróker.

### Qué comprobar

1. Confirma que todas las pruebas pasan. Con `--auditar` comprueba tres prefijos reconstruidos, reinicio tras el toque H1, la misma transición siguiente y cero cambios duplicados. El caso unitario de fase 8 cubre los tres desenlaces aunque la serie artificial no produzca de forma espontánea todos ellos.
2. Compara por par las huellas de las cuatro series, del replay y del estado con el [manifiesto sintético de prueba](../../10_LABORATORIO/Experimentos/Fase8/manifiesto_demo_publica.json). Si discrepan, informa versión de Python, revisión Git y primer campo que difiere.
3. Abre el HTML generado: revisa las cuatro temporalidades, los pasos de espera, confirmación e invalidez, y el retroceso. Las velas futuras no deben verse antes del corte. Un hueco no es una confirmación.

## Reproducir el histórico real, solo con una copia autorizada

Los OHLC de ForexClub **no están** en este repositorio. Para reproducir la corrida histórica exacta, no uses los sintéticos como sustitutos: necesitas las mismas capturas selladas y permiso para usarlas. Conserva cada archivo como `03_DATOS_MERCADO/Snapshots/Local/<id-captura>/velas.json` y verifica proveedor, ID, cortes y hashes de filas. En tu propio clon, sin añadir datos a Git:

```sh
python -B 10_LABORATORIO/Backtesting/construir_memoria.py "03_DATOS_MERCADO/Snapshots/Local/<id-captura>/velas.json"
python -B 10_LABORATORIO/Experimentos/Fase8/visor_determinista.py "10_LABORATORIO/Backtesting/Local/Memoria/<almacen>.sqlite3"
```

El paquete permite una auditoría independiente del código y sus controles con datos reproducibles. La auditoría de los precios exactos de ForexClub requiere la fuente original autorizada. Una fuente diferente debe identificarse por separado y no reproduce las huellas del histórico original.

Evidencia histórica que se puede revisar sin precios: [rama de auditoría BOS/CHoCH](https://github.com/vjack666/ICT-4.0/tree/audit/bos-choch-20261217/10_LABORATORIO/Backtesting/Datos_Auditoria/BOS_CHoCH).

## Auditoría del visor conectado

El cursor recorrió el historial autorizado completo. El HTML incluye casos representativos y cuatro marcos. Con un informe determinista y su almacén autorizado, el visor también permite abrir una ventana consecutiva por índice (véase el plan de replay). Adelante, atrás y reproducir avanzan exclusivamente por **cierres M15 existentes**; los cierres D1/H4/H1 y las zonas visibles se actualizan hasta ese mismo corte. El visor no decide señales: muestra el resultado del cursor. El visor conectado proyecta las zonas activas del motor; retira la figura cuando la memoria registra su salida, sin confundir el cierre del escenario con la invalidación del FVG. Una alerta de hueco aparece al primer cierre disponible y desaparece al retroceder. No se rellena el tramo ni se atribuye su causa.

| Histórico autorizado | Velas M15 | Confirmado | Invalidado | Sin evidencia |
|---|---:|---:|---:|---:|
| EUR/USD | 74.593 | 26 | 40 | 33 |
| GBP/USD | 74.593 | 24 | 41 | 40 |
| USD/JPY | 74.578 | 30 | 40 | 35 |
| **Total** | **223.764** | **80** | **121** | **108** |

Se probaron cuatro gráficos, pasos, pausa, retroceso, visibilidad del FVG y aviso de huecos en Edge sin conexión para los tres pares. La huella del visor coincidió con el replay independiente en cada par. No hay operaciones ni PnL: «confirmado» es un estado técnico del escenario. El histórico real se comparte aquí solo como **conteos agregados**; los HTML con precios y las velas originales se quedan en el laboratorio.
