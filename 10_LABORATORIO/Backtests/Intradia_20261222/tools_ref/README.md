# Adaptación de `.ref` — herramientas técnicas

**Modo:** `RESEARCH_ONLY_NO_ORDER` · sin órdenes, demo ni datos reales.
**Fecha:** 2026-12-21/22.
**Alcance:** esta carpeta contiene adaptaciones de empaquetado de referencias `.ref` y sus pruebas; no modifica los `.ref` originales ni lleva datos de mercado.

## Qué se adaptó

- BOS, CHoCH, FVG, relaciones FVG/OB, linaje y objetos de mercado.
- Las adaptaciones agregan APIs/estructura (`events`, `lineage`, `relations`, `market_object`) para que las pruebas de las referencias corran en el worktree; la lógica causal de detectores se mantiene de la fuente.
- Hay pruebas de invarianza de prefijo, sin lookahead, DST, sesión, frescura, manifiesto/hash y POIs.
- No se incluyen cotizaciones, OHLC reales ni registros operativos; los datos son sintéticos.

## Pruebas

Desde esta carpeta (necesario para que `adapters` sea importable):

```bash
cd 10_LABORATORIO/Backtests/Intradia_20261222/tools_ref
"C:/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe" -m unittest discover -s tests -v
```

Resultado: **107/107 OK**.

Si se ejecuta `discover -s .../tools_ref/tests` desde la raíz del repo, 9 módulos fallan por importar `adapters`; es un detalle de ruta del test, no del código. Para evitarlo usa `cd tools_ref` o añade `tools_ref` a `sys.path`.

## Procedencia

Las adaptaciones documentan procedencia y hash en sus encabezados y pruebas; no sobrescriben las fuentes. Las pruebas validan el comportamiento causal y la ausencia de lookahead, no la rentabilidad ni la ejecución real.

## Límites

- La adaptación es de paquete/estructura; no sustituye una validación OOS ni un motor de ejecución.
- No se certifican UTC histórico, bid/ask, calendario ni comisión; ver `../data_audit/README.md`.
- No se usan estas herramientas para operar; `entry_authorized=false`.