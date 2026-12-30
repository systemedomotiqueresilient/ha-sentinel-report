# Changelog

Toutes les modifications notables de ce projet sont documentées ici.
Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions selon [SemVer](https://semver.org/lang/fr/).

---

## [Non publié]

---

## [0.7.11] - 2026-12-30

Remise au propre après l'entrée au catalogue du Marketplace (28 décembre 2026).

### Modifié
- **README en deux fichiers**, selon le modèle commun SDR (templates 1.0.0) : `README.md` en anglais (celui que montrent GitHub et le Marketplace) et `README.fr.md` en français, mêmes titres dans le même ordre. L'installation commence par la recherche dans le Marketplace (HACS avant Home Assistant 2026.11, copie manuelle en dernier) ; la ligne Statut indique l'entrée au catalogue ; liens vers la fiche du site.
- `hub_sdr` 0.3.3 (copie identique à ha-sdr) : invitation discrète à mettre une étoile sur GitHub, proposée aux administrateurs après sept jours d'installation, qui disparaît pour de bon après un clic.
- Brique Hub SDR : le lien « fiche de l'intégration » pointe vers la fiche du site SDR.
- ROADMAP selon le modèle commun, sans rubrique « Fait » (l'historique est ici).
- Documentation : CONTRIBUTING.md commun SDR (issues adressées au mainteneur, pull requests seulement après son accord explicite), SECURITY.md à jour (0.7.x, sans mention de `hass.data`), modèles d'issues alignés.

### Tests
- Les marqueurs `ha-marketplace:exclude` et les titres des deux README sont contrôlés ; empreintes de `hub_sdr` 0.3.3.

---

## [0.7.10] - 2026-12-18

Corrections demandées par la revue du catalogue de Home Assistant.

### Supprimé
- Ajout du dossier du rapport à `allowlist_external_dirs` : l'intégration écrit ses fichiers
  elle-même, dans l'exécuteur, et ne modifie plus la liste d'accès aux fichiers de Home
  Assistant (config flow, options flow, démarrage, traductions, README).
- Repli sur les données internes de Sentinel (`hass.data["sentinel"]`, signal
  `sentinel_update`) : seuls l'événement public `sentinel_item_changed` et le service
  `sentinel.check` sont utilisés.

### Ajouté
- Réparation « Sentinel Report ne peut pas lire Sentinel » quand l'option `fire_events` de
  Sentinel est désactivée ; elle disparaît dès que l'option est réactivée et l'intégration rechargée.
- Rapport : la section Sentinel indique « Sentinel illisible » au lieu de « No problems
  detected » quand Sentinel n'envoie pas ses événements.

### Corrigé
- Panneau Hub SDR (hub_sdr 0.3.2) : plus de rechargement automatique de la page quand une nouvelle version est installée ; le bandeau propose un bouton « Recharger la page » et l'utilisateur décide.

### Modifié
- README : Spook 5.x et 6.x (6.0.0 vérifié sur l'instance de test).

---

## [0.7.9] - 2026-12-04

### Modifié
- Alignement sur les règles de HA : version minimale de HA portée à 2026.3 (`hacs.json`, README).
- `strings.json` supprimé ; `translations/en.json` et `translations/fr.json` (complets) font foi.
- README : sections Installation et badges encadrées par `ha-marketplace:exclude-start/end`.

### Tests
- `tests/test_ha_rules.py` : pas de strings.json, traductions identiques, plancher, marqueurs.

---

## [0.7.8] - 2026-12-01

### Modifié
- **Actions réservées aux administrateurs** : `sentinel_report.generate` (écrit le rapport)
  et `sentinel_report.purge_history` (supprime des fichiers) sont enregistrées avec
  `async_register_admin_service`, comme l'exige le catalogue pour toute action qui lit ou
  écrit des fichiers. Un utilisateur non administrateur est refusé ; les appels sans
  utilisateur (automatisations, scripts, page du Hub) restent autorisés.
- **Détection de Spook sans données internes** : Sentinel Report ne lit plus `hass.data["spook"]`
  (détail interne de Spook). Spook est reconnu par son entrée de configuration ou par la
  liste des intégrations chargées.

---

## [0.7.7] - 2026-11-29

### Corrigé
- **Rapport sans Spook ni Réparations HA après un changement d'options** : lorsque
  l'intégration se rechargeait alors que Home Assistant tournait déjà, les collecteurs
  Spook et Réparations HA attendaient un `homeassistant_started` qui ne revient jamais.
  Ils restaient vides et le rapport affichait à tort « No Spook issues detected » et
  « No HA deprecation issues detected ». Ils collectent désormais tout de suite quand
  Home Assistant est déjà démarré, comme le collecteur Sentinel.
- Les abonnements des collecteurs au registre des réparations sont retirés au
  rechargement au lieu de s'empiler.

---

## [0.7.6] - 2026-11-29

### Ajouté
- **Hub SDR** : Sentinel Report s'inscrit dans le panneau latéral unique des intégrations
  SDR (socle `hub_sdr/` 0.3.0, copié à l'identique depuis ha-sdr ; empreintes SHA-256
  vérifiées par des tests). Une page « Rapport », réservée aux administrateurs : compteurs
  (erreurs et avertissements Sentinel, Spook, Réparations HA, total), heure du dernier
  rapport, texte du rapport (déjà masqué si l'option est active), bouton « Générer
  maintenant » (même action que `sentinel_report.generate`) et « Copier le rapport ».
  Le hub reçoit aussi l'état de l'intégration (ok, à examiner, erreur) et les compléments :
  Sentinel (requis) et Spook (facultatif). Le panneau n'est jamais bâti avec du balisage :
  tout passe par `textContent`.
- Commandes WebSocket `sentinel_report/hub_status`, `sentinel_report/report` et
  `sentinel_report/generate`, toutes réservées aux administrateurs.
- Seule la copie en mémoire du dernier rapport sert la page : rien n'est relu ni envoyé
  ailleurs, et aucune donnée de plus n'est écrite sur le disque.

### Modifié
- Manifest : dépendances `http` et `websocket_api`, après-dépendances `frontend` et
  `repairs` (prérequis du hub). Traductions : bloc `issues.hub_sdr_grouping` (réparation
  de regroupement du hub, textes fournis par le socle).
- Avec une seule intégration SDR, son entrée de menu garde son nom ; dès qu'une deuxième
  est installée, une réparation propose le regroupement (rien ne change avant validation).

## [0.7.5] - 2026-11-29

### Ajouté
- **Masquage des données personnelles et des secrets** (option « Masquer les données
  personnelles », activée par défaut). Sentinel nomme certains éléments d'après le titre du
  compte surveillé, qui peut être une adresse e-mail : le rapport, ses archives et les
  notifications la recopiaient telle quelle. Tout passe maintenant par un seul module
  (`masking.py`) avant l'écriture. Masqués : adresses e-mail, URL avec identifiants,
  jetons et clés d'API (JWT, jetons GitHub, `Bearer`, `token=…`, `password: …`), adresses
  IPv4 et IPv6, adresses MAC et identifiants de 6 à 8 octets, coordonnées GPS, numéros de
  téléphone. Jamais masqués : adresses Zigbee `0x…`, identifiants de registre, noms
  d'entités et d'appareils, dates et versions (un rapport réel de test sort inchangé).
- Le nom d'un élément cité dans une notification du téléphone admin (échec de restart,
  incident résolu) est masqué de la même façon.

## [0.7.4] - 2026-11-28

### Modifié
- **admin_phone 1.3.0** (copié à l'identique depuis ha-sdr, SHA-256 `38f74609…8ddf8`) : le
  capteur « Téléphone admin » publie aussi le marqueur `admin_phone_convention` (entier 1),
  ce qui permet aux intégrations sœurs de le reconnaître sans liste fermée. Avec une
  entité notify de l'application mobile, le tag et le son sont de nouveau transmis (envoi
  au service `notify.mobile_app_*` du même appareil).
- Les Réparations du domaine `marketplace` sont exclues du rapport, comme celles de `hacs`
  (le Marketplace de Home Assistant 2026.11 remplace HACS, même bruit « redémarrage requis »).
- Journal : le repli volontaire sur l'API interne de Sentinel (option `fire_events` coupée)
  est écrit en INFO au lieu de WARNING.
- Workflows : `actions/checkout` et `actions/setup-python` en v7 (Node.js 24).

### Ajouté
- Manifest : clé `categories` (`computers_network.monitoring`) ; `tools/check_manifest.py`
  (modèle commun SDR) lancé par un test.
- README : section Installation détaillée (bouton My Home Assistant, HACS, manuel, prérequis).
- ROADMAP : branchement au Hub SDR, sans échéance.

## [0.7.3] - 2026-11-21

### Ajouté
- **Téléphone admin commun aux intégrations SDR** (module `admin_phone.py` 1.2.0,
  copié à l'identique depuis le dépôt de référence ; SHA-256 `1d720150…545b`).
  Nouveau capteur diagnostic « Téléphone admin » (unique_id
  `<entry_id>_admin_notify_target`, état = cible ou inconnu, attribut `notify_service`).
- Le champ est prérempli à l'installation avec le téléphone déjà choisi dans une
  autre intégration SDR, et accepte un service `notify.mobile_app_*` ou une entité notify.
- Erreur de saisie `invalid_target` si la valeur n'est pas de la forme `notify.xxx`.

### Modifié
- L'envoi des notifications companion passe par `async_notify_admin` (ne lève jamais
  d'exception, gère services et entités).
- La cible est stockée dans `entry.data["admin_notify_target"]` ; l'options flow la met à jour.

### Migration
- `companion_device` (entry.data ou options) est migré automatiquement vers
  `admin_notify_target` (version de configuration 1.2), sans perte. La clé yaml
  `companion_device` reste lue en repli.

## [0.7.2] - 2026-11-02

### Modifié
- **Rapport complet après le démarrage.** Spook et certains HA Repairs (ex:
  `backup_checkup`) créent leurs issues progressivement, pendant environ 2 minutes
  après le boot. En plus du rapport rapide (10 s après `homeassistant_started`), un
  second rapport est généré 180 s après. Les deux minuteurs sont annulés au
  déchargement de l'intégration.
- Tant que HA vient de démarrer (180 s), un résultat vide n'est plus présenté comme
  "✔ No Spook issues detected" / "All clear" : le rapport affiche "⏳ en cours
  d'initialisation — résultat non définitif" et une note en en-tête.

### Corrigé
- **Issues Spook sans détail.** Le collecteur Spook n'affichait que les placeholders
  qu'il connaissait : `empty_areas` (placeholder `area`) apparaissait deux fois sous
  la forme `[empty_areas]`, indiscernables. Tout placeholder non vide est maintenant
  affiché (liens et aide exclus), sur une seule ligne et limité à 200 caractères.
- **HA Repairs : valeurs multi-lignes.** Un exemple YAML (`yaml_example` des issues
  `platform_config_not_supported`) s'étalait sur plusieurs lignes du rapport. Il est
  ramené sur une seule ligne, sans les balises ```.

### Ajouté
- `tests/test_labels.py` : 9 tests des libellés Spook et HA Repairs.
- `tests/test_startup.py` : tests des libellés de démarrage, de la planification
  des rapports et de la fenêtre d'initialisation.

---

## [0.7.1] - 2026-10-28

### Corrigé
- **Issues "fantômes" dans les sections SPOOK et HA REPAIRS.** Au démarrage, Home
  Assistant recharge depuis son stockage les issues non persistantes avec
  `active=False`, sans clé de traduction, sans placeholders et sans sévérité.
  L'interface Repairs les masque, mais les collecteurs les listaient : après un
  redémarrage, les issues Spook s'affichaient sous la forme brute
  `[type_hash]` et plusieurs HA Repairs devenaient des WARNING sans détail
  (ex: `backup_checkup`, passé d'ERROR à WARNING). Les collecteurs Spook et
  HA Repairs ignorent maintenant les issues inactives.
- Les issues `stale_access_tokens` et `orphaned_statistics`, supprimées de Spook
  depuis la v5.3.0 mais toujours présentes dans le stockage de HA, ne
  réapparaissent plus dans le rapport.

### Modifié
- `tests/test_inactive_issues.py` : 6 tests couvrant les issues inactives.

### Notes
- Juste après un redémarrage, ces sections peuvent être plus courtes tant que
  Spook et HA n'ont pas recréé leurs issues actives. Un `sentinel_report.generate`
  quelques minutes plus tard donne le tableau complet.

---

## [0.7.0] - 2026-10-27

### Modifié
- **Le collecteur Sentinel s'appuie sur le contrat public de Sentinel**, comme le
  recommande son auteur : l'événement `sentinel_item_changed` alimente l'état et le
  StabilityWatcher, et le service public `sentinel.check` fournit l'état initial
  (il ré-émet un événement par élément en défaut).
- Les horodatages `since` du rapport sont convertis dans le fuseau horaire de Home
  Assistant (ils s'affichaient en UTC alors que l'en-tête était en heure locale).
- `collector_sentinel.async_setup()` retourne une fonction de désabonnement,
  enregistrée par l'orchestrateur avec `entry.async_on_unload`.

### Ajouté
- **Repli "au mieux"** sur `hass.data["sentinel"]` et le signal `sentinel_update`
  (API non officielle de Sentinel) si l'option `fire_events` est désactivée dans
  Sentinel ou si le service `sentinel.check` est introuvable. Un avertissement
  est écrit dans les logs.
- `StabilityWatcher.cancel_all()` : annule les timers au déchargement.
- Paramètre optionnel `on_stability_change` du StabilityWatcher.
- `tests/test_sentinel_events.py` : 27 tests (mode événements, instantané, repli,
  désabonnement, conversion des horodatages).
- `ha_repairs` : les horodatages ISO 8601 des placeholders (ex: sauvegardes)
  sont affichés en heure locale.

### Corrigé
- Après un rechargement de l'intégration (changement d'options), le collecteur
  Sentinel ne se réabonnait plus aux mises à jour (il attendait
  `homeassistant_started`, déjà passé) et les anciens écouteurs n'étaient pas
  supprimés.
- La mention "N'a pas redémarré après X échec(s)" n'était pas dans la liste
  d'items au moment de la génération du rapport : la liste est maintenant
  republiée avant la génération.
- Les métadonnées de stabilité d'un item sont effacées quand il redevient sain.

### Notes
- Prérequis côté Sentinel : l'option `fire_events` (activée par défaut) doit rester
  activée pour le mode événements.

---

## [0.6.2] - 2026-09-07

### Ajouté
- **Collecteur `collectors/ha_repairs.py`** : lit toutes les issues du repair
  registry HA natif (deprecated warnings, configurations obsolètes, migrations
  en attente) en excluant le domaine `spook` (géré par son propre collecteur)
- **Section `--- HA REPAIRS ---`** dans le rapport avec affichage de la version
  de rupture (`⚠️  Cassant dans HA x.y`) quand disponible
- **Option `include_ha_repairs`** dans le config flow (activée par défaut)
- **Alerte companion app `on_ha_repair`** : notification push quand des HA Repairs
  sont détectés
- `DATA_KEY_HA_REPAIRS` dans `const.py`
- `HA_REPAIRS_EXCLUDED_DOMAINS` : liste des domaines exclus du collecteur
  (actuellement `{"spook"}`)

### Modifié
- `generate_report()` accepte maintenant `ha_repairs` comme 3ème paramètre
  (signature : `sentinel_items, spook_issues, ha_repairs, resolved_incidents, ...`)
- `_do_generate()` passe `ha_repairs` à `generate_report()` et intègre le
  compteur dans le sensor et les notifications
- `_extract_conf()` : typage encore plus défensif avec `or DEFAULT_*` pour
  éviter les `None` venant des selectors HA
- `_get_defaults_v062()` : injection des défauts de migration depuis v0.6.1
- `COMPANION_ALERT_OPTIONS` étendu avec `on_ha_repair`
- Traductions fr/en/strings.json : nouveau champ `include_ha_repairs` et
  nouvelle option selector `on_ha_repair`

---

## [0.6.1] - 2026-09-01

### Ajouté
- **StabilityWatcher** dans `collectors/sentinel.py` : détecte les cycles
  d'instabilité (plantage/restart répétés) et déclenche automatiquement
  la génération du rapport après stabilisation
- **Délai de stabilité** configurable dans le config flow (60 → 3600 secondes,
  défaut 60s) avec validation bloquante si < 60s
- **Section `INCIDENTS RÉSOLUS`** dans le rapport : affichée uniquement dans
  le rapport généré à la résolution, disparaît au prochain generate manuel.
  Contient : nom, cycles d'instabilité, durée totale, horodatage d'origine
- **Enrichissement `SENTINEL PROBLEMS`** : mention "N'a pas redémarré après
  X échec(s) sur Y min Z sec" si toujours en erreur à expiration du timer
- **Génération automatique** déclenchée par le StabilityWatcher (en plus du
  démarrage et du service manuel)
- **Notifications companion app** : nouveau champ "Smartphone administrateur"
  (menu déroulant `notify.mobile_app_*`) et choix multiple des types d'alertes :
  - À chaque nouveau rapport
  - Si le rapport contient des problèmes
  - Échec de restart (timer expiré, toujours en erreur)
  - Résolution d'instabilité
- Nouvelles clés `hass.data` : `DATA_KEY_STABILITY`, `DATA_KEY_RESOLVED`
- Nouvelles constantes : `CONF_STABILITY_DELAY`, `CONF_COMPANION_DEVICE`,
  `CONF_COMPANION_ALERTS`, `COMPANION_ALERT_OPTIONS`, `STABILITY_MIN_CYCLES`

### Modifié
- `generate_report()` retourne maintenant un tuple `(str, bool, bool)` :
  `(content, has_problems, has_resolved)`
- `collector_sentinel.async_setup()` accepte maintenant `stability_delay`
  et `generate_callback` en paramètres
- `_make_generate_callback()` crée le callback passé au StabilityWatcher
- L'archivage horodaté est déclenché aussi sur `has_resolved` (pas seulement
  `has_problems`)
- Traductions fr/en/strings.json : 5 nouveaux champs + section selector
  `companion_alerts`

---

## [0.6.0] - 2026-08-31

### Ajouté
- Collecteurs intégrés dans `sentinel_report/collectors/` — une seule vignette
  dans Paramètres → Appareils et services (plus de `sentinel_report_sentinel`
  et `sentinel_report_spook` visibles indépendamment)
- Détection automatique de Spook via `_is_spook_available()` — le collecteur
  Spook est initialisé si et seulement si Spook est chargé
- `manifest.json` simplifié : `dependencies: ["sentinel"]`, `after_dependencies: ["spook"]`

### Modifié
- Code des collecteurs déplacé de `custom_components/sentinel_report_sentinel/` et
  `custom_components/sentinel_report_spook/` vers
  `custom_components/sentinel_report/collectors/sentinel.py` et `collectors/spook.py`
- Tests mis à jour pour importer depuis les nouveaux chemins internes
- `_flatten_placeholder` filtre maintenant les domaines HA seuls (mqtt, tuya…)
  qui apparaîssaient entre les entity_id dans Spook 5.1.0

### Migration depuis v0.5.0
1. Supprimer les dossiers `custom_components/sentinel_report_sentinel/` et
   `custom_components/sentinel_report_spook/` de ton instance HA
2. Supprimer leurs config entries depuis Paramètres → Appareils et services
   (bouton ⋮ → Supprimer) avant de redémarrer
3. Copier le nouveau `custom_components/sentinel_report/` complet
4. Redémarrer Home Assistant

### Obsolète
- `custom_components/sentinel_report_sentinel/` — conservé dans le repo
  pour référence mais plus nécessaire à l'installation
- `custom_components/sentinel_report_spook/` — idem

---

## [0.5.0] - 2026-08-30

### Ajouté
- Purge automatique de l'historique à chaque génération de rapport
  - Mode `keep_files` : conserver les N derniers fichiers (défaut: 30)
  - Mode `keep_days` : conserver les fichiers des X derniers jours (défaut: 30)
  - Mode `disabled` : pas de purge
- Service `sentinel_report.purge_history` pour une purge manuelle immédiate
- Configuration via le config flow UI et l'options flow (3 nouveaux champs)
- Configuration via `configuration.yaml` (fallback) : `purge_mode`, `purge_keep_files`, `purge_keep_days`
- 18 tests unitaires couvrant tous les cas de purge (`tests/test_purge.py`)
- Compatibilité Spook 5.1.0 : `_build_label` étendu avec les nouveaux placeholders
  (`areas`, `resources`, `triggers`, `conditions`, `integration`, `token`, `owner`, `last_active`)

### Modifié
- `services.yaml` : documentation du service `generate` mise à jour + ajout de `purge_history`
- `translations/fr.json` et `en.json` : 3 nouvelles clés pour les options de purge

---

## [0.4.0] - 2026-08-29

### Ajouté
- Tests d'intégration sur le config flow : validation de chemin, schéma voluptuous,
  seuils de notification, valeurs par défaut (`tests/test_config_flow.py`)
- Tests unitaires des collecteurs avec mocks HA : filtrage des états transitoires,
  exclusion des domaines, formatage des items, normalisation de sévérité Spook,
  aplatissement des placeholders, collecte d'issues (`tests/test_collectors.py`)
- Tests unitaires des constantes de filtrage (`tests/test_sentinel_filter.py`)
- CI : couverture de code via `pytest-cov` avec seuil minimum à 60%
- CI : job `translations` vérifiant la cohérence des clés entre `fr.json` et `en.json`
- `pyproject.toml` : configuration `pytest-asyncio` et `coverage`

### Modifié
- `requirements_dev.txt` : ajout de `pytest-asyncio`, `pytest-cov`, `homeassistant`
- CI Gitea et GitHub : 5 jobs indépendants (lint, tests+coverage, versions, yaml, translations)
- Compatibilité Spook 5.1.0 : `_build_label` étendu avec les nouveaux types de placeholders
  (`areas`, `resources`, `triggers`, `conditions`, `integration`, `token`, `owner`, `last_active`)
  pour les 23 nouveaux repairs (dead entities, missing resources, area refs, trigger/condition refs,
  stale access tokens, etc.) — aucune modification de l'API, rétrocompatible avec Spook 4.x

---

## [0.3.1] - 2026-08-27

### Ajouté
- Création automatique des config entries de `sentinel_report_sentinel` et
  `sentinel_report_spook` au premier démarrage de `sentinel_report` — plus
  besoin de déclarer les collecteurs dans `configuration.yaml`
- Config flow minimal (sans formulaire) pour chaque collecteur, permettant
  la création programmatique par l'orchestrateur
- `sentinel_report_spook` resté optionnel : si Spook n'est pas installé,
  la création de sa config entry échoue silencieusement

### Modifié
- `CONFIG_SCHEMA` supprimé des collecteurs — ils n'ont plus besoin
  d'être déclarés dans `configuration.yaml`
- `async_setup` remplacé par `async_setup_entry` dans les deux collecteurs
- `manifest.json` des collecteurs : `config_flow: true`

### Migration depuis v0.3.0
- Retirer les lignes `sentinel_report_sentinel:` et `sentinel_report_spook:`
  de `configuration.yaml` après mise à jour — elles ne sont plus nécessaires
- Les config entries seront créées automatiquement au redémarrage

---

## [0.3.0] - 2026-08-27

### Ajouté
- Config flow UI — configuration depuis l'interface HA sans toucher à `configuration.yaml`
  (Paramètres → Appareils et services → Ajouter une intégration → Sentinel Report)
- Options flow — modification de la configuration après installation via le bouton Configurer
- Enregistrement automatique du dossier de rapport dans `allowlist_external_dirs` à
  l'installation et à chaque changement de chemin dans les options
- Notifications HA persistantes optionnelles (`persistent_notification`) en cas de problèmes,
  avec seuil configurable : erreurs uniquement ou tous les problèmes
- Support double mode : config flow (recommandé) + `configuration.yaml` (fallback)
- Traductions fr/en pour le config flow (`translations/fr.json`, `translations/en.json`)
- Rechargement automatique de l'integration quand les options changent
- Validation du chemin et du nom de fichier dans le config flow avec messages d'erreur
  explicites

### Modifié
- `manifest.json` : `config_flow: true`
- `sensor.py` : supporte `async_setup_entry` (config flow) et `async_setup_platform`
  (yaml legacy) sans duplication de code
- `configuration.yaml` reste supporté en fallback pour compatibilité v0.1/v0.2

---

## [0.2.0] - 2026-08-26

### Ajouté
- Sensor HA `sensor.sentinel_report_problems` exposant le nombre total de problèmes
  (Sentinel + Spook) avec attributs détaillés (`sentinel_errors`, `sentinel_warnings`,
  `spook_issues`, `last_generated`, `report_path`, `version`)
- Mise à jour du sensor via dispatcher interne après chaque génération de rapport
- Validation du chemin de rapport au démarrage — warning clair si le dossier
  n'est pas accessible en écriture
- Tests unitaires couvrant le flag `has_problems` (tuple retourné par `generate_report`)
- CI Gitea Actions divisée en 4 jobs indépendants : lint, tests, versions, yaml
- Validation YAML des fichiers de configuration dans la CI

---
## [0.1.1] - 2026-08-23

### Ajouté
- Version affichée dans le header du rapport (`Version : x.y.z`)
- Archivage horodaté des rapports contenant des problèmes dans
  `/share/sentinel_report_history/sentinel_report_YYYY-MM-DD_HH-MM-SS.txt`
- Option `keep_history` dans `configuration.yaml` (défaut: `true`) pour
  activer/désactiver l'archivage — les rapports "all clear" ne sont pas archivés

### Corrigé
- Import relatif entre custom_components remplacé par import absolu
  (`from custom_components.sentinel_report.const import ...`)
- `hass.async_create_task` appelé depuis un thread executor dans
  `sentinel_report_spook` — corrigé avec `@callback` dans l'event loop
- Exception dans le dispatcher `sentinel_update` — corrigé avec `@callback`
  et `async_dispatcher_connect` après `homeassistant_started`
- Placeholders Spook multi-lignes (listes markdown) aplatis en une seule ligne
- Sévérité Spook `[NONE]` normalisée en `[WARNING]`

---

## [0.1.0] - 2026-08-18

### Ajouté
- Architecture initiale en trois custom_components indépendants :
  `sentinel_report` (orchestrateur), `sentinel_report_sentinel` (collecteur Sentinel),
  `sentinel_report_spook` (collecteur Spook)
- Génération du rapport texte `/share/sentinel_report.txt` au format Watchman
- Déclenchement automatique au démarrage de Home Assistant (`homeassistant_started`)
- Service `sentinel_report.generate` pour un déclenchement manuel
- Collecte en temps réel via le dispatcher `sentinel_update` de Sentinel
- Mise à jour automatique sur `repairs_issue_registry_updated` pour Spook
- Fonctionnement dégradé si Spook n'est pas installé (section omise, pas d'erreur)
- Configuration via `configuration.yaml` : chemin, nom de fichier, filtrage warnings

> Première version fonctionnelle — usage personnel, non encore publiée sur GitHub.
