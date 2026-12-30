# 14 — The CAR relay in São Paulo

**Prepared 30 December 2026. Not deployed.**

## Why

`geoserver.car.gov.br` does not answer foreign addresses. Checked on 30 December 2026:

| From | Result |
|---|---|
| Canada | timeout |
| Canada, browser VPN with a Brazilian exit | works |
| Cloud Run `us-west1`, where Camposcope runs | connection failures in the log |
| Cloud Run `southamerica-east1` | HTTP 200 in 0.16 s |

It worked from outside Brazil in August 2026, so the rule is recent and may change again.

## What it does

`relay/main.py` runs in São Paulo and passes the app's property queries to the GeoServer.
The app stays in `us-west1`, with its domain and its open connections untouched.

- The destination is fixed. Only `GetFeature` on a CAR layer, with a filter, is accepted.
- Only the app's service account can call it (Cloud Run checks an identity token).
- It stores nothing and does not log queries.
- The map layer (WMS) does **not** use it. The visitor's browser loads that layer, so it
  appears only for visitors in Brazil.

A property opened in Camposcope is therefore visible from any country. The CAR limits are
public data, but the block may be a choice of the agency: ask the MGI/SFB for official access.

## Deploy

1. The relay, private, one machine at most:

```bash
gcloud run deploy car-relay --source relay --project ee-leandromet --region southamerica-east1 --no-allow-unauthenticated --max-instances 1 --memory 512Mi --concurrency 8 --timeout 60
```

2. Let only Camposcope call it:

```bash
gcloud run services add-iam-policy-binding car-relay --project ee-leandromet --region southamerica-east1 --member serviceAccount:streamlit-ee-service@ee-leandromet.iam.gserviceaccount.com --role roles/run.invoker
```

3. Push `main`, so the published app knows the setting.

4. Point the app at it, with the address printed by step 1:

```bash
gcloud run services update camposcope --project ee-leandromet --region us-west1 --update-env-vars CS_SICAR_RELAY=<address>
```

To undo, remove the setting: `--remove-env-vars CS_SICAR_RELAY`.
