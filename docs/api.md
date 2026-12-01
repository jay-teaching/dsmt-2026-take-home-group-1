# Telco Churn Predictions API

The backend runs on port 4547 with Docker, or 8000 with `fastapi dev`. Interactive docs are at `/docs`.

!!! warning "The live backend is private"
    On Azure the backend only accepts traffic from the frontend, so these endpoints can't be called from the internet. Use them against a local backend: port 4547 with `docker compose`, or 8000 with `fastapi dev`.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Checks the API and both models |
| `GET` | `/schema` | JSON schema for the six-feature customer |
| `POST` | `/predict` | Prediction from the six-feature model |
| `POST` | `/predict_old` | Prediction from the three-feature model |
| `POST` | `/predict_both` | Predictions from both models |

## Example

```bash
curl -X POST http://localhost:4547/predict_both \
  -H "Content-Type: application/json" \
  -d '{"tenure": 12, "monthly": 70.5, "techsupport": 1,
       "1year_contract": 1, "2year_contract": 0, "PaperlessBilling": 1}'
```

```json
{"old_prediction": 0.38, "new_prediction": 0.42}
```

## Request bodies

=== "/predict, /predict_both"

    | API name | Model feature | Type | Meaning |
    |---|---|---|---|
    | `tenure` | `tenure` | integer | Months the customer has stayed |
    | `monthly` | `MonthlyCharges` | number | Amount charged per month |
    | `techsupport` | `TechSupport_yes` | integer | Has tech support (`1` or `0`) |
    | `1year_contract` | `one_year_contract` | integer | One-year contract (`1` or `0`) |
    | `2year_contract` | `two_year_contract` | integer | Two-year contract (`1` or `0`) |
    | `PaperlessBilling` | `PaperlessBilling` | integer | Paperless billing (`1` or `0`) |

    Month-to-Month is both contract fields set to `0`.

=== "/predict_old"

    ```json
    {"tenure": 12, "monthly": 70.5, "techsupport": 1}
    ```

## Responses

`/predict` and `/predict_old`:

```json
{"prediction": 0.42}
```

`/predict_both`:

```json
{"old_prediction": 0.38, "new_prediction": 0.42}
```

`/health` answers `200` with a test prediction from each model, or `503` if a model fails:

```json
{
  "status": "healthy",
  "api": "running",
  "model": "working",
  "old_test_prediction": 0.25,
  "new_test_prediction": 0.31
}
```
