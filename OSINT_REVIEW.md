# OSINT_REVIEW.md — Revue des modules (lecture seule)

Ce document liste les modules du hub selon qu'ils **sondent des personnes**
(téléphone, email, photo, identité) ou qu'ils **interrogent des sources
publiques** (entreprises, sites, astronomie), avec leur niveau de risque.

**Aucun module n'est supprimé** par cette revue : toute suppression ou
modification nécessite l'accord explicite de wre. Voir aussi la charte
[ETHIQUE.md](ETHIQUE.md).

## 1. Modules qui sondent des personnes — risque élevé

| Module | Cible | Données manipulées | Risque | Pourquoi |
|---|---|---|---|---|
| `osint_hub/modules/name_osint.py` | Nom / prénom / username | Sondage de 26 plateformes (GitHub, X, Instagram, Telegram…), permutations d'emails, dorks moteurs de recherche | **Élevé** | Corrélation d'identité d'une personne physique ; faux positifs possibles ; dorks sur annuaires (PagesJaunes, 118712) |
| `osint_hub/modules/email_osint.py` | Adresse email | MX/A, avatar Gravatar, empreinte SHA1 (k-anonymity HaveIBeenPwned), dorks | **Élevé** | Donnée personnelle directement identifiante ; indice de fuites de données |
| `osint_hub/modules/phone_osint.py` | Numéro de téléphone | Parsing phonenumbers, opérateur, région, fuseaux, liens Truecaller/Sync.me/Epieos | **Élevé** | Donnée personnelle ; géolocalisation grossière ; annuaires inversés communautaires |
| `osint_hub/modules/photo_osint.py` | Photo uploadée | EXIF (appareil, date, auteur), coordonnées GPS, reverse geocoding (Nominatim) | **Élevé** | Géolocalisation précise d'un lieu ; métadonnées personnelles si la photo représente/émane d'une personne |
| `osint_hub/modules/external_tools.py` (runners personne) | username / email / téléphone | Exécute Sherlock, Maigret, socialscan, Instaloader (username), Holehe, h8mail (email), PhoneInfoga (téléphone) | **Élevé** | Sondage automatisé de centaines de plateformes à partir d'identifiants personnels ; volume de requêtes important |

## 2. Modules sur sources publiques — risque faible

| Module | Cible | Données manipulées | Risque | Pourquoi |
|---|---|---|---|---|
| `osint_hub/modules/company_osint.py` | Entreprise / SIREN / dirigeant | API officielle gouv.fr (SIRENE/INSEE/INPI/BODACC), liens Pappers/Infogreffe | **Faible à modéré** | Données d'entreprises publiques ; **attention** : une recherche par nom de personne renvoie des données de dirigeants (nom, prénoms, année de naissance) — données légalement publiques en France mais personnelles |
| `osint_hub/modules/web_osint.py` | Site / domaine | DNS (A/AAAA/CNAME/NS/MX), en-têtes HTTP, technologies, liens WHOIS/Shodan/crt.sh | **Faible** | Recon passif d'infrastructure publique ; aucune donnée personnelle |
| `osint_hub/modules/astronomy.py` | Coordonnées GPS + date | Lever/coucher du Soleil et de la Lune, positions des planètes | **Nul** | Calcul déterministe à partir de coordonnées ; aucune donnée personnelle collectée |

## 3. Rappels

- Toute recherche ciblant une **personne physique** doit respecter le RGPD
  (finalité légitime, minimisation, durée de conservation limitée) — voir
  [ETHIQUE.md](ETHIQUE.md).
- Aucun module ne doit contourner une authentification ni scraper massivement
  des données personnelles.
- En cas de doute sur un module, ne pas l'utiliser et escalader auprès de wre.
