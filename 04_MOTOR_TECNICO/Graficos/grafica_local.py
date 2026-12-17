"""Render all closed input candles in a static local HTML, without another feed."""
from datetime import datetime, timezone
from html import escape

from contrato_velas import FRAMES, MODE, canonical, same_rows, validate


def graph(capture, reading):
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
        close = datetime.fromtimestamp(capture["frames"][frame]["latest_closed_by_utc_epoch"], timezone.utc)
        sections.append(f'<section data-frame="{frame}" data-row-sha256="{accepted[frame]}"><h2>{frame}</h2>'
                        f'<p>{len(rows)} velas cerradas · Último cierre acreditado a más tardar {close:%H:%M UTC} · '
                        f'{len(reading["events"][frame])} FVG observados</p>'
                        f'<svg role="img" aria-label="Velas {frame}" viewBox="0 0 884 242">{"".join(marks)}</svg></section>')
    sym = escape(capture["symbol"])
    cid = escape(capture["capture_id"])
    html = (f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>ICT 4.0 · {sym}</title><style>body{{background:#111925;color:#e7eef7;font:16px system-ui;max-width:940px;margin:30px auto;padding:16px}}'
            'section{background:#202b3b;padding:16px;margin:18px 0;border-radius:12px}svg{width:100%;background:#121925}code{overflow-wrap:anywhere}</style>'
            f'<main data-capture-id="{cid}"><h1>{sym} · ForexClub demo</h1><p>Solo observación. Sin órdenes.</p>'
            f'<p>Captura <code>{cid}</code></p><p>Las etiquetas de las velas usan el reloj del proveedor; no certifican horarios históricos UTC.</p>'
            f'{"".join(sections)}</main></html>')
    return html, accepted
