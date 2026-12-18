# Piloto intradía de EUR/USD: referencias y solicitud de plan

**Alcance cerrado:** reloj civil de Londres y Nueva York y pruebas de causalidad contra el motor actual. El plan de estrategia queda para revisión. No hay entradas programadas, órdenes, cambios de tareas ni activación en producción.

| Referencia | Qué se reutiliza | Qué queda fuera |
|---|---|---|
| `session_schedule.py.ref` | Hora de la plaza convertida a UTC y Ecuador, con los cambios de hora de cada plaza por separado. | Horas de entrada, tareas de ICT 3.0, calendario histórico del bróker y equivalencia entre reloj del bróker y UTC. |
| `test_phase_d_lineage.py.ref` | Rechazo de un padre posterior, escenario duplicado y continuidad de identidad cuando el futuro toma dos caminos. | Modelos e importaciones legadas. |
| `bos.py.ref`, `choch.py.ref`, `fvg.py.ref`, `poi_anchor.py.ref`, `lineage.py.ref`, `invalidation.py.ref` | Versiones adaptadas o reglas ya verificadas en ICT 4.0. | Copiar de nuevo los originales o confundir la invalidación de una zona con la ubicación del stop. |

## Pruebas

`sesiones_civiles.py` usa exclusivamente la versión de [tzdata fijada en PyPI](https://pypi.org/project/tzdata/2026.6/), la fuente que complementa [zoneinfo en Windows](https://docs.python.org/3.11/library/zoneinfo.html). La instalación local usa versión y SHA-256; no cambia el Python operativo. Una fecha hábil no prueba que el bróker haya negociado. Antes de etiquetar velas reales por sesión, verificar su equivalencia histórica con UTC o declarar ese corte no verificable.

Desde la raíz del repo, en PowerShell:

```powershell
$lab = '10_LABORATORIO/Experimentos/Intradia'
$deps = '10_LABORATORIO/Backtesting/Local/Dependencias_Intradia'
python -m pip install --only-binary :all: --no-deps --require-hashes --target $deps -r "$lab/requirements-lab.txt"
$env:PYTHONPATH = (Resolve-Path $deps).Path
python -B 11_CALIDAD_AUDITORIA/ejecutar_pruebas.py
```

Instalar en la carpeta aislada, no globalmente. Sin la dependencia fijada, la suite general indica que no ejecutó los tres controles de conversión.

## Encargo para revisión externa

> Draft a staged work plan for a single EUR/USD intraday pilot using D1 BOS/CHoCH, a BOS-linked H4 FVG, an H1 touch and a later closed M15 confirmation. Use London's range as context for New York, not as an extra gate. Specify exactly one testable entry/stop/exit and a no-trade rule, plus expected artifacts and pass/fail criteria. Separate civil clocks from verified provider timestamps; define how to handle missing candles, ambiguous fills, spread and slippage. Freeze the hypothesis before testing unseen dates. Report sample size honestly. Preserve no-look-ahead and observe-only; do not implement, place orders, change production or add filters yet.

**Siguiente:** revisar el plan que devuelva la otra IA, escoger una única hipótesis y comprobar la alineación histórica de reloj antes de simular por sesión. La auditoría anterior del replay mide secuencias, no rentabilidad.

**Resultado de la adaptación:** 96 pruebas aprobadas, incluidas siete de este piloto. Se verificaron los desfases de marzo y octubre de 2026, los horarios ambiguos e inexistentes, el rechazo de una marca del bróker como fecha civil, y la estabilidad de los ID cuando se cambian las velas futuras. No se etiquetó el histórico de ForexClub como UTC.
