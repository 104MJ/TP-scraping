"""Contrôle sans réseau : python tests/verif.py — rejoue l'extraction sur
une page enregistrée, affiche OK/ÉCHEC pour 3 contrôles (nb d'objets,
une normalisation, déduplication/rejet)."""
from __future__ import annotations

import sys
from pathlib import Path

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "sample_page.html"


def check(label: str, condition: bool) -> bool:
    print(f"[{'OK' if condition else 'ÉCHEC'}] {label}")
    return condition


def main() -> int:
    if not FIXTURE_PATH.exists():
        print(f"[ÉCHEC] page enregistrée absente : {FIXTURE_PATH}")
        print("TODO : enregistrer une page réelle dans tests/fixtures/sample_page.html")
        return 1

    results = []

    # TODO contrôle 1 : nombre d'objets extraits
    results.append(check("nombre d'objets extraits", False))

    # TODO contrôle 2 : une normalisation (ex: date)
    results.append(check("normalisation appliquée", False))

    # TODO contrôle 3 : déduplication / rejet d'un objet incomplet
    results.append(check("déduplication ou rejet", False))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
