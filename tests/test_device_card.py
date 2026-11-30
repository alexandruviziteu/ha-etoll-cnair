"""Cardul „Device info”: „<model> by <manufacturer>”. Valori fictive."""

from __future__ import annotations

from types import SimpleNamespace

from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.etoll_cnair.const import DOMAIN

from .conftest import NOW, PLATE, setup_entry


async def test_vehicle_device_card_text(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_api: SimpleNamespace,
    freezer: FrozenDateTimeFactory,
) -> None:
    freezer.move_to(NOW)
    await setup_entry(hass, mock_config_entry)
    device = dr.async_get(hass).async_get_device(
        identifiers={(DOMAIN, f"{mock_config_entry.entry_id}_{PLATE}")}
    )
    assert device is not None
    assert device.model == "CNAIR eToll 2026"
    assert device.manufacturer == "Alexandru Viziteu"
    assert f"{device.model} by {device.manufacturer}" == (
        "CNAIR eToll 2026 by Alexandru Viziteu"
    )
    assert device.name == f"Rovinietă {PLATE}"


async def test_account_device_has_no_cnair_manufacturer(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_api: SimpleNamespace,
    freezer: FrozenDateTimeFactory,
) -> None:
    freezer.move_to(NOW)
    await setup_entry(hass, mock_config_entry)
    device = dr.async_get(hass).async_get_device(
        identifiers={(DOMAIN, mock_config_entry.entry_id)}
    )
    assert device is not None
    assert device.manufacturer == "Alexandru Viziteu"
    assert device.name == "CNAIR eToll 2026"


async def test_existing_devices_get_new_values_without_new_device(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_api: SimpleNamespace,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Device creat cu valorile vechi primește valorile noi la setup, nu unul nou."""
    freezer.move_to(NOW)
    entry = mock_config_entry
    entry.add_to_hass(hass)
    registry = dr.async_get(hass)
    vehicle_ids = {(DOMAIN, f"{entry.entry_id}_{PLATE}")}
    account_ids = {(DOMAIN, entry.entry_id)}
    old_vehicle = registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers=vehicle_ids,
        name=f"Rovinietă {PLATE}",
        manufacturer="CNAIR",
        model="Rovinietă (eToll)",
    )
    old_account = registry.async_get_or_create(
        config_entry_id=entry.entry_id,
        identifiers=account_ids,
        name="CNAIR eToll 2026",
        manufacturer="CNAIR",
    )
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    vehicle = registry.async_get(old_vehicle.id)
    account = registry.async_get(old_account.id)
    assert vehicle.manufacturer == "Alexandru Viziteu"
    assert vehicle.model == "CNAIR eToll 2026"
    assert account.manufacturer == "Alexandru Viziteu"
    assert vehicle.identifiers == vehicle_ids and account.identifiers == account_ids
    assert vehicle.name == old_vehicle.name
    assert len(registry.devices) == 2  # același număr: fără device nou
