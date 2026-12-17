"""Civil session-clock adapter for observation in the ICT4 intraday lab."""
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
from zoneinfo import ZoneInfo

TZDATA_VERSION = "2026.6"
_ZONES = {"LONDRES": "Europe/London", "NUEVA_YORK": "America/New_York"}
_DISPLAY = "America/Guayaquil"


@lru_cache(maxsize=len(_ZONES) + 1)
def _zone(key):
    try:
        installed = version("tzdata")
    except PackageNotFoundError as exc:
        raise RuntimeError("Install requirements-lab.txt in the isolated lab.") from exc
    if installed != TZDATA_VERSION:
        raise RuntimeError(f"The isolated lab requires tzdata {TZDATA_VERSION}.")
    zonefile = files("tzdata.zoneinfo").joinpath(*key.split("/"))
    with zonefile.open("rb") as stream:
        return ZoneInfo.from_file(stream, key=key)


@dataclass(frozen=True)
class CorteCivil:
    session: str
    market: datetime
    utc: datetime
    guayaquil: datetime
    weekday: bool
    tzdata_version: str = TZDATA_VERSION
    source: str = "RELOJ_CIVIL_NO_CALENDARIO_DEL_BROKER"


def corte_m15(session: str, market_date: date, local_cut: time) -> CorteCivil:
    """Convert a configurable M15 boundary; never accept broker epoch or certify market hours."""
    if session not in _ZONES:
        raise ValueError("Choose LONDRES or NUEVA_YORK.")
    if type(market_date) is not date or type(local_cut) is not time or local_cut.tzinfo is not None:
        raise ValueError("Provide a market date and its local wall time.")
    if local_cut.minute % 15 or local_cut.second or local_cut.microsecond:
        raise ValueError("The wall time must be an exact M15 boundary.")
    zone = _zone(_ZONES[session])
    wall = datetime.combine(market_date, local_cut)
    candidates = {}
    for fold in (0, 1):
        market = wall.replace(tzinfo=zone, fold=fold)
        moment = market.astimezone(timezone.utc)
        if moment.astimezone(zone).replace(tzinfo=None) == wall:
            candidates[moment] = moment.astimezone(zone)
    if len(candidates) != 1:
        raise ValueError("This local time is ambiguous or nonexistent because of a clock change.")
    moment, market = candidates.popitem()
    return CorteCivil(session, market, moment, moment.astimezone(_zone(_DISPLAY)), market_date.weekday() < 5)


def cierres_contexto_londres(day: date) -> tuple[datetime, ...]:
    """Expected civil close grid only, never evidence that a broker candle exists."""
    start = corte_m15("LONDRES", day, time(8)).utc
    end = corte_m15("NUEVA_YORK", day, time(8)).utc
    interval = timedelta(minutes=15)
    count, remainder = divmod(end - start, interval)
    if remainder or count <= 0:
        raise ValueError("Civil session boundaries do not define an exact M15 grid.")
    return tuple(start + interval * n for n in range(1, count+1))
