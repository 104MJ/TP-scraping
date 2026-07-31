"""Configuration centralisée du collecteur. Aucune valeur secrète ici."""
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
        """Charge la configuration depuis les variables d'environnement."""
        # TODO : charger un .env si besoin (python-dotenv ou lecture manuelle)
        return cls(
            base_url=os.environ.get("BASE_URL", "https://science.nasa.gov/science-missions/"),
            max_objects=int(os.environ.get("MAX_OBJECTS", "60")),
            request_delay_seconds=float(os.environ.get("REQUEST_DELAY_SECONDS", "1.5")),
            output_format=os.environ.get("OUTPUT_FORMAT", "jsonl"),
            output_path=os.environ.get("OUTPUT_PATH", "samples/sample_output.jsonl"),
            user_agent=os.environ.get("USER_AGENT", "tp-scraping-mj/1.0"),
        )
