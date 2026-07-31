# TP Scraping individuel — NASA Science Missions (cible S02)

## Cible et périmètre

- Site : NASA Science Missions
- URL de départ : https://science.nasa.gov/science-missions/
- Objet collecté : `Mission`
- Volume maximum : 60 objets (plafond, pas un objectif)
- Champs minimaux : `name, status, type, target, launch_date, summary, url`
- Type de rendu (confirmé par le diagnostic du 30-31/07/2026) : HTML/SSR pour la page liste (51 cartes présentes dans la réponse HTTP brute, avant JavaScript) et pour les fiches détail. La pagination au-delà de la page 1 est pilotée par JavaScript, via une API interne publique (`wp-json/smd/v1/content-list`), vérifiée sans cookie ni authentification.
- Périmètre retenu : la page 1 (51 missions, HTML/SSR) plus, si besoin pour approcher le plafond de 60, un appel à l'API de pagination pour quelques missions supplémentaires. Chaque mission listée est enrichie via sa fiche détail (`/mission/<slug>/`), où vivent `status`, `type`, `target`, `launch_date`.
- `robots.txt` : `User-agent: * / Allow: /`, aucun chemin interdit. Le détail complet est dans `docs/architecture.md`.

Détail des preuves (chiffres, comparaisons, structure HTML) dans `docs/architecture.md`, rubrique Diagnostic.

## Prérequis

- Python 3.11 ou plus
- Dépendances listées dans `requirements.txt`

## Installation

```
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp config.example .env         # puis ajuster si besoin, sans secret
```

## Lancement (collecte limitée)

TODO : commande exacte une fois `src/main.py` implémenté, par exemple :

```
python -m src.main --limit 10 --delay 1.5 --output samples/sample_output.jsonl
```

## Vérification (sans réseau)

```
python tests/verif.py
```

Rejoue l'extraction sur une page HTML enregistrée dans `tests/fixtures/` et affiche `OK`/`ECHEC` pour chaque contrôle : nombre d'objets extraits, une normalisation, la déduplication (ou le rejet d'un objet incomplet).

## Architecture

Voir `docs/architecture.md` pour le détail des responsabilités (configuration, acquisition, extraction, normalisation/validation, export, journalisation) et le schéma de flux.

## Format de sortie

JSONL : un objet `Mission` par ligne, dans `samples/sample_output.jsonl`.

## Limites connues

TODO à compléter après la collecte.

## Règles d'usage responsable appliquées

- `robots.txt` vérifié avant toute collecte (détail dans `docs/architecture.md`)
- une seule requête à la fois, délai configurable respecté
- volume plafonné à 60 objets
- aucune donnée personnelle collectée
- aucun secret versionné (`config.example` ne contient aucune valeur sensible)
