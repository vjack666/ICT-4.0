"""Stable public entry point for the factory intake."""
from pathlib import Path as _Path
from runpy import run_path as _run_path

_source = _Path(__file__).parent / "03_DATOS_MERCADO" / "Validacion" / "fabrica.py"
if __name__ == "__main__":
    _run_path(str(_source), run_name="__main__")
else:
    globals().update((k, v) for k, v in _run_path(str(_source)).items() if not k.startswith("_"))
