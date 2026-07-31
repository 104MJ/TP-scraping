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


# API interne (wp-json) repérée au diagnostic : utilisée seulement si la page 1
# (51 missions) ne suffit pas à atteindre le nombre demandé. response_format=html
# renvoie un fragment HTML directement exploitable par parse_mission_cards.
API_URL_TEMPLATE = (
    "https://science.nasa.gov/wp-json/smd/v1/content-list/"
    "?block_id=all-missions&exclude_child_terms=false&exclude_child_pages=true"
    "&layout=grid&listing_page=no&listing_page_category_id=0&number_of_items=51"
    "&order=ASC&orderby=title&current_page={page}&requesting_id=47243&science_only=true"
    "&show_content_type_tags=no&show_excerpts=yes&show_pagination=true"
    "&show_publish_date=no&show_readtime=no&show_thumbnails=yes"
    "&calendar_overflow_mode=modal&response_format=html&show_drafts=false"
    "&use_content_term_filters=false&filter_logic=default&post_types=mission"
    "&base_terms=%7B%22category%22%3A%22%22%2C%22science-org%22%3A%22%22%2C"
    "%22internal-terms%22%3A%22%22%2C%22news-tags%22%3A%22%22%7D"
)


def fetch_api_page(page_number: int, config: Config, session: requests.Session | None = None) -> dict:
    """Récupère une page supplémentaire de missions via l'API interne (page >= 2)."""
    session = session or requests.Session()
    time.sleep(config.request_delay_seconds)
    response = session.get(
        API_URL_TEMPLATE.format(page=page_number),
        headers={"User-Agent": config.user_agent},
        timeout=15,
    )
    response.raise_for_status()
    return response.json()
