"""Collecteurs Spook / Réparations HA : rechargement de l'entrée après le démarrage.

Régression 0.7.7 : après un rechargement (changement d'options) alors que HA tourne
déjà, homeassistant_started ne revient pas ; les collecteurs restaient à [] et le
rapport affichait « No Spook issues detected » à tort.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from homeassistant.core import CoreState

from custom_components.sentinel_report.collectors import ha_repairs, spook
from custom_components.sentinel_report.const import DATA_KEY_HA_REPAIRS, DATA_KEY_SPOOK

CASES = [
    (spook, DATA_KEY_SPOOK),
    (ha_repairs, DATA_KEY_HA_REPAIRS),
]


def _hass(state: CoreState) -> MagicMock:
    hass = MagicMock()
    hass.state = state
    hass.data = {}
    hass.bus.async_listen = MagicMock(side_effect=lambda *a, **k: MagicMock())
    hass.bus.async_listen_once = MagicMock(side_effect=lambda *a, **k: MagicMock())
    return hass


@pytest.mark.parametrize("module,key", CASES)
async def test_running_collects_immediately(module, key, monkeypatch):
    monkeypatch.setattr(module, "_collect_issues", lambda hass: [{"issue_id": "x"}])
    hass = _hass(CoreState.running)

    await module.async_setup(hass)

    assert hass.data[key] == [{"issue_id": "x"}]
    hass.bus.async_listen.assert_called_once()
    assert hass.bus.async_listen.call_args.args[0] == "repairs_issue_registry_updated"
    hass.bus.async_listen_once.assert_not_called()


@pytest.mark.parametrize("module,key", CASES)
async def test_starting_defers_to_started(module, key, monkeypatch):
    monkeypatch.setattr(module, "_collect_issues", lambda hass: [{"issue_id": "x"}])
    hass = _hass(CoreState.starting)

    await module.async_setup(hass)

    assert hass.data[key] == []
    hass.bus.async_listen_once.assert_called_once()
    assert hass.bus.async_listen_once.call_args.args[0] == "homeassistant_started"
    hass.bus.async_listen.assert_not_called()

    # Au démarrage de HA : collecte puis abonnement aux mises à jour du registre.
    await hass.bus.async_listen_once.call_args.args[1](SimpleNamespace())
    assert hass.data[key] == [{"issue_id": "x"}]
    hass.bus.async_listen.assert_called_once()


@pytest.mark.parametrize("module,key", CASES)
async def test_reload_unsubscribes_previous_listeners(module, key, monkeypatch):
    monkeypatch.setattr(module, "_collect_issues", lambda hass: [])
    hass = _hass(CoreState.running)
    first_unsub = MagicMock()
    hass.bus.async_listen = MagicMock(side_effect=[first_unsub, MagicMock()])

    await module.async_setup(hass)
    await module.async_setup(hass)

    first_unsub.assert_called_once()
