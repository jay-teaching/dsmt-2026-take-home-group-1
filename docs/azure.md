# Azure deployment

The app runs on [Azure Container Apps](https://learn.microsoft.com/azure/container-apps/), one container app per service:

| Container app | Image | Port | Access |
|---|---|---|---|
| `frontend` | `ghcr.io/jay-teaching/dsmt-2026-take-home-group-1-frontend` | 4548 | Public |
| `backend` | `ghcr.io/jay-teaching/dsmt-2026-take-home-group-1-backend` | 4547 | Internal, frontend only |

Both live in the resource group `telco-churn-docs`, region Belgium Central.

**Live app:** <https://frontend.mangomeadow-dbfd9d6c.belgiumcentral.azurecontainerapps.io/>

!!! warning "Only the frontend is public"
    The live link opens the frontend. The backend has no public address: only the frontend can reach it, so the [API](api.md) can't be called directly on Azure.

## How a deploy works

Every push to `main` that changes app code, models or tests runs the **Unit Tests and Deployment** workflow (`.github/workflows/unit_tests_and_deployment.yaml`):

```mermaid
flowchart LR
    T[test<br/>pytest] --> P[publish<br/>build and push images to GHCR]
    P --> D[deploy<br/>update the container apps]
```

1. **test** runs `pytest`. If it fails, nothing is published or deployed.
2. **publish** builds both Docker images and pushes them to GitHub Container Registry, tagged `latest` and with the commit SHA.
3. **deploy** logs in to Azure and points each container app at the image for that commit SHA, which starts a new revision:

    ```bash
    az containerapp update \
      --name <service> \
      --resource-group <resource group> \
      --image ghcr.io/jay-teaching/dsmt-2026-take-home-group-1-<service>:<commit sha>
    ```

Deploying the SHA tag rather than `latest` means every revision maps to exactly one commit.

!!! warning "One service at a time"
    The deploy job uses `max-parallel: 1`. Updating both container apps at once made Azure reject requests with HTTP 429 (too many requests), so the backend and frontend deploy one after the other.

You can also start the workflow by hand from the **Actions** tab with **Run workflow**.

## Login without secrets

GitHub Actions logs in to Azure with OpenID Connect: the workflow requests a short-lived token (`id-token: write`) and Azure trusts it through a federated credential on an app registration. No Azure password or key is stored in GitHub.

The workflow reads these repository **variables** (Settings → Secrets and variables → Actions → Variables):

| Variable | Value |
|---|---|
| `AZURE_CLIENT_ID` | Client ID of the app registration that deploys |
| `AZURE_TENANT_ID` | Azure tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Subscription that holds the resource group |
| `AZURE_RESOURCE_GROUP` | `telco-churn-docs` |

## Common tasks

Run these with the [Azure CLI](https://learn.microsoft.com/cli/azure/) after `az login`.

Follow a service's logs:

```bash
az containerapp logs show --name backend --resource-group telco-churn-docs --follow
```

Roll back to an earlier commit's image:

```bash
az containerapp update \
  --name backend \
  --resource-group telco-churn-docs \
  --image ghcr.io/jay-teaching/dsmt-2026-take-home-group-1-backend:<older commit sha>
```

List a service's revisions:

```bash
az containerapp revision list --name frontend --resource-group telco-churn-docs -o table
```
