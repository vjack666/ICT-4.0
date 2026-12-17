import unittest
from types import SimpleNamespace
from unittest.mock import patch
import abrir_mt5 as app


class Demo(unittest.TestCase):
    def setUp(self):
        self.t = SimpleNamespace(path=str(app.EXE.parent), connected=True,
                                 trade_allowed=True, tradeapi_disabled=False)
        self.c = SimpleNamespace(login=12345, server=app.SERVIDOR, trade_allowed=True,
                                 trade_expert=True, trade_mode=app.mt5.ACCOUNT_TRADE_MODE_DEMO)
        self.file = self.enterContext(patch.object(app, "CUENTA"))
        self.file.read_text.return_value = "12345"

    def test_demo(self):
        app.validar_demo(self.t, self.c, operar=True)

    def test_bloqueos(self):
        for obj, field, value in [
            (self.t, "connected", False), (self.t, "path", "otro"),
            (self.c, "trade_mode", app.mt5.ACCOUNT_TRADE_MODE_REAL),
            (self.c, "trade_mode", app.mt5.ACCOUNT_TRADE_MODE_CONTEST),
            (self.c, "login", 22345), (self.c, "server", "otro"),
            (self.t, "tradeapi_disabled", True), (self.t, "trade_allowed", False),
            (self.c, "trade_allowed", False), (self.c, "trade_expert", False)
        ]:
            with self.subTest(field=field, value=value), patch.object(obj, field, value):
                with self.assertRaises(RuntimeError):
                    app.validar_demo(self.t, self.c, operar=True)

    def test_sin_vinculo(self):
        self.file.read_text.side_effect = FileNotFoundError()
        with self.assertRaises(RuntimeError):
            app.validar_demo(self.t, self.c)
