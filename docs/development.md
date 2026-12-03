# Development

## Setup

Install dependencies with [uv](https://docs.astral.sh/uv/) and the pre-commit hooks, once per clone:

```bash
uv sync
uv run pre-commit install
```

In a dev container or Codespace the hooks are installed automatically.

## Run without Docker

In two terminals:

```bash
uv run fastapi dev backend.py --port 4547   # backend on port 4547, same as Docker
uv run streamlit run frontend.py            # frontend, talks to localhost:4547 by default
```

To point the frontend at another backend, set `BACKEND_URL`, for example `BACKEND_URL=http://localhost:9000 uv run streamlit run frontend.py`.

## Other commands

```bash
uv run marimo edit --no-token notebooks/telco_marimo.py         # open the three-feature training notebook
uv run marimo edit --no-token notebooks/retraining_notebook.py  # open the six-feature training notebook
uv run notebooks/retraining_notebook.py                         # retrain headless, re-export the model and its model card
uv run scripts/build_feature_reference.py                       # refresh the historic percentiles and histograms the frontend shows
uv run --group docs zensical serve                              # preview these docs at http://localhost:8000
```

The retraining notebook resolves `input/` and `models/` from its own location, so it runs on macOS, Linux and Windows and from any working directory.

## Tests

```bash
uv run pytest
```

This works from the repo root because `pyproject.toml` adds the root to the pytest `pythonpath`, so tests can import `prediction` directly.

Tests cover every module, one test file each in `tests/`:

| File | Covers |
|---|---|
| `test_prediction.py` | Both prediction functions return a probability |
| `test_backend.py` | `/health` answers 200 when the models work and 503 when one fails |
| `test_frontend_payload.py` | Form values map to the `/predict` body the backend schema accepts |
| `test_frontend_risk.py` | Probabilities land in the right risk tier, including custom thresholds |
| `test_frontend_history.py` | The session's predictions export to CSV |
| `test_frontend_cost.py` | Expected loss, break-even churn probability and contact timing follow the cost rules |
| `test_frontend_reference.py` | The historic percentiles and histograms are complete and ranked correctly |
| `test_frontend.py` | The Streamlit page itself through `AppTest`, with the backend calls mocked so no server is needed |

## Pre-commit hooks

The [pre-commit](https://pre-commit.com) framework runs the same checks as CI before every commit, from the terminal and from VS Code alike.

On `git commit` it checks the code with `ruff check`, `ruff format --check` and `ty check`, without changing any files. If a check fails, the commit is stopped and the hook's name tells you the fix:

```bash
uvx ruff@0.17.6 check --fix
uvx ruff@0.17.6 format
```

Fix type errors by hand, then stage the changes and commit again.

It then checks that the message follows [Conventional Commits](https://www.conventionalcommits.org), for example `feat(frontend): add contract input`. Messages like `feat : creates api` or `updated readme` are rejected.

Run every hook on the whole repo without committing:

```bash
uv run pre-commit run --all-files
```

The hooks live in `.pre-commit-config.yaml`.

!!! warning "Keep tool versions in sync"
    ruff and ty are pinned to the same versions in `.pre-commit-config.yaml` and `.github/workflows/code_quality.yaml`, so a commit that passes locally also passes CI. To upgrade a tool, change its version in both files in the same commit.

!!! note "Coming from the old `.githooks` hook?"
    If you enabled it before it was removed, run `git config --unset core.hooksPath` once before `uv run pre-commit install`.
