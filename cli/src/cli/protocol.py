from rich.console import RenderableType

from .tab import Command, Tab


# TODO: Implement Protocol
class Protocol(Tab):
    def title(self) -> str:
        return "Protocol"

    def commands(self) -> list[Command]:
        return []

    def render(self) -> RenderableType:
        return "This is the content of Protocol Tab"
