import json
import logging
from abc import ABC, abstractmethod

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class WebSocketMessageHandler(ABC):
    @abstractmethod
    def handle_message(self, msg_type: str, data: dict) -> bool:
        pass

class WebSocketHandler:
    def __init__(self, websocket: WebSocket, handlers: list[WebSocketMessageHandler]):
        self._ws = websocket
        self._handlers = handlers

    async def run(self) -> None:
        await self._ws.accept()
        logger.info("WebSocket connection accepted")
        try:
            while True:
                raw = await self._ws.receive_text()
                await self._handle_message(raw)
        except WebSocketDisconnect:
            logger.info("WebSocket connection closed")

    async def _handle_message(self, raw: str) -> None:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            logger.warning("Invalid client message JSON: %s", exc)
            return
        msg_type = data.get("type")
        for handler in self._handlers:
            if handler.handle_message(msg_type, data):
                return
        logger.warning("Ignoring unsupported websocket message type: %s", msg_type)
    