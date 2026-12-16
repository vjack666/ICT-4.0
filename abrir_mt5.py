from pathlib import Path
import time

import MetaTrader5 as mt5

EXE = Path(r"C:\Program Files\ForexClub MT5\terminal64.exe")


def main():
    if not EXE.is_file():
        raise SystemExit("No se encontró ForexClub MT5.")
    if not mt5.initialize(str(EXE), timeout=60000):
        raise SystemExit(f"No se pudo conectar a MT5: {mt5.last_error()}")
    try:
        for _ in range(60):
            terminal = mt5.terminal_info()
            if terminal and Path(terminal.path) != EXE.parent:
                raise SystemExit("Terminal inesperado. Se cancela la conexión.")
            if terminal and terminal.connected:
                cuenta = mt5.account_info()
                if cuenta:
                    if cuenta.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
                        raise SystemExit("La cuenta activa no es demo. Acceso rechazado.")
                    print(f"DEMO conectada | {cuenta.server} | ***{str(cuenta.login)[-4:]}")
                    return
            time.sleep(0.5)
        raise SystemExit("No se pudo verificar la conexión con la cuenta demo.")
    finally:
        mt5.shutdown()


if __name__ == "__main__":
    main()
