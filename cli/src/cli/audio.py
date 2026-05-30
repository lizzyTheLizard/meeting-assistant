from __future__ import annotations

import logging
import queue
import threading
from enum import Enum, auto

import sounddevice as sd

from .backend import BackendThread
from .config import AppConfig

logger = logging.getLogger(__name__)

AUDIO_QUEUE_SENTINEL: bytes | None = None


class RecordingState(Enum):
    PAUSED = auto()
    RECORDING = auto()


class AudioThread(threading.Thread):
    def __init__(
        self, config: AppConfig, backend: BackendThread, stop_event: threading.Event
    ) -> None:
        super().__init__(name="audio-thread", daemon=True)
        self._config = config
        self._backend = backend
        self._stop_event = stop_event
        self._recording_event = threading.Event()

    def toggle_recording(self) -> RecordingState:
        """Toggle recording state and return new state."""
        if self._recording_event.is_set():
            self._recording_event.clear()
            logger.info("Recording paused")
            return RecordingState.PAUSED
        else:
            self._recording_event.set()
            logger.info("Recording started")
            return RecordingState.RECORDING

    @property
    def recording_state(self) -> RecordingState:
        if self._recording_event.is_set():
            return RecordingState.RECORDING
        return RecordingState.PAUSED

    @property
    # TODO: Get better device name, maybe cache it since it won't change during runtime
    def device(self) -> str:
        try:
            device_info = sd.query_devices(self._config.audio.device, "input")
            return device_info["name"]
        except Exception as e:
            logger.warning("Could not get audio device name: %s", e)
            return f"Device {self._config.audio.device}"

    def run(self) -> None:
        config = self._config

        try:
            stream = sd.RawInputStream(
                samplerate=config.audio.sample_rate,
                blocksize=config.audio.frames_per_chunk,
                device=config.audio.device,
                channels=config.audio.channels,
                dtype=config.audio.dtype,
                callback=self._callback,
            )
            with stream:
                logger.info(
                    "Audio stream open: %dHz %dch %dms chunks",
                    config.audio.sample_rate,
                    config.audio.channels,
                    config.audio.chunk_ms,
                )
                self._stop_event.wait()
        except sd.PortAudioError as e:
            logger.warning("Audio error: %s", e)
        finally:
            logger.info("Audio thread exiting")

    def _callback(self, indata: bytes, _f: int, _t: object, status_flags: sd.CallbackFlags) -> None:
        if status_flags:
            logger.debug("Audio callback flags: %s", status_flags)
        if not self._recording_event.is_set():
            return
        try:
            self._backend.upload_audio_chunk(bytes(indata))
        except queue.Full:
            logger.warning("Audio queue full, dropping chunk")
