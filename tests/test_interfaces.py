"""Tests for network interface discovery."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from ghostwire.core import interfaces
from ghostwire.core.interfaces import (
    InterfaceDiscoveryError,
    NetworkInterface,
    discover_interfaces,
    get_default_interface,
)


def make_device(
    name="Ethernet",
    index=13,
    identifier="test-interface",
    ipv4=None,
    ipv6=None,
):
    """Create a simulated adapter for isolated testing."""
    return SimpleNamespace(
        network_name=identifier,
        name=name,
        description=name,
        index=index,
        mac="02:00:00:00:00:01",
        ips={
            4: ipv4 or [],
            6: ipv6 or [],
        },
    )


def mock_interfaces(monkeypatch, devices):
    """Replace hardware discovery with controlled test data."""
    registry = Mock()
    registry.values.return_value = devices

    monkeypatch.setattr(
        interfaces,
        "conf",
        SimpleNamespace(ifaces=registry),
    )

    return registry


def test_interface_discovery(monkeypatch):
    device = make_device(
        ipv4=["192.0.2.10"],
        ipv6=["2001:db8::10"],
    )

    registry = mock_interfaces(monkeypatch, [device])
    result = discover_interfaces()

    assert len(result) == 1
    assert isinstance(result[0], NetworkInterface)
    assert result[0].name == "Ethernet"
    assert result[0].index == 13
    assert result[0].identifier == "test-interface"
    assert result[0].ipv4_addresses == ("192.0.2.10",)
    assert result[0].ipv6_addresses == ("2001:db8::10",)
    assert result[0].mac_address == "02:00:00:00:00:01"

    registry.reload.assert_called_once()


def test_display_name(monkeypatch):
    device = make_device(ipv4=["192.0.2.10"])
    mock_interfaces(monkeypatch, [device])

    result = discover_interfaces()

    assert result[0].display_name == "Ethernet (192.0.2.10)"


def test_interface_without_ipv4(monkeypatch):
    mock_interfaces(monkeypatch, [make_device()])

    result = discover_interfaces()

    assert result[0].ipv4_addresses == ()
    assert result[0].display_name == "Ethernet (No IPv4 address)"


@pytest.mark.parametrize(
    "name,ipv4,ipv6",
    [
        ("Loopback Pseudo-Interface 1", [], []),
        ("lo", [], []),
        ("Adapter", ["127.0.0.1"], []),
        ("Adapter", [], ["::1"]),
    ],
)
def test_loopback_detection(monkeypatch, name, ipv4, ipv6):
    device = make_device(
        name=name,
        ipv4=ipv4,
        ipv6=ipv6,
    )

    mock_interfaces(monkeypatch, [device])

    assert discover_interfaces()[0].is_loopback is True


def test_non_loopback_interface(monkeypatch):
    device = make_device(ipv4=["192.0.2.10"])
    mock_interfaces(monkeypatch, [device])

    assert discover_interfaces()[0].is_loopback is False


def test_interface_sorting(monkeypatch):
    devices = [
        make_device(name="Wi-Fi"),
        make_device(name="Loopback"),
        make_device(name="Ethernet"),
    ]

    mock_interfaces(monkeypatch, devices)

    names = [device.name for device in discover_interfaces()]

    assert names == ["Ethernet", "Wi-Fi", "Loopback"]


def test_empty_interface_discovery(monkeypatch):
    mock_interfaces(monkeypatch, [])

    assert discover_interfaces() == []


def test_interface_discovery_failure(monkeypatch):
    registry = mock_interfaces(monkeypatch, [])
    registry.reload.side_effect = OSError("Discovery failed")

    with pytest.raises(InterfaceDiscoveryError) as error:
        discover_interfaces()

    assert isinstance(error.value.__cause__, OSError)


def test_default_interface(monkeypatch):
    monkeypatch.setattr(
        interfaces,
        "conf",
        SimpleNamespace(iface=make_device()),
    )

    assert get_default_interface() == "test-interface"


def test_missing_default_interface(monkeypatch):
    monkeypatch.setattr(
        interfaces,
        "conf",
        SimpleNamespace(iface=None),
    )

    assert get_default_interface() is None


def test_default_interface_failure(monkeypatch):
    monkeypatch.setattr(
        interfaces,
        "conf",
        SimpleNamespace(iface=object()),
    )

    assert get_default_interface() is None
