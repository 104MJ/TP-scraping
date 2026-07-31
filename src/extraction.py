"""Extraction : transforme le HTML en dictionnaires bruts (voir docs/architecture.md, ancrage)."""
from __future__ import annotations

from bs4 import BeautifulSoup


def extract_taxonomy_values(class_list: list[str], prefix: str) -> list[str]:
    """Valeurs de taxonomie WordPress (classes CSS <prefix><slug> sur <article>)."""
    return [token[len(prefix):] for token in class_list if token.startswith(prefix)]


def parse_mission_cards(html: str) -> list[dict]:
    """Extrait les cartes mission de la page liste (ou d'un fragment de l'API de pagination)."""
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".content-list-item-mission")

    results = []
    for card in cards:
        heading = card.select_one(".hds-a11y-heading-22")
        link = card.select_one("a.hds-content-item-heading")
        summary = card.select_one(".hds-content-item-inner p")
        results.append(
            {
                "name": heading.get_text(strip=True) if heading else None,
                "url": link.get("href") if link else None,
                "summary": summary.get_text(strip=True) if summary else None,
            }
        )
    return results


def parse_mission_detail(html: str) -> dict:
    """Extrait status/type/target/launch_date d'une fiche mission (taxonomie + panneau de faits)."""
    soup = BeautifulSoup(html, "lxml")

    article = soup.select_one("article.mission")
    class_list = article.get("class", []) if article else []

    status_values = extract_taxonomy_values(class_list, "mission-status-")
    type_values = extract_taxonomy_values(class_list, "mission-type-")
    target_values = extract_taxonomy_values(class_list, "mission-target-")
    programs_values = extract_taxonomy_values(class_list, "mission-programs-")

    # "Launch" n'est pas à position fixe : on cherche l'étiquette, puis sa valeur voisine.
    launch_date_raw = None
    for label in soup.select("p.label"):
        if label.get_text(strip=True) == "Launch":
            wrapper = label.find_parent()
            value_element = wrapper.find_next_sibling() if wrapper else None
            if value_element:
                launch_date_raw = value_element.get_text(strip=True)
            break

    return {
        "status_values": status_values,
        "type_values": type_values,
        "target_values": target_values,
        "programs_values": programs_values,
        "launch_date_raw": launch_date_raw,
    }
