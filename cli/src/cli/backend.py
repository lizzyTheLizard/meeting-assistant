from __future__ import annotations

import json
import logging
import queue
import random
import threading
from collections.abc import Iterable
from enum import Enum, auto
from typing import Any

from websockets import Data
from websockets.exceptions import WebSocketException
from websockets.sync.client import connect
from websockets.sync.connection import Connection
from websockets.typing import DataLike

from .config import AppConfig
from .tab import TabRepository

_QUEUE_MAX = 20

logger = logging.getLogger(__name__)


class BackendState(Enum):
    DISCONNECTED = auto()
    CONNECTING = auto()
    CONNECTED = auto()
    RECONNECTING = auto()


class BackendThread(threading.Thread):
    _queue: queue.Queue[DataLike | Iterable[DataLike]] = queue.Queue(maxsize=_QUEUE_MAX)
    _status: BackendState = BackendState.DISCONNECTED
    _last_transcript: str | None = None
    _reconnect_attempt: int = 0

    def __init__(self, config: AppConfig, stop_event: threading.Event, tabs: TabRepository) -> None:
        super().__init__(name="backend-thread", daemon=True)
        self._config = config
        self._stop_event = stop_event
        self._tabs = tabs

    # TODO: Instead of single functions, a generic send / receive system for all tabs
    def upload_audio_chunk(self, chunk: bytes) -> None:
        try:
            # TODO: Not a real message...
            msg = {"type": "audio.chunk", "data": chunk.hex()}
            self._queue.put(msg, timeout=1)
        except queue.Full:
            # TODO: Better error handling!
            logger.warning("Queue full, dropping chunk")

    @property
    def state(self) -> BackendState:
        return self._status

    @property
    def server(self) -> str:
        return self._config.websocket.uri

    @property
    def last_transcript(self) -> str | None:
        return self._last_transcript

    def run(self) -> None:
        self._status: BackendState = BackendState.CONNECTING
        uri = self._config.websocket.uri
        while not self._stop_event.is_set():
            try:
                logger.info("Connecting to %s (attempt %d)", uri, self._reconnect_attempt)
                with connect(
                    uri,
                    open_timeout=self._config.websocket.open_timeout,
                    ping_interval=self._config.websocket.ping_interval,
                    ping_timeout=self._config.websocket.ping_timeout,
                ) as connection:
                    self._reconnect_attempt = 0
                    logger.info("Connected to %s", uri)
                    self._status = BackendState.CONNECTED
                    self._send_loop(connection)
                    break

            except (WebSocketException, OSError) as exc:
                if self._stop_event.is_set():
                    break
                self._status = BackendState.RECONNECTING
                delay = self._backoff_delay()
                self._reconnect_attempt = min(self._reconnect_attempt + 1, 6)
                logger.warning("Connection lost (%s), retrying in %.1fs", exc, delay)
                self._stop_event.wait(timeout=delay)
        self._status = BackendState.DISCONNECTED
        logger.info("WebSocket thread exiting")

    def _backoff_delay(self) -> float:
        cfg = self._config.websocket
        raw = min(cfg.reconnect_base_delay * (2**self._reconnect_attempt), cfg.reconnect_max_delay)
        return raw * random.random()

    def _send_loop(self, ws: Connection) -> None:
        session_start = {"type": "session.start", "config": self._config}
        ws.send(json.dumps(session_start))
        logger.info("Sent session.start")

        while not self._stop_event.is_set():
            try:
                msg = self._queue.get(timeout=0.1)
                ws.send(json.dumps(msg))
            except queue.Empty:
                pass

            try:
                raw = ws.recv(timeout=0.0)
                self._handle_server_message(raw)
            except TimeoutError:
                pass

    def _handle_server_message(self, raw: Data) -> None:
        try:
            msg: dict[str, Any] = json.loads(raw)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON from server: {e}") from e
        except ValueError as e:
            logger.warning("Bad server message: %s", e)
            return

        if "type" not in msg:
            raise ValueError("Server message missing 'type' field")
        msg_type = msg.get("type")
        if msg_type == "transcript":
            self._last_transcript = msg.get("text", "")
        elif msg_type == "error":
            # TODO: Better error handling!
            logger.warning("Server error: %s", msg.get("message", ""))
