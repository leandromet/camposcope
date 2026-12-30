# Camposcope

*English · [Português](README_pt-br.md)*

**Land-cover history and landscape context for a rural property registered in the CAR.**

**Live:** <https://camposcope.umaterra.com.br>, part of the [UmaTerra](https://umaterra.com.br) suite.

| | |
|---|---|
| ![The "what to check" card, in Portuguese](doc/img/check_card.jpg) | ![The same property around 2008 and today](doc/img/land_2008_today.jpg) |
| The card "O que conferir no cadastro" (what to check in the registration), in plain Portuguese, with what to do next. | The same property around 2008 (SPOT) and today. Public CAR data, with no personal data. |

Find a property — by its `cod_imovel`, by clicking the map, or by browsing a município —
and Camposcope pulls its official boundary from the Serviço Florestal Brasileiro's
GeoServer, builds neighbourhood rings around it, and runs the full land-use analysis stack
inside both: MapBiomas trajectory 1985–2025, land-cover transitions as Sankey diagrams,
Hansen forest loss split at the property's registration date, ESA CCI above-ground biomass,
Sentinel-2 / Landsat context imagery, and the SPOT 2008 mosaic — the imagery nearest the
Forest Code's own reference date of 22 July 2008.

Camposcope is a sibling of [Naturametrics](https://github.com/leandromet/naturametrics) and
[Yvynation](https://github.com/leandromet/yvynation), not a fork of either. The three are defined by
**what kind of object they study**:

| App | Object of analysis | Boundary comes from |
|---|---|---|
| Yvynation | Protected and Indigenous territories | A curated registry |
| Naturametrics | An arbitrary place | A coordinate you click |
| **Camposcope** | **A rural property** | **The CAR — an official, self-declared cadastre** |

They share engineering — Earth Engine access, tile caching, the Reflex state structure, the
persistent Leaflet map — not a product.

---

## ⚠️ What the CAR is, and what it is not

The Cadastro Ambiental Rural is **auto-declaratório**. A registered polygon means someone
drew a boundary and filed it. It is **not** a survey, **not** a title, and **not** proof of
ownership, possession or environmental compliance. Registrations overlap routinely — the
first random point tested during development was covered by two.

Camposcope shows every cadastral field verbatim, surfaces overlaps instead of dissolving
them, and issues **no compliance verdict of any kind**. See
[`doc/01-premises.md`](doc/01-premises.md) §5.

---

## What it does

- **What to check:** overlaps, declared and measured area, status and stage of analysis, with the official way to correct each one
- **One-page PDF sheet** with the map, the points and a QR code, to take to a union or a technician
- **Rings** of 500 m, 2 km and 5 km around the property
- **Land cover** from 1985 to 2025, with transitions between years (Sankey)
- **Forest loss** (Hansen) split at the registration date, **fire** (MapBiomas Fire) and **biomass** (ESA CCI)
- **Imagery:** SPOT around 2008, always with its date, plus Landsat and Sentinel-2
- **Exports:** PDF and HTML report, spreadsheets and data files with their sources

The phase plan and its history are in [`doc/03-roadmap.md`](doc/03-roadmap.md).

### Finding a property

One search box resolves four kinds of input, in order, stopping at the first match — a CAR
code, a coordinate (decimal, DMS or a Google Maps URL), a município, and only then a place
name. Rural properties largely do not have street addresses, so address search is the last
resort rather than the headline, and a place result **frames the map without selecting any
property**. See [`doc/11-search-and-navigation.md`](doc/11-search-and-navigation.md).

---

## Quick start

Requires **Python 3.12**, **Node ≥ 18**, and Earth Engine access to the `ee-leandromet`
project (needed from Phase 3 on; Phases 0–2 run without it).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

cp .env.example .env        # then edit

python scripts/fetch_uf_boundaries.py   # once — click → UF routing
python scripts/fetch_municipios.py      # once — the município selector

reflex run
```

Then open **http://localhost:3020**. Deep-link straight to a property:

```
http://localhost:3020/?car=MT-5108501-CBE0F5EDD27A4D7888E7392EA7D44793
```

The first `reflex run` compiles the frontend toolchain and takes a few minutes; later
starts take seconds.

### Earth Engine authentication

```bash
earthengine authenticate          # once
export CS_GCP_PROJECT_ID=ee-leandromet
```

The Partner-tier grant is attached to that project — a different one silently drops to
contributor limits.

---

## Tests

```bash
pytest              # default — no network, no Earth Engine
pytest -m live      # opt-in — hits the real CAR GeoServer
```

---

## Documentation

Everything is in [`doc/`](doc/README.md). Start with
[`doc/01-premises.md`](doc/01-premises.md) for scope and constraints, and
[`doc/05-sicar-geoserver.md`](doc/05-sicar-geoserver.md) for the CAR GeoServer — its layers,
schema, queries and limits, all verified against the live service.

The CAR GeoServer answers only Brazilian addresses. The published app reaches it through a
small private relay in São Paulo: [`doc/14-car-relay.md`](doc/14-car-relay.md) explains why and how.

---

## Data sources

CAR/SICAR (Serviço Florestal Brasileiro) · MapBiomas Collection 11 and Fire Collection 5 (CC BY-SA 4.0) ·
Hansen Global Forest Change, Hansen/UMD/Google/USGS/NASA (CC BY 4.0) · ESA CCI Biomass v6.0,
Santoro & Cartus 2025 (CC BY 4.0) · Copernicus Sentinel-2 · USGS Landsat ·
Google LLC, Brazil Forest Imagery Dataset 2008, from circa 2008 SPOT images ·
IBGE — biomes and domains 1:250,000, territorial meshes and localities ·
Place search © OpenStreetMap contributors (ODbL) · Processed on Google Earth Engine.

Full table with licences and caveats: [`doc/04-data-sources.md`](doc/04-data-sources.md).

---

## Licence

**Code: GNU GPL v3** — see [LICENSE](LICENSE). The same licence covers Naturametrics and
Yvynation, the two sibling apps this codebase shares engineering with.

**Outputs: CC BY 4.0** — the property analyses, figures, and exported files (ODS
workbooks, HTML reports, CSVs) this application generates are public, open and free to use
with attribution, independent of the upstream licence on each input dataset (see
[Data sources](#data-sources) above, which those inputs keep).
