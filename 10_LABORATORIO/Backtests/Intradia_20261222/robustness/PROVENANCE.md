# Procedencia y adaptaciones de las referencias `.ref`

Fecha de auditoría: 2026-12-21. Rama: `jarvis/intradia-rentabilidad-20261222`.
Alcance: solo la carpeta `10_LABORATORIO/Backtests/Intradia_20261222/robustness/`.
No se modificó ningún archivo fuera de esa carpeta; ningún `.ref` fue sobrescrito.

## Regla aplicada

Antes de crear/adaptar herramientas de prueba se buscaron los `.ref` relevantes.
Se adaptaron copias en este worktree con procedencia, hash y pruebas. Las
adaptaciones son de empaquetado/estructura (el repositorio upstream no contiene
el paquete `engine`), no cambian la lógica causal de los detectores. Las pruebas
se ejecutaron contra las adaptaciones y todas pasaron.

## Fuentes `.ref`

| Archivo fuente | Commit | Git blob | SHA-256 |
|---|---|---:|---|
| `04_MOTOR_TECNICO/Estructura/BOS/Fuentes_ICT2/bos.py.ref` | `5808c02` | `9832b9d7ccd3dc1ed40eed5654fdfe3dd73c7846` | `6d2dc1daed4d2546ee0ab35f4de77447995a74eb20714b61ecc7b4b960b63c60` |
| `04_MOTOR_TECNICO/Estructura/CHOCH/Fuentes_ICT2/choch.py.ref` | `5808c02` | `f70ceba1b2033888ffce5e120535babb8dce7891` | `c4cdf9b6b768ef248581c824b01b938e5ed481735b2dc6fcd2618ba981b65b84` |
| `04_MOTOR_TECNICO/FVG/Fuentes_ICT2/fvg.py.ref` | `5808c02` | `df57274c185358241f0e7135ca77de408bf91a4c` | `f2576aa9ff0a7a991a21170e968a36477e492af5ff969a4fb3fe67b593c3d412` |
| `04_MOTOR_TECNICO/FVG/Fuentes_ICT2/relations.py.ref` | `5808c02` | `808e157577455f895d7dca6a192b0bbcb8bdb8e9` | `a027f7d2e3db5e7a0282dacc07e49fc221957615fbde49c5530cb3231085e832` |
| `11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_fvg_ob_relations.py.ref` | `5808c02` | `9648d4bb1df94036cb12b345d213dc7771132d11` | `71fb0a5079fe4c3b7aade327ed3a0caf1f8b2e9b712c073a622ceb4de889f6ab` |
| `11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_c_detectors.py.ref` | `5808c02` | `84d623c6ae84ad5c9e07c097929130d6cb023efb` | `6c31e0989a2c7158ce9be672c394bf497b3720667d5df7161337ddc4589a788e` |
| `11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT2/test_phase_d_lineage.py.ref` | `5808c02` | `6fb4638cfb3126505e21a33c5bed3e96a7127864` | `ce1bedf2c892b65e3d8df00a2f8b8fb29725c0b7d05b5db6aaeebc4f27bf61fc` |
| `11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_SMC_SYSTEMS/synthetic_ohlcv.py.ref` | `5808c02` | `c03fea99546d9006250af2ab144ee359056c51d5` | `c13811963a6aefe3f608a083deb954be81bf801883edcb72c69206278445f3df` |
| `11_CALIDAD_AUDITORIA/Pruebas_Unitarias/Fuentes_ICT3/test_no_lookahead.py.ref` | `5808c02` | `ddcb36bb12f9d84d5fc2b296d4b699dbf22b21b2` | `95278ee101a7264542b14dd5f550cf3d5c842407ff6aba4a8a6e9be7d6acb234` |

## Adaptaciones

