# Sentinel Report

🇬🇧 **English** · 🇫🇷 [Français](README.fr.md)

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-sentinel-report/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-sentinel-report/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/systemedomotiqueresilient/ha-sentinel-report)](https://github.com/systemedomotiqueresilient/ha-sentinel-report/releases)
<!-- ha-marketplace:exclude-end -->

**One text file that gathers what Sentinel, Spook and Home Assistant Repairs report.**

Sentinel Report is for people who already use [Sentinel](https://github.com/GuiPoM/ha-sentinel) to watch the health of their integrations, devices and add-ons, and [Spook](https://github.com/frenck/spook) to find broken references. Their warnings stay inside the Home Assistant interface; Sentinel Report writes them into a single readable file that any tool can pick up (a script, a cron job, a dashboard), in a format close to [Watchman](https://github.com/dummylabs/thewatchman). It only reads: Sentinel and Spook are never modified, and it relies on their public interfaces only.

- A text report, a history of dated reports, a sensor and optional notifications.
- Personal data (e-mail addresses, IPs, MACs, GPS coordinates, phone numbers, tokens) masked before anything is written.
- A "Report" page in the Hub SDR, reserved for administrators.

**Status:** In the Home Assistant Marketplace catalog.

📖 **Integration page** (in French): <https://www.systemedomotiqueresilient.fr/integrations/sentinel-report/>

<!-- ha-marketplace:exclude-start -->
## Installation

Sentinel must be installed first: Sentinel Report does not load without it. Spook is optional.

### Marketplace (Home Assistant 2026.11+)

*Settings → Marketplace* → search for **Sentinel Report** → Install.

### HACS (Home Assistant before 2026.11)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-sentinel-report&category=integration)

### Manual

Copy `custom_components/sentinel_report/` into `/config/custom_components/` and restart Home Assistant.
<!-- ha-marketplace:exclude-end -->

## Configuration

*Settings → Devices & services → Add integration → Sentinel Report*.

Choose the report folder and filename, then the options you want. The report is written by the integration itself and no Home Assistant setting is changed. If another integration or action must read the folder, add it yourself to `allowlist_external_dirs` in your configuration.

| Option | Description | Default |
|--------|-------------|---------|
| Report folder | Absolute path of the report | `/share` |
| Report filename | Name of the report file | `sentinel_report.txt` |
| Include Sentinel warnings | Sentinel warnings in the report | on |
| Archive reports with problems | Timestamped copies when problems are found | on |
| Include HA Repairs | Native Home Assistant deprecation warnings | on |
| Mask personal data | E-mails, IP and MAC addresses, GPS, phone numbers, tokens are replaced by `[… masqué]` in the report, the archives and the notifications | on |
| History purge mode | `disabled` / `keep_files` / `keep_days` | `keep_files` |
| Number of files to keep | Used by `keep_files` | `30` |
| Number of days to keep | Used by `keep_days` | `30` |
| Stability delay | Seconds before the automatic report (60 to 3600) | `60` |
| Send a HA notification | Persistent notification when problems are found | off |
| HA notification threshold | Errors only / Everything | errors only |
| Admin phone | `notify.mobile_app_*` service or notify entity (pre-filled from the other SDR integrations) | none |
| Companion app alert types | Push on: report / problems / restart failure / resolution | none |

## Usage

- **At startup:** a quick report 10 seconds after Home Assistant has started, then a full one after 180 seconds.
- **On demand:** the `sentinel_report.generate` action (administrators only; automations are allowed), or the "Generate now" button of the Hub SDR page.
- **History:** reports that contain problems are archived with a timestamp in `sentinel_report_history/`; the `sentinel_report.purge_history` action purges it by hand.
- **Real time:** Sentinel's public `sentinel_item_changed` event and the repair registry keep the sources up to date. The file, the sensor and the notifications are only refreshed at startup, on demand, and after a crash/restart cycle has settled (the stability watcher).
- **Sensor:** `sensor.sentinel_report_problems` is the total number of problems. Its attributes: `sentinel_errors`, `sentinel_warnings`, `spook_issues`, `last_generated`, `report_path`, `version`.
- **Companion app:** push notifications to the administrator's phone for restart failures, resolved instabilities and new reports (choose the alert types in the options).

Example of an automation that refreshes the report every hour:

```yaml
automation:
  alias: "Sentinel Report, every hour"
  triggers:
    - trigger: time_pattern
      hours: "/1"
  actions:
    - action: sentinel_report.generate
```

## Report example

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

## Requirements

- Home Assistant 2026.3 or later.
- [Sentinel](https://github.com/GuiPoM/ha-sentinel) 0.7.4 or later recommended (documented event contract), required. Its `fire_events` option must stay on: otherwise a repair says so and the Sentinel section of the report reads "Sentinel illisible" (unreadable) instead of a false all-clear.
- [Spook](https://github.com/frenck/spook) 5.x or 6.x, optional.

## Admin phone

Sentinel Report sends its alerts to the administrator's phone, a setting shared by the SDR integrations: it is pre-filled from another SDR integration if one already has it, and can be changed in the options. It may stay empty.

## Hub SDR

When several SDR integrations are installed, Home Assistant offers to group their panels under a single **Hub SDR** sidebar entry. Sentinel Report then has its own "Report" page there: counters, the text of the report, a button to generate it now.

## Removal

1. *Settings → Devices & services → Sentinel Report → ⋮ → Delete*.
2. Uninstall it: *Settings → Marketplace → Sentinel Report → ⋮ → Uninstall* (or HACS before 2026.11).
3. The report and its history stay in the report folder (`sentinel_report.txt` and `sentinel_report_history/`); delete them by hand if you no longer want them.

## Development

```bash
pip install -r requirements_dev.txt
pytest --cov
ruff check custom_components/
```

Architecture and setup details (in French): [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/SETUP.md](docs/SETUP.md).

## Contributing

Issues are welcome. Pull requests only after the maintainer's explicit approval in an issue: see [CONTRIBUTING.md](CONTRIBUTING.md).

The collectors (`collectors/sentinel.py` and `collectors/spook.py`) only read their sources: the code of Sentinel and Spook must never be modified.

## Credits

- [GuiPoM](https://github.com/GuiPoM): ha-sentinel
- [frenck](https://github.com/frenck): spook
- [dummylabs](https://github.com/dummylabs): thewatchman (inspiration for the format)

## License

MIT — see [LICENSE](LICENSE).
