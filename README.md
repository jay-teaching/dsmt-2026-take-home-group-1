# Telco Churn Predictions

Predicts whether a telco customer will churn, using a logistic regression model trained on the IBM Telco Customer Churn dataset. A FastAPI backend serves the model and a Streamlit frontend lets you try it in the browser.

## Run the app

Requires Docker. From the repo root:

```bash
docker compose up --build -d
```

Then open the streamlit frontend in your browser: 

**http://localhost:4548** if you are running it locally<br/>
**https://(codespace-name-with-suffix)-4548.app.github.dev** if you are in a codespace <br/>
*You can find the url under "Ports" (right next to the "Terminal" tab)*

The page reads like a telco account statement: the five account details (Tenure, Monthly Payment, Contract, Has Tech Support, Uses Paperless Billing) are bill line items, and Predict calls `POST /predict_both` to show the six-feature model's churn probability, with the old three-feature model's estimate underneath for comparison

Stop it with:

```bash
docker compose down
```

The backend can take a few seconds to start. A badge at the top of the page shows `Model starting` until `/health` answers, then `Model online`, and clicking Predict before that shows a short retry hint instead of an error.

## Design

The frontend reads like a printed report rather than a dashboard: warm paper background, near-black ink and a single oxblood accent, Newsreader for prose and IBM Plex Mono for numbers, and square corners. The theme lives in `.streamlit/config.toml`, so it applies locally and in Docker alike

### Settings sidebar

The sidebar holds a slider for the Moderate Risk range (40% to 60% by default, below is Low Risk and above is High Risk), its track coloured yellow, orange and red by tier, the outreach cost, success rate and value horizon for the cost-based recommendation, the predictions made this session with a CSV download, and a short model card read from `models/model_card.json`. There is no database: predictions live only in the browser session until downloaded, and the dataset is the static IBM sample. The model card is written by the retraining notebook every time it exports the model, so the training date, row count and feature list always match the model in use

### Distribution bubbles

Below the inputs, two small popovers show a histogram of tenure and of monthly payment across the historic customers, with an oxblood line at the value currently entered. The bins are saved in `models/feature_reference.json` next to the percentiles

### Cost-based recommendation

After each prediction the page says whether contacting the customer pays off, and when. The rules live in `frontend_lib/frontend_cost.py`:

- **Expected loss** = churn probability × monthly payment × value horizon, the revenue lost if nothing is done
- **Break-even churn probability** = outreach cost / (success rate × monthly payment × value horizon). Above it, the expected saving is larger than the cost of outreach, so the customer is worth contacting
- **Timing**: customers keep paying until their contract ends, so the remaining contract decides when to act, not how much is at stake. With 2 months or fewer left (always the case for Month-to-Month) the advice is `Contact now`, otherwise `Contact in N months`, 2 months before the contract ends

Outreach cost ($20), success rate (75%) and value horizon (12 months) are editable in the sidebar. The remaining contract is an optional input; left empty it is the full term of the chosen contract (1, 12 or 24 months). The value horizon approximates customer value, since a customer who stays is likely worth more than 12 months of payments. The recommendation is also included in the CSV download

## API

The backend runs on port 4547. Interactive docs are under /docs.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Checks whether the API and both prediction models are working |
| `GET` | `/schema` | Returns the JSON schema for the six-feature customer model |
| `POST` | `/predict` | Returns a prediction from the six-feature model |
| `POST` | `/predict_old` | Returns a prediction from the three-feature model |
| `POST` | `/predict_both` | Returns predictions from both models |

### Customer fields

The `/predict` and `/predict_both` endpoints accept:

| Field | API name | JSON type | Description |
|---|---|---|---|
| `tenure` | `tenure` | integer | Months the customer has stayed |
| `MonthlyCharges` | `monthly` | number | Amount charged per month |
| `TechSupport_yes` | `techsupport` | integer | Whether the customer has tech support (`1` or `0`) |
| `one_year_contract` | `1year_contract` | integer | Whether the customer has a one-year contract (`1` or `0`) |
| `two_year_contract` | `2year_contract` | integer | Whether the customer has a two-year contract (`1` or `0`) |
| `PaperlessBilling` | `PaperlessBilling` | integer | Whether the customer uses paperless billing (`1` or `0`) |

The `/predict_old` endpoint uses the three-feature customer model and accepts only:

```json
{
  "tenure": 12,
  "monthly": 70.5,
  "techsupport": 1
}
```

### Response formats

