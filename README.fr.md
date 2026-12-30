# Sentinel Report

🇬🇧 [English](README.md) · 🇫🇷 **Français**

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-sentinel-report/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-sentinel-report/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-sentinel-report)](https://github.com/systemedomotiqueresilient/ha-sentinel-report/releases)
<!-- ha-marketplace:exclude-end -->

*Un seul fichier texte qui rassemble ce que signalent Sentinel, Spook et les Réparations de Home Assistant.*

**Un seul fichier texte pour tout ce que Sentinel, Spook et les Réparations signalent.**

Sentinel Report s'adresse à ceux qui utilisent déjà [Sentinel](https://github.com/GuiPoM/ha-sentinel) pour surveiller la santé de leurs intégrations, appareils et modules complémentaires, et [Spook](https://github.com/frenck/spook) pour repérer les références cassées. Leurs avertissements restent dans l'interface de Home Assistant ; Sentinel Report les écrit dans un seul fichier lisible que n'importe quel outil peut reprendre (un script, une tâche cron, un tableau de bord), dans un format proche de [Watchman](https://github.com/dummylabs/thewatchman). Il ne fait que lire : Sentinel et Spook ne sont jamais modifiés, et seules leurs interfaces publiques sont utilisées.

- Un rapport texte, un historique de rapports datés, un capteur et des notifications facultatives.
- Les données personnelles (adresses e-mail, IP, MAC, coordonnées GPS, téléphones, jetons) sont masquées avant toute écriture.
- Une page « Rapport » dans le Hub SDR, réservée aux administrateurs.

**Statut :** Au catalogue du Marketplace de Home Assistant.

📖 **Fiche de l'intégration** : <https://www.systemedomotiqueresilient.fr/integrations/sentinel-report/>

<!-- ha-marketplace:exclude-start -->
## Installation

Sentinel doit être installé d'abord : Sentinel Report ne se charge pas sans lui. Spook est facultatif.

### Marketplace (Home Assistant 2026.11 et plus)

*Paramètres → Marketplace* → rechercher **Sentinel Report** → Installer.

### HACS (Home Assistant avant 2026.11)

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-sentinel-report&category=integration)

### Manuelle

Copier `custom_components/sentinel_report/` dans `/config/custom_components/`, puis redémarrer Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Configuration

*Paramètres → Appareils et services → Ajouter une intégration → Sentinel Report*.

Choisir le dossier et le nom du fichier du rapport, puis les options souhaitées. Le rapport est écrit par l'intégration elle-même et aucun réglage de Home Assistant n'est modifié. Si une autre intégration ou une autre action doit lire ce dossier, ajoutez-le vous-même à `allowlist_external_dirs` dans votre configuration.

| Option | Description | Défaut |
|--------|-------------|--------|
| Dossier de destination | Chemin absolu du rapport | `/share` |
| Nom du fichier | Nom du fichier rapport | `sentinel_report.txt` |
| Inclure les warnings | Avertissements Sentinel dans le rapport | oui |
| Archiver les rapports | Copies horodatées si des problèmes sont détectés | oui |
| HA Repairs | Avertissements d'obsolescence natifs de Home Assistant | oui |
| Masquer les données personnelles | E-mails, adresses IP et MAC, GPS, téléphones, jetons : remplacés par `[… masqué]` dans le rapport, les archives et les notifications | oui |
| Mode de purge | `disabled` / `keep_files` / `keep_days` | `keep_files` |
| Nombre de fichiers | Fichiers à conserver (mode `keep_files`) | `30` |
| Nombre de jours | Jours à conserver (mode `keep_days`) | `30` |
| Délai de stabilité | Secondes avant le rapport automatique (60 à 3600) | `60` |
| Notifications HA | Notification persistante si des problèmes sont détectés | non |
| Seuil HA | Erreurs uniquement / Tout | erreurs uniquement |
| Téléphone admin | Service `notify.mobile_app_*` ou entité notify (prérempli depuis les autres intégrations SDR) | aucun |
| Types d'alertes | Push sur : rapport / problèmes / échec de redémarrage / résolution | aucun |

## Utilisation

