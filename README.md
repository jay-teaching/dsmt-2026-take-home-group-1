# Telco Churn Predictions

Predicts whether a telco customer will churn, and whether contacting them pays off. A logistic regression trained on the IBM Telco Customer Churn dataset is served by a FastAPI backend, and a Streamlit frontend lets you try it in the browser.

![Churn prediction page with settings sidebar, account details and a Moderate Risk result](docs/assets/app-screenshot.png)

**Live app: https://frontend.mangomeadow-dbfd9d6c.belgiumcentral.azurecontainerapps.io/** 
  - Please be patient and wait a couple of seconds when opening the link, the containers are likely cold starting. :)
  - Only the frontend container is public. The backend is reachable only from the frontend.<br/>

**Documentation: https://jay-teaching.github.io/dsmt-2026-take-home-group-1/**

## Run the app

Requires Docker. From the repo root:

```bash
docker compose up --build -d
```

Then open the frontend in your browser:

- **http://localhost:4548** when running locally
- **https://(codespace-name)-4548.app.github.dev** in a Codespace, listed under **Ports** next to the **Terminal** tab

The backend takes a few seconds to start; the badge at the top of the page shows `Model online` once it is ready. Stop it with:

```bash
docker compose down
```

## Features

- **Churn risk score** from the six-feature model, with a Low, Moderate or High Risk tier
- **Model comparison** with the older three-feature model's estimate for the same customer
- **Outreach recommendation**: whether contacting the customer pays off, and when, from an editable outreach cost, success rate and remaining contract
- **Outlier warnings and distribution charts** comparing the entered values with 7,043 historic customers
- **Settings sidebar** with adjustable risk thresholds, a session log with CSV download, and the model card

