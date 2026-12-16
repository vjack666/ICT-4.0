from pathlib import Path
import time

import MetaTrader5 as mt5

EXE = Path(r"C:\Program Files\ForexClub MT5\terminal64.exe")
CUENTA = Path(__file__).with_name("cuenta.local")
SERVIDOR = "ForexClub-MT5 Demo Server"


def validar_demo(terminal, cuenta, *, operar=False):
    if not terminal or not terminal.connected or Path(terminal.path) != EXE.parent:
        raise RuntimeError("Terminal inesperado o desconectado.")
    if not cuenta or cuenta.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        raise RuntimeError("No se confirmó el modo demo.")
    try:
        login = CUENTA.read_text(encoding="ascii").strip()
    except (OSError, UnicodeError) as exc:
        raise RuntimeError("Falta una vinculación local válida.") from exc
    if not login.isdecimal() or str(cuenta.login) != login or cuenta.server != SERVIDOR:
        raise RuntimeError("La cuenta o el servidor no coinciden con la demo autorizada.")
    if operar and not (terminal.trade_allowed and not terminal.tradeapi_disabled
                       and cuenta.trade_allowed and cuenta.trade_expert):
        raise RuntimeError("Permisos de operación insuficientes.")


def main():
    if not EXE.is_file():
        raise SystemExit("No se encontró ForexClub MT5.")
    if not mt5.initialize(str(EXE), timeout=60000):
        raise SystemExit(f"No se pudo conectar a MT5: {mt5.last_error()}")
    try:
        for _ in range(60):
            terminal = mt5.terminal_info()
            if terminal and terminal.connected:
                cuenta = mt5.account_info()
                if cuenta:
                    validar_demo(terminal, cuenta)
                    print(f"DEMO conectada | {cuenta.server} | ***{str(cuenta.login)[-4:]}")
                    return
            time.sleep(0.5)
        raise SystemExit("No se pudo verificar la conexión con la cuenta demo.")
    except RuntimeError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        mt5.shutdown()


if __name__ == "__main__":
    main()
