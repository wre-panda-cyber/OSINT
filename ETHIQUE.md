# Charte d'usage éthique et légal (ETHIQUE.md)

Ce document définit le cadre d'utilisation d'OSINT Hub. Il s'applique à toute
personne qui déploie, utilise ou contribue à ce projet. En utilisant cet
outil, vous acceptez ces règles.

## 1. Sources autorisées

Sont autorisées uniquement les sources **ouvertes et publiques** :

- données ouvertes (open data) et registres officiels publics (ex. API
  `recherche-entreprises.api.gouv.fr`, SIRENE, INPI, BODACC) ;
- pages et profils **publics**, accessibles sans compte ni authentification ;
- API publiques documentées, utilisées dans leurs conditions d'usage et leurs
  limites de débit (rate limiting) ;
- informations publiées par la personne elle-même ou avec son consentement.

**Aucun contournement d'authentification** n'est autorisé : pas d'accès à des
espaces réservés, pas de contournement de mot de passe, de captcha, de 2FA ou
de toute autre mesure de protection, même si des identifiants sont disponibles.

## 2. Pratiques interdites

Sont strictement interdits :

- **l'accès à des comptes** : messageries, réseaux sociaux privés, comptes
  bancaires, services professionnels, ou tout système nécessitant une
  authentification, même avec des identifiants obtenus par ailleurs ;
- **le scraping massif de données personnelles** : collecte en volume de
  données concernant des personnes physiques, sans base légale ni finalité
  légitime démontrable ;
- **tout usage contre des particuliers** : harcèlement, doxxing,
  surveillance ciblée, intimidation, ou nuisance à l'encontre d'une
  personne physique ;
- la revente ou la réutilisation des données collectées à d'autres fins
  que la finalité déclarée.

## 3. Conformité RGPD

- **Finalité** : l'outil est destiné à la recherche défensive en
  cybersécurité, aux tests d'intrusion explicitement autorisés, à la veille et
  à l'éducation. Il ne doit pas servir à constituer des fichiers de
  personnes physiques.
- **Minimisation** : ne recherchez et ne conservez que les données
  strictement nécessaires et proportionnées à la finalité poursuivie.
- **Durée de conservation** : l'application elle-même ne stocke aucune
  donnée personnelle (pas de base de données ; les photos uploadées restent
  locales et temporaires). Les rapports exportés (JSON/PDF) sont placés
  sous la responsabilité de l'utilisateur, qui doit les conserver pendant
  une durée limitée à la finalité poursuivie, puis les supprimer
  définitivement.
- **Droits des personnes** : conformément au RGPD, toute personne
  dispose de droits d'accès, de rectification, d'effacement et
  d'opposition sur les données la concernant ; le responsable du traitement
  doit être en mesure d'y répondre.

## 4. Responsabilité

Les auteurs et contributeurs du projet déclinent toute responsabilité en
cas d'usage détourné. Toute investigation doit être menée dans le respect de
la législation applicable (RGPD, loi Informatique et Libertés, Code pénal —
notamment ses dispositions sur l'accès frauduleux à un système de traitement
automatisé de données et l'atteinte à la vie privée).