| Docs | Contents |
|---|---|
| [Using the app](https://jay-teaching.github.io/dsmt-2026-take-home-group-1/) | Inputs, risk tiers, outreach rules, settings and design |
| [API](https://jay-teaching.github.io/dsmt-2026-take-home-group-1/api/) | Endpoints, request bodies and responses |
| [Models](https://jay-teaching.github.io/dsmt-2026-take-home-group-1/models/) | Features, training notebooks and how the two models compare |
| [Development](https://jay-teaching.github.io/dsmt-2026-take-home-group-1/development/) | Running without Docker, tests, pre-commit hooks |
| [Azure deployment](https://jay-teaching.github.io/dsmt-2026-take-home-group-1/azure/) | How pushes to `main` reach Azure Container Apps, logs and rollbacks |

## How we planned the implementation

Before building, we split the project into four paths: the app itself, and three CI pipeline paths that check, ship and document it.

![Plan of the four paths: The App, then the CI pipeline split into Code Quality and Tests, Deployment to Azure, and Docs](docs/assets/implementation-plan.png)

**1. The App** is built in order, each step using the one before:

1. Tweak the model in a marimo notebook and export it as a `.joblib` file once we are happy with it ([notebooks/](notebooks/), [models/](models/))
2. Load the `.joblib` file in [prediction.py](prediction.py) and write the functions that use the model, such as `new_make_prediction`
3. Build a FastAPI backend whose endpoints call those functions ([backend.py](backend.py), for example `POST /predict`)
4. Build a Streamlit frontend that calls the backend ([frontend.py](frontend.py))
5. Containerise backend and frontend so both run locally with one `docker compose up` ([compose.yaml](compose.yaml), [docker/](docker/))

**2. Code Quality and Tests** guard every change:

1. The test suite covers the prediction functions with pytest and the backend through FastAPI's `TestClient` ([tests/](tests/))
2. Linting, formatting, import sorting and type checking run with ruff and ty
3. Checks and tests fail loudly and turn the pipeline red. They never change code automatically in the pipeline, since fixing code there would be bad practice

**3. Deployment to Azure** ships only tested code:

1. Deployment depends on the tests: if they fail, nothing is deployed
2. Both images are built and pushed to the GitHub Container Registry, tagged with the commit SHA
3. The latest images are deployed to Azure Container Apps, the backend as internal and the frontend as public
4. In the first-time setup, the frontend's public URL is linked at the top of this README, so anyone can open the app

**4. Docs** explain the project to others:

1. Documentation written in Zensical and deployed to GitHub Pages ([docs/](docs/), [zensical.toml](zensical.toml))
2. This README, kept up to date with the repo

## CI and deployment

GitHub Actions on `main`:

| Workflow | Runs on | Does |
|---|---|---|
| Code Quality | Every push and pull request | `ruff check`, `ruff format --check`, `ty check` |
| Unit Tests and Deployment | Pushes that change app code, models or tests | `pytest`, then builds both images to GitHub Container Registry and deploys them to Azure Container Apps |
| Documentation | Pushes that change `docs/` or `zensical.toml` | Builds the docs with Zensical and publishes them to GitHub Pages |

## Project structure

```
backend.py             FastAPI app
frontend.py            Streamlit app
frontend_lib/          Helpers for the Streamlit app, kept free of Streamlit so they can be unit tested
  frontend_cost.py       Recommends whether and when to contact a customer from outreach cost and contract
  frontend_history.py    Exports the predictions of a session as CSV
  frontend_payload.py    Maps frontend form values to the /predict request body
  frontend_reference.py  Ranks entered values against historic customers and flags unusual ones
  frontend_risk.py       Assigns a Low, Moderate or High Risk tier to a churn probability
prediction.py          Loads the model and makes predictions
compose.yaml           Runs backend and frontend together
docker/                Dockerfiles for backend and frontend
docs/                  Documentation site (Zensical)
models/                Trained models, model card and historic feature percentiles and histograms
notebooks/             Models training notebooks
scripts/               One-off data scripts
input/                 Raw dataset
tests/                 Unit tests
```

## Changes made to this repository

From first commit to now, by concept rather than by commit. See `git log` for the detail

- **project setup** (Gabriel): repository, dataset and the original three-feature model
- **backend first draft** (Erion): a simple prediction backend
- **code quality tooling** (Erion): ruff for linting, formatting and import sorting, a pre-commit hook that auto-fixes and lets VS Code users commit with a warning, and separate CI workflows for code quality and unit tests
- **frontend first draft** (Erion): a basic Streamlit page for single predictions
- **containers** (Erion): Dockerfiles for backend and frontend, a compose setup, and a dev container that enables the hook on start
- **six-feature model** (Gabriel): retrained with contract length and paperless billing in a marimo notebook, exported alongside the original model
- **FastAPI backend** (Gabriel): endpoints for the new model, the old model, both side by side, the input schema and a health check, plus ty type checking
- **documentation** (Erion, Gabriel): run instructions, Codespaces access, API reference and model descriptions
- **portable notebook** (Ruby): the retraining notebook resolves its data and model paths itself, so it runs on any OS and from any folder
- **test setup** (Ruby): `uv run pytest` works out of the box
- **shared lock file** (Ruby): `uv.lock` is no longer listed in `.gitignore`, so every teammate and every Docker build installs the same pinned versions with `uv sync`
- **frontend payload** (Ruby): form values (tenure, charges, tech support, contract choice, paperless billing) are mapped to the six-feature `/predict` body in a pure function, tested against the backend schema itself so frontend and API cannot drift apart
- **working frontend** (Ruby): the Streamlit page asks for all six inputs and calls `POST /predict`, replacing a call to an endpoint that did not exist, and the frontend image now ships the payload module
- **pre-commit framework** (Ruby): ruff, ruff format and ty run through `pre-commit` on every commit, and commit messages are checked against Conventional Commits
- **single hook system** (Ruby): the earlier bash hook in `.githooks/` is removed and the dev container installs the pre-commit hooks instead
- **frontend smoke test** (Ruby): `AppTest` runs the Streamlit page headless, checking the six inputs render, a prediction is shown, the chosen contract reaches the request and backend errors are reported
- **paper theme** (Ruby): Streamlit theme with paper, ink and oxblood colours, serif and mono fonts and a minimal toolbar, shipped in the frontend image
- **statement layout** (Ruby): inputs laid out as bill line items in an `Account Details` block, with a short description under each item and oxblood mono labels
- **live toggles** (Ruby): tech support and paperless billing are toggles whose description follows their state, for example `Selected: No, bills by post` turns into `Selected: Yes, bills sent by email`
- **risk score and tier** (Ruby): the prediction shows as a churn risk score above a 0 to 100 progress bar in the accent colour, with a Low, Moderate or High Risk tier underneath (below 40%, 40 to 60%, from 60%), the tier thresholds kept in a tested module
- **backend status** (Ruby): a badge shows whether the model API is online, and a backend that is still starting gives a friendly retry hint instead of a crash
- **model comparison** (Ruby): below the risk tier, a line shows what the previous three-feature model estimated for the same customer, using `/predict_both`
- **outlier warning** (Ruby): tenure and monthly payment are ranked against the 7,043 historic customers, and values outside the middle 98% get a warning before predicting, using percentiles saved by `scripts/build_feature_reference.py`
- **settings sidebar** (Ruby): adjustable risk tier thresholds, a session log of predictions with CSV download, and a model card showing when the model was trained and on how many customers
- **generated model card** (Ruby): the retraining notebook writes `models/model_card.json` on export, so the card updates whenever the model changes
- **distribution bubbles** (Ruby): popovers with a histogram of historic tenure and monthly payment, marking the value entered
- **consistent customer counts** (David): the caption under the inputs says it compares with the 7,043 historic customers instead of claiming the model was trained on them, since training uses the 7,032 rows the model card shows
- **honest health check** (David): `/health` answers 503 when a model fails, so the badge no longer shows `Model online` for a broken model, with the first backend tests
- **fair model comparison** (David): the retraining notebook scores both models on the same 1,407 held-out customers neither was trained on, then refits on every row for export. The new model's gain turns out modest: recall 0.519 against 0.481, ROC-AUC 0.827 against 0.818
- **docs that match the code** (David): the README describes the pre-commit hooks as checks, uses the labels and toggle text the page really shows, lists what each test file covers, and the notebook describes `PaperlessBilling` and the contract features correctly
- **portable, explicit model loading** (David): `prediction.py` and the three-feature notebook find their files from their own location, and the six-feature pipeline is used whole instead of taken apart by step name, with tests on both model files' format and feature order
- **pinned tools** (David): `altair` is a declared dependency, and ruff and ty run at the same pinned versions in pre-commit and CI
- **cost-based recommendation** (Ruby): after each prediction the page weighs the expected loss against an editable outreach cost, success rate and value horizon, and says whether to contact the customer now, later before the contract ends, or not at all
- **continuous deployment** (Erion): after the tests pass on `main`, GitHub Actions builds the backend and frontend images, publishes them to GitHub Container Registry and deploys them to Azure Container Apps, one service at a time to avoid Azure's request throttling (HTTP 429)
- **documentation site** (Erion): API, app, model and development docs built with Zensical and published to GitHub Pages, leaving the README as a short overview
