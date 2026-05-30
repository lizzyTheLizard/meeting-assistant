import logging

import uvicorn
from fastapi import FastAPI, WebSocket

from .websocket_handler import WebSocketHandler

logger = logging.getLogger(__name__)


class App:
    def __init__(self, host: str = "0.0.0.0", port: int = 8080) -> None:
        self.host = host
        self.port = port

    async def health(self) -> dict[str, str]:
        return {"status": "ok"}

    async def websocket_endpoint(self, websocket: WebSocket) -> None:
        handler = WebSocketHandler(websocket)
        await handler.run()

    def run(self) -> None:
        logging.basicConfig(level=logging.INFO)
        app = FastAPI()

        app.add_api_route("/health", self.health, methods=["GET"])
        app.add_api_websocket_route("/ws", self.websocket_endpoint)

        logger.info("Starting backend")
        uvicorn.run(app, host=self.host, port=self.port, log_level="info")