`POST /predict` and `POST /predict_old` return:

```json
{"prediction": 0.42}
```

`POST /predict_both` returns:

```json
{
  "old_prediction": 0.38,
  "new_prediction": 0.42
}
```

`GET /health` reports the status of the API and models. A healthy response includes test predictions from both models:

```json
{
  "status": "healthy",
  "api": "running",
  "model": "working",
  "old_test_prediction": 0.25,
  "new_test_prediction": 0.31
}
```


## The models 

### 3 features model 
A `scikit-learn` logistic regression using three features:

- `tenure`: months the customer has stayed with the company
- `MonthlyCharges`: amount charged per month
- `TechSupport_yes`: whether the customer has tech support

It is trained in `notebooks/telco_marimo.py` and saved, together with its scaler, to `models/telco_logistic_regression.joblib`.

### 6 features model 
A `scikit-learn` logistic regression using six features:

- `tenure`: months the customer has stayed with the company
- `MonthlyCharges`: amount charged per month
- `TechSupport_yes`: whether the customer has tech support
- `1year_contract` : if it is a 1 year binding contract
- `2year_contract` : if it is a 2 year biding contract
- `PaperlessBilling` : if the customer don't receive paper bills 

It is trained in `notebooks/retraining_notebook.py` and saved as a scikit-learn `Pipeline` (scaler and model in one object) to `models/ext_telco_logistic_regression.joblib`.

## Development

### Pre-commit hooks

The [pre-commit](https://pre-commit.com) framework runs the same checks as CI before every commit, from the terminal and from VS Code alike. Install once per clone:

```bash
git config --unset core.hooksPath   # only if you enabled the old .githooks hook before it was removed
uv run pre-commit install
```

On `git commit` it checks the code with `ruff check`, `ruff format --check` and `ty check`, without changing any files. If a check fails, the commit is stopped and the hook's name tells you the fix: run `uvx ruff@0.17.6 check --fix` or `uvx ruff@0.17.6 format`, or fix type errors by hand, then stage the changes and commit again. It then checks that the message follows [Conventional Commits](https://www.conventionalcommits.org), for example `feat(frontend): add contract input`. Messages like `feat : creates api` or `updated readme` are rejected

Run every hook on the whole repo without committing:

```bash
uv run pre-commit run --all-files
```

The hooks live in `.pre-commit-config.yaml`. In a dev container or Codespace they are installed automatically when it is created

ruff and ty are pinned to the same versions in `.pre-commit-config.yaml` and `.github/workflows/code_quality.yaml`, so a commit that passes locally also passes CI. To upgrade a tool, change its version in both files in the same commit

Install dependencies with [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Run without Docker (two terminals):

```bash
uv run fastapi dev backend.py        # backend on port 8000
uv run streamlit run frontend.py     # frontend, talks to localhost:8000 by default
```

The frontend reads the backend address from the `BACKEND_URL` environment variable.

Other commands:

```bash
uv run marimo edit notebooks/telco_marimo.py         # open the three-feature training notebook
uv run marimo edit notebooks/retraining_notebook.py  # open the six-feature training notebook
uv run notebooks/retraining_notebook.py              # retrain headless, re-export the model and its model card
uv run pytest                                        # run tests
uv run scripts/build_feature_reference.py           # refresh the historic percentiles and histograms the frontend shows
```

The retraining notebook resolves `input/` and `models/` from its own location, so it runs on macOS, Linux and Windows and from any working directory

`uv run pytest` works from the repo root because `pyproject.toml` adds the root to the pytest `pythonpath`, so tests can import `prediction` directly

Tests cover every module, one test file each in `tests/`:

- `test_prediction.py`: both prediction functions return a probability
- `test_backend.py`: `/health` answers 200 when the models work and 503 when one fails
- `test_frontend_payload.py`: form values map to the `/predict` body the backend schema accepts
- `test_frontend_risk.py`: probabilities land in the right risk tier, including custom thresholds
- `test_frontend_history.py`: the session's predictions export to CSV
- `test_frontend_cost.py`: expected loss, break-even churn probability and contact timing follow the cost rules
- `test_frontend_reference.py`: the historic percentiles and histograms are complete and ranked correctly
- `test_frontend.py`: the Streamlit page itself through `AppTest`, with the backend calls mocked so no server is needed

## CI

GitHub Actions runs on every push and pull request to `main`:

- **Code Quality**: `ruff check`, `ruff format --check`, `ty check`
- **Unit Tests**: `pytest`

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
