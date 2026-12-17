"""Run the ICT 4.0 offline test suite from its department."""
from pathlib import Path
import sys
import unittest


def main() -> int:
    here = Path(__file__).resolve().parent
    root = here.parent
    sys.dont_write_bytecode = True
    for folder in (
        root / "04_MOTOR_TECNICO" / "Estructura" / "BOS",
        root / "06_PRODUCCION" / "01_Escanear",
        root / "03_DATOS_MERCADO" / "Validacion",
        root / "02_INFRAESTRUCTURA" / "MT5",
        root / "02_INFRAESTRUCTURA" / "Puente_MCP",
        root / "02_INFRAESTRUCTURA" / "Automatizaciones",
    ):
        sys.path.insert(0, str(folder))
    suite = unittest.TestSuite()
    for group in ("Pruebas_Unitarias", "Pruebas_Integracion"):
        suite.addTests(unittest.TestLoader().discover(str(here / group)))
    if not suite.countTestCases():
        raise RuntimeError("No se encontraron pruebas.")
    return int(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
