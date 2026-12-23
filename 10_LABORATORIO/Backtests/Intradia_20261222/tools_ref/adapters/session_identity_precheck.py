"""Precheck de identidad/observación para sesiones ICT3 — alternativa mínima.

PROVENANCE
  source (no portable tal cual) : 03_DATOS_MERCADO/Validacion/Fuentes_ICT3/session_certification.py.ref
  commit : 5808c02 (rama jarvis/intradia-rentabilidad-20261222)
  deps   : stdlib only

Por qué no es un port literal: el .ref importa export_london (70 KB, ligado a
export_london.EXPECTED_MODE / safe_symbol), motor_smc.instrumentos
(MT5_SYMBOLS, SESSION_INDEX_ALIASES — catálogo de 33 símbolos) y
provider_routing (DUKASCOPY/MT5/routes). Ninguno de esos módulos existe en este
worktree y el .ref valida pruebas de archivo Dukascopy y muestreo de reloj MT5
que requieren datos/terminal reales. Para el piloto offline se prueban solo las
puertas puras y deterministas que el piloto necesita de verdad:

  * identidad de sesión: ventana, fecha, corte UTC/local, prefijo de snapshot_id;
  * coherencia manifest <-> validation <-> opening <-> capture;
  * observe_only: modo, entry_authorized false, ausencia de claves de ejecución;
  * inventario de artefactos: file_count y lista exacta de rutas (catálogo reducido).

No sustituye a la certificación completa (catálogo 33, Dukascopy, reloj MT5):
eso queda BLOQUEADO por falta de módulos y de datos acreditados, y se documenta
como tal en REPORT_TOOLING_REF.md.
"""

from __future__ import annotations

import re
from datetime import date, datetime, timezone
from typing import Iterable, Optional, Sequence

EXPECTED_MODE = "OBSERVE_ONLY_NO_ORDER"

# Claves de ejecución que nunca deben aparecer en un manifeste/captura de laboratorio.
FORBIDDEN_KEYS = frozenset({
    "entry", "order", "fill", "lots", "volume", "pnl", "position",
    "cash_value", "balance", "equity", "margin", "ticket", "deal",
})

SHA256 = re.compile(r"[0-9a-f]{64}")

# Catálogo reducido del piloto (EUR/USD solo). El catálogo completo de 33
# símbolos vive en motor_smc.instrumentos, fuera de este worktree.
PILOT_SYMBOLS = ("EURUSD",)


def expected_snapshot_id_prefix(window_name: str, session_date: date,
                               cutoff_epoch: int) -> str:
    """Prefijo determinista: <ventana sin guiones>_AAAAMMDD_<cutoff>_"""
    return f"{window_name.replace('_', '')}_{session_date:%Y%m%d}_{int(cutoff_epoch)}_"


def _check_time(value, label: str, cutoff: Optional[int], issues: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, int) or isinstance(value, bool) or value > cutoff:
        issues.append(f"{label}: instante posterior al corte o tipo invalido")


def _walk_forbidden(node, prefix: str = "", issues: Optional[list[str]] = None) -> list[str]:
    if issues is None:
        issues = []
    if isinstance(node, dict):
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            if str(key).lower() in FORBIDDEN_KEYS:
                issues.append(f"{path}: clave prohibida")
            _walk_forbidden(value, path, issues)
    elif isinstance(node, (list, tuple)):
        for index, value in enumerate(node):
            _walk_forbidden(value, f"{prefix}[{index}]", issues)
    return issues


def check_observe_only(manifest: dict, capture: Optional[dict] = None) -> list[str]:
    """Modo OBSERVE_ONLY_NO_ORDER y entry_authorized=false en todos los niveles."""
    issues: list[str] = []
    if manifest.get("engine_mode") != EXPECTED_MODE:
        issues.append(f"engine_mode={manifest.get('engine_mode')!r}")
    if manifest.get("entry_authorized", False) is not False:
        issues.append("manifest.entry_authorized debe ser false")
    if capture is not None:
        if capture.get("account_mode") != "DEMO":
            issues.append(f"account_mode={capture.get('account_mode')!r}")
        if capture.get("entry_authorized") is not False:
            issues.append("capture.entry_authorized debe ser false")
    _walk_forbidden(manifest, "manifest", issues)
    if capture is not None:
        _walk_forbidden(capture, "capture", issues)
    return issues