- **Au démarrage :** un rapport rapide 10 secondes après le démarrage de Home Assistant, puis un rapport complet à 180 secondes.
- **À la demande :** l'action `sentinel_report.generate` (réservée aux administrateurs ; les automatisations restent autorisées), ou le bouton « Générer maintenant » de la page du Hub SDR.
- **Historique :** les rapports qui contiennent des problèmes sont archivés avec un horodatage dans `sentinel_report_history/` ; l'action `sentinel_report.purge_history` le purge à la main.
- **Temps réel :** l'événement public `sentinel_item_changed` de Sentinel et le registre des réparations tiennent les sources à jour. Le fichier, le capteur et les notifications ne sont mis à jour qu'au démarrage, à la demande, et quand un cycle de plantage et de redémarrage s'est stabilisé (le surveillant de stabilité).
- **Capteur :** `sensor.sentinel_report_problems` donne le nombre total de problèmes. Ses attributs : `sentinel_errors`, `sentinel_warnings`, `spook_issues`, `last_generated`, `report_path`, `version`.
- **Application mobile :** notifications push sur le téléphone de l'administrateur pour les échecs de redémarrage, les instabilités résolues et les nouveaux rapports (types d'alertes à choisir dans les options).

Exemple d'automatisation qui actualise le rapport toutes les heures :

```yaml
automation:
  alias: "Sentinel Report, toutes les heures"
  triggers:
    - trigger: time_pattern
      hours: "/1"
  actions:
    - action: sentinel_report.generate
```

## Exemple de rapport

```
==========================================
  HA SENTINEL REPORT
  Version : 0.7.11
  Generated: 2026-08-31 07:30:00
==========================================

--- SENTINEL PROBLEMS (3) ---

  [INTEGRATIONS]
  [ERROR] Netatmo (netatmo) — setup_error since 2026-08-31 06:00:00
           → Reason: Token expired | Failures: 3
  [WARNING] Z-Wave JS (zwave_js) — setup_retry since 2026-08-31 07:01:00

  [DEVICES]
  [ERROR] Ampoule salon (hue) — unavailable since 2026-08-31 05:45:00

--- SPOOK REPAIRS (2) ---
  [WARNING] [dead_entities] — integration: Tuya — entities: switch.old_device
  [WARNING] [unused_blueprints] — domain: automation — blueprint: Zone Notification

--- HA REPAIRS (1) ---
  [WARNING] [http/config_yaml_deprecated]
             → ⚠️  Cassant dans HA 2027.2

--- INCIDENTS RÉSOLUS (1) ---
  [RESOLVED] Zigbee2MQTT Bridge
             → Stable depuis 2026-08-31 07:32:15 | 2 cycles d'instabilité sur 3 min 12 sec

==========================================
  ✖ 2 sentinel errors, 1 sentinel warning, 2 spook issues, 1 incident résolu
==========================================
```

## Prérequis

- Home Assistant 2026.3 ou plus récent.
- [Sentinel](https://github.com/GuiPoM/ha-sentinel) 0.7.4 ou plus recommandé (contrat d'événement documenté), obligatoire. Son option `fire_events` doit rester activée : sinon une Réparation le signale et la section Sentinel du rapport indique « Sentinel illisible » au lieu d'un faux « tout va bien ».
- [Spook](https://github.com/frenck/spook) 5.x ou 6.x, facultatif.

## Téléphone admin

Sentinel Report envoie ses alertes au téléphone de l'administrateur, un réglage commun aux intégrations SDR : il est prérempli depuis une autre intégration SDR qui l'a déjà, et se change dans les options. Il peut rester vide.

## Hub SDR

Quand plusieurs intégrations SDR sont installées, Home Assistant propose de regrouper leurs panneaux sous une seule entrée **Hub SDR** du menu. Sentinel Report y a alors sa propre page « Rapport » : compteurs, texte du rapport, bouton pour le générer maintenant.

## Suppression

1. *Paramètres → Appareils et services → Sentinel Report → ⋮ → Supprimer*.
2. La désinstaller : *Paramètres → Marketplace → Sentinel Report → ⋮ → Désinstaller* (ou HACS avant 2026.11).
3. Le rapport et son historique restent dans le dossier du rapport (`sentinel_report.txt` et `sentinel_report_history/`) ; les supprimer à la main si vous n'en voulez plus.

## Développement

```bash
pip install -r requirements_dev.txt
pytest --cov
ruff check custom_components/
```

Détails d'architecture et d'installation : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/SETUP.md](docs/SETUP.md).

## Contribuer

Les issues sont bienvenues. Les pull requests seulement après l'accord explicite du mainteneur dans une issue : voir [CONTRIBUTING.md](CONTRIBUTING.md).

Les collecteurs (`collectors/sentinel.py` et `collectors/spook.py`) ne font que lire leurs sources : le code de Sentinel et de Spook ne doit jamais être modifié.

## Crédits

- [GuiPoM](https://github.com/GuiPoM) : ha-sentinel
- [frenck](https://github.com/frenck) : spook
- [dummylabs](https://github.com/dummylabs) : thewatchman (inspiration du format)

## Licence

MIT — voir [LICENSE](LICENSE).
