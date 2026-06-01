import logging

import uvicorn
from fastapi import FastAPI, WebSocket

from .audio_processor import AudioProcessor
from .websocket_handler import WebSocketHandler, WebSocketMessageHandler

logger = logging.getLogger(__name__)


class App:
    async def health(self) -> dict[str, str]:
        return {"status": "ok"}

    async def websocket_endpoint(self, websocket: WebSocket) -> None:
        handlers: list[WebSocketMessageHandler] = [AudioProcessor()]
        webSocketHandler = WebSocketHandler(websocket, handlers)
        await webSocketHandler.run()

    def run(self) -> None:
        logging.basicConfig(level=logging.INFO)
        app = FastAPI()

        app.add_api_route("/health", self.health, methods=["GET"])
        app.add_api_websocket_route("/ws", self.websocket_endpoint)

        logger.info("Starting backend")
        uvicorn.run(app, host="0.0.0.0", port=8080, log_level="info")
