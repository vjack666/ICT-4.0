"""London context is a descriptive annotation, never an eligibility filter."""
from dataclasses import dataclass
from datetime import datetime, timedelta

from ejecucion_sintetica import utc
from sesiones_civiles import cierres_contexto_londres


@dataclass(frozen=True)
class CivilBar:
    opened: datetime
    closed: datetime
    low: int
    high: int


def contexto_londres(day, bars, *, price, civil_clock_verified):
    if civil_clock_verified is not True:
        return {"state":"SIN_PROCEDENCIA_UTC"}
    expected = cierres_contexto_londres(day)
    allowed = set(expected)
    found = {}
    for b in bars:
        closed, opened = utc(b.closed), utc(b.opened)
        if closed not in allowed:
            continue
        if (closed in found or closed-opened != timedelta(minutes=15)
                or type(b.low) is not int or type(b.high) is not int or not 0 < b.low <= b.high):
            return {"state":"COBERTURA_INVALIDA"}
        found[closed] = b
    if len(found) != len(expected):
        return {"state":"CONTEXTO_INCOMPLETO", "esperadas":len(expected), "observadas":len(found)}
    low, high = min(b.low for b in found.values()), max(b.high for b in found.values())
    return {"state":"DISPONIBLE", "low":low, "high":high, "width":high-low,
            "position":"DEBAJO" if price < low else "ENCIMA" if price > high else "DENTRO"}
