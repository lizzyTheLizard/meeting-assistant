from __future__ import annotations

import typer

from .app import App

app = typer.Typer(
    name="meeting-assistant",
    help="Real-time meeting audio streaming assistant.",
    no_args_is_help=True,
    add_completion=False,
)

_verbose_option = typer.Option(False, "--verbose", "-v", help="Enable debug logging")


@app.command()
def start(file: str, verbose: bool = _verbose_option) -> None:
    """Start the meeting assistant"""
    _app = App(verbose=verbose, file=file)
    _app.run()


if __name__ == "__main__":
    app()
