# CLAUDE.md — Meeting Assistant

AI coding assistant guidelines for this repository.

## Project Overview

Meeting Assistant is a fully local, privacy-first tool that helps users prepare for meetings, record and transcribe audio, track time, and generate meeting protocols. It consists of three independent Python 3.12 components:

- **cli/** — Typer-based user interface; packaged as an exe for end-users
- **backend/** — FastAPI service with Ollama + Gemma 3 for AI inference; distributed as a Docker image
- **testdatagenerator/** — standalone script that produces `.wav` test fixtures using Piper TTS

## Per-Change Checklist

Run these commands inside the affected component directory before every commit:

```bash
uv run ruff check . && uv run ruff format .   # lint and format
uv run pyright                                 # type checking
uv run pytest                                  # tests
```

Also update `README.md` and `CLAUDE.md` when your change affects:
- public-facing behaviour or commands
- architecture or component interactions
- development or contribution workflow
- these guidelines themselves

## Branch and Merge Rules

- Every issue or feature must have its own branch (named after the issue, e.g. `42-add-timekeeping`).
- `main` is protected — merges only via Pull Request, no direct pushes.
- Keep PRs focused on a single issue; avoid bundling unrelated changes.

## Coding Guidelines

See [CODING_GUIDELINES.md](CODING_GUIDELINES.md).

## Skills

The following custom skills are available to automate common workflows. Invoke them with `/skill-name` in Claude Code:

| Skill | Command | Description |
|---|---|---|
| `create-issue` | `/create-issue` | Create a new GitHub issue for this repository |
| `implement-issue` | `/implement-issue` | Pick up a GitHub issue, create a branch, and implement it following the coding guidelines |
| `review` | `/review` | Review the whole project for quality, consistency, and guideline compliance — trigger manually when needed |

## Development Environment

Each component is an independent Python project managed with [uv](https://docs.astral.sh/uv/). Set up a component:

```bash
cd <component>          # cli | backend | testdatagenerator
uv sync                 # creates .venv and installs all deps including dev group
```

Run tools without activating the venv: `uv run <tool>`. Ruff and Pyright are configured in each component's `pyproject.toml`. Do not add top-level config files.
