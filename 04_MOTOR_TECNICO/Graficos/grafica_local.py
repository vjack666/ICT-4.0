"""Render all closed input candles in a static local HTML, without another feed."""
from datetime import datetime, timezone
from html import escape

from visor_interactivo import embed_interactive

from contrato_velas import FRAMES, MODE, canonical, same_rows, validate


def graph(capture, reading):
    page, hashes = _graph(capture, reading)
    return embed_interactive(page), hashes


def graph_bos(capture):
    from bos_observacion import analyze_bos

    structure = analyze_bos(capture)
    page, hashes = _graph(capture, structure, structure["frames"])
    return embed_interactive(page), hashes


def _graph(capture, reading, structure=None):
    validate(capture)
    accepted = same_rows(capture)
    if (reading.get("capture_id") != capture["capture_id"] or reading.get("row_sha256") != accepted
            or reading.get("mode") != MODE or reading.get("entry_authorized") is not False):
        raise ValueError("El análisis no corresponde al archivo de velas.")
    sections = []
    for frame in FRAMES:
        rows = capture["frames"][frame]["rows"]
        low = min(r["low"] for r in rows)
        high = max(r["high"] for r in rows)
        step = 840 / len(rows)

        def y(price):
            return 226 - (price - low) / max(high-low, 0.00000001) * 206

        marks = []
        for i, r in enumerate(rows):
            x = 22 + (i+0.5)*step
            color = "#3dd6a1" if r["close"] >= r["open"] else "#ff8b82"
            op, cl = y(r["open"]), y(r["close"])
            title = (f"Hora bróker: {r['open_broker_epoch']} · Apertura {r['open']} · "
                     f"Máximo {r['high']} · Mínimo {r['low']} · Cierre {r['close']}")
            payload = escape(canonical([r[k] for k in ("open", "high", "low", "close")]).decode(), quote=True)
            marks.append(f'<g data-open-broker="{r["open_broker_epoch"]}" data-ohlc="{payload}"><title>{escape(title)}</title>'
                         f'<line x1="{x:.2f}" x2="{x:.2f}" y1="{y(r["high"]):.2f}" y2="{y(r["low"]):.2f}" stroke="{color}"/>'
                         f'<rect x="{x - step*.25:.2f}" width="{step*.5:.2f}" y="{min(op,cl):.2f}" height="{max(1,abs(op-cl)):.2f}" fill="{color}"/></g>')
        note = ""
        if structure is not None:
            index = {r["open_broker_epoch"]: i for i, r in enumerate(rows)}
            events = structure[frame]["breaks"]
            bos = [event for event in events if event["kind"] == "BOS_OBSERVED"]
            for event in bos:
                pivot = event["pivot"]
                level = pivot["level"]
                origin = pivot["pivot_open_broker_epoch"]
                crossed = event["break_open_broker_epoch"]
                left = 22 + (index[origin] + 0.5) * step
                right = 22 + (index[crossed] + 0.5) * step
                color = "#ffcf73"
                direction = "alcista" if event["direction"] == "UP" else "bajista"
                marks.append(
                    f'<g data-bos-pivot="{origin}" data-bos-break="{crossed}" data-level="{level}" '
                    f'data-close="{event["close"]}" data-direction="{event["direction"]}">'
                    f'<title>BOS {direction}: nivel {level}; cierre {event["close"]}</title>'
                    f'<line x1="{left:.2f}" x2="{right:.2f}" y1="{y(level):.2f}" y2="{y(level):.2f}" '
                    f'stroke="{color}" stroke-width="2" stroke-dasharray="5 3"/>'
                    f'<circle class="pivot" cx="{left:.2f}" cy="{y(level):.2f}" r="4" fill="{color}"/>'
                    f'<circle class="break" cx="{right:.2f}" cy="{y(event["close"]):.2f}" r="5" '
                    f'fill="none" stroke="{color}" stroke-width="2"/></g>'
                )
            if bos:
                event = bos[-1]
                side = "por encima" if event["direction"] == "UP" else "por debajo"
                note = (f'Último BOS: cerró en {event["close"]}, {side} del nivel {event["pivot"]["level"]}. '
                        'Es una ruptura observada, no una entrada.')
            else:
                note = "Sin BOS: no se marcó una ruptura de continuación en estas velas."
            other = len(events) - len(bos)
            if other:
                note += f" Otros cruces que no cuentan como BOS: {other}."
        else:
            note = f'{len(reading["events"][frame])} FVG observados'
        close = datetime.fromtimestamp(capture["frames"][frame]["latest_closed_by_utc_epoch"], timezone.utc)
        sections.append(f'<section data-frame="{frame}" data-row-sha256="{accepted[frame]}"><h2>{frame}</h2>'
                        f'<p>{len(rows)} velas cerradas · Último cierre acreditado a más tardar {close:%H:%M UTC} · '
                        f'{note}</p>'
                        f'<svg role="img" aria-label="Velas {frame}" viewBox="0 0 884 242">{"".join(marks)}</svg></section>')
    sym = escape(capture["symbol"])
    cid = escape(capture["capture_id"])
    cutoff = datetime.fromtimestamp(capture["cutoff_utc_epoch"], timezone.utc)
    legend = f'<p>Lectura de un corte guardado: {cutoff:%Y-%m-%d %H:%M UTC}. No es un precio en vivo.</p>'
    if structure is not None:
        legend += '<p>Marca dorada: nivel previo y vela que cerró al otro lado.</p>'
    html = (f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>ICT 4.0 · {sym}</title><style>body{{background:#111925;color:#e7eef7;font:16px system-ui;max-width:940px;margin:30px auto;padding:16px}}'
            'section{background:#202b3b;padding:16px;margin:18px 0;border-radius:12px}svg{width:100%;background:#121925}code{overflow-wrap:anywhere}</style>'
            f'<main data-capture-id="{cid}"><h1>{sym} · ForexClub demo</h1><p>Solo observación. Sin órdenes.</p>'
            f'<p>Captura <code>{cid}</code></p><p>Las etiquetas de las velas usan el reloj del proveedor; no certifican horarios históricos UTC.</p>'
            f'{legend}{"".join(sections)}</main></html>')
    return html, accepted