def check_identity(manifest: dict, validation: dict, opening: dict, capture: dict,
                   window, day: date, cutoff: int,
                   symbols_requested: Sequence[str] = PILOT_SYMBOLS) -> list[str]:
    """Coherencia de identidad de sesión entre los cuatro artefactos."""
    issues: list[str] = []
    expected_prefix = expected_snapshot_id_prefix(window.name, day, cutoff)

    if window.is_weekday(day) is False:
        issues.append("la fecha no es hábil en el mercado de la ventana")
    if manifest.get("session") != window.name:
        issues.append("manifest.session != ventana")
    if validation.get("session") != window.name:
        issues.append("validation.session != ventana")
    if (manifest.get("session_date") != str(day)
            or validation.get("session_date") != str(day)
            or manifest.get("session_date") != validation.get("session_date")):
        issues.append("manifest/validation session_date != fecha de sesión")
    if (manifest.get("snapshot_cutoff_utc") != cutoff
            or validation.get("cutoff") != cutoff
            or manifest.get("snapshot_cutoff_utc") != validation.get("cutoff")):
        issues.append("manifest/validation cutoff != corte calculado")
    if manifest.get("snapshot_cutoff_local") != window.cutoff(day).isoformat():
        issues.append("snapshot_cutoff_local != corte local IANA")
    if manifest.get("expected_cutoff_from_date") != cutoff:
        issues.append("expected_cutoff_from_date != corte desde la fecha")
    if manifest.get("cutoff_matches_date") is not True:
        issues.append("cutoff_matches_date no es true")
    doc_id = manifest.get("snapshot_id")
    if not isinstance(doc_id, str) or not doc_id.startswith(expected_prefix):
        issues.append(f"snapshot_id no tiene el prefijo esperado {expected_prefix!r}")
    if validation.get("snapshot_id") != opening.get("snapshot_id") != doc_id:
        issues.append("snapshot_id no coincide entre manifest/validation/opening")
    if opening.get("session") != window.name or opening.get("session_date") != str(day):
        issues.append("opening no corresponde a la sesión/fecha")
    if opening.get("cutoff_epoch") != cutoff:
        issues.append("opening.cutoff_epoch != corte")
    if capture.get("session") != window.name or capture.get("session_date") != str(day):
        issues.append("capture no corresponde a la sesión/fecha")
    if manifest.get("symbols_requested") != list(symbols_requested):
        issues.append("symbols_requested no coincide con el catálogo del piloto")
    return issues


def expected_artifact_paths(instrument_symbols: Sequence[str] = PILOT_SYMBOLS,
                           manifest: Optional[dict] = None) -> set[str]:
    """Inventario mínimo esperado (evidencia + instrumento)."""
    instrument_symbols = tuple(
        (manifest or {}).get("coverage", {}).get("coverage_by_symbol_tf", {}).keys()
        or instrument_symbols
    )
    paths = {
        "capture.json", "opening_m15.json", "freshness_report.json",
        "symbol_resolution.json", "provider_report.json", "data_quality.json",
        "validation.json", "snapshot_global.md",
    }
    for symbol in instrument_symbols:
        safe = str(symbol).replace("/", "_")
        for source in ("analysis.json", "analysis.md", "chart_objects.json",
                       "events.json", "liquidity.json", "poi.json"):
            paths.add(f"instruments/{safe}/{source}")
    return paths


def check_inventory(manifest: dict, instrument_symbols: Sequence[str] = PILOT_SYMBOLS) -> list[str]:
    """file_count y lista exacta de rutas (sin rutas absolutas ni fuera del snapshot)."""
    issues: list[str] = []
    expected = expected_artifact_paths(instrument_symbols, manifest)
    listed = {entry.get("path") for entry in manifest.get("files", []) if isinstance(entry, dict)}
    if manifest.get("file_count") != len(expected):
        issues.append(f"file_count={manifest.get('file_count')} != esperado {len(expected)}")
    if listed != expected:
        missing = sorted(expected - listed)
        extra = sorted(listed - expected)
        if missing:
            issues.append(f"rutas faltantes: {missing[:5]}{'...' if len(missing) > 5 else ''}")
        if extra:
            issues.append(f"rutas inesperadas: {extra[:5]}{'...' if len(extra) > 5 else ''}")
    for entry in manifest.get("files", []):
        path = str(entry.get("path", ""))
        if path.startswith("/") or ".." in path.split("/"):
            issues.append(f"ruta no segura: {path}")
        digest = entry.get("sha256")
        if not isinstance(digest, str) or not SHA256.fullmatch(digest):
            issues.append(f"sha256 invalido: {path}")
        size = entry.get("bytes")
        if not isinstance(size, int) or isinstance(size, bool) or size < 0:
            issues.append(f"bytes invalido: {path}")
    return issues


def precheck(manifest: dict, validation: dict, opening: dict, capture: dict, window,
            day: date, cutoff: int, instrument_symbols: Sequence[str] = PILOT_SYMBOLS) -> dict:
    """Ejecuta las puertas puras y devuelve estado + problemas por grupo."""
    issues = {
        "identity": check_identity(manifest, validation, opening, capture, window, day, cutoff,
                                 instrument_symbols),
        "observe_only": check_observe_only(manifest, capture),
        "inventory": check_inventory(manifest, instrument_symbols),
    }
    flat = [item for group in issues.values() for item in group]
    return {
        "status": "PASS" if not flat else "FAIL",
        "issues": flat,
        "by_group": issues,
        "eligible": not flat,
        "promotable": False,  # el piloto nunca promociona: no hay ejecución
        "engine_mode": EXPECTED_MODE,
        "entry_authorized": False,
    }