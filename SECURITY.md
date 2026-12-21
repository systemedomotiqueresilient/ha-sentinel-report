# Politique de sécurité

## Versions supportées

| Version | Supportée          |
|---------|--------------------|
| 0.7.x   | :white_check_mark: |
| < 0.7.0 | :x:                |

## Signaler une vulnérabilité

**Ne pas ouvrir une Issue publique pour un problème de sécurité.**

Sentinel Report s'exécute localement sur ton instance Home Assistant et n'expose
aucun service réseau. Les risques sont limités mais réels : il écrit le rapport, son
historique et des notifications (par défaut dans `/share/`, lisible depuis le réseau
local), et il reprend des noms d'éléments fournis par Sentinel, qui peuvent contenir
des données personnelles (le masquage est actif par défaut). Il lit Sentinel par son
événement et son service publics, Spook et les Réparations par le registre des
réparations de Home Assistant, sans lire les données internes d'une autre intégration.

Pour signaler une vulnérabilité :

1. Utiliser les [Security Advisories](https://github.com/systemedomotiqueresilient/ha-sentinel-report/security/advisories/new)
   de GitHub (onglet Security → Report a vulnerability)
2. Décrire le vecteur d'attaque et l'impact potentiel
3. Laisser un délai raisonnable (14 jours) avant toute divulgation publique

Ce dépôt est maintenu par une seule personne : une réponse sera apportée dès que possible.
