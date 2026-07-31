"""Normalisation, validation et déduplication des objets Mission."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass

from .log_utils import log


@dataclass(frozen=True)
class Mission:
    id: str
    name: str
    status: str | None
    type: list[str] | None
    target: list[str] | None
    launch_date: str | None  # ISO 8601 (AAAA-MM-JJ), None si absent ou illisible
    summary: str | None
    url: str
    source_url: str
    collected_at: str  # ISO 8601 avec fuseau


class InvalidMissionError(ValueError):
    """Champ obligatoire manquant : signal visible, pas un enregistrement incomplet."""


def build_id(url: str) -> str:
    """Identifiant = dernier segment de l'URL (.../mission/cassini/ -> "cassini")."""
    return url.rstrip("/").rsplit("/", 1)[-1]


def normalize_text(raw: str | None) -> str | None:
    """Espaces superflus retirés, chaîne vide ramenée à None."""
    if raw is None:
        return None
    cleaned = " ".join(raw.split())
    return cleaned or None


def normalize_date(raw: str | None) -> str | None:
    """'Oct. 15, 1997' -> '1997-10-15'. None si vide ou format inconnu (journalisé)."""
    if not raw:
        return None
    cleaned = raw.replace(".", "").strip()
    try:
        parsed = dt.datetime.strptime(cleaned, "%b %d, %Y")
        return parsed.date().isoformat()
    except ValueError:
        log(f"normalisation de date échouée pour la valeur brute : {raw!r}")
        return None


def choose_type(type_values: list[str], programs_values: list[str]) -> list[str] | None:
    """Repli mission-type-* -> mission-programs-* (voir docs/architecture.md)."""
    if type_values:
        return type_values
    if programs_values:
        return programs_values
    return None


def normalize_mission(raw: dict, source_url: str) -> Mission:
    """Construit un Mission valide. Lève InvalidMissionError si name/url manquent."""
    name = normalize_text(raw.get("name"))
    url = raw.get("url")
    if not name or not url:
        raise InvalidMissionError(f"champ obligatoire manquant dans {raw!r}")

    status_values = raw.get("status_values") or []

    return Mission(
        id=build_id(url),
        name=name,
        status=status_values[0] if status_values else None,
        type=choose_type(raw.get("type_values", []), raw.get("programs_values", [])),
        target=raw.get("target_values") or None,
        launch_date=normalize_date(raw.get("launch_date_raw")),
        summary=normalize_text(raw.get("summary")),
        url=url,
        source_url=source_url,
        collected_at=now_iso(),
    )


def deduplicate(missions: list[Mission]) -> list[Mission]:
    """Retire les doublons sur `id`, garde la première occurrence."""
    seen: set[str] = set()
    unique: list[Mission] = []
    for mission in missions:
        if mission.id in seen:
            continue
        seen.add(mission.id)
        unique.append(mission)
    return unique


def now_iso() -> str:
    """Horodatage de collecte, avec fuseau, au format ISO 8601."""
    return dt.datetime.now(dt.timezone.utc).isoformat()
