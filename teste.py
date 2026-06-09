# =============================================================================
#  WEB SCRAPER — quotes.toscrape.com
#  Ce script récupère toutes les citations du site et les sauvegarde en CSV
#  Installation : pip install requests beautifulsoup4
# =============================================================================


# =============================================================================
#  ÉTAPE 1 — IMPORTS
#  On importe les bibliothèques dont on a besoin
# =============================================================================

import requests          # Pour envoyer des requêtes HTTP (comme un navigateur)
from bs4 import BeautifulSoup  # Pour analyser et naviguer dans le HTML
import csv               # Pour sauvegarder les données dans un fichier CSV
import time              # Pour faire des pauses entre les requêtes


# =============================================================================
#  ÉTAPE 2 — CONFIGURATION
#  On définit les paramètres globaux du scraper
# =============================================================================

# URL de base du site qu'on veut scraper (fait exprès pour s'entraîner)
URL_BASE = "http://quotes.toscrape.com"

# On simule un vrai navigateur avec le champ "User-Agent"
# Sans ça, certains sites détectent et bloquent les robots
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

# Fichier de sortie où on va sauvegarder les données
FICHIER_SORTIE = "citations.csv"

# Pause en secondes entre chaque requête (respecter le serveur)
PAUSE = 1


# =============================================================================
#  ÉTAPE 3 — FONCTION DE SCRAPING D'UNE PAGE
#  Cette fonction reçoit le HTML d'une page et extrait les citations
# =============================================================================

def extraire_citations(soup):
    """
    Reçoit un objet BeautifulSoup (HTML parsé) et retourne
    une liste de dictionnaires contenant les données de chaque citation.
    """

    resultats = []  # liste qui va stocker les citations de cette page

    # find_all() cherche TOUS les blocs <div class="quote">
    # Chaque bloc correspond à une citation complète sur la page
    quotes = soup.find_all("div", class_="quote")

    # On boucle sur chaque bloc de citation trouvé
    for q in quotes:

        # .find() cherche le PREMIER élément qui correspond
        # .get_text(strip=True) extrait le texte brut sans les balises HTML
        # strip=True supprime les espaces inutiles au début et à la fin

        # Extraction du texte de la citation (dans <span class="text">)
        texte = q.find("span", class_="text").get_text(strip=True)

        # Extraction du nom de l'auteur (dans <small class="author">)
        auteur = q.find("small", class_="author").get_text(strip=True)

        # Extraction des tags — il peut y en avoir plusieurs
        # On utilise une liste en compréhension pour les récupérer tous
        # Chaque tag est dans un <a class="tag">
        tags = [
            t.get_text(strip=True)
            for t in q.find_all("a", class_="tag")
        ]

        # On ajoute la citation à notre liste sous forme de dictionnaire
        resultats.append({
            "texte":  texte,
            "auteur": auteur,
            "tags":   ", ".join(tags)  # on réunit les tags avec une virgule
        })

    return resultats


# =============================================================================
#  ÉTAPE 4 — BOUCLE PRINCIPALE
#  On parcourt toutes les pages du site une par une
# =============================================================================

def scraper_tout_le_site():
    """
    Parcourt toutes les pages du site et retourne
    l'ensemble des citations récupérées.
    """

    toutes_les_citations = []  # liste finale qui contiendra tout
    page = 1                   # on commence à la page 1

    print("=" * 50)
    print("  Démarrage du scraping...")
    print("=" * 50)

    while True:  # on boucle jusqu'à ce qu'il n'y ait plus de pages

        # Construction de l'URL de la page courante
        # Ex: page 1 → http://quotes.toscrape.com/page/1/
        url = f"{URL_BASE}/page/{page}/"

        print(f"\nPage {page} → {url}")

        # --- Envoi de la requête HTTP ---
        # requests.get() envoie une requête GET et récupère la réponse
        try:
            response = requests.get(url, headers=HEADERS, timeout=10)
        except requests.exceptions.RequestException as e:
            # En cas d'erreur réseau (connexion refusée, timeout, etc.)
            print(f"  ✗ Erreur réseau : {e}")
            break

        # Vérification du code de statut HTTP
        # 200 = OK | 404 = page introuvable | 500 = erreur serveur
        if response.status_code != 200:
            print(f"  ✗ Erreur HTTP {response.status_code} — arrêt du scraping")
            break

        # --- Parsing du HTML ---
        # BeautifulSoup transforme le HTML brut (texte) en un objet
        # qu'on peut interroger facilement (comme un mini-DOM)
        soup = BeautifulSoup(response.text, "html.parser")

        # --- Extraction des citations de cette page ---
        citations_page = extraire_citations(soup)

        # Si aucune citation trouvée → on a dépassé la dernière page
        if not citations_page:
            print(f"  → Aucune citation trouvée. Fin du site atteinte.")
            break

        # On affiche un résumé et on ajoute au total
        print(f"  ✓ {len(citations_page)} citations récupérées")
        toutes_les_citations.extend(citations_page)

        # On passe à la page suivante
        page += 1

        # Pause entre les requêtes — bonne pratique pour ne pas surcharger
        # le serveur et éviter d'être bloqué
        time.sleep(PAUSE)

    return toutes_les_citations


# =============================================================================
#  ÉTAPE 5 — SAUVEGARDE EN CSV
#  On écrit toutes les données dans un fichier CSV
# =============================================================================

def sauvegarder_csv(data, fichier):
    """
    Reçoit une liste de dictionnaires et les sauvegarde dans un fichier CSV.
    """

    # open() ouvre/crée le fichier
    # mode "w"       = écriture (écrase si existe déjà)
    # newline=""     = évite les lignes vides sous Windows
    # encoding="utf-8" = gère les accents et caractères spéciaux
    with open(fichier, "w", newline="", encoding="utf-8") as f:

        # DictWriter crée automatiquement les colonnes
        # depuis les clés des dictionnaires
        writer = csv.DictWriter(f, fieldnames=["texte", "auteur", "tags"])

        # Écrit la première ligne avec les noms des colonnes
        writer.writeheader()

        # Écrit toutes les lignes de données d'un coup
        writer.writerows(data)


# =============================================================================
#  ÉTAPE 6 — POINT D'ENTRÉE
#  C'est ici que le programme démarre quand on l'exécute
# =============================================================================

if __name__ == "__main__":

    # Lancement du scraping
    citations = scraper_tout_le_site()

    # Sauvegarde si on a des données
    if citations:
        sauvegarder_csv(citations, FICHIER_SORTIE)
        print("\n" + "=" * 50)
        print(f"  ✓ {len(citations)} citations sauvegardées dans '{FICHIER_SORTIE}'")
        print("=" * 50)
    else:
        print("\n  ✗ Aucune donnée récupérée. Vérifie ta connexion internet.")