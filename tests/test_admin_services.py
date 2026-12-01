"""Les actions qui écrivent ou suppriment des fichiers sont réservées aux administrateurs.

Leçon de la revue d'Entity Brief (hacs/default #15170) : toute action qui lit ou
écrit des fichiers passe par async_register_admin_service.
"""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.exceptions import Unauthorized

from custom_components.sentinel_report import _register_services
from custom_components.sentinel_report.const import DOMAIN


def _setup():
    hass = MagicMock()
    hass.services.has_service.return_value = False
    handlers: dict[str, object] = {}
    hass.services.async_register.side_effect = (
        lambda domain, service, handler, *a, **k: handlers.__setitem__(service, handler)
    )
    generate_cb = AsyncMock()
    hass.async_add_executor_job = AsyncMock(return_value=0)
    opts = {"report_path": "/share", "purge_mode": "keep_files",
            "purge_keep_files": 30, "purge_keep_days": 30}
    _register_services(hass, "/share/sentinel_report.txt", opts, generate_cb)
    return hass, handlers, generate_cb


def _call(user_id):
    return SimpleNamespace(context=SimpleNamespace(user_id=user_id), data={})


def test_both_services_registered_as_admin_services():
    with patch("custom_components.sentinel_report.async_register_admin_service") as reg:
        hass = MagicMock()
        hass.services.has_service.return_value = False
        _register_services(hass, "/share/x.txt", {}, AsyncMock())
    assert [c.args[2] for c in reg.call_args_list] == ["generate", "purge_history"]
    assert all(c.args[1] == DOMAIN for c in reg.call_args_list)
    hass.services.async_register.assert_not_called()


@pytest.mark.parametrize("service", ["generate", "purge_history"])
async def test_non_admin_user_refused(service):
    hass, handlers, generate_cb = _setup()
    hass.auth.async_get_user = AsyncMock(return_value=SimpleNamespace(is_admin=False))
    with pytest.raises(Unauthorized):
        await handlers[service](_call("user-1"))
    generate_cb.assert_not_awaited()
    hass.async_add_executor_job.assert_not_awaited()


async def test_admin_user_allowed():
    hass, handlers, generate_cb = _setup()
    hass.auth.async_get_user = AsyncMock(return_value=SimpleNamespace(is_admin=True))
    hass.async_run_hass_job = lambda job, call: job.target(call)
    await handlers["generate"](_call("admin-1"))
    generate_cb.assert_awaited_once()


async def test_call_without_user_allowed_for_automations():
    hass, handlers, generate_cb = _setup()
    hass.async_run_hass_job = lambda job, call: job.target(call)
    await handlers["generate"](_call(None))
    generate_cb.assert_awaited_once()


def test_spook_detection_never_reads_its_internal_data():
    from custom_components.sentinel_report import _is_spook_available

    hass = MagicMock()
    hass.config_entries.async_entries.return_value = []
    hass.config.components = set()
    # hass.data est rempli par Spook : c'est un détail interne, il ne compte pas.
    hass.data = {"spook": object()}
    assert _is_spook_available(hass) is False

    hass.config.components = {"spook"}
    assert _is_spook_available(hass) is True

    hass.config.components = set()
    hass.config_entries.async_entries.return_value = [object()]
    assert _is_spook_available(hass) is True
