"""Contrôle sans réseau : python tests/verif.py — rejoue l'extraction sur
des pages enregistrées, affiche OK/ÉCHEC pour 3 contrôles (nb d'objets,
une normalisation, déduplication/rejet)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))  # pour importer src/ en lancant ce fichier directement

from src.extraction import parse_mission_cards, parse_mission_detail
from src.normalize import InvalidMissionError, deduplicate, normalize_date, normalize_mission

FIXTURES = Path(__file__).parent / "fixtures"
LIST_PAGE = FIXTURES / "sample_list.html"
DETAIL_PAGE = FIXTURES / "sample_detail.html"

EXPECTED_CARD_COUNT = 51  # constaté au diagnostic sur cette page enregistrée
EXPECTED_LAUNCH_DATE = "2018-12-05"  # 3D Tissue Chips, brut "Dec. 5, 2018"


def check(label: str, condition: bool) -> bool:
    print(f"[{'OK' if condition else 'ÉCHEC'}] {label}")
    return condition


def main() -> int:
    if not LIST_PAGE.exists() or not DETAIL_PAGE.exists():
        print(f"[ÉCHEC] page(s) enregistrée(s) absente(s) dans {FIXTURES}")
        return 1

    results = []

    # 1. Nombre d'objets extraits d'une page enregistrée
    cards = parse_mission_cards(LIST_PAGE.read_text(encoding="utf-8"))
    results.append(
        check(f"nombre de cartes = {EXPECTED_CARD_COUNT} (obtenu {len(cards)})", len(cards) == EXPECTED_CARD_COUNT)
    )

    # 2. Une normalisation (date), rejouée sur une fiche détail enregistrée
    detail = parse_mission_detail(DETAIL_PAGE.read_text(encoding="utf-8"))
    normalized = normalize_date(detail.get("launch_date_raw"))
    results.append(
        check(f"normalisation de date = {EXPECTED_LAUNCH_DATE!r} (obtenu {normalized!r})",
              normalized == EXPECTED_LAUNCH_DATE)
    )

    # 3. Déduplication et rejet d'un objet incomplet
    pair = [
        normalize_mission({"name": "X", "url": "https://example.com/mission/x/"}, source_url="https://example.com"),
        normalize_mission({"name": "X", "url": "https://example.com/mission/x/"}, source_url="https://example.com"),
    ]
    dedup_ok = len(deduplicate(pair)) == 1

    rejet_ok = False
    try:
        normalize_mission({"name": None, "url": None}, source_url="https://example.com")
    except InvalidMissionError:
        rejet_ok = True

    results.append(check("déduplication (2 identiques -> 1) et rejet d'un objet incomplet", dedup_ok and rejet_ok))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
