from __future__ import annotations

import logging
import threading
from typing import Protocol

from .audio import AudioThread
from .backend import BackendThread
from .config import load_config
from .display import DisplayThread
from .input import InputThread
from .protocol import Protocol
from .tab import TabRepository
from .transcript import Transcript

logger = logging.getLogger(__name__)


class App:
    def __init__(self, verbose: bool, file: str) -> None:
        self._config = load_config()
        self._configure_logging(verbose)
        self._stop_event = threading.Event()
        tabs = TabRepository()
        backend = BackendThread(config=self._config, stop_event=self._stop_event, tabs=tabs)
        audio = AudioThread(config=self._config, stop_event=self._stop_event, backend=backend)
        display = DisplayThread(
            config=self._config,
            stop_event=self._stop_event,
            audio=audio,
            backend=backend,
            tabs=tabs,
            file=file,
        )
        input = InputThread(stop_event=self._stop_event, on_quit=self._shutdown, tabs=tabs)
        tabs.add_tab(Transcript(audio))
        tabs.add_tab(Protocol())
        self.threads = [audio, backend, display, input]

    def run(self) -> None:
        """Start the application and wait for it to finish.

        All other parts of the application run in background threads,
        so this method just starts the threads and waits for the stop event to be set.
        """
        logger.info("Starting Meeting Assistant")
        for thread in self.threads:
            thread.start()
        try:
            self._stop_event.wait()
        except KeyboardInterrupt:
            pass
        finally:
            self._shutdown()
            self._wait_for_threads()

    def _configure_logging(self, verbose) -> None:
        level = logging.DEBUG if verbose else logging.WARNING
        logging.basicConfig(
            level=level,
            format="%(asctime)s %(name)s %(levelname)s %(message)s",
            datefmt="%H:%M:%S",
            filename=self._config.log_file,
            encoding="utf-8",
        )

    def _shutdown(self) -> None:
        if self._stop_event.is_set():
            return
        logger.info("Shutting down...")
        self._stop_event.set()

    def _wait_for_threads(self) -> None:
        for thread in self.threads:
            thread.join(timeout=5.0)
            if thread.is_alive():
                logger.warning("Thread %s did not exit cleanly", thread.name)
        logger.info("Shutdown complete")
