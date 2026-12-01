# Using the app

The page reads like a telco account statement. Enter a customer's account details, click **Predict**, and the page shows their churn risk and whether contacting them pays off.

![Churn prediction page with settings sidebar, account details and a Moderate Risk result](assets/app-screenshot.png)

!!! note "Model starting"
    The backend takes a few seconds to start. The badge at the top of the page shows `Model starting` until `/health` answers, then `Model online`. Clicking **Predict** before that shows a retry hint instead of an error.

## Account details

| Input | Meaning |
|---|---|
| Tenure | Months the customer has stayed |
| Monthly Payment | Amount charged per month |
| Contract | Month-to-Month, One Year or Two Year |
| Has Tech Support | Toggle, its description follows its state |
| Uses Paperless Billing | Toggle, for example `Selected: No, bills by post` |
| Remaining Contract | Optional. Left empty, it is the full term of the chosen contract (1, 12 or 24 months) |

Tenure and monthly payment are ranked against the 7,043 historic customers. Values outside the middle 98% get a warning before you predict.

### Distribution bubbles

Below the inputs, two popovers show a histogram of tenure and of monthly payment across the historic customers, with an oxblood line at the value entered. The bins are saved in `models/feature_reference.json` next to the percentiles.

## Prediction

**Predict** calls `POST /predict_both` and shows:

1. The six-feature model's **churn risk score**, above a 0 to 100 bar
2. A **risk tier**: Low (below 40%), Moderate (40 to 60%) or High (from 60%)
3. What the older three-feature model estimated, for comparison
4. The **outreach recommendation**

## Outreach recommendation

After each prediction the page says whether contacting the customer pays off, and when. The rules live in `frontend_lib/frontend_cost.py`.

- **Expected loss** = churn probability × monthly payment × value horizon. The revenue lost if nothing is done.
- **Break-even churn probability** = outreach cost / (success rate × monthly payment × value horizon). Above it, the expected saving is larger than the cost of outreach.
- **Timing**: customers keep paying until their contract ends, so the remaining contract decides *when* to act, not how much is at stake.

| Situation | Advice |
|---|---|
| Churn probability at or below break-even | `Not worth contacting` |
| 2 months or fewer left (always for Month-to-Month) | `Contact now` |
| More than 2 months left | `Contact in N months`, 2 months before the contract ends |

!!! example
    A customer paying $70 a month with a 30% churn probability, on default settings:

    - Expected loss = 0.30 × 70 × 12 = **$252**
    - Break-even = 20 / (0.75 × 70 × 12) ≈ **3.2%**
    - 30% is above 3.2%, so contacting pays off. With 8 months left on a one-year contract, the advice is `Contact in 6 months`.

## Settings sidebar

| Setting | Default |
|---|---|
| Moderate Risk range | 40% to 60%, the slider track coloured yellow, orange and red by tier |
| Outreach cost | $20 |
| Success rate | 75% |
| Value horizon | 12 months |

The value horizon approximates customer value, since a customer who stays is likely worth more than 12 months of payments.

The sidebar also lists the predictions made this session, with a CSV download that includes the recommendation, and a model card read from `models/model_card.json`.

!!! info "No database"
    Predictions live only in the browser session until downloaded. The dataset is the static IBM sample.

## Design

The frontend reads like a printed report rather than a dashboard: warm paper background, near-black ink and a single oxblood accent, Newsreader for prose and IBM Plex Mono for numbers, and square corners. The theme lives in `.streamlit/config.toml`, so it applies locally and in Docker alike.
