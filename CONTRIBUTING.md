# Contribuer / Contributing

🇫🇷 [Français](#français) · 🇬🇧 [English](#english)

---

## Français

Merci de l'intérêt que vous portez à ce projet du **Système Domotique Résilient (SDR)**.
Ce dépôt est maintenu par une seule personne. Les règles ci-dessous permettent de garder des échanges clairs pour tout le monde.

### Issues

Une issue ouverte sur ce dépôt s'adresse **au mainteneur**. C'est lui qui l'analyse, pose les questions nécessaires et décide de la suite à donner.

Pour un rapport de bug, merci d'indiquer :

- la version de l'intégration ;
- la méthode d'installation et les versions de Home Assistant (Paramètres → À propos : Core, Supervisor, Operating System) ;
- le matériel concerné (modèle, intégration qui l'expose) ;
- les étapes pour reproduire le problème ;
- les journaux utiles (Paramètres → Système → Journaux), après avoir retiré toute information personnelle.

Pour une demande de fonctionnalité, décrivez le besoin et le cas d'usage plutôt qu'une solution technique imposée.

### Pull requests

**Les pull requests non sollicitées ne sont pas acceptées.**

Si vous souhaitez proposer du code :

1. commentez d'abord l'issue concernée (ou ouvrez-en une) pour décrire ce que vous comptez faire ;
2. attendez l'accord **explicite** du mainteneur dans l'issue ;
3. une fois cet accord obtenu, ouvrez votre pull request en la liant à l'issue (`Closes #123`).

Une pull request ouverte sans accord préalable sera fermée sans revue, quelle que soit sa qualité. Il ne s'agit pas d'un jugement sur votre travail, mais du fonctionnement de ce dépôt.

### Communication

Toute personne qui travaille sur une issue, même avec l'accord du mainteneur, s'engage à **le signaler dans l'issue** pour que son auteur soit notifié. Les simples références croisées (« referenced this ») ne déclenchent aucune notification sur GitHub.

### Tests

Les retours de test sur du matériel réel sont toujours bienvenus, en commentaire de l'issue ou de la pull request concernée : configuration utilisée, versions, ce qui fonctionne et ce qui ne fonctionne pas.

### Notes techniques (pour une contribution acceptée)

À lire seulement une fois l'accord du mainteneur obtenu dans l'issue.

- **Ne jamais modifier** le code de Sentinel ni de Spook : Sentinel Report ne fait que les lire, par leurs contrats publics.
- Respecter l'architecture des collecteurs (`collectors/sentinel.py`, `collectors/spook.py`, `collectors/ha_repairs.py`). Un nouveau collecteur est un module de `collectors/` avec son propre `async_setup(hass)` et sa clé `DATA_KEY_*` dans `const.py`.
- Ne pas lire les données internes d'une autre intégration (`hass.data`, signaux) et ne pas modifier `allowlist_external_dirs`.
- Mettre à jour `const.py` et `VERSION` ensemble, et consigner chaque changement dans `CHANGELOG.md` (section `[Non publié]`).
- Les modules `admin_phone.py` et `hub_sdr/` sont copiés à l'identique depuis le dépôt commun : ne pas les modifier ici.

---

## English

Thank you for your interest in this **Système Domotique Résilient (SDR)** project.
This repository is maintained by a single person. The rules below keep things clear for everyone.

### Issues

An issue opened on this repository is addressed **to the maintainer**, who reviews it, asks the necessary questions and decides what happens next.

For a bug report, please include:

- the integration version;
- the installation method and Home Assistant versions (Settings → About: Core, Supervisor, Operating System);
- the hardware involved (model, integration exposing it);
- steps to reproduce;
- relevant logs (Settings → System → Logs), with any personal information removed.

For a feature request, describe the need and the use case rather than a fixed technical solution.

### Pull requests

**Unsolicited pull requests are not accepted.**

If you want to contribute code:

1. first comment on the related issue (or open one) to describe what you plan to do;
2. wait for the maintainer's **explicit** approval in the issue;
3. once approved, open your pull request and link it to the issue (`Closes #123`).

A pull request opened without prior approval will be closed without review, whatever its quality. This is not a judgement on your work, just how this repository operates.

### Communication

Anyone working on an issue, even with the maintainer's approval, agrees to **say so in the issue** so that its author gets notified. Plain cross-references ("referenced this") do not trigger any GitHub notification.

### Testing

Test reports on real hardware are always welcome, as a comment on the related issue or pull request: setup used, versions, what works and what doesn't.

### Technical notes (for an approved contribution)

Read these only after the maintainer has approved your plan in the issue.

- **Never modify** the code of Sentinel or Spook: Sentinel Report only reads them, through their public contracts.
- Keep the collector architecture (`collectors/sentinel.py`, `collectors/spook.py`, `collectors/ha_repairs.py`). A new collector is a module in `collectors/` with its own `async_setup(hass)` and a `DATA_KEY_*` key in `const.py`.
- Do not read another integration's internal data (`hass.data`, signals) and do not touch `allowlist_external_dirs`.
- Update `const.py` and `VERSION` together, and record every change in `CHANGELOG.md` (`[Non publié]` section).
- The `admin_phone.py` and `hub_sdr/` modules are copied unchanged from the shared repository: do not edit them here.
