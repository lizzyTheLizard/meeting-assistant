from __future__ import annotations

import threading

from rich.console import RenderableType
from rich.layout import Layout
from rich.live import Live
from rich.padding import Padding
from rich.panel import Panel
from rich.text import Text

from .audio import AudioThread, RecordingState
from .backend import BackendState, BackendThread
from .config import AppConfig
from .tab import TabRepository


class DisplayThread(threading.Thread):
    def __init__(
        self,
        config: AppConfig,
        backend: BackendThread,
        audio: AudioThread,
        tabs: TabRepository,
        file: str,
        stop_event: threading.Event,
    ) -> None:
        super().__init__(name="display-thread", daemon=True)
        self._stop_event = stop_event
        self._backend = backend
        self._audio = audio
        self._file = file
        self._config = config
        self._tabs = tabs

    def run(self) -> None:
        layout = Layout()
        layout.split_column(
            Layout(self._tabs.active.render(), name="body"),
            Layout(self._render_footer(), name="footer", size=4),
        )

        with Live(layout, refresh_per_second=4, screen=True):
            while not self._stop_event.is_set():
                layout["body"].update(self._tabs.active.render())
                layout["footer"].update(self._render_footer())
                self._stop_event.wait(0.25)

    def _render_footer(self) -> Panel:
        layout = Layout()
        layout.split_column(Layout(name="titles"), Layout(name="status"))
        layout["titles"].split_row(*self._render_tabs())
        layout["status"].split_row(
            Layout(Padding(self._file, (0, 2, 0, 2))),
            Layout(Padding(self._backend.server, (0, 2, 0, 2))),
            Layout(Padding(self._render_backend_state(), (0, 2, 0, 2))),
            Layout(Padding(self._render_recording_state(), (0, 2, 0, 2))),
        )
        return Panel(
            layout, title="[bold]Meeting Assistant[/bold]", subtitle=self._render_commands()
        )

    def _render_tabs(self) -> list[RenderableType]:
        return [
            Padding(
                Text(tab.title(), style="bold" if tab == self._tabs.active else ""),
                (0, 2, 0, 2),
            )
            for tab in self._tabs.tabs
        ]

    def _render_recording_state(self) -> Text:
        rec = self._audio.recording_state
        if rec == RecordingState.RECORDING:
            return Text("● RECORDING", style="bold red")
        else:
            return Text("○ Recording paused", style="bold bright_cyan")

    def _render_backend_state(self) -> Text:
        state = self._backend.state
        if state == BackendState.CONNECTED:
            return Text("● Connected", style="bold green")
        elif state in (BackendState.CONNECTING, BackendState.RECONNECTING):
            return Text("○ Connecting...", style="bold bright_cyan")
        elif state == BackendState.DISCONNECTED:
            return Text("○ Disconnected", style="bold red")
        else:
            return Text(str(state), style="bold dim")

    def _render_commands(self) -> str:
        tab_commands = self._tabs.active.commands()
        commands = (
            ["Tab: Change Tab"]
            + [f"{command.key}: {command.description}" for command in tab_commands]
            + ["Q: Quit"]
        )
        return f"[dim]{'   '.join(commands)}[/dim]"
