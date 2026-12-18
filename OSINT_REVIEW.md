# OSINT_REVIEW.md — Fonctions candidates à la désactivation

> **Aucune fonction n'est désactivée ni supprimée dans ce document.** Cette
> liste est soumise à la validation de wre : chaque désactivation fera l'objet
> d'une PR dédiée après accord explicite. Voir aussi [ETHIQUE.md](ETHIQUE.md).

## Fonctions à désactiver (après validation de wre)

| # | Fonction / module | Risque | Impact d'une désactivation | Fonction de repli |
|---|---|---|---|---|
| 1 | `email_osint.py` — sondes « compte enregistré ? » via pages de mot de passe oublié (`RESET_ENDPOINTS`) | **Élevé** : énumération de comptes (la page « mot de passe oublié » révèle l'existence d'un compte) ; non conforme à ETHIQUE.md §3 | Perte de l'indice d'existence de compte sur quelques plateformes | Conserver MX/A, Gravatar, HIBP k-anonymity et les dorks ; supprimer le bloc `RESET_ENDPOINTS` |
| 2 | `external_tools.py` — `run_instaloader` (mode sondage de profil Instagram) | **Élevé** : sondage automatisé de profils (énumération de comptes) sur une plateforme de réseau social | Perte du check d'existence d'un profil Instagram public | Sonde HTTP simple de `instagram.com/<u>` dans `name_osint`, ou lien manuel |
| 3 | `name_osint.py` — `_probe_platforms` (sondage HTTP de 26 plateformes par pseudo) | **Élevé** : énumération massive de comptes (jusqu'à 26 requêtes × N candidats), faux positifs, pression sur les rate-limits des plateformes | Perte de la détection automatisée de présence ; l'interface garde les candidats et les dorks | Conserver `_candidates_from_name` + `_email_permutations` + `_search_dorks` ; remplacer le sondage par des liens cliquables uniquement |
| 4 | `web_osint.py` — sondage de pseudos / lookups (à confirmer) | **Modéré** : le module lui-même fait du recon passif de domaine (DNS/HTTP), mais la liste de lookups et l'auto-exécution de dnstwist peuvent servir à l'énumération (variantes de domaines, moteurs orientés personnes) | Perte des liens de lookup automatiques ; le DNS/HTTP de base reste | Conserver DNS + en-têtes HTTP ; retirer la liste `lookups` et/ou le runner dnstwist |

## Note sur web_osint

`web_osint.py` ne sonde pas directement des pseudos (c'est `name_osint` qui le
fait). Si wre vise le « sondage de pseudos » via les outils externes, la cible
est plutôt le runner `dnstwist`/`sherlock` côté `external_tools.py`. À
confirmer avec wre avant toute PR de désactivation.

## Rappels

- Toute désactivation se fait par PR séparée, après accord écrit de wre.
- Aucune donnée personnelle ne doit être ajoutée au dépôt.
- En cas de doute, ne pas utiliser la fonction et escalader auprès de wre.
