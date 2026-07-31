"""Configuration centralisée du collecteur.

Toutes les valeurs modifiables (URL de départ, volume, délai, format de
sortie) vivent ici et non dispersées dans le code. Aucune valeur secrète
ne doit figurer dans ce fichier ni dans config.example.
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    base_url: str
    max_objects: int
    request_delay_seconds: float
    output_format: str
    output_path: str
    user_agent: str

    @classmethod
    def from_env(cls, env_path: str | None = None) -> "Config":
        """Charge la configuration depuis les variables d'environnement.

        TODO : brancher un chargement de fichier .env si utile (ex: via
        python-dotenv, ou lecture manuelle simple pour rester sans
        dépendance supplémentaire).
        """
        return cls(
            base_url=os.environ.get("BASE_URL", "https://science.nasa.gov/science-missions/"),
            max_objects=int(os.environ.get("MAX_OBJECTS", "60")),
            request_delay_seconds=float(os.environ.get("REQUEST_DELAY_SECONDS", "1.5")),
            output_format=os.environ.get("OUTPUT_FORMAT", "jsonl"),
            output_path=os.environ.get("OUTPUT_PATH", "samples/sample_output.jsonl"),
            user_agent=os.environ.get("USER_AGENT", "tp-scraping-mj/1.0"),
        )
