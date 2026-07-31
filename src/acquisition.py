"""Acquisition : récupération des pages HTML brutes (voir docs/architecture.md)."""
from __future__ import annotations

import time

import requests

from .config import Config


def fetch_page(url: str, config: Config, session: requests.Session | None = None) -> str:
    """Récupère le HTML brut d'une page, avec délai respecté avant l'appel."""
    # TODO : gestion des erreurs HTTP et retry
    session = session or requests.Session()
    time.sleep(config.request_delay_seconds)
    response = session.get(
        url,
        headers={"User-Agent": config.user_agent},
        timeout=15,
    )
    response.raise_for_status()
    return response.text
