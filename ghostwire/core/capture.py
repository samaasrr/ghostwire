"""Background packet capture engine."""

import logging
import threading
from dataclasses import dataclass
from enum import Enum
from queue import Empty, Full, Queue

from scapy.all import conf, sniff
from scapy.packet import Packet

logger = logging.getLogger(__name__)


class CaptureState(str, Enum):
    """Possible states of the capture engine."""

    IDLE = "idle"
    STARTING = "starting"
    RUNNING = "running"
    STOPPING = "stopping"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class CaptureStats:
    """Thread-safe snapshot of capture statistics."""

    received: int
    dropped: int
    queued: int
    state: CaptureState


class CaptureEngine:
    """Capture network packets without blocking the GUI."""

    def __init__(self, queue_size: int = 10000) -> None:
        if queue_size <= 0:
            raise ValueError("Queue size must be positive.")

        self._queue: Queue[Packet] = Queue(maxsize=queue_size)

        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: threading.Thread | None = None

        self._state = CaptureState.IDLE
        self._received = 0
        self._dropped = 0
        self._error: str | None = None

    @property
    def state(self) -> CaptureState:
        """Return the current capture state."""

        with self._lock:
            return self._state

    @property
    def error(self) -> str | None:
        """Return the most recent capture error."""

        with self._lock:
            return self._error

    def start(self, interface: str) -> None:
        """Start capturing packets on the selected interface."""

        if not interface.strip():
            raise ValueError("A capture interface is required.")

        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                raise RuntimeError("Capture is already active.")

            self._clear_queue()

            self._received = 0
            self._dropped = 0
            self._error = None

            self._stop_event.clear()
            self._state = CaptureState.STARTING

            self._thread = threading.Thread(
                target=self._capture_worker,
                args=(interface,),
                name="ghostwire-capture",
                daemon=True,
            )

            try:
                self._thread.start()

            except Exception as exc:
                self._state = CaptureState.FAILED
                self._error = str(exc)
                raise

    def _capture_worker(self, interface: str) -> None:
        """Run packet capture in a dedicated background thread."""

        capture_socket = None

        try:
            if self._stop_event.is_set():
                return

            capture_socket = conf.L2listen(
                iface=interface,
                promisc=False,
            )

            with self._lock:
                if self._stop_event.is_set():
                    return

                self._state = CaptureState.RUNNING

            logger.info("Packet capture started")

            while not self._stop_event.is_set():
                sniff(
                    opened_socket=capture_socket,
                    store=False,
                    prn=self._handle_packet,
                    timeout=0.5,
                    stop_filter=lambda packet: self._stop_event.is_set(),
                )

        except Exception as exc:
            with self._lock:
                self._state = CaptureState.FAILED
                self._error = str(exc)

            logger.exception("Packet capture failed")

        finally:
            if capture_socket is not None:
                try:
                    capture_socket.close()

                except Exception:
                    logger.exception("Unable to close capture socket")

            with self._lock:
                if self._state != CaptureState.FAILED:
                    self._state = CaptureState.IDLE

            logger.info("Packet capture worker exited")

    def _handle_packet(self, packet: Packet) -> None:
        """Place a captured packet into the bounded queue."""

        with self._lock:
            self._received += 1

            try:
                self._queue.put_nowait(packet)

            except Full:
                self._dropped += 1

    def drain(self, limit: int = 200) -> list[Packet]:
        """Retrieve a limited batch of captured packets."""

        if limit <= 0:
            raise ValueError("Drain limit must be positive.")

        packets: list[Packet] = []

        with self._lock:
            for _ in range(limit):
                try:
                    packets.append(self._queue.get_nowait())

                except Empty:
                    break

        return packets

    def statistics(self) -> CaptureStats:
        """Return a consistent snapshot of capture statistics."""

        with self._lock:
            return CaptureStats(
                received=self._received,
                dropped=self._dropped,
                queued=self._queue.qsize(),
                state=self._state,
            )

    def stop(self, timeout: float = 3.0) -> bool:
        """Request capture shutdown and wait for the worker."""

        if timeout < 0:
            raise ValueError("Timeout cannot be negative.")

        with self._lock:
            thread = self._thread

            if thread is None or not thread.is_alive():
                return True

            if self._state != CaptureState.FAILED:
                self._state = CaptureState.STOPPING

            self._stop_event.set()

        thread.join(timeout=timeout)

        if thread.is_alive():
            logger.warning("Capture worker shutdown timed out")
            return False

        return True

    def _clear_queue(self) -> None:
        """Discard packets remaining from an earlier session."""

        while True:
            try:
                self._queue.get_nowait()

            except Empty:
                break
