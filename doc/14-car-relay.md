# 14 — The CAR relay in São Paulo

**Relay deployed on 30 December 2026** at `https://car-relay-652582010777.southamerica-east1.run.app`
(steps 1 and 2 below). Tested against the real GeoServer: code, point, overlaps, count and list
all answer in about half a second, and a caller without permission gets 403.
The app setting has been on since the same day (steps 3 and 4), and properties open again on the
live site.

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
- The map layer (WMS) also passes through it: the browser asks Camposcope (`/_car_map.png`,
  `services/car_tiles.py`), which asks the relay. Only 256-pixel squares, inside Brazil, from
  zoom 8. Five at a time per copy of the app, kept in memory (64 MB) and for a day in the browser.
  **Written and tested with a stand-in server on 30 December 2026; the relay online does not
  have it yet.** Update the relay (step 1) *before* publishing the app: with the old relay,
  the CAR layer would disappear for everybody.

Properties and the CAR layer are therefore visible from any country. The CAR limits are
public data, but the block may be a choice of the agency: ask the MGI/SFB for official access.

## Deploy

1. The relay, private, one machine at most:

```bash
gcloud builds submit relay --tag gcr.io/ee-leandromet/car-relay:latest --project ee-leandromet
gcloud run deploy car-relay --image gcr.io/ee-leandromet/car-relay:latest --project ee-leandromet --region southamerica-east1 --no-allow-unauthenticated --max-instances 1 --memory 512Mi --concurrency 16 --timeout 60
```

2. Let only Camposcope call it:

```bash
gcloud run services add-iam-policy-binding car-relay --project ee-leandromet --region southamerica-east1 --member serviceAccount:streamlit-ee-service@ee-leandromet.iam.gserviceaccount.com --role roles/run.invoker
```

3. Push `main`, so the published app knows the setting.

4. Point the app at it:

```bash
gcloud run services update camposcope --project ee-leandromet --region us-west1 --update-env-vars CS_SICAR_RELAY=https://car-relay-652582010777.southamerica-east1.run.app
```

To undo, remove the setting: `--remove-env-vars CS_SICAR_RELAY`.
