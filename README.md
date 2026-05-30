# Meeting Assistant

Meeting Assistant is a fully local AI-powered tool that helps you prepare for meetings, takes notes by listening to audio, supports you during the meeting with timekeeping, and generates a structured protocol afterwards. All processing happens on your device — no data ever leaves your machine, making data privacy the top priority.

## Architecture

The project consists of three independent components:

```
┌───────────────────┐
│        CLI        │
│                   │
│        │ HTTP     │
│        ▼          │
│      Backend      │
└───────────────────┘

┌───────────────────┐
│ TestDataGenerator │
└───────────────────┘
```

| Component | Tech | Purpose |
|---|---|---|
| **CLI** | Python 3.12, Typer | User-facing interface — prepare, record, and review meetings; reads config from `%APPDATA%\meeting-assistant\config.yaml` |
| **Backend** | Python 3.12, FastAPI, Ollama + Gemma 3 | AI inference and meeting logic; exposed on port 8080; run locally with Docker or deploy on a server |
| **TestDataGenerator** | Python 3.12, Piper TTS | Generates `.wav` audio test fixtures; used for development and testing only |

## Prerequisites

- [Python 3.12](https://www.python.org/downloads/)
- [Docker](https://www.docker.com/) (for the backend)
- [UV](https://docs.astral.sh/uv/)

## Usage

### End-user

1. Build and start the backend:
   ```bash
   docker build -t meeting-assistant-backend ./backend
   docker run -p 8080:8080 meeting-assistant-backend
   ```
2. Build or download the CLI executable.
3. Create a config file at `%APPDATA%\meeting-assistant\config.yaml` pointing to your backend.
4. Run the CLI executable.

### Development

```bash
# Build and start the backend
docker build -t meeting-assistant-backend ./backend
docker run -p 8080:8080 meeting-assistant-backend

# Run the CLI
cd cli
uv run python -m cli
```

## Develop

Each component is an independent Python project managed with [uv](https://docs.astral.sh/uv/). Dependencies are declared in each component's `pyproject.toml`:

```bash
cd <component>          # cli | backend | testdatagenerator
uv sync                 # creates .venv and installs all dependencies (including dev group)
```

`uv sync` installs the component in editable mode and generates a `uv.lock` lockfile for reproducible installs. Source changes are picked up without reinstalling.

Tooling (configured in each component's `pyproject.toml`):

| Tool | Purpose |
|---|---|
| `ruff` | Linting and formatting |
| `pyright` | Static type checking |
| `pytest` | Tests |

Run them via uv so the component's own venv is used:

```bash
uv run ruff check . && uv run ruff format .
uv run pyright
uv run pytest
```

Generate audio test data:

```bash
cd testdatagenerator
python main.py
```

## Contribute

Contributions are welcome! Please follow the standard [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow):

1. Open an issue describing the change.
2. Create a branch for your issue.
3. Implement and test your changes.
4. Open a Pull Request against `main`.

See [CODING_GUIDELINES.md](CODING_GUIDELINES.md) for coding standards and [CLAUDE.md](CLAUDE.md) for AI assistant guidelines.

## Changelog

All notable changes are documented in [GitHub Releases](https://github.com/lizzyTheLizard/meeting-assistant/releases).

## License

[MIT](LICENSE)
