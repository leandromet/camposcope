# 14 — The CAR relay in São Paulo

**In short.** The CAR GeoServer stopped answering addresses outside Brazil. Camposcope runs in
Oregon, so it could no longer open a property. On 30 December 2026 we put a small private
service, the *relay*, in Google's São Paulo region. Camposcope asks the relay, and the relay
asks the GeoServer. The app itself did not move.

## What happened

- Between 7 and 30 December 2026 the published app's log shows connection failures to
  `geoserver.car.gov.br` on seven days. In August 2026 the same code worked from Oregon.
- On 30 December we tested the same server from several places:

| From | Result |
|---|---|
| Canada | timeout |
| Canada, browser VPN with a Brazilian exit | works |
| Canada, browser with a false location | timeout: the server looks at the address, not the location |
| Cloud Run `us-west1` (Oregon), where Camposcope runs | connection failures in the log |
| Cloud Run `southamerica-east1` (São Paulo) | HTTP 200 in 0.16 s |

We found no public notice about the block. We do not know if it is deliberate or permanent.

## Why a relay, and not moving the app

Google Cloud Run does not offer its own domain mapping in São Paulo, and Camposcope keeps an
open connection (WebSocket) with each visitor, which complicates the alternatives. The relay is
one file with no dependencies, runs only when somebody searches, and is undone with one setting.

## How it works

```
property search   browser ─▶ Camposcope (Oregon) ─▶ relay (São Paulo) ─▶ CAR GeoServer
CAR map layer     browser ─▶ Camposcope /_car_map.png ─▶ relay ─▶ CAR GeoServer
```

| Part | File |
|---|---|
| The relay | `relay/main.py`, `relay/Dockerfile` |
| Property searches | `camposcope/services/sicar.py` |
| Map images | `camposcope/services/car_tiles.py`, route in `camposcope/api/__init__.py` |
| Setting | `CS_SICAR_RELAY` (empty = call the GeoServer directly, as before) |
| Tests | `tests/test_car_relay.py`, `test_car_tiles.py`, `test_overlap_outline.py` |

**The map images leave out cancelled (`CA`) and rectified (`RE`) registrations**
([10](10-open-decisions.md), D7), since the relay's third version, on 30 December 2026. Checked in
Mato Grosso: 7 places with only a cancelled registration are empty, 8 valid ones are drawn.

**It is not an open proxy.**

- The destination is fixed. It accepts only `GetFeature` on a CAR layer, with a filter, and
  256-pixel map squares from zoom 8.
- Only the app's service account can call it; Cloud Run checks an identity token. Anyone else
  gets 403.
- It stores nothing, and its own code logs no query. Google's standard request log does record
  the address of each request, as it does for the app.
- Certificate checks stay on.

**It is gentle with the GeoServer** (constraint C5). Searches still go one at a time. Each copy
of the app asks for at most five map images at once, only inside Brazil, and keeps them in memory
(64 MB); the browser keeps them for a day. The relay is two machines at most.

## Neighbours of properties with a long outline

The relay's log also showed an older limit: the GeoServer refuses addresses longer than about
8,000 characters (HTTP 414; 7,953 accepted, 9,033 refused). To find neighbours, the app sends the
property's outline in the address, so very detailed properties failed.

Now a long outline is grown by a few metres and simplified until it fits. It still covers the
whole property, and each answer is then compared with the exact outline. In 8 real properties the
simplified and the exact outline gave the same neighbours; 5 with long outlines now answer.

## What was checked on 30 December 2026

- Code, point, overlaps, count and list through the relay: 0.4 to 0.5 s each.
- 96 real map images in Mato Grosso and Espírito Santo, at zooms 8, 11, 13 and 16: all arrived.
  The first image took 0.4 to 1 s from zoom 11 up, and 3 to 5 s at zoom 8.
- A caller without permission: 403.

## When the CAR or the relay does not answer

A click opens the 500 ha square, with a notice and a button to ask again ([08](08-ui-ux.md)).

## Limits, and the lasting solution

Properties and the CAR layer become visible from any country. The CAR limits are public data, but
the block may be a choice of the agency. The lasting solution is official access: ask the MGI/SFB.
If they ask us to stop, remove the setting. If the GeoServer opens again, remove it too.

## Size and cost (30 December 2026)

0 to 2 machines, 1 CPU, 256 MiB, 16 requests each. It is off, and costs nothing, when nobody searches.

- **Why not less than 1 CPU:** Cloud Run then accepts one request at a time per machine. With two machines, a map
  that asks for five images at once would wait. One CPU shared by 16 requests is cheaper than that.
- **Why not 128 MiB:** it used about 41 MB, but one CAR answer can have 30 MB. The free memory allowance runs out
  after the CPU one, so less memory saves nothing.
- **Use on the first day, with all our tests:** 306 seconds of machine time and 36 MB sent. Google's free allowance is
  180,000 CPU-seconds a month for the whole billing account, shared with the other apps, at the prices of the
  cheaper regions. Data leaving São Paulo may be charged apart.
- **Test after the change:** 40 map images, 20 at a time: all arrived, half within 0.5 s, the slowest in 1.6 s.

## Deploy, change or undo

Always update the relay **before** publishing an app version that needs something new from it.

1. The relay, private, two machines at most:

```bash
gcloud builds submit relay --tag gcr.io/ee-leandromet/car-relay:latest --project ee-leandromet
gcloud run deploy car-relay --image gcr.io/ee-leandromet/car-relay:latest --project ee-leandromet --region southamerica-east1 --no-allow-unauthenticated --cpu 1 --memory 256Mi --min-instances 0 --max-instances 2 --concurrency 16 --cpu-throttling --no-cpu-boost --timeout 60
```

2. Let only Camposcope call it:

```bash
gcloud run services add-iam-policy-binding car-relay --project ee-leandromet --region southamerica-east1 --member serviceAccount:streamlit-ee-service@ee-leandromet.iam.gserviceaccount.com --role roles/run.invoker
```

3. The setting `CS_SICAR_RELAY` lives in `cloudbuild.yaml`, in the `--set-env-vars` line. Push
   `main` to publish it. **Do not set it only with `gcloud`:** each publication replaces the whole
   list, and on 30 December 2026 the app lost the relay this way, on the first push after it.

To undo, remove it from `cloudbuild.yaml` and push. For an immediate effect, also run:

```bash
gcloud run services update camposcope --project ee-leandromet --region us-west1 --remove-env-vars CS_SICAR_RELAY
```
