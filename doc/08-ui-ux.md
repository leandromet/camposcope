# 08 — UI / UX

## 1. The screen

One page. A map that fills the viewport, a left sidebar that holds everything else, and a
results drawer that rises from the bottom when there is something to show.

```
┌──────────────────────────────────────────────────────────────────────┐
│ Camposcope            [buscar imóvel…]              [pt|en]  [?]     │
├────────────────┬─────────────────────────────────────────────────────┤
│ BUSCA          │                                                     │
│  ○ código CAR  │                                                     │
│  ○ no mapa     │                    MAP                              │
│  ○ município   │         CAR boundaries (WMS) · property (GeoJSON)   │
│                │         rings · MapBiomas year layer · imagery      │
│ ── IMÓVEL ──   │                                                     │
│  MT-5108501-…  │                                          [year ◀▶]  │
│  Vera / MT     │                                          [legend]   │
│  3 240,10 ha   │                                                     │
│  (calc. 3 238) │                                                     │
│  AT · Analisado│                                                     │
│  reg. 2025-11  │                                                     │
│  ⓘ autodeclar. ├─────────────────────────────────────────────────────┤
│                │  COBERTURA │ TRANSIÇÕES │ FLORESTA │ BIOMASSA │ ⇩   │
│ ── ZONAS ──    │                                                     │
│ ── CAMADAS ──  │              charts for the selected zone           │
│ ── EXPORTAR ── │                                                     │
└────────────────┴─────────────────────────────────────────────────────┘
```

## 2. The search box and the gestures

One box resolves four kinds of input in a fixed order — code, coordinate, município, place
name — and **says how it read what you typed** before acting on it
([11-search-and-navigation.md](11-search-and-navigation.md) §2):

```
┌──────────────────────────────────────────┐
│ 🔍  código CAR, coordenada ou lugar…     │
└──────────────────────────────────────────┘
   ↳ lido como: coordenada -12.4979, -55.4977
```

That echo line is not decoration. It is what stops a transposed coordinate pair or a
mistyped code from quietly resolving somewhere plausible and wrong.

A place-name result **frames the map and selects no property**. Finding a place and
identifying a registration are different acts, and a fuzzy address match must never become
an implied claim about who holds what.

**Paste a code.** The `UF-<ibge>-<32hex>` shape is validated locally first — a malformed
code fails instantly with a message about its shape, and no request leaves the machine. The
UF prefix picks the layer.

**Click the map.** Point → UF (local boundaries, **D5**) → `INTERSECTS` query. **When more
than one property comes back — the normal case — a chooser appears**, listing each
candidate with its area, `condicao` and registration date, and the map highlights the one
under the cursor. Never auto-select the first ([05](05-sicar-geoserver.md) §5.2).

**Browse a município.** UF select → município select → a paged, sortable list showing code,
area and `condicao`. Geometry is not requested for the list, only for the row that is
clicked — the difference between kilobytes and megabytes.

**Type a place.** Last resort, and deliberately so: rural properties largely do not have
street addresses ([11](11-search-and-navigation.md) §1). The result is a framed map plus the
OpenStreetMap attribution shown *with the result*, not buried in an About page.

A property is also addressable: `/?car=MT-5108501-CBE0…` loads straight into it, which is
the whole persistence model ([01](01-premises.md) §4).

Choosing a property writes that address by itself: `car` (or `pid` on the Canada page), the centroid
as `lat`/`lon`, and `lang`. `car`/`pid` win when the link is read. A link with only `lat`/`lon` centres
the map and marks the place; it never queries the cadastre, the reader's click does. The 500 ha square
and the Canadian protected areas have no code, so their link is a place. See `state/_link.py`.

## 3. The cadastral card — where C4 lives

Sits directly under the search, permanently visible once a property is selected:

| Field | Presentation |
|---|---|
| `cod_imovel` | monospace, click to copy |
| `municipio` / `uf` | plain |
| `area` | **declared**, labelled as declared |
| computed area | next to it, with the delta and % when it differs materially |
| `m_fiscal` | with the size class in words (pequena / média / grande propriedade) |
| `condicao` | **verbatim**, in full, no truncation, no icon, no colour |
| `status_imovel` | **verbatim** code |
| `dat_criacao` / `data_atualizacao` | dates; `data_atualizacao` shown as *"não informada"* when null |
| disclosure | **permanent, non-dismissible**: the CAR is self-declared and does not prove ownership, regularity or possession |

