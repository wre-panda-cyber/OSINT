# Charte d'usage éthique et légal (ETHIQUE.md)

Ce document définit le cadre d'utilisation d'OSINT Hub. En utilisant cet outil,
vous acceptez ces règles. Toute question juridique doit être soumise à wre ou
à un juriste.

## 1. Finalité

OSINT Hub est destiné à la **recherche défensive en cybersécurité**, aux
tests d'intrusion **explicitement autorisés**, à la veille et à l'éducation.
Il ne doit pas servir à constituer des fichiers de personnes physiques ni à
mener des investigations non autorisées.

## 2. Sources autorisées

Uniquement des sources **ouvertes et publiques**, **sans contournement
d'authentification** :

- données ouvertes (open data) et registres officiels publics (ex. API
  `recherche-entreprises.api.gouv.fr`) ;
- pages et profils publics, accessibles sans compte ;
- API publiques documentées, utilisées dans leurs limites de débit ;
- **aucun contournement** de mot de passe, captcha, 2FA ou autre mesure de
  protection, même si des identifiants sont disponibles.

## 3. Interdictions

Sont strictement interdits :

- **l'énumération de comptes** sur des plateformes (sonde systématique de
  l'existence de comptes associés à un identifiant) hors cadre d'un test
  d'intrusion autorisé écrit ;
- **l'accès à des comptes** : messageries, réseaux sociaux privés, banques, ou
  tout système nécessitant une authentification ;
- **le scraping de réseaux sociaux** et le scraping massif de données
  personnelles ;
- **tout usage contre des particuliers** : harcèlement, doxxing,
  surveillance ciblée, intimidation.

## 4. Base légale et conservation (RGPD) — À VALIDER

> **À VALIDER** par wre ou un juriste avant mise en production.

- **Base légale** : à compléter (ex. consentement, intérêt légitime, mission de
  sécurité/défense selon le cas d'usage). *À VALIDER*
- **Minimisation** : ne collecter que les données strictement nécessaires et
  proportionnées à la finalité.
- **Durée de conservation** : l'application ne stocke aucune donnée
  personnelle en base (pas de BDD ; les uploads restent locaux). Les rapports
  exportés sont sous la responsabilité de l'utilisateur, pour une durée limitée
  à la finalité, puis supprimés. *Durée exacte À VALIDER.*
- **Droits des personnes** : droits d'accès, rectification, effacement et
  opposition exerçables auprès du responsable du traitement. *À VALIDER*

## 5. Responsabilité

Les auteurs et contributeurs déclinent toute responsabilité en cas d'usage
détourné. Toute investigation doit respecter la législation applicable (RGPD,
loi Informatique et Libertés, dispositions du Code pénal sur l'accès frauduleux
à un système de traitement automatisé de données et l'atteinte à la vie privée).
