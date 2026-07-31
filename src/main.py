"""Point d'entrée CLI du collecteur."""
from __future__ import annotations

import argparse
from dataclasses import replace

import requests

from .acquisition import fetch_api_page, fetch_page
from .config import Config
from .export import write_jsonl
from .extraction import parse_mission_cards, parse_mission_detail
from .log_utils import RunCounters, log
from .normalize import InvalidMissionError, deduplicate, normalize_mission


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Collecteur NASA Science Missions")
    parser.add_argument("--limit", type=int, default=None, help="Plafond d'objets (<= MAX_OBJECTS)")
    parser.add_argument("--delay", type=float, default=None, help="Délai entre requêtes, en secondes")
    parser.add_argument("--output", type=str, default=None, help="Chemin du fichier de sortie")
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    config = Config.from_env()
    if args.delay is not None:
        config = replace(config, request_delay_seconds=args.delay)

    limit = min(args.limit, config.max_objects) if args.limit else config.max_objects
    output_path = args.output or config.output_path

    counters = RunCounters()
    log(f"Démarrage de la collecte (limite={limit}, délai={config.request_delay_seconds}s)")

    session = requests.Session()
    list_html = fetch_page(config.base_url, config, session=session)
    cards = parse_mission_cards(list_html)

    # page 1 (51 missions) ne suffit pas toujours : on complète via l'API
    # interne seulement si le nombre demandé le justifie (voir docs/architecture.md).
    page_number = 2
    while len(cards) < limit:
        data = fetch_api_page(page_number, config, session=session)
        page_cards = parse_mission_cards(data.get("content", ""))
        if not page_cards:
            break
        cards.extend(page_cards)
        meta = data.get("pagination_meta", {})
        if meta.get("current", page_number) >= meta.get("total", page_number):
            break
        page_number += 1

    cards = cards[:limit]
    counters.seen = len(cards)

    missions = []
    for card in cards:
        detail_url = card.get("url")
        if not detail_url:
            counters.rejected += 1
            continue

        detail_html = fetch_page(detail_url, config, session=session)
        raw = {**card, **parse_mission_detail(detail_html)}

        try:
            missions.append(normalize_mission(raw, source_url=detail_url))
            counters.accepted += 1
        except InvalidMissionError as exc:
            log(f"objet rejeté : {exc}")
            counters.rejected += 1

    before = len(missions)
    missions = deduplicate(missions)
    counters.duplicates = before - len(missions)

    write_jsonl(missions, output_path)
    counters.exported = len(missions)

    log(f"Fin de la collecte : {counters.summary()}")


if __name__ == "__main__":
    main()
