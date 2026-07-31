
import requests
from bs4 import BeautifulSoup

TARGET_URL = "https://science.nasa.gov/science-missions/"
ROBOTS_URL = "https://science.nasa.gov/robots.txt"

# --- 1. La page cible, telle qu'un client HTTP simple la reçoit ---
response = requests.get(TARGET_URL)
print("Page cible")
print("  statut HTTP :", response.status_code)
print("  taille du texte reçu :", len(response.text), "caractères")

with open("diag_raw.html", "w", encoding="utf-8") as f:
    f.write(response.text)
print("  contenu brut sauvegardé dans diag_raw.html")

# --- 2. Le robots.txt du site ---
robots_response = requests.get(ROBOTS_URL)
print()
print("robots.txt")
print("  statut HTTP :", robots_response.status_code)

with open("diag_robots.txt", "w", encoding="utf-8") as f:
    f.write(robots_response.text)
print("  contenu sauvegardé dans diag_robots.txt")

# --- 3. Est-ce que les cartes de mission sont dans le HTML brut ? ---
# On construit l'arbre interrogeable à partir du texte reçu plus haut.
soup = BeautifulSoup(response.text, "lxml")

# .select() prend un sélecteur CSS. Le point devant le nom cible une classe.
# Ici on cherche toutes les balises portant la classe "content-list-item-mission",
# la classe repérée en inspectant une carte de mission dans Chrome.
cards = soup.select(".content-list-item-mission")
print()
print("Cartes de mission trouvées dans le HTML brut :", len(cards))

if cards:
    print()
    print("--- structure de la première carte ---")
    # .prettify() reformate le bout de HTML avec indentation, pour le lire facilement
    print(cards[0].prettify())

# --- 4. La pagination est-elle déjà dans le HTML, ou ajoutée par JS ? ---
pagination = soup.select_one(".pagination")
if pagination:
    print("--- bloc de pagination trouvé ---")
    print(pagination.prettify())
else:
    print("Aucun bloc de pagination trouvé avec ce sélecteur.")

# --- 5. L'API interne repérée dans DevTools répond-elle sans navigateur ? ---
# requests.get() n'envoie aucun cookie par défaut : si ça marche quand même,
# c'est la preuve que l'endpoint ne demande ni session ni authentification.
API_URL = (
    "https://science.nasa.gov/wp-json/smd/v1/content-list/"
    "?block_id=all-missions&exclude_child_terms=false&exclude_child_pages=true"
    "&layout=grid&listing_page=no&listing_page_category_id=0&number_of_items=51"
    "&order=ASC&orderby=title&current_page=2&requesting_id=47243&science_only=true"
    "&show_content_type_tags=no&show_excerpts=yes&show_pagination=true"
    "&show_publish_date=no&show_readtime=no&show_thumbnails=yes"
    "&calendar_overflow_mode=modal&response_format=html&show_drafts=false"
    "&use_content_term_filters=false&filter_logic=default&post_types=mission"
    "&base_terms=%7B%22category%22%3A%22%22%2C%22science-org%22%3A%22%22%2C"
    "%22internal-terms%22%3A%22%22%2C%22news-tags%22%3A%22%22%7D"
)

api_response = requests.get(API_URL)
print()
print("API interne (wp-json content-list, page 2)")
print("  statut HTTP :", api_response.status_code)
print("  Content-Type reçu :", api_response.headers.get("Content-Type"))

# Content-Type annonce du JSON : on tente de le décoder comme tel.
try:
    data = api_response.json()
    print("  clés du JSON reçu :", list(data.keys()))
    # On descend dans le dictionnaire : data["pagination_meta"] est lui-même
    # un dictionnaire (ou une liste), avec le total de missions et de pages.
    print("  pagination_meta :", data.get("pagination_meta"))
    # data["content"] est probablement une chaîne HTML : on n'affiche que le
    # début (les 500 premiers caractères) pour ne pas noyer le terminal.
    print("  aperçu de content :", str(data.get("content"))[:500])
except requests.exceptions.JSONDecodeError:
    print("  la réponse n'est pas du JSON valide, voir api_response.text")

# --- 6. Une fiche détail : où sont status, type, target, launch_date ? ---
DETAIL_URL = "https://science.nasa.gov/mission/3d-tissue-chips/"
detail_response = requests.get(DETAIL_URL)
print()
print("Fiche détail (", DETAIL_URL, ")")
print("  statut HTTP :", detail_response.status_code)
print("  taille du texte reçu :", len(detail_response.text), "caractères")

with open("diag_detail.html", "w", encoding="utf-8") as f:
    f.write(detail_response.text)
print("  contenu brut sauvegardé dans diag_detail.html")

# --- 7. Test de bout en bout : extraction + normalisation sur un cas réel ---
# On importe nos propres modules, pas seulement des bibliothèques externes.
from src.extraction import parse_mission_cards, parse_mission_detail
from src.normalize import normalize_mission

card_data = parse_mission_cards(response.text)[0]  # 3D Tissue Chips, 1ère carte
detail_data = parse_mission_detail(detail_response.text)

# On fusionne les deux dicts : {**a, **b} copie les clés de a puis de b
# dans un nouveau dict. Si une clé existe dans les deux, la valeur de b gagne.
raw = {**card_data, **detail_data}
print()
print("Dict brut fusionné :", raw)

mission = normalize_mission(raw, source_url=DETAIL_URL)
print()
print("Mission normalisée :", mission)
