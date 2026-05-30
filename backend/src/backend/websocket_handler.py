import json
import logging

from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class WebSocketHandler:
    def __init__(self, websocket: WebSocket) -> None:
        self._ws = websocket

    async def run(self) -> None:
        """Accept and process inbound websocket messages until disconnect."""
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
        if msg_type == "session.start":
            logger.info("Session started")
            return

        if msg_type == "audio.chunk":
            chunk_hex = data.get("data")
            if not isinstance(chunk_hex, str):
                logger.warning("Invalid audio.chunk message: missing or invalid data")
                return
            try:
                bytes.fromhex(chunk_hex)
            except ValueError:
                logger.warning("Invalid audio.chunk message: data is not valid hex")
                return
            logger.debug("Audio chunk received")
            return

        logger.warning("Ignoring unsupported websocket message type: %s", msg_type)
