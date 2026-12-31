"""Automated tests for the background capture engine."""

import threading
from unittest.mock import Mock

import pytest
from scapy.layers.inet import IP, TCP

from ghostwire.core import capture
from ghostwire.core.capture import CaptureEngine, CaptureState


@pytest.fixture
def engine():
    instance = CaptureEngine(queue_size=3)

    yield instance

    assert instance.stop()


@pytest.fixture
def backend(monkeypatch):
    socket = Mock()
    ready = threading.Event()
    release = threading.Event()

    def fake_sniff(**kwargs):
        ready.set()
        release.wait(timeout=0.05)

    monkeypatch.setattr(
        capture.conf,
        "L2listen",
        Mock(return_value=socket),
    )

    monkeypatch.setattr(capture, "sniff", fake_sniff)

    yield socket, ready

    release.set()


def test_initial_state(engine):
    stats = engine.statistics()

    assert stats.state == CaptureState.IDLE
    assert stats.received == 0
    assert stats.dropped == 0
    assert stats.queued == 0
    assert engine.error is None


@pytest.mark.parametrize("size", [0, -1])
def test_invalid_queue_size(size):
    with pytest.raises(ValueError):
        CaptureEngine(queue_size=size)


@pytest.mark.parametrize("interface", ["", "   "])
def test_invalid_interface(engine, interface):
    with pytest.raises(ValueError):
        engine.start(interface)


def test_packet_queue(engine):
    packet = IP(dst="192.0.2.1") / TCP()

    engine._handle_packet(packet)

    stats = engine.statistics()

    assert stats.received == 1
    assert stats.queued == 1
    assert stats.dropped == 0
    assert engine.drain() == [packet]


def test_queue_overflow(engine):
    for _ in range(5):
        engine._handle_packet(IP() / TCP())

    stats = engine.statistics()

    assert stats.received == 5
    assert stats.queued == 3
    assert stats.dropped == 2


def test_drain_limit_and_order(engine):
    packets = [IP(dst=f"192.0.2.{index}") / TCP() for index in range(1, 4)]

    for packet in packets:
        engine._handle_packet(packet)

    assert engine.drain(limit=2) == packets[:2]
    assert engine.statistics().queued == 1
    assert engine.drain() == packets[2:]
    assert engine.drain() == []


def test_invalid_drain_limit(engine):
    with pytest.raises(ValueError):
        engine.drain(limit=0)


def test_capture_start_and_stop(engine, backend):
    socket, ready = backend

    engine.start("test-interface")

    assert ready.wait(timeout=2)
    assert engine.state == CaptureState.RUNNING

    capture.conf.L2listen.assert_called_once_with(
        iface="test-interface",
        promisc=False,
    )

    assert engine.stop()
    assert engine.state == CaptureState.IDLE

    socket.close.assert_called_once()


def test_duplicate_start(engine, backend):
    _, ready = backend

    engine.start("test-interface")

    assert ready.wait(timeout=2)

    with pytest.raises(RuntimeError):
        engine.start("another-interface")


def test_stop_idle_engine(engine):
    assert engine.stop()
    assert engine.state == CaptureState.IDLE


def test_invalid_stop_timeout(engine):
    with pytest.raises(ValueError):
        engine.stop(timeout=-1)


def test_capture_failure(engine, monkeypatch):
    attempted = threading.Event()

    def failed_socket(**kwargs):
        attempted.set()
        raise PermissionError("Capture permission denied")

    monkeypatch.setattr(
        capture.conf,
        "L2listen",
        failed_socket,
    )

    engine.start("test-interface")

    assert attempted.wait(timeout=2)
    assert engine.stop()

    assert engine.state == CaptureState.FAILED
    assert engine.error == "Capture permission denied"


def test_restart_resets_statistics(engine, backend):
    _, ready = backend

    engine.start("test-interface")

    assert ready.wait(timeout=2)

    for _ in range(5):
        engine._handle_packet(IP() / TCP())

    assert engine.statistics().dropped == 2
    assert engine.stop()

    ready.clear()

    engine.start("test-interface")

    assert ready.wait(timeout=2)

    stats = engine.statistics()

    assert stats.received == 0
    assert stats.dropped == 0
    assert stats.queued == 0
    assert stats.state == CaptureState.RUNNING
