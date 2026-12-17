# Flujo local ForexClub demo

**Estado:** piloto local ICT 4.0. Sin órdenes ni integración con las tareas antiguas.

## Entrada → análisis → gráfica

1. [Proveedor de lectura](../../03_DATOS_MERCADO/Recoleccion/forexclub_lectura.py): valida la cuenta demo local y el terminal ForexClub exactos antes y después. No cambia de cuenta, no selecciona símbolos ocultos y no contiene llamadas para órdenes.
2. [Contrato de velas](../../03_DATOS_MERCADO/Validacion/contrato_velas.py): descarta la vela de posición 0 (actual), fija el corte y conserva D1/H4/H1/M15 exclusivamente. Dos cotizaciones recientes deben coincidir en el desfase observado. Conserva la hora declarada del proveedor para filas antiguas; no proyecta el desfase de hoy a toda la historia.
3. [Lectura FVG](../../04_MOTOR_TECNICO/FVG/lectura_fvg.py): adapta la regla causal de tres velas de ICT 2.0. No toma discontinuidades de sesión como FVG ni convierte una observación en entrada. La [lectura de estructura BOS y CHoCH](../04_MOTOR_TECNICO/ACTIVACION_BOS.md) también usa el mismo archivo y añade marcas al gráfico sin convertirse en filtro ni orden. El análisis guarda la estructura junto al FVG; la vista habitual no la recalcula. Las demás referencias permanecen inactivas.
4. [Gráfica](../../04_MOTOR_TECNICO/Graficos/grafica_local.py): dibuja las velas del archivo sellado en el mismo visor TradingView que BOS, sin un segundo acceso a MT5 ni una descarga en el navegador. Verifica ID, hashes y cada OHLC incluido en el HTML, junto a las marcas visibles BOS/CHoCH y la referencia vigente por marco.
5. [Flujo](../../06_PRODUCCION/01_Escanear/flujo_forexclub.py): guarda velas, análisis, gráfica y recibo en sus respectivas carpetas `Local`. Publica el recibo solo si todo coincide. Los datos quedan excluidos de Git. Un resultado demuestra la paridad de este flujo ICT 4.0, no certificación de sesiones ni paridad del antiguo motor.

## Ejecutar desde la raíz

```powershell
.\.venv\Scripts\python.exe -B .\06_PRODUCCION\01_Escanear\flujo_forexclub.py --symbol EURUSD --bars 32
```

`--replay` acepta la ruta local `03_DATOS_MERCADO/Snapshots/Local/<captura>/velas.json`. Reproduce la comprobación sin conectar con MT5. Si el reloj no concilia, cambia la cabeza durante la captura o el símbolo no está visible, el lote se bloquea sin tomar velas de otro proveedor.

El JSON de salida apunta al `grafica.html` vigente en `FVG/<huella>/` y a su nuevo recibo. Para abrir el gráfico usa `chart_entry`: la ruta corta `Local/<captura>/grafica.html` se actualiza como copia exacta del gráfico vigente. Si ya existía otra versión en esa ruta, primero se guardan y verifican sus bytes en `Historico/<sha256>/grafica.html`; los recibos viejos no se reescriben. Si verificas un recibo antiguo que apunta a la ruta corta, busca la copia histórica por el hash que declara. Los recibos nuevos apuntan directamente a sus gráficos inmutables. El visor estándar tiene una vista estática de respaldo dentro del mismo archivo si el navegador no carga el visor interactivo.

## Fuentes

- [MetaQuotes: posición 0 y obtención de barras](https://www.mql5.com/en/docs/python_metatrader5/mt5copyratesfrompos_py).
- [Catálogo de referencias migradas](../10_LABORATORIO/Migracion_ICT3/CATALOGO_FUENTES_MIGRADAS.md).

## Restauración del piloto base

El commit b957e7e se restauró desde un bundle privado en una copia aislada. El replay no abrió MT5 y reprodujo las 128 velas cerradas (32 por marco), los cuatro hashes de filas y los bytes de la gráfica. La captura y el recibo se conservan por separado, fuera de Git, en 15_MANTENIMIENTO/Respaldos/Local. No se verifica un respaldo externo ni se publicó el código.
