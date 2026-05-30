from __future__ import annotations

import logging
import threading
from collections.abc import Callable

import readchar

from .tab import TabRepository

logger = logging.getLogger(__name__)


class InputThread(threading.Thread):
    def __init__(
        self,
        on_quit: Callable[[], None],
        stop_event: threading.Event,
        tabs: TabRepository,
    ) -> None:
        super().__init__(name="input-thread", daemon=True)
        self._on_quit = on_quit
        self._stop_event = stop_event
        self._tabs = tabs

    def run(self) -> None:
        # TODO: This is very basic and more is needed here, but for now just handle recording toggle
        logger.info("Key input handler started (R=record toggle, Q=quit)")
        while not self._stop_event.is_set():
            try:
                key = readchar.readchar()
            except Exception:
                break
            if key == readchar.key.TAB:
                self._tabs.activate_next()
            elif key.lower() == "q" or key == readchar.key.CTRL_C:
                self._on_quit()
                break
            for command in self._tabs.active.commands():
                if key.lower() == command.key.lower():
                    command.execute()
