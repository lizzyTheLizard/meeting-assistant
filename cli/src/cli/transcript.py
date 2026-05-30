from rich.console import RenderableType

from .audio import AudioThread
from .tab import Command, Tab


# TODO: Show transcript
# TODO: Allo device selction
class Transcript(Tab):
    def __init__(self, audio: AudioThread) -> None:
        self._audio = audio

    def title(self) -> str:
        return "Transcript"

    def commands(self) -> list[Command]:
        return [ToggleRecordingCommand(self._audio)]

    def render(self) -> RenderableType:
        return "This is the content of Transcript Tab"


class ToggleRecordingCommand(Command):
    def __init__(self, audio: AudioThread) -> None:
        self._audio = audio

    def execute(self) -> None:
        self._audio.toggle_recording()

    @property
    def key(self) -> str:
        return "R"

    @property
    def description(self) -> str:
        return "Toggle recording"
