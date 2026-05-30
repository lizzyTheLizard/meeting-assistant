from abc import ABC, abstractmethod

from rich.console import RenderableType


class Command(ABC):
    @abstractmethod
    def execute(self) -> None:
        """Execute the command"""
        pass

    @property
    @abstractmethod
    def key(self) -> str:
        """Return the key of the command"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Return the description of the command"""
        pass


class Tab(ABC):
    @abstractmethod
    def title(self) -> str:
        """Return the title of the tab"""
        pass

    @abstractmethod
    def commands(self) -> list[Command]:
        """Return a list of Command objects for the tab"""
        pass

    @abstractmethod
    def render(self) -> RenderableType:
        """Return the content to be rendered in the body of the display when this tab is active."""
        pass


class TabRepository:
    _tabs: list[Tab] = []
    _active_tab: Tab

    def activate_next(self) -> None:
        """Activate the next tab in the list, wrapping around to the beginning."""
        current_index = self._tabs.index(self._active_tab)
        next_index = (current_index + 1) % len(self._tabs)
        self._active_tab = self._tabs[next_index]

    @property
    def active(self) -> Tab:
        return self._active_tab

    @property
    def tabs(self) -> list[Tab]:
        return self._tabs

    def add_tab(self, tab: Tab):
        self._tabs.append(tab)
        if self._active_tab is None:
            self._active_tab = tab
