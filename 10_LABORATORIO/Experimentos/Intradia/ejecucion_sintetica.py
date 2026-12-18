"""Pure synthetic execution oracle for the proposed EUR/USD lab pilot.

Quotes and prices use integer 0.00001 units. No connectors or market I/O.
This is intentionally not wired to a market-data reader.
"""
from dataclasses import dataclass
from datetime import datetime, time, timedelta, timezone
from fractions import Fraction
from itertools import groupby

from sesiones_civiles import corte_m15

PIP = 10
SLIP = 1
MINUTE = timedelta(seconds=60)


def utc(t):
    if not isinstance(t, datetime) or t.utcoffset() != timedelta(0):
        raise ValueError("A verified UTC datetime is required, not a broker label.")
    return t.astimezone(timezone.utc)


@dataclass(frozen=True)
class Signal:
    case_id: str
    direction: int
    touched_at: datetime
    confirmed_at: datetime
    low_h1: int
    high_h1: int


@dataclass(frozen=True)
class Quote:
    at: datetime
    sequence: int
    bid: int
    ask: int


@dataclass(frozen=True)
class Gap:
    """Unknown coverage begins at this instant, before any later price evidence."""
    at: datetime


@dataclass(frozen=True)
class Outcome:
    status: str
    reason: str
    case_id: str
    entry: int | None = None
    stop: int | None = None
    target: int | None = None
    exit: int | None = None
    net_r: Fraction | None = None
    possible_net_r: dict[str, Fraction] | None = None


def window(day):
    return [corte_m15("NUEVA_YORK", day, hour) for hour in (time(8), time(11), time(16))]


def _ny_date(t):
    from sesiones_civiles import _zone
    return utc(t).astimezone(_zone("America/New_York")).date()


def daily_selection(signals):
    """Positive eligibility and tie-breaking only; never use descriptive context."""
    seen, chosen = set(), {}
    for s in signals:
        t, touch = utc(s.confirmed_at), utc(s.touched_at)
        if not s.case_id or s.case_id in seen:
            raise ValueError("Duplicate or missing case identifier.")
        seen.add(s.case_id)
        if touch >= t or t.minute % 15 or t.second or t.microsecond:
            continue
        day = _ny_date(t)
        first, last, _ = window(day)
        if first.weekday and first.utc <= t < last.utc:
            score = (t, s.case_id)
            if day not in chosen or score < chosen[day][0]:
                chosen[day] = (score, s)
    return {day: item[1] for day, item in sorted(chosen.items())}


def simulate(signal, tape, *, covered_through, commission, lane):
    """A quote-by-quote synthetic fixture; lack of sequence or coverage is not a loss."""
    if lane != "SYNTHETIC_LAB_ONLY":
        raise ValueError("Market execution is not enabled.")
    return _solve_quote_path(signal, tape, covered_through=covered_through, commission=commission)


