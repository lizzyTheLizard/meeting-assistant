
import logging

from .websocket_handler import WebSocketMessageHandler

logger = logging.getLogger(__name__)
 

class AudioProcessor(WebSocketMessageHandler):

    def handle_message(self, msg_type: str, data: dict) -> bool:
        if msg_type == "audio.start":
            self.start_transcription(data)
            return True
        if msg_type == "audio.end":
            self.end_transcription(data)
            return True
        if msg_type == "audio.chunk":
            self.audio_chunk_received(data)
            return True
        return False

    def start_transcription(self, data) -> None:
        logger.info("Starting new transcription session")
        pass

    def end_transcription(self, data) -> None:
        logger.info("Ending transcription session")
        pass

    def audio_chunk_received(self, data) -> None:
        chunk_hex = data.get("data")
        if not isinstance(chunk_hex, str):
            logger.warning("Invalid audio.chunk message: missing or invalid data")
            return
        try:
            audio_chunk = bytes.fromhex(chunk_hex)
            logger.info("Received audio chunk with %d samples", len(audio_chunk))
        except ValueError:
            logger.warning("Invalid audio.chunk message: data is not valid hex")
            return
        return






