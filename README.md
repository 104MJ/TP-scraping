# TP Scraping individuel — NASA Science Missions (cible S02)

## Cible et périmètre

- Site : NASA Science Missions
- URL de départ : https://science.nasa.gov/science-missions/
- Objet collecté : `Mission`
- Volume maximum : 60 objets (plafond, pas un objectif)
- Champs minimaux : `name, status, type, target, launch_date, summary, url`
- Type de rendu (confirmé par le diagnostic du 30-31/07/2026) : HTML/SSR pour la page liste (51 cartes présentes dans la réponse HTTP brute, avant JavaScript) et pour les fiches détail. La pagination au-delà de la page 1 est pilotée par JavaScript, via une API interne publique (`wp-json/smd/v1/content-list`), vérifiée sans cookie ni authentification.
- Périmètre retenu : la page 1 (51 missions, HTML/SSR), complétée automatiquement par l'API de pagination interne (`wp-json/smd/v1/content-list`) si le nombre demandé dépasse 51, jusqu'au plafond de 60. Chaque mission listée est enrichie via sa fiche détail (`/mission/<slug>/`), où vivent `status`, `type`, `target`, `launch_date`.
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

```
python -m src.main --limit 10 --delay 1.5 --output samples/sample_output.jsonl
```

Sans `--limit`, la collecte va jusqu'au plafond de `MAX_OBJECTS` (60) : 51 missions de la page 1, complétées par la page 2 de l'API de pagination si besoin.

## Vérification (sans réseau)

```
python tests/verif.py
```

Rejoue l'extraction sur deux pages HTML enregistrées dans `tests/fixtures/` et affiche `OK`/`ÉCHEC` pour chaque contrôle : nombre d'objets extraits, une normalisation de date, la déduplication et le rejet d'un objet incomplet.

## Architecture

Voir `docs/architecture.md` pour le détail des responsabilités (configuration, acquisition, extraction, normalisation/validation, export, journalisation) et le schéma de flux.

## Format de sortie

JSONL : un objet `Mission` par ligne, dans `samples/sample_output.jsonl`.

## Limites connues

Constaté sur une collecte complète des 51 missions de la page 1 (30-31/07/2026) :

- `launch_date` absent pour 16/51 missions : certaines fiches n'ont simplement pas de panneau « Launch » (ex. missions ISS), et 8 valeurs brutes ne sont pas des dates uniques normalisables (plages comme `2011-2015`, saisons comme `Summer 2025`, ou texte libre comme `Multiple`, `TBD`). Ces cas restent volontairement à `null`, journalisés, plutôt que de forcer une date inventée.
- `target` absent pour 4/51 missions (ex. instruments ou constellations sans corps céleste unique).
- `type` absent pour seulement 1/51 mission, grâce au repli `mission-type-*` -> `mission-programs-*` (voir `docs/architecture.md`).
- L'API de pagination interne (`wp-json/smd/v1/content-list`) est maintenant appelée automatiquement quand `--limit` (ou `MAX_OBJECTS`) dépasse 51. Testée avec `--limit 60` : 9 missions de la page 2 ajoutées aux 51 de la page 1, 60/60 acceptées, 0 rejet, mêmes formats de date déjà connus en échec.
- Pages 3 à 9 non testées : la page 2 confirme que l'API renvoie la même structure de carte que la page 1, mais rien ne garantit que ça reste vrai plus loin dans la pagination.

## Règles d'usage responsable appliquées

- `robots.txt` vérifié avant toute collecte (détail dans `docs/architecture.md`)
- une seule requête à la fois, délai configurable respecté
- volume plafonné à 60 objets
- aucune donnée personnelle collectée
- aucun secret versionné (`config.example` ne contient aucune valeur sensible)