def _solve_quote_path(signal, tape, *, covered_through, commission, slippage=SLIP):
    """Pure shared arithmetic, not an authority for the tape or its clock."""
    if not isinstance(commission, Fraction) or commission < 0:
        raise ValueError("Require explicit full-turn commission, in price units.")
    if type(slippage) is not int or slippage < 0:
        raise ValueError("Slippage must be nonnegative integer price units.")
    t, end = utc(signal.confirmed_at), utc(covered_through)
    if (type(signal.direction) is not int or signal.direction not in (-1, 1)
            or any(type(x) is not int for x in (signal.low_h1, signal.high_h1))
            or not 0 < signal.low_h1 <= signal.high_h1):
        raise ValueError("Invalid side or H1 bounds.")
    day = _ny_date(t)
    entry_from, entry_to, exit_time = window(day)
    if (utc(signal.touched_at) >= t or not entry_from.weekday or
            not entry_from.utc <= t < entry_to.utc or t.minute % 15 or t.second or t.microsecond):
        return Outcome("SIN_ENTRADA", "FUERA_DE_REGLA_CAUSAL_U_HORARIA", signal.case_id)
    entry_deadline, exit_limit = t + MINUTE, exit_time.utc + MINUTE
    position, previous = None, None
    side = signal.direction

    def uncertain(reason):
        if position is None:
            return Outcome("ENTRADA_INCIERTA", reason, signal.case_id)
        e, s, target, _ = position
        return Outcome("SALIDA_INDETERMINADA", reason, signal.case_id, e, s, target)

    def finish(reason, px):
        e, s, target, risk = position
        net = (side * (px-e) - commission) / risk
        return Outcome("RESUELTO", reason, signal.case_id, e, s, target, px, net)

    def witnessed_tape():
        # Decide the whole equal-time group before allowing any quote to fill.
        for raw_at, group in groupby(tape, lambda q: q.at):
            if utc(raw_at) > end:
                return
            batch = list(group)
            if any(isinstance(q, Gap) for q in batch):
                yield Gap(raw_at)
                continue
            keys = [q.sequence for q in batch]
            if any(type(key) is not int or key < 0 for key in keys) or any(
                    a >= b for a, b in zip(keys, keys[1:])):
                yield tuple(batch)
                continue
            yield from batch

    for q in witnessed_tape():
        at = utc(q[0].at if isinstance(q, tuple) else q.at)
        if at > end:
            break
        if at <= t and not isinstance(q, Gap):
            continue
        if position is None and (at > entry_deadline or at >= entry_to.utc):
            return uncertain("SIN_COTIZACION_EJECUTABLE_EN_60S")
        if position is not None and at > exit_limit:
            return uncertain("SIN_COTIZACION_PARA_CIERRE_HORARIO")
        if isinstance(q, tuple):
            result = uncertain("ORDEN_DE_COTIZACIONES_NO_ACREDITADO")
            if position is None or at >= exit_time.utc:
                return result
            _, stop, target, _ = position
            quotes = [row.bid if side == 1 else row.ask for row in q if
                      type(row.bid) is int and type(row.ask) is int and 0 < row.bid <= row.ask]
            adverse = [px for px in quotes if side*(px-stop)<=0]
            reached = any(side*(px-target)>=0 for px in quotes)
            if adverse and reached:
                from dataclasses import replace
                # Preserve the range of calculable stop-first results; never select a winner.
                stopped = [finish("STOP",px-side*slippage).net_r for px in adverse]
                result = replace(result, possible_net_r={"stop_first_min":min(stopped),
                                 "stop_first_max":max(stopped),"target_first":finish("OBJETIVO",target).net_r})
            return result
        if isinstance(q, Gap):
            return uncertain("CONTINUIDAD_NO_VERIFICADA")
        if (type(q.sequence) is not int or q.sequence < 0
                or any(type(x) is not int for x in (q.bid, q.ask)) or not 0 < q.bid <= q.ask):
            return uncertain("COTIZACION_O_SECUENCIA_INVALIDA")
        key = (at, q.sequence)
        if previous is not None and key <= previous:
            return uncertain("ORDEN_DE_COTIZACIONES_NO_ACREDITADO")
        previous = key
        executable_exit = q.bid if side == 1 else q.ask
        if position is None:
            e = (q.ask if side == 1 else q.bid) + side * slippage
            s = signal.low_h1 - PIP if side == 1 else signal.high_h1 + PIP
            r = side * (e-s)
            if r <= 0 or side * (executable_exit-s) <= 0:
                return Outcome("SIN_ENTRADA", "RIESGO_NO_POSITIVO_O_STOP_YA_TOCADO", signal.case_id)
            position = (e, s, e+side*2*r, r)
            continue
        _, stop, target, _ = position
        if at >= exit_time.utc:
            return finish("CIERRE_HORARIO", executable_exit-side*slippage)
        if side*(executable_exit-stop) <= 0:
            return finish("STOP", executable_exit-side*slippage)
        if side*(executable_exit-target) >= 0:
            return finish("OBJETIVO", target)
    if position is None:
        if end >= min(entry_deadline, entry_to.utc):
            return uncertain("SIN_COTIZACION_EJECUTABLE_EN_60S")
        return Outcome("PENDIENTE", "VENTANA_DE_ENTRADA_ABIERTA", signal.case_id)
    if end >= exit_limit:
        return uncertain("SIN_COTIZACION_PARA_CIERRE_HORARIO")
    e, s, target, _ = position
    return Outcome("PENDIENTE", "POSICION_SIMULADA_ABIERTA", signal.case_id, e, s, target)
