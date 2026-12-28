"""Network interface discovery and selection."""

import logging
from dataclasses import dataclass

from scapy.all import conf

logger = logging.getLogger(__name__)


class InterfaceDiscoveryError(RuntimeError):
    """Raised when network interfaces cannot be discovered."""


@dataclass(frozen=True, slots=True)
class NetworkInterface:
    """Metadata describing an available network interface."""

    identifier: str
    name: str
    description: str
    index: int
    mac_address: str
    ipv4_addresses: tuple[str, ...]
    ipv6_addresses: tuple[str, ...]

    @property
    def display_name(self) -> str:
        """Return a human-readable interface label."""
        address = next(iter(self.ipv4_addresses), "No IPv4 address")
        return f"{self.name} ({address})"

    @property
    def is_loopback(self) -> bool:
        """Determine whether this is a loopback interface."""
        return (
            "loopback" in self.name.lower()
            or "127.0.0.1" in self.ipv4_addresses
            or "::1" in self.ipv6_addresses
            or self.name == "lo"
        )


def discover_interfaces() -> list[NetworkInterface]:
    """Discover network interfaces using Scapy."""
    interfaces: list[NetworkInterface] = []

    try:
        conf.ifaces.reload()

        for device in conf.ifaces.values():
            addresses = device.ips or {}

            interface = NetworkInterface(
                identifier=str(device.network_name),
                name=str(device.name),
                description=str(device.description or device.name),
                index=int(device.index or 0),
                mac_address=str(device.mac or ""),
                ipv4_addresses=tuple(str(address) for address in addresses.get(4, [])),
                ipv6_addresses=tuple(str(address) for address in addresses.get(6, [])),
            )

            interfaces.append(interface)

    except Exception as exc:
        logger.exception("Network interface discovery failed")
        raise InterfaceDiscoveryError("Unable to discover network interfaces.") from exc

    interfaces.sort(
        key=lambda interface: (
            interface.is_loopback,
            interface.name.lower(),
        )
    )

    logger.info("Discovered %d network interfaces", len(interfaces))

    return interfaces


def get_default_interface() -> str | None:
    """Return the identifier of Scapy's default interface."""
    try:
        interface = conf.iface

        if interface is None:
            return None

        return str(interface.network_name)

    except Exception:
        logger.warning(
            "Unable to determine default network interface",
            exc_info=True,
        )
        return None
