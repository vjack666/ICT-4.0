"""Local, redacted status for the lab's owner-only Site file view."""
from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4


class Progress:
    def __init__(self, root, encode):
        self.root=root.resolve()
        self.path=self.root/"10_LABORATORIO/Backtesting/Local/Progreso/progreso.json"
        self.encode=encode
        self.run_id=uuid4().hex
        if not self.path.resolve().is_relative_to(self.root):
            raise ValueError("Progress path escaped the local workspace.")

    def mark(self, stage, *, symbol=None, frame=None, done=0, total=4, candles=None):
        record={"schema":"ict4.backtest.progress/1","run_id":self.run_id,"stage":stage,
                "updated_at":datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "symbol":symbol,"frame":frame,"done":done,"total":total,"candles":candles}
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with NamedTemporaryFile(dir=self.path.parent,delete=False) as writer:
            temporary=Path(writer.name)
            writer.write(self.encode(record)+b"\n")
        try:
            os.replace(temporary,self.path)
        finally:
            temporary.unlink(missing_ok=True)
