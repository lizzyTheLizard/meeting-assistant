# Coding Guidelines

## Style

This project follows [PEP 8](https://peps.python.org/pep-0008/) enforced by [Ruff](https://docs.astral.sh/ruff/). All code must pass linting and formatting before committing:

```bash
ruff check .    # lint
ruff format .   # format
```

Ruff is configured per component in `pyproject.toml`. Do not suppress Ruff warnings without a documented reason.

## Functions and scope

- Write small functions with a single, clearly defined responsibility.
- If a function grows beyond ~30 lines, consider splitting it.
- Avoid side effects in functions that are named as queries (getters, finders).

## Type annotations and docstrings

- Add type annotations to **all** function signatures (parameters and return type).
- Add a docstring to every **public** method and class. Use Google-style docstrings:

  ```python
  def transcribe(audio_path: Path) -> str:
      """Transcribe an audio file to text.

      Args:
          audio_path: Path to the .wav file to transcribe.

      Returns:
          The transcribed text.
      """
  ```

- Private helpers (`_prefixed`) do not require docstrings unless the logic is non-obvious.

## Imports

- Order imports in three groups, separated by a blank line: stdlib → third-party → local.
- Never use wildcard imports (`from x import *`).
- Prefer explicit imports (`from pathlib import Path`) over module-level imports (`import pathlib`) for frequently used symbols.
- Prefer relative imports (`from .app import App`) over absolute import (`from backend.app import App`)

## Error handling

- Raise exceptions rather than returning `None` or sentinel values to signal failure.
- Use the most specific built-in exception type that fits (`ValueError`, `FileNotFoundError`, etc.). Only define a custom exception class when callers need to catch it separately from built-ins.
- Never swallow exceptions silently. If an exception is caught and not re-raised, log it at `WARNING` or `ERROR` level.
- Do not use bare `except:` — always name the exception type.

## Logging

- Use the standard `logging` module. Never use `print` for diagnostic output.
- Obtain a logger per module: `logger = logging.getLogger(__name__)`.
- Use the appropriate level: `DEBUG` for internal state, `INFO` for normal lifecycle events, `WARNING` for recoverable issues, `ERROR` for failures.
- Never log sensitive data (audio content, personal names, meeting content) — privacy is a core requirement of this project.

## File and class organisation

- Keep each Python file to **a single class**. Put all logic related to that class inside it.
- Avoid large utility modules — if helpers are needed, group them with the class that uses them most.
- Name the file after the class it contains (snake_case), e.g. `meeting_recorder.py` → `MeetingRecorder`.

## Testing

- Write self-contained unit tests for each class in `tests/`.
- Tests must not depend on external services (backend, Ollama, filesystem paths outside of `tmp_path`). Mock at the boundary.
- Test behaviour and edge cases, not trivial getters or internal implementation details.
- Do not aim for 100 % coverage mechanically — aim for confidence in the important paths.
