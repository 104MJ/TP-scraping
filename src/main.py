"""Point d'entrée CLI du collecteur.

TODO : brancher les arguments --limit / --delay / --output sur Config,
appeler acquisition -> extraction -> normalize -> export, et afficher le
RunCounters.summary() en fin d'exécution.
"""
from __future__ import annotations

import argparse

from .config import Config
from .log_utils import RunCounters, log


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Collecteur NASA Science Missions")
    parser.add_argument("--limit", type=int, default=None, help="Plafond d'objets (<= MAX_OBJECTS)")
    parser.add_argument("--delay", type=float, default=None, help="Délai entre requêtes, en secondes")
    parser.add_argument("--output", type=str, default=None, help="Chemin du fichier de sortie")
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    config = Config.from_env()
    counters = RunCounters()

    log("Démarrage de la collecte (squelette non implémenté)")
    # TODO : boucle d'acquisition -> extraction -> normalisation -> export
    log(f"Fin de la collecte : {counters.summary()}")


if __name__ == "__main__":
    main()
