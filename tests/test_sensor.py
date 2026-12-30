"""Test sensor registration with synthetic configuration entries."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from custom_components.rte_ecowatt.const import DOMAIN
from custom_components.rte_ecowatt.sensor import async_setup_entry


@pytest.mark.parametrize(
    "configured, expected",
    [
        ([], []),
        ([("days", 1), ("days", 2), ("days", 3)], ["1-days", "2-days", "3-days"]),
        ([("days", 1), ("days", 1)], ["1-days"]),
        ([("days", 0), ("hours", 0)] * 2, []),
        ([("hours", 1), ("days", 1), ("hours", 1)], ["1-hours", "1-days"]),
    ],
)
def test_sensor_ids_on_repeated_setup(configured, expected):
    """Each setup should register every offset once, including the defaults."""
    sensors = [{"unit": unit, "shift": shift} for unit, shift in configured]
    entry = SimpleNamespace(entry_id="test", data={"sensors": sensors})
    for _ in range(2):
        coordinator = Mock(async_config_entry_first_refresh=AsyncMock())
        hass = SimpleNamespace(
            data={DOMAIN: {entry.entry_id: {"rte_coordinator": coordinator}}}
        )
        added = []
        asyncio.run(async_setup_entry(hass, entry, added.extend))
        assert [sensor.unique_id for sensor in added] == [
            f"ecowatt-level-in-{offset}" for offset in ["0-days", "0-hours", *expected]
        ]
        assert entry.data == {
            "sensors": [{"unit": unit, "shift": shift} for unit, shift in configured]
        }
