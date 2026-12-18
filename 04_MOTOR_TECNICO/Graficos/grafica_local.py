"""Render all closed input candles in a static local HTML, without another feed."""
from datetime import datetime, timezone
from html import escape

from visor_interactivo import embed_interactive

from contrato_velas import FRAMES, MODE, canonical, same_rows, validate


from estructura_activa import PROFILE, analyze_structure, visible_events


def graph(capture, reading, root=None):
    structure = reading.get("structure")
    if structure is None:
        structure = analyze_structure(capture, root)
    if (structure.get("profile") != PROFILE
            or structure.get("capture_id") != capture["capture_id"]
            or structure.get("row_sha256") != capture["row_sha256"]
            or structure.get("cutoff_utc_epoch") != capture["cutoff_utc_epoch"]
            or structure.get("mode") != MODE or structure.get("entry_authorized") is not False):
        raise ValueError("La estructura no corresponde al corte de la captura.")
    page, hashes = _graph(capture, reading, structure["frames"], structure["last_choch"])
    return embed_interactive(page), hashes


def graph_bos(capture, root=None):
    structure = analyze_structure(capture, root)
    page, hashes = _graph(capture, structure, structure["frames"], structure["last_choch"])
    return embed_interactive(page), hashes


def _graph(capture, reading, structure, references):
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
            turns = structure[frame]["choch"]
            for event in visible_events(structure[frame]):
                pivot = event["pivot"]
                level = pivot["level"]
                origin = pivot["pivot_open_broker_epoch"]
                crossed = event["break_open_broker_epoch"]
                left = 22 + (index[origin] + 0.5) * step
                right = 22 + (index[crossed] + 0.5) * step
                label = "CHoCH" if event["kind"] == "CHOCH_OBSERVED" else "BOS"
                color = "#b8a0ff" if label == "CHoCH" else "#ffcf73"
                direction = "alcista" if event["direction"] == "UP" else "bajista"
                stage = {"CONTINUACION": "continuación", "AVISO_GIRO": "aviso de giro",
                         "CONFIRMA_GIRO": "confirma el giro"}[event["stage"]]
                marks.append(
                    f'<g data-structure="{label}" data-pivot="{origin}" data-break="{crossed}" data-level="{level}" '
                    f'data-close="{event["close"]}" data-direction="{event["direction"]}" data-stage="{event["stage"]}">'
                    f'<title>{label} {direction}, {stage}: nivel {level}; cierre {event["close"]}</title>'
                    f'<line x1="{left:.2f}" x2="{right:.2f}" y1="{y(level):.2f}" y2="{y(level):.2f}" '
                    f'stroke="{color}" stroke-width="2" stroke-dasharray="5 3"/>'
                    f'<circle class="pivot" cx="{left:.2f}" cy="{y(level):.2f}" r="3" fill="{color}"/>'
                    f'<circle class="break" cx="{right:.2f}" cy="{y(event["close"]):.2f}" r="5" fill="none" '
                    f'stroke="{color}" stroke-width="2"/></g>'
                )
            if bos:
                event = bos[-1]
                side = "por encima" if event["direction"] == "UP" else "por debajo"
                note = (f'Último BOS: cerró en {event["close"]}, {side} del nivel {event["pivot"]["level"]}. '
                        'Es una ruptura observada, no una entrada.')
                if event["stage"] == "CONFIRMA_GIRO":
                    note += " Este BOS confirmó el giro que avisó el CHoCH."
            else:
                note = "Sin BOS: no se marcó una ruptura de continuación en estas velas."
            reference = (references or {}).get(frame)
            ref_attrs = ""
            if reference or turns:
                turn = reference["event"] if reference else turns[-1]
                historical = reference and reference["capture_id"] != capture["capture_id"]
                ref_origin = reference["capture_id"] if reference else capture["capture_id"]
                ref_level = turn["pivot"]["level"]
                ref_attrs = (f' data-last-choch-level="{ref_level}" data-last-choch-origin="{ref_origin}"'
                             f' data-last-choch-close-broker="{turn["break_closed_by_broker_epoch"]}"')
                label = "CHoCH anterior conservado" if historical else "Último CHoCH"
                if historical:
                    time = datetime.fromtimestamp(reference["capture_cutoff_utc_epoch"], timezone.utc)
                    note += f' Referencia registrada en el corte {time:%Y-%m-%d %H:%M UTC}.'
                note += (f' {label}: cierre {turn["close"]} cruzó el nivel protegido '
                         f'{turn["pivot"]["level"]}. Es un aviso, no un giro confirmado.')
            else:
                note += " Sin CHoCH registrado en las capturas disponibles."
            if "events" in reading:
                from lectura_fvg import invalidation_index

                active = 0
                for zone in reading["events"][frame]:
                    birth=zone["confirmed_bar_broker_epoch"]
                    if invalidation_index(rows,index[birth],zone) is not None:
                        continue
                    active+=1
                    zlow,zhigh=zone["low"],zone["high"]
                    side="UP" if zone["direction"]=="BULLISH" else "DOWN"
                    color="#61dab8" if side=="UP" else "#ff9da6"
                    left=22+(index[birth]+.5)*step
                    width=22+len(rows)*step-left
                    marks.insert(0, f'<rect data-zone="{birth}" data-direction="{side}" data-low="{zlow}" '
                                   f'data-high="{zhigh}" x="{left:.2f}" y="{y(zhigh):.2f}" '
                                   f'width="{width:.2f}" height="{y(zlow)-y(zhigh):.2f}" fill="{color}" '
                                   f'fill-opacity=".16" stroke="{color}"/>')
                note += f' {len(reading["events"][frame])} FVG observados, {active} activos.'
            other = len(events) - len(bos)
            if other:
                note += f" Otros cruces que no cuentan como BOS: {other}."
        close = datetime.fromtimestamp(capture["frames"][frame]["latest_closed_by_utc_epoch"], timezone.utc)
        sections.append(f'<section data-frame="{frame}" data-row-sha256="{accepted[frame]}"{ref_attrs}><h2>{frame}</h2>'
                        f'<p>{len(rows)} velas cerradas · Último cierre acreditado a más tardar {close:%H:%M UTC} · '
                        f'{note}</p>'
                        f'<svg role="img" aria-label="Velas {frame}" viewBox="0 0 884 242">{"".join(marks)}</svg></section>')
    sym = escape(capture["symbol"])
    cid = escape(capture["capture_id"])
    cutoff = datetime.fromtimestamp(capture["cutoff_utc_epoch"], timezone.utc)
    legend = f'<p>Lectura de un corte guardado: {cutoff:%Y-%m-%d %H:%M UTC}. No es un precio en vivo.</p>'
    if structure is not None:
        legend += '<p>BOS: línea dorada. CHoCH: línea violeta punteada. FVG: rectángulo entre dos precios.</p>'
    html = (f'<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<title>ICT 4.0 · {sym}</title><style>body{{background:#111925;color:#e7eef7;font:16px system-ui;max-width:940px;margin:30px auto;padding:16px}}'
            'section{background:#202b3b;padding:16px;margin:18px 0;border-radius:12px}svg{width:100%;background:#121925}code{overflow-wrap:anywhere}</style>'
            f'<main data-capture-id="{cid}"><h1>{sym} · ForexClub demo</h1><p>Solo observación. Sin órdenes.</p>'
            f'<p>Captura <code>{cid}</code></p><p>Las etiquetas de las velas usan el reloj del proveedor; no certifican horarios históricos UTC.</p>'
            f'{legend}{"".join(sections)}</main></html>')
    return html, accepted
