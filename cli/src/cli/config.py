from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml


@dataclass
class AudioConfig:
    sample_rate: int = 16_000
    channels: int = 1
    dtype: str = "int16"
    chunk_ms: int = 100
    device: int | None = None
    encoding: str = "pcm_s16le"

    @property
    def frames_per_chunk(self) -> int:
        return int(self.sample_rate * self.chunk_ms / 1000)

    @property
    def bytes_per_chunk(self) -> int:
        return self.frames_per_chunk * self.channels * 2  # int16 = 2 bytes


@dataclass
class WebSocketConfig:
    uri: str = "ws://localhost:8080/ws"
    open_timeout: float = 10.0
    ping_interval: float = 20.0
    ping_timeout: float = 20.0
    reconnect_base_delay: float = 1.0
    reconnect_max_delay: float = 60.0


@dataclass
class AppConfig:
    audio: AudioConfig = field(default_factory=AudioConfig)
    websocket: WebSocketConfig = field(default_factory=WebSocketConfig)
    log_file: str = "meeting_assistant.log"


def load_config() -> AppConfig:
    """Build AppConfig by merging config.yaml defaults with CLI option overrides."""
    yaml_cfg = _load_yaml_config()

    audio = AudioConfig(
        sample_rate=int(yaml_cfg.get("sample_rate", 16_000)),
        channels=int(yaml_cfg.get("channels", 1)),
        chunk_ms=int(yaml_cfg.get("chunk_ms", 100)),
        device=yaml_cfg.get("device"),
    )
    ws = WebSocketConfig(
        uri=str(yaml_cfg.get("server", "ws://localhost:8080/ws")),
    )
    log_file = str(yaml_cfg.get("log_file", "meeting_assistant.log"))
    return AppConfig(audio=audio, websocket=ws, log_file=log_file)


def _load_yaml_config() -> dict[str, Any]:
    path = _config_file_path()
    if not path.exists():
        return {}
    with path.open() as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _config_file_path() -> Path:
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", Path.home()))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "meeting-assistant" / "config.yaml"
