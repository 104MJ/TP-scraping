"""Export des objets Mission vers un fichier ouvert (JSONL par défaut)."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .normalize import Mission


def write_jsonl(missions: list[Mission], output_path: str) -> None:
    """Écrit un objet Mission par ligne au format JSON Lines."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for mission in missions:
            f.write(json.dumps(asdict(mission), ensure_ascii=False))
            f.write("\n")
