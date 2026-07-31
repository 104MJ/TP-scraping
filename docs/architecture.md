# Architecture

## Schéma de flux

```
[config] -> [acquisition (liste + fiches détail)] -> [extraction (cartes + panneau de faits)]
                                                          -> [normalisation/validation] -> [export JSONL]
                                                                        |
                                                                 [journalisation]
```

`diagnostic.py`, à la racine du dépôt, n'appartient pas à ce flux : c'est un script de reconnaissance ponctuel (module 01), pas une brique du collecteur. Il a servi à produire les preuves ci-dessous.

## Responsabilités

| Responsabilité | Fichier | Rôle |
|---|---|---|
| Configuration | `src/config.py` | URL de départ, volume max, délai, format de sortie |
| Acquisition | `src/acquisition.py` | Requêtes HTTP, respect du débit et du robots.txt |
| Extraction | `src/extraction.py` | Sélecteurs -> dictionnaires bruts (cartes liste + fiche détail) |
| Normalisation / validation | `src/normalize.py` | Identifiant, normalisations, chaîne de repli, déduplication |
| Export | `src/export.py` | Écriture JSONL |
| Journalisation | `src/log_utils.py` | Traces horodatées, compteurs |

## Diagnostic de la cible

Constaté le 30-31/07/2026, via `diagnostic.py` et Chrome DevTools :

- **robots.txt** : `User-agent: *` / `Allow: /`, aucun `Disallow`. Une règle `Crawl-delay: 1` existe mais uniquement pour le user-agent `usasearch` (le widget de recherche du site), qui ne nous concerne pas. Rien n'interdit `/science-missions/`, `/mission/*`, ni `/wp-json/*`.
- **Page liste** (`https://science.nasa.gov/science-missions/`) : statut 200, 419 322 caractères de HTML brut. Le sélecteur CSS `.content-list-item-mission` y trouve **51 cartes complètes** (nom, URL, résumé) directement dans la réponse HTTP, avant toute exécution de JavaScript. Rendu confirmé HTML/SSR pour la page 1.
- **Fiches détail** (ex. `/mission/3d-tissue-chips/`, `/mission/webb/`, `/mission/cassini/`) : également HTML/SSR, vérifié par recherche du même texte (`Dec 25, 2021`) dans la réponse brute et dans le DOM affiché par Chrome.
- **Pagination** : 9 pages au total (`data-max-pages="9"`), mais les liens portent `href="#"` : le changement de page est déclenché par JavaScript. Confirmé en observant, dans l'onglet Network de Chrome, une requête `GET /wp-json/smd/v1/content-list/?...&current_page=2` apparaître au clic. Cette API a été testée hors navigateur avec `requests.get()`, sans cookie : réponse 200, JSON structuré (`content`, `pagination_meta: {"current": 2, "total": 9}`). Publique, sans secret, autorisée par robots.txt : utilisation admise par le TP.
- **Chemin liste -> détail** : chaque carte porte un lien `/mission/<slug>/` vers une fiche détail, où vivent `status`, `type`, `target`, `launch_date`, absents des cartes de la liste.
- **Variabilité des champs** (3 fiches comparées) : `mission-status-*` présent dans les 3 cas (`active`, `active`, `past`). `mission-type-*` présent pour 2/3, absent pour Webb. `mission-target-*` présent pour 2/3, absent pour Webb. `mission-programs-*` présent dans les 3 cas. Le « Launch » du panneau de faits est présent pour 2 missions sur 3 testées, au format texte variable (`Dec 25, 2021`, `Oct. 15, 1997`, `Dec. 5, 2018`).

## Décisions structurantes

1. **Client HTTP simple (`requests` + BeautifulSoup) plutôt que navigateur piloté (Playwright).** Le diagnostic a prouvé que la page liste et les fiches détail sont entièrement rendues côté serveur : 51 cartes extraites directement de la réponse HTTP brute, sans JavaScript. Alternative écartée : Playwright, qui aurait ajouté une dépendance lourde (navigateur téléchargé, démarrage plus lent) sans aucun bénéfice 

2. **Utilisation de l'API interne `wp-json/smd/v1/content-list` plutôt que le pilotage d'un navigateur pour la pagination.** Vérifiée publique (statut 200 sans cookie ni jeton d'authentification envoyé), autorisée par robots.txt, renvoie la même structure de carte que la page 1 (le paramètre `response_format=html` renvoie un fragment HTML directement réutilisable par `parse_mission_cards`, sans code d'extraction supplémentaire). Alternative écartée : simuler des clics sur la pagination avec un navigateur, plus coûteux pour un gain identique. Comme le plafond de volume est 60 objets et que la page 1 fournit déjà 51 missions, `main.py` n'appelle cette API que si le nombre demandé dépasse ce que la page 1 fournit : ce n'est pas la voie principale, mais un complément déclenché seulement quand il est utile. Testé de bout en bout avec `--limit 60` : 51 missions de la page 1 + 9 de la page 2, 60/60 acceptées, 0 rejet.
3. **`type` comme liste avec chaîne de repli `mission-type-*` -> `mission-programs-*`.** Le diagnostic a montré qu'une mission peut avoir zéro, une ou plusieurs valeurs de type, et que `mission-type-*` seul est absent pour certaines missions (Webb). Alternative écartée : ne garder que `mission-type-*`, plus simple mais qui aurait laissé `type` à `None` pour des missions où une information pertinente existe pourtant (`mission-programs-*`).

## Ancrage des sélecteurs

### Champ `status`

- **Ancrage retenu** : la classe CSS `mission-status-<slug>` sur la balise `<article>` de la fiche détail (ex. `mission-status-active`, `mission-status-past`).
- **Pourquoi plus stable qu'une alternative écartée** : l'alternative visible est le texte du badge affiché à côté de l'icône de statut (`Active Mission`, ou `Occurred 9 years ago` pour une mission passée). Ce texte est une phrase dynamique, non uniforme d'un statut à l'autre, et vouée à changer avec le temps (« 9 years ago » deviendra « 10 years ago »). La classe CSS encode une valeur stable de type slug, issue de la taxonomie du site, qui ne changerait pas sans casser aussi son propre CSS.
- **Si cet ancrage disparaît** : la recherche par préfixe ne trouve rien, `status` devient `None` explicitement (voir `normalize.py`). L'objet `Mission` est quand même produit, avec ce champ absent documenté, pas une erreur silencieuse ni un rejet total (`name` et `url` restent les deux seuls champs obligatoires).

### Champ `type`

- **Ancrage retenu** : chaîne de repli sur deux classes CSS, `mission-type-<slug>` en priorité (ex. `orbiter`, `probe`, `experiment`), puis `mission-programs-<slug>` si la première est absente (ex. `astrophysics`, `planetary-science`).
- **Pourquoi plus stable qu'une alternative écartée** : l'alternative est le texte affiché dans le panneau de faits (« Mission Type: Astrophysics »), mais ce panneau n'existe pas sur toutes les fiches (absent sur 3D Tissue Chips) et ses étiquettes varient d'une mission à l'autre. Les classes CSS de taxonomie sont plus systématiques : sur les 3 fiches testées au diagnostic, au moins une des deux (`mission-type` ou `mission-programs`) était toujours présente.
- **Si cet ancrage disparaît** : si aucune des deux classes n'est trouvée, `type` devient `None`. Ce cas ne s'est produit sur aucune des 3 missions testées, mais le code ne suppose jamais sa présence (`choose_type()` retourne `None` explicitement si les deux listes sont vides).
