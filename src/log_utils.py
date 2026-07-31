"""Journalisation minimale : traces horodatées.

Objectif : pouvoir dire, à la fin d'une collecte, combien d'objets ont
été vus, acceptés, rejetés et exportés.
"""
from __future__ import annotations

import datetime as dt


def log(message: str) -> None:
    timestamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    print(f"[{timestamp}] {message}")


class RunCounters:
    """Compteurs d'exécution, à afficher en fin de collecte."""

    def __init__(self) -> None:
        self.seen = 0
        self.accepted = 0
        self.rejected = 0
        self.exported = 0
        self.duplicates = 0

    def summary(self) -> str:
        return (
            f"vus={self.seen} acceptés={self.accepted} "
            f"rejetés={self.rejected} doublons={self.duplicates} "
            f"exportés={self.exported}"
        )
