import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.websocket_handler import WebSocketHandler


def _make_handler() -> tuple[WebSocketHandler, AsyncMock]:
    ws = MagicMock()
    ws.accept = AsyncMock()
    ws.send_text = AsyncMock()
    handler = WebSocketHandler(ws)
    return handler, ws


@pytest.mark.asyncio
async def test_handle_session_start_does_not_raise() -> None:
    handler, _ = _make_handler()
    await handler._handle_message(json.dumps({"type": "session.start"}))


@pytest.mark.asyncio
async def test_handle_audio_chunk_valid() -> None:
    handler, _ = _make_handler()
    await handler._handle_message(json.dumps({"type": "audio.chunk", "data": "deadbeef"}))


@pytest.mark.asyncio
async def test_handle_audio_chunk_invalid_hex(caplog: pytest.LogCaptureFixture) -> None:
    handler, _ = _make_handler()
    with caplog.at_level("WARNING"):
        await handler._handle_message(json.dumps({"type": "audio.chunk", "data": "nothex!"}))
    assert "not valid hex" in caplog.text


@pytest.mark.asyncio
async def test_handle_audio_chunk_missing_data(caplog: pytest.LogCaptureFixture) -> None:
    handler, _ = _make_handler()
    with caplog.at_level("WARNING"):
        await handler._handle_message(json.dumps({"type": "audio.chunk"}))
    assert "missing or invalid data" in caplog.text


@pytest.mark.asyncio
async def test_handle_unknown_type_logs_warning(caplog: pytest.LogCaptureFixture) -> None:
    handler, _ = _make_handler()
    with caplog.at_level("WARNING"):
        await handler._handle_message(json.dumps({"type": "unknown.type"}))
    assert "unsupported" in caplog.text


@pytest.mark.asyncio
async def test_handle_invalid_json_logs_warning(caplog: pytest.LogCaptureFixture) -> None:
    handler, _ = _make_handler()
    with caplog.at_level("WARNING"):
        await handler._handle_message("not json{")
    assert "Invalid client message JSON" in caplog.text