| Adaptación | SHA-256 | Cambios |
|---|---|---:|
| `adapted/bos.py` | `e2d3d68fa66befbe8b3af53b41797d431566645d7ae9e3e645a6a453487f2ee0` | Docstring de procedencia; se añade `bos_events()` para exponer eventos como dicts. La lógica `detect_bos` es la del `.ref`. |
| `adapted/choch.py` | `54b97e15d583312063e4ffadee24f9982a7b79685475d36d248da31d414451ad` | Docstring de procedencia; se añade `choch_events()`. La lógica `detect_choch` es la del `.ref`. |
| `adapted/engine/detectors/fvg.py` | `68698603752118aa15567f6696ed16779024623da3df33cb308abf6f9b1c6b5e` | Docstring y formato; imports del motor local. La lógica de FVG (3 velas cerradas, zona entre primera y tercera) es la del `.ref`. |
| `adapted/engine/detectors/relations.py` | `ff623e5d961727d6742fdad214154f22beaf91dd70970ec87ef0d9b62b6428bb` | Docstring, comentarios y formato; imports del motor local. Semántica strict/symmetric idéntica; `parent_bar` simplificado (mismo valor). |
| `adapted/engine/market_object.py` | `1da619a518b055aa7a48f2de5d6d0867fa20bf9c8693a3910c7bf1a06f8eef2d` | Nuevo: contrato `MarketObject`/`CausalLink`/`link`/`validate_links` exigido por los `.ref` y sus pruebas. |
| `adapted/engine/lineage.py` | `6aa1f84188561f653b86c9351ea66f9e58831888ea209a9de51525020997ec5e` | Nuevo: re-export de `link`/`validate_links`/`CausalLink`. |
| `adapted/engine/relations.py` | `aa7ab30c3222ab16dc16dcd597e30fef51579006bd72af38f83cab3f0861511f` | Nuevo: API pública `engine.relations` reexportando `relate_fvg_ob`/`relation_links`. |
| `adapted/engine/detectors/ob.py` | `e63e98a530bf0839d3c34af180b95ab5f31bc6d189c5af476f76211afb96715d` | Nuevo: detector de order blocks con follow-through cerrado, alineado con `test_phase_c_detectors.py.ref`. |
| `adapted/engine/detectors/__init__.py`, `adapted/engine/__init__.py` | vacío | Paquetes Python. |

El repositorio upstream no contiene `engine/market_object.py`, `engine/lineage.py`,
`engine/relations.py` ni `engine/detectors/ob.py`. Por eso las adaptaciones son
autocontenidas: no importan nada fuera de `adapted/`. Los `.ref` originales se
conservan intactos en su ruta.

## Pruebas ejecutadas

Comando (venv del proyecto):

```
/c/Users/USUARIO/Desktop/ICT 4.0/.venv/Scripts/python.exe -m unittest discover \
  -s 10_LABORATORIO/Backtests/Intradia_20261222/robustness/tests -v
```

Resultado: **24 tests, OK** (0.27 s). Incluye:

- las 5 pruebas de `test_fvg_ob_relations.py.ref` (strict, rechazo de OB posterior,
  dirección/distancia, simétrico, ventana futura);
- las 7 de `test_phase_c_detectors.py.ref` (FVG alcista/bajista, prefijo, OB con
  follow-through, prefijo de OB, sin señal solo con footprint);
- las 7 de `test_phase_d_lineage.py.ref` (padre antes que hijo, padre futuro,
  `parent_time` futuro, duplicados, `bar_index` ausente, referencia de padre,
  inmutabilidad);
- invarianza de prefijo en FVG, OB, BOS y CHoCH sobre datos sintéticos
  (`synthetic_ohlcv.py.ref`) y corte de snapshot sin eventos futuros.

### Ajustes de prueba (no de detectores)

- `MarketObject.creation_time` es obligatorio en el motor local; los helpers de
  prueba lo pasan. Esto no cambia la lógica de detección.
- La prueba de corte se corrigió para permitir eventos posteriores al corte en
  la muestra completa y comparar la trunca con el subconjunto filtrado; la
  aserción anterior habría sido falsa por construcción.

## Límites

- Estas adaptaciones son de linaje/pruebas. El backtest de 15.000 barras usa los
  módulos canónicos del proyecto (`bos_observacion`, `choch_observacion`,
  `lectura_fvg`) y el motor externo copiado, no estas adaptaciones.
- No se certifica UTC histórico, bid/ask, calendario ni comisión. Ver
  `README.md` y el protocolo.