`condicao` gets no traffic light, no badge colour and no rewording. The temptation to turn
*"Analisado, aguardando regularização ambiental"* into a red chip is exactly what C4
forbids: the moment it becomes a colour, Camposcope is issuing a verdict
([01](01-premises.md) §5).

## 4. Zones

A zone selector — the property, then each ring — governs which geometry the charts describe.
Selecting a zone highlights it on the map; hovering a chart series highlights the
corresponding class on the map layer. **The viewport does not move** (C1), ever, for any of
this.

Ring radii are editable (default 500 m / 2 km / 5 km — three rings, not four; a fourth ring added little and cost an extra Earth Engine feature per analysis). Large properties get reduced
radii automatically with a visible notice explaining why ([06](06-ee-layers.md) §7).

## 5. Results tabs

| Tab | Content | Map layer while active |
|---|---|---|
| **Cobertura** | Chart + class-breakdown table side by side, `dat_criacao` marked on the axis | MapBiomas, selected year |
| **Transições** | Two-stage Sankey + table side by side, plus the multi-stage diagram ([07](07-transitions.md)) | none — a diagram, not a single raster |
| **Floresta** | Three period stats (até 2008 / 2008 até o registro / depois do registro) + chart + table | Hansen loss/gain since 2008 or since registration |
| **Biomassa** | Chart + snapshot table side by side, gaps drawn as gaps | ESA CCI, selected snapshot |
| **Validação** | Mode switch (SPOT×2008 / IBGE×2022); bucket-matrix table for the IBGE mode | Two layers, swipe-clipped left/right |
| **⇩** | Export panel | — |

Chart and table are always side by side (`components/layout.py::split_panel`), stacking only
on a narrow drawer — a full-width chart with the numbers behind it a tooltip away was the
wrong trade once every tab needed a table.

**The map shows whatever the active tab is about.** Switching tabs mints (or reuses) that
tab's tile layer — never a fresh Earth Engine call on a tab already visited this session — and
an **on-map legend control**, not a sidebar section, carries its on/off switch and the one
control specific to that layer: a year for Cobertura and Biomassa, "desde 2008" / "desde o
registro" for Floresta. It sits where a native Leaflet control would, in the map's corner,
above Leaflet's own panes and below the results drawer in z-order.

Each figure also carries a one-line provenance strip underneath — dataset, scale, date
computed — not in a tooltip, not behind an info icon. If a claim can be screenshotted, its
sources go in the screenshot.

Two layers carry a permanent note in the sidebar layer panel for the same reason — they are
orientation/context layers, not tied to a results tab, so they stay in the sidebar rather
than the on-map legend:

- **SPOT 2008** — the acquisition date range of the pixels under *this* property, the
  fraction imaged before 2008-07-22, the fraction not covered at all, and the statement that
  Camposcope does not classify área consolidada ([12](12-spot-2008.md) §4). The mosaic is
  *circa* 2008; a screenshot without its dates implies a date it may not have.
- **Biomas e domínios** — approximate to roughly a kilometre, for orientation only
  ([11](11-search-and-navigation.md) §6). It names itself on hover, which is why it is the
  one vector layer in an app of tiles.

## 6. Loading and failure

The two halves of the app fail independently and the UI must show that
([02](02-architecture.md) §7):

- **SICAR pending** (~1 s): skeleton on the card, map unchanged.
- **SICAR failed**: an error naming the service and offering retry. Nothing else on the page
  is blocked; a previously loaded property stays.
- **EE pending** (seconds to a minute): the boundary, rings, card and map are fully
  interactive; each results tab shows its own progress.
- **EE failed**: per-analysis error in its own tab. A failed biomass call must not hide a
  successful cobertura chart.

The one thing never done: a full-page spinner. Something useful is on screen within a second
of every gesture.

## 7. Language

pt-BR default, English available, following Naturametrics' `translations/` package. Source
terms — `condicao` values, `status_imovel`, `tipo_imovel` — are **never translated**. They
are cadastral vocabulary; the English UI shows them in Portuguese with a gloss, because a
translated `condicao` is no longer quotable against the source.

## 8. Mobile

