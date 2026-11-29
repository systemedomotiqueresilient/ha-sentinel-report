"""Réparations de Sentinel Report : seules celles du Hub SDR existent ici."""

from __future__ import annotations

from typing import Any

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow
from homeassistant.core import HomeAssistant

from . import hub_sdr


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow:
    """Flow de la réparation du hub (regroupement des intégrations SDR), sinon confirmation."""
    flow = await hub_sdr.async_create_fix_flow(hass, issue_id, data)
    if flow is not None:
        return flow
    return ConfirmRepairFlow()
