"""Acquisition : récupération des pages HTML brutes.

Responsabilité unique : parler au réseau. Ne fait aucune extraction ni
normalisation. Doit respecter le débit imposé par la fiche de cible
(une requête à la fois, délai configurable, Crawl-delay de robots.txt
si présent).

Diagnostic confirmé (voir docs/architecture.md) : un simple GET suffit,
la page liste et les fiches détail sont en HTML/SSR, aucun rendu
navigateur nécessaire. robots.txt vérifié : aucun chemin interdit.
"""
from __future__ import annotations

import time

import requests

from .config import Config


def fetch_page(url: str, config: Config, session: requests.Session | None = None) -> str:
    """Récupère le HTML brut d'une page, avec délai respecté avant l'appel.

    TODO : gestion des erreurs HTTP (timeout, status != 200), retry
    raisonnable, journalisation de chaque requête.
    """
    session = session or requests.Session()
    time.sleep(config.request_delay_seconds)
    response = session.get(
        url,
        headers={"User-Agent": config.user_agent},
        timeout=15,
    )
    response.raise_for_status()
    return response.text