The sidebar collapses to a bottom sheet; the map keeps the full viewport. Reflex needs the
explicit viewport meta tag or every breakpoint evaluates as desktop — ported from
Naturametrics' app entry, along with the comment explaining why.

## Land cover first in words, clear days and ground heat

- **Land cover** opens with a sentence (main cover at both ends; a peak or low only when it passes both by 5 points), the property against its rings in percentage points, and then-and-now with a table. Rules in `services/cover_summary.py`; years with more than 5% unseen are not used. "Simple" groups are in `config/cover_groups.py` and have the same total as the official classes, which remain on the map and in the exports.
- **Clearest day / before and after** (`services/clear_scene.py`): one real date, scored for cloud, snow and shadow inside the property and 500 m around it. The date and satellite always show on the map. Old and new come from the same time of year; when they cannot, only the recent one shows.
- **Ground heat** (`services/heat.py`): surface temperature, never air temperature. Cells on the boundary are left out, so a property with no 1 km cell inside it shows its surroundings only. In the report and the workbook once computed.
- **Share image** (`services/share_image.py`, drawn by `report_kit/share.py`): by default it names no property: no code, coordinates, hectares, outline or exact link, in the picture, the file name or the metadata. Its map is the region, 15 km wide in 150 m cells on a 5 km grid, with nothing marked. The code, outline and link are a choice, off by default and off again for each new property. In Canada only the province is given.
- **Statistics** (`analytics.py`): the code and place of a property are blanked in whatever the Google tag sends.

## What to check in the record

- The card (`services/checklist.py`, `components/checklist.py`) reads the public record and the outline and lists points to look at: neighbours over the outline, size, status, stage, last change, fiscal modules. It quotes `condicao` as SICAR gives it, uses no traffic-light colours and gives no verdict. Each point says what a person can do next.
- The sheet (`services/sheet.py`) is the same list on one A4 page, with the map, boxes to tick, how to correct the record and a link back.
- "The land in 2008" is an extra: a button puts the SPOT 2008 mosaic under the outline, with the dates of the images over that property beside it (doc/12), and the sheet gets a second page with 2008 and a recent image in the same frame. Where there is no image, the card says so and the sheet stays at one page.
- Overlaps are asked for as soon as a property is chosen, one request more than before. When SICAR does not answer, the card says so and offers to ask again.

## Accessibility

The target is WCAG 2.2 level AA. The rules are in `components/accessible.py`; `tests/test_accessible.py` keeps them.

- Everything a mouse does, the keyboard does: results are buttons, the phone sheet takes arrows, Enter and Space, and the map is never the only way to choose a property.
- Files shared with the other platforms are not edited here; their contrast and focus are set by the CSS in `accessible.py`.
- Checked on 2026-12-30 with axe in 16 states (Brazil, Canada, walkthrough; 1366, 390 and 320 px), a keyboard walk-through and wider text spacing. Not checked: a real screen reader, and people who use one.

## Layout since 30 December 2026

- **Side panel:** each area (what to check, property, municipality, zones) opens and closes by its
  title. One longer than about 20 lines is cut and fades, with "Ver tudo" (`components/fold.py`).
  The CAR disclosure stays outside the area, always visible (constraint C4).
- **Layers:** a "Camadas" box over the map on a computer; still a group in the sheet on a phone.
- **Several registrations at one point:** the largest opens, and a box over the map offers the others
  ([10](10-open-decisions.md), D7). Before, a question waited in the scrolled side panel, unseen.
- **Cobertura:** a third for "Antes e agora", two thirds for the yearly chart and its table, when the
  panel is at least 860 px wide; one below the other otherwise.
- **The Canada page has the same areas, layers box and offer** (`components/fold.py`, `components/offer.py`).
- **500 ha square in Brazil:** opens where there is no registration, and also when the CAR does not answer
  a click. In the second case a box says so, says there may be a registration there, and has a button to
  ask again. A click tries the CAR once (4 s to connect, 12 s to answer); after a failure, clicks open the
  square at once for a minute. Searching by code still gives the error, since a code has no place to show.
- **Results panel:** it has its own background, so the map no longer shows at the end of the scroll.
- **`/recuperar`:** a second page over the same property, from the header (doc/15). On a phone the header's
  buttons sit closer, so that all eight fit in 390 px.
