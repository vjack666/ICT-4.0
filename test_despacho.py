"""Keep the existing unittest discovery and named command."""
from pathlib import Path
from runpy import run_path
from unittest import TestCase

_source = Path(__file__).parent / "11_CALIDAD_AUDITORIA" / "Pruebas_Integracion" / "test_despacho.py"
globals().update((name, value) for name, value in run_path(str(_source)).items()
                 if isinstance(value, type) and issubclass(value, TestCase)
                 and value.__module__ == "<run_path>")
