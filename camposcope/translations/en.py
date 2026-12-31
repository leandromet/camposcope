"""English — overrides only. Missing keys fall back to Portuguese
(``translations/__init__.py::get_translations``); this file does not need to
mirror ``pt.py`` key-for-key while coverage is still being built out, but
``python -m camposcope.translations`` should reach parity as it grows.
"""

from __future__ import annotations

TRANSLATIONS_EN: dict[str, str] = {
    "region_usa": "USA",
    "region_canada": "Canada",
    "region_brazil": "Brazil",
    "go_to_usa": "Go to USA",
    "go_to_brazil": "Go to Brazil",
    # --- header --------------------------------------------------------- #
    "app_name": "Camposcope - Earth Engine for the CAR",
    "go_to_canada": "Go to Canada",
    "start_hint": "Click anywhere in Brazil to start",
    "clear_property": "Clear the property",
    "link_place_hint": "Click a property near the marker",
    "address_notice": (
        "The address of this page now identifies this property. "
        "Whoever has it can see this analysis."
    ),

    # --- search panel ----------------------------------------------------- #
    "search_title": "Search",
    "search_clear": "Clear the search",
    "chart_aria": "Chart. The main numbers are in the table on this tab.",
    "language_label": "Language",
    "search_placeholder": "CAR code, CEP, address, coordinate, municipality…",
    "search_read_as": "read as:",
    "search_button": "Search",
    "search_button_busy": "Searching…",
    "search_municipios_heading": "Municipalities",
    "search_territorios_heading": "Indigenous lands and conservation units",
    "search_territorios_note": (
        "A territory only frames the map and switches its layer on. Click a "
        "property to analyse it."
    ),
    "search_places_heading": "Places and addresses",
    "search_places_note": (
        "A place only frames the map. Click on a property to analyse it."
    ),
    "search_places_attribution": (
        "Place search © OpenStreetMap contributors (ODbL)"
    ),
    "search_candidates_note": "This point has more than one registration. The largest is open; you can switch:",
    "candidates_open": "open now",
    "echo_codigo": "CAR code",
    "echo_coordenada": "coordinate",
    "echo_municipio": "municipality",
    "echo_territorio": "territory",
    "echo_lugar": "place",
    "echo_cep": "CEP (postcode)",
    "search_as_place": "Search as an address or place instead",
    "search_place_hint": "click the property on the map to analyse it",
    "precision_endereco": "address",
    "precision_rua": "street",
    "precision_cep": "postcode",
    "precision_bairro": "neighbourhood",
    "precision_cidade": "town",
    "precision_regiao": "region",
    "precision_lugar": "place",
    "erro_cep_nao_encontrado": (
        "CEP {cep} not found. Try the street address or the municipality name."
    ),

    # --- quick start (components/quickstart.py) ------------------------- #
    "qs_title": "Get started in 30 seconds",
    "qs_step1_lead": "Search",
    "qs_step1_body": (
        "a CAR code, CEP (postcode), address, coordinate, municipality or "
        "Indigenous land — or just pan the map."
    ),
    "qs_step2_lead": "Click a property",
    "qs_step2_body": (
        "to select it. If there is more than one, the largest opens, and you can switch."
    ),
    "qs_step3_lead": "Read the results",
    "qs_step3_body": (
        "in the map's panel: land cover since 1985, forest loss, biomass and "
        "fire."
    ),
    "qs_step4_lead": "Export",
    "qs_step4_body": "a PDF report or the data from the Export button.",
    "qs_more": (
        "There is much more: buffer rings, year-to-year comparisons, 2008 "
        "imagery checks and species records."
    ),
    "qs_got_it": "Got it",
    "qs_full_howto": "See the full how-to",
    "qs_close_aria": "Close the quick start",

    # --- full how-to (components/help.py) ------------------------------- #
    "help_trigger": "How to use",
    "help_demo_link": "Rather see it working? Open the step-by-step walkthrough on a real property →",
    "help_dialog_title": "How to use Camposcope",
    "help_dialog_desc": (
        "From a rural property to an analysis of its landscape — and what "
        "this page cannot claim."
    ),
    "help_step1_title": "Find the place",
    "help_step1_body": (
        "The search box takes a CAR code, a CEP (postcode), a street address, "
        "a coordinate (decimal, degrees-minutes-seconds or a Google Maps "
        "link), a municipality, an Indigenous land or a protected area. "
        "Before acting it shows how it read your text («read as»). When a "
        "name is also a municipality, use «Search as an address or place "
        "instead». A place only frames the map and drops a blue pin — it "
        "never selects a property."
    ),
    "help_step2_title": "Select a property",
    "help_step2_body": (
        "Click the map. If more than one registration covers the point — "
        "overlaps are common in the CAR — the largest opens, and a box on "
        "the map offers the others. Cancelled or rectified registrations are not shown. Outside any property the analysis uses "
        "a 500 ha reference square. Choosing a municipality lists its "
        "registered properties in the panel."
    ),
    "help_step3_title": "Read the registration card",
    "help_step3_body": (
        "Condition, status and declared area are shown exactly as SICAR "
        "publishes them. The CAR is self-declared: Camposcope issues no "
        "compliance verdict and does not rank the property."
    ),
    "help_step4_title": "Pick the zone",
    "help_step4_body": (
        "The property and three rings — 500 m, 2 km and 5 km — measured "
        "outward from the declared boundary. Charts show the active zone; "
        "switch it to compare the property with its surroundings."
    ),
    "help_step5_title": "Go through the results tabs",
    "help_step5_body": (
        "Cover (MapBiomas since 1985), Transitions between two years, Forest "
        "(Hansen loss up to 2008, 2008 to registration, and after), Biomass, "
        "Landscape, Fire, Validation and GBIF. The map shows the active "
        "tab's layer with its own legend."
    ),
    "help_step6_title": "Turn on reference layers",
    "help_step6_body": (
        "In the Layers panel: base map, biomes, Indigenous lands and "
        "protected areas."
    ),
    "help_step7_title": "Export and share",
    "help_step7_body": (
        "«Export» builds a PDF or HTML report and the data spreadsheets; "
        "every chart downloads as a PNG and every table as a CSV from the "
        "icon beside it. To share a property, use «Copy link» on "
        "the map."
    ),
    "help_step8_title": "Cite",
    "help_step8_body": (
        "«How to cite» in the header gives the reference for the app and for "
        "every dataset."
    ),
    "help_show_quickstart": "Show the quick start again",
    "help_close": "Close",
    "municipio_browser_title": "Properties in this municipality",
    "municipio_browser_total": "records",
    "municipio_browser_prev": "‹ previous",
    "municipio_browser_next": "next ›",

    # --- cadastral card ----------------------------------------------------- #
    "cadastro_title": "Rural property",
    "cadastro_codigo": "Code",
    "cadastro_municipio": "Municipality",
    "cadastro_area_declarada": "Declared area",
    "cadastro_area_utm": "Area of the outline, in UTM zone",
    "cadastro_area_local": "Area of the outline, in the local system",
    "cadastro_area_note": (
        "The UTM area is the one compared with the declared area. The local system is the method Incra, the land "
        "agency, requires in certified surveys: for a certified property, that area may be the closest to the land title."
    ),
    "cadastro_area_disagreement_prefix": (
        "The declared area and the outline's UTM area differ by"
    ),
    "cadastro_area_disagreement_suffix": "Both are shown as they are.",
    "cadastro_modulos_fiscais": "Fiscal modules",
    "cadastro_tipo": "Type",
    "cadastro_status": "Status",
    "cadastro_condicao": "Condition",
    "cadastro_registrado_em": "Registered on",
    "cadastro_atualizado_em": "Updated on",
    "cadastro_nao_informada": "not informed",
    "cadastro_sobreposicoes": "Overlaps with other registrations",
    "cadastro_details_toggle": "Registration details",
    "zonas_title": "Zones",
    "zonas_note": "Rings measured outward from the property's boundary, not from its middle.",

    # --- synthetic 500 ha fallback card -------------------------------- #
    "square_area": "Area of the square",
    "square_title": "Analysis area",
    "square_note": (
        "No CAR registration at this point — this is a synthetic 500 ha "
        "square centred on where you clicked, so the land-cover, forest, "
        "biomass and fire tabs still have something to analyse."
    ),
    "square_offline_note": (
        "The CAR service did not answer. This is a 500 ha square around the point, not a "
        "property: there may be a registration here."
    ),
    "square_offline_retry": "Ask the CAR again",
    "square_coordinate": "Centre point",
    "square_disclosure": (
        "This boundary is not a CAR record or any kind of official record "
        "— it is a fixed-size square drawn around a coordinate, so analysis "
        "stays possible even with no registration."
    ),

    # --- results: shared --------------------------------------------------- #
    "calcular": "Calculate",
    "calculando": "Calculating…",
    "map_layer_note": (
        "The matching layer appears on the map — use the legend in the "
        "map's corner to turn it on/off or change the year."
    ),
    "tab_cobertura": "Cover",
    "tab_cobertura_hint": (
        "Land-use and land-cover history, 1985–2025, by MapBiomas class — "
        "the same series as the main chart."
    ),
    "tab_transicoes": "Transitions",
    "tab_transicoes_hint": (
        "Where one class went between two chosen years — what turned to "
        "pasture, what regrew, and so on."
    ),
    "tab_floresta": "Forest",
    "tab_floresta_hint": (
        "Forest loss (Hansen), split into three periods relative to 2008 "
        "and the property's own CAR registration date."
    ),
    "tab_biomassa": "Biomass",
    "tab_biomassa_hint": (
        "Above-ground biomass (ESA CCI) over time, for the selected area."
    ),
    "tab_paisagem": "Landscape",
    "tab_paisagem_hint": (
        "Fragmentation metrics for the natural vegetation — patch count, "
        "edge, effective mesh size — for the property and its zones."
    ),
    "tab_fogo": "Fire",
    "tab_fogo_hint": "Fire scar history for the selected area.",
    "tab_validacao": "Validation",
    "tab_validacao_hint": (
        "Checks MapBiomas' classification against SPOT 2008 imagery or "
        "IBGE's vegetation map, to spot-check the 2008 classification."
    ),
    "tab_gbif": "GBIF",
    "tab_gbif_hint": (
        "Species occurrences recorded in the area — observations, "
        "collection specimens and other sources aggregated by the "
        "worldwide biodiversity network (GBIF)."
    ),
    "gbif_zoom_note": (
        "On the map: zoom in (10 or more) to see occurrence points — at "
        "country zoom a single view can hold tens of thousands of records. "
        "\"Calculate\" fetches something different: the exact species count "
        "for each zone, with no zoom limit."
    ),
    "gbif_attribution": "GBIF.org — Global Biodiversity Information Facility",
    "gbif_col_species": "Species",
    "gbif_col_records": "Records",
    "gbif_records_word": "records",
    "gbif_species_word": "species",
    "gbif_zone_empty": "No species recorded in this zone.",
    "gbif_empty": (
        "No results yet. Click Calculate to fetch the species already "
        "recorded in GBIF for each zone around the property."
    ),
    "gbif_cumulative_note": (
        "An aggregate query — it counts the records without downloading "
        "them. Each zone's totals below are cumulative: the \"2 km – 5 "
        "km\" zone already includes everything inside the property and "
        "the inner rings, not only what is found exclusively between 2 "
        "and 5 km."
    ),
    "gbif_export_ods_hint": (
        "ODS workbook: one metadata tab (property, caveats and licences) "
        "and one tab per zone, with species and their record counts."
    ),
    "gbif_export_csv_hint": (
        "Single CSV with every zone (zone, species, records, % of zone). "
        "No metadata — the workbook's caveats still apply."
    ),
    "gbif_export_nothing": "Calculate the species before exporting.",

    # --- Cover tab ------------------------------------------------------- #
    "cover_detail": "Classes in the table and chart",
    "cover_simple": "Simple",
    "cover_full": "Full",
    "then_now_title": "Then and now, in % of the area shown",
    "see_numbers": "See the numbers",
    "then_now_caption": "Share of the area shown and hectares, at the start and the end of the series",
    "then_now_change": "Change in points",
    "scene_title": "Image of one clear day",
    "scene_clearest": "Clearest day",
    "scene_pair": "Before and after",
    "scene_running": "Looking for days without cloud…",
    "scene_none": "No clear day was found in the last three years.",
    "scene_no_pair": "There is no clear old image from the same time of year. The map shows only the recent one.",
    "scene_failed": "The image search failed. Try again.",
    "scene_hint": "One real day, chosen for the least cloud and shadow over the property and 500 m around it. Before and after are from the same time of year.",
    "scene_snow": "with snow",
    "scene_hide": "Take the image off the map",
    "tab_calor": "Heat",
    "tab_calor_hint": "Temperature of the ground surface, by day and by night, since 2003.",
    "heat_what": "Temperature of the ground surface, measured by satellite. It is not air temperature: in the sun, bare ground gets much warmer than the air.",
    "heat_run": "Compute ground heat",
    "heat_failed": "The temperature data could not be read. Try again.",
    "heat_too_small": "Each measure covers about 1 km. The property is too small to have one of its own, so only the surroundings, up to 5 km, are shown.",
    "heat_caption": "Mean of the year, in °C, at the ground surface. A dash marks a year with too much cloud.",
    "heat_day_property": "Day, area",
    "heat_day_around": "Day, surroundings",
    "heat_night_property": "Night, area",
    "heat_night_around": "Night, surroundings",
    "heat_source": "MODIS Aqua MYD11A2 v6.1 (NASA) · cells of about 1 km · means of eight days under clear sky, with an error up to 2 °C · cells on the boundary are left out.",
    "cobertura_ano": "Year",
    "cobertura_classe": "Class",
    "cobertura_hectares": "hectares",
    "cobertura_percentual": "percentage",
    "cobertura_degraded": (
        "Result computed at reduced resolution after a temporary Earth "
        "Engine failure."
    ),
    "cobertura_running": "Computing MapBiomas trajectory…",
    "cobertura_empty": "Select a property to see its land-cover trajectory.",
    "cobertura_attribution": (
        "MapBiomas Collection 11 (CC BY-SA 4.0) · 30 m scale · batched "
        "reduceRegions per zone."
    ),

    # --- Forest tab ------------------------------------------------------- #
    "floresta_intro": (
        "Forest cover loss by period: up to 2008 (the Forest Code's cutoff "
        "date), 2008 to CAR registration, and after registration. Gain is a "
        "single undated layer (2000–2012), never summed with loss."
    ),
    "floresta_ate_2008": "Up to 2008",
    "floresta_2008_ate_registro": "2008 to registration",
    "floresta_depois_registro": "After registration",
    "floresta_ganho_sem_data": "Gain (undated)",
    "floresta_col_ano": "Year",
    "floresta_col_perda": "Loss (ha)",
    "floresta_col_periodo": "Period",
    "floresta_attribution": "Hansen/UMD/Google/USGS/NASA — Global Forest Change · 30 m scale.",

    # --- Biomass tab ------------------------------------------------------- #
    "biomassa_intro": (
        "Above-ground biomass for ten reference years: 2007, 2010, then annual from 2015. "
        "The gap between them is a real gap in the source, not missing data "
        "— not interpolated."
    ),
    "biomassa_col_ano": "Year",
    "biomassa_col_mg_ha": "Mg/ha",
    "biomassa_col_total_mg": "Total (Mg)",
    "biomassa_attribution": "ESA CCI Biomass v6.0 — Santoro & Cartus (2025) · 100 m scale.",

    # --- Landscape tab ------------------------------------------------------ #
    "paisagem_ano": "Year",
    "paisagem_col_zona": "Zone",
    "paisagem_col_area": "Area (ha)",
    "paisagem_col_fragmentos": "Patches",
    "paisagem_col_densidade": "Density",
    "paisagem_col_maior": "Largest patch (%)",
    "paisagem_col_borda": "Edge density",
    "paisagem_col_meff": "Meff (ha)",
    "paisagem_col_shannon": "Shannon",
    "paisagem_col_simpson": "Simpson",
    "paisagem_col_evenness": "Evenness",
    "paisagem_empty": "Metrics not computed yet.",
    "paisagem_attribution": (
        "MapBiomas Collection 11 — fragmentation metrics (NP, PD, LPI, ED, "
        "Meff) per zone, 30 m scale."
    ),
    "connectivity_hint": (
        "Distance to the nearest forest patch — slower (vectorising + local "
        "search), computed only on request."
    ),
    "connectivity_run_button": "Compute connectivity (slower)",
    "connectivity_empty": "Not computed yet — click to run.",
    "connectivity_n_fragments": "Fragments",
    "connectivity_enn_mean": "Mean nearest-neighbour dist. (m)",
    "connectivity_enn_median": "Median (m)",
    "connectivity_degraded": (
        "One or more zones had more forest patches than the processed "
        "limit; the distance considered only the first ones Earth Engine "
        "returned, not the full set."
    ),

    # --- Transitions tab ---------------------------------------------------- #
    "transicoes_intro": (
        "Pixel-level land-cover transitions — soybean that became forest is "
        "still counted as soybean at both ends of the comparison."
    ),
    "transicoes_multi_stage_title": "Before · CAR registration · today",
    "transicoes_multi_stage_running": "Computing transitions…",
    "transicoes_de": "From",
    "transicoes_para": "To",
    "transicoes_maiores": "Largest transitions",
    "transicoes_min_gap_note_prefix": "MapBiomas Collection 11 · year pairs less than",
    "transicoes_min_gap_note_suffix": (
        "years apart are refused — at that interval most \"transitions\" "
        "are classification noise, not real change."
    ),

    # --- Validation tab ------------------------------------------------------ #
    "validacao_mode_spot": "SPOT × MapBiomas 2008",
    "validacao_mode_ibge": "IBGE × MapBiomas 2022",
    "validacao_spot_mosaic": "SPOT mosaic",
    "validacao_spot_visual": "Visual",
    "validacao_spot_analytic": "False colour (NIR)",
    "validacao_spot_analytic_short": "False colour",
    "validacao_spot_note": (
        "Circa-2008 SPOT imagery next to the MapBiomas classification for "
        "the same year — the closest visual reference to the Forest Code's "
        "cutoff date (22 July 2008)."
    ),
    "validacao_no_verdict": "Does not classify consolidated area or assess compliance.",
    "validacao_no_verdict_short": "Does not classify consolidated area.",
    "validacao_floresta": "Forest",
    "validacao_natural": "Natural",
    "validacao_col_ibge": "IBGE (left)",
    "validacao_col_mapbiomas": "MapBiomas (right)",
    "validacao_ibge_intro": (
        "IBGE Vegetação (1:250,000, 2022) against the same year's MapBiomas "
        "classification, both reduced to a shared 6-group taxonomy — the "
        "two maps share no classes."
    ),
    "validacao_ibge_caveat": (
        "IBGE's 'Vegetação Secundária' has no direct MapBiomas equivalent by "
        "definition; the table shows what MapBiomas currently reads those "
        "polygons as."
    ),
    "validacao_attribution": (
        "IBGE — Mapa de Vegetação do Brasil 1:250,000 (2022) · Google Brazil "
        "Forest Imagery Dataset 2008."
    ),

    # --- on-map legend -------------------------------------------------------- #
    "legend_mapbiomas": "MapBiomas",
    "legend_title": "Legend",
    "legend_layer_switch": "Show the layer on the map",
    "legend_collapse_aria": "Collapse the legend",
    "legend_expand_aria": "Expand the legend",
    "legend_mapbiomas_palette": "Colours: official MapBiomas palette",
    "legend_floresta_hansen": "Forest — Hansen",
    "legend_hansen_since_2008": "since 2008",
    "legend_hansen_since_registro": "since registration",
    "legend_perda": "Loss",
    "legend_ganho_sem_data": "Gain (undated)",
    "legend_spot_2008": "SPOT 2008 imagery",
    "legend_loading": "Loading…",
    "legend_verifying": "Checking…",
    "legend_verify_coverage": "Check coverage",
    "legend_no_coverage": "No SPOT coverage in this zone.",
    "legend_spot_before_cutoff": "before 22 July 2008",
    "legend_biomassa_esa": "Biomass — ESA CCI",
    "legend_paisagem_fragmentos": "Landscape patches",
    "legend_fogo_frequencia": "Fire — Frequency",
    "legend_fogo_ocorrencias": "occurrences (1985–2025)",
    "legend_mapbiomas_comparacao": "MapBiomas — comparison",
    "legend_choose_years": "Choose the years on the Transitions tab.",
    "legend_drag_to_compare": "Drag the bar on the map to compare.",
    "legend_gbif": "GBIF — Occurrences",
    "legend_gbif_zoom_note": "Zoom in to see the points.",
    "legend_choose_mode": "Choose the mode on the Validation tab.",
    "legend_run_calcular": "Click Calculate on the Validation tab to see the classes.",
    "legend_run_cobertura": "Run the Cover tab (year 2008) to see the classes.",
    "legend_visual": "Visual",
    "legend_falsa_cor": "False colour",

    # --- layers panel --------------------------------------------------------- #
    "layers_title": "Layers",
    "candidates_close": "Close",
    "map_layers_title": "Layers",
    "fold_more": "See everything",
    "fold_less": "See less",
    "layers_basemap": "Background image of the map",
    "layers_loading": "Loading layer…",
    "layers_spot_hint": "Coverage and date check: Forest tab.",
    "layers_car_wms": "CAR properties (WMS)",
    "layers_car_wms_note": "Appears from zoom 8 onward.",
    "layers_biomes": "Biomes and domains (IBGE)",
    "layers_biomes_note": (
        "Approximate boundaries (~1 km) — orientation only, does not "
        "decide a specific property's biome."
    ),
    "layers_terras_indigenas": "Indigenous lands (Funai)",
    "layers_unidades_conservacao": "Conservation units (ICMBio)",
    "layers_territorios_labels": "Territory names",
    "layers_territorios_note": (
        "Approximate boundaries (~200 m) — orientation only, does not decide "
        "whether a property falls inside an indigenous land or a conservation "
        "unit. Names appear from zoom 8 onward."
    ),
    "sidebar_hide_aria": "Hide panel",
    "sidebar_show_aria": "Show panel",
    "sheet_handle_aria": "Resize panel — drag or use the arrow keys",
    "results_resize_aria": "Resize the results panel",
    "results_resize_label": "Resize",
    "results_resize_hint": "Cycles the panel's height between compact, half, and expanded.",
    "mobile_options_toggle": "Search options",
    "mobile_panel_toggle": "Data & options",
    "mobile_cadastro_zonas_toggle": "Registration & zones",

    # --- runtime errors --------------------------------------------------- #
    "erro_fora_brasil": (
        "This point is outside the Brazilian territory covered by CAR."
    ),
    "erro_lugar_nao_encontrado": (
        "No place found for “{query}”. Try a municipality, a "
        "coordinate, or a CAR code."
    ),
    "erro_zonas": "Could not build the zones: {detail}",
    "erro_camada_aba": "Could not load this tab's map layer.",
    "erro_camadas_comparacao": "Could not load the comparison layers.",
    "erro_camadas_comparacao_spot": (
        "Could not load the comparison layers. SPOT may require "
        "CS_SPOT_ENABLED=true."
    ),
    "erro_basemap": (
        "Could not load the '{name}' layer. It may require a licence this "
        "installation does not have (CS_SPOT_ENABLED)."
    ),
    "erro_transicao": "Could not compute the transition: {detail}",
    "erro_transicoes_multi": "Could not compute the transitions: {detail}",
    "erro_transicao_dados_insuficientes": (
        "Not enough transition data for the diagram."
    ),
    "erro_trajetoria_mapbiomas": (
        "Could not compute the MapBiomas trajectory: {detail}"
    ),
    "erro_mapbiomas_sem_classes": (
        "The MapBiomas query returned no classes for this geometry."
    ),
    "erro_perda_florestal": "Could not compute forest loss: {detail}",
    "erro_biomassa": "Could not compute biomass: {detail}",
    "erro_paisagem": "Could not compute landscape metrics: {detail}",
    "erro_connectivity": "Could not compute connectivity: {detail}",
    "erro_fogo": "Could not compute fire analysis: {detail}",
    "erro_spot_cobertura": "Could not check SPOT coverage: {detail}",
    "erro_comparacao_ibge": "Could not compute the comparison: {detail}",

    # --- Fire tab (components/fogo.py) -------------------------------------- #
    "fogo_intro": (
        "Fire history analysis (% of years with detected fire), fire frequency, "
        "and year of last fire occurrence."
    ),
    "fogo_col_ano": "Year",
    "fogo_col_cicatrizes": "Fire scars (%)",
    "fogo_col_frequencia": "Frequency",
    "fogo_historio_anos": "Years with fire",
    "fogo_frequencia_ocorrencias": "Frequency (occurrences)",
    "fogo_ultima_queimada": "Last fire",
    "fogo_attribution": "MapBiomas Fire Collection 5 (CC BY-SA 4.0) · 30 m scale · Landsat classification (NBR) with deep learning.",

    # --- export dialog (components/exports.py) ------------------------------ #
    "download_button": "Download data",
    "share_image_title": "Image to share",
    "share_image_desc": "The main sentence, the numbers then and now, and a map of the region. The image does not identify the place unless you choose so here.",
    "share_image_named": "Include the property code, boundary and link",
    "share_image_phone": "For a phone",
    "share_image_link": "Wide image",
    "share_image_map": "Map only",
    "share_image_wait": "Making the image. It takes a few seconds…",
    "share_image_failed": "The image could not be made. Try again.",
    "export_dialog_title": "Download data",
    "export_dialog_desc": (
        "A spreadsheet with everything already computed for this property, "
        "or a laid-out report (PDF or HTML)."
    ),
    "export_choose_imovel_first": "Select a property first.",
    "export_stage_waiting": "Waiting for the MapBiomas trajectory to finish…",
    "export_stage_building": "Building the file…",
    "export_workbook_failed": "Failed to build the spreadsheet: {exc}",
    "export_report_failed": "Failed to build the report: {exc}",
    "download_workbook_button": "Download spreadsheet (.ods)",
    "download_workbook_hint": "Select a property on the map or search to enable this.",
    "workbook_desc": (
        "A spreadsheet with land cover per zone and year, forest loss, "
        "biomass, transitions and fire already computed, the IBGE "
        "validation (if computed), the MapBiomas class dictionary, and a "
        "metadata tab with the provenance of every query."
    ),
    "check_gbif_label": "Species (GBIF)",
    "check_gbif_detail": (
        "Includes the per-zone species tables (GBIF) in the spreadsheet "
        "and the report below. Off by default — the species list can be "
        "large, and needs the GBIF tab calculated first."
    ),
    # --- the laid-out report (doc/13 §7; shared anatomy doc/13 §2.9) ------- #
    "report_section_title": "Report",
    "report_section_desc": (
        "A laid-out document: identification, the CAR notice, maps, charts "
        "and tables with short explanations. Language: the interface's. "
        "Tabs not yet calculated are listed as «not run»."
    ),
    "report_check_maps_label": "Maps",
    "report_check_maps_detail": (
        "Sentinel-2, MapBiomas, Hansen and — where covered — SPOT 2008, with "
        "the declared boundary and the rings."
    ),
    "report_check_figures_label": "Charts",
    "report_check_figures_detail": (
        "The same charts as on screen, for the active zone, rendered by the "
        "browser."
    ),
    "report_check_tables_label": "Summary tables",
    "report_check_tables_detail": (
        "One table per section, with the numbers quoted in the text."
    ),
    "report_check_appendix_label": "Appendix",
    "report_check_appendix_detail": (
        "Full land-cover and fire tables per zone (several pages)."
    ),
    "report_pdf_button": "Download PDF",
    "report_html_button": "HTML",
    "report_stage_charts": "Charts {got}/{total}…",
    "report_stage_maps": "Maps: querying Earth Engine…",
    "report_stage_building": "Building the report…",
    "report_reason_no_property": "Select a property first.",
    "report_reason_busy": "A report is already being built.",
    "report_reason_history": "Wait for the MapBiomas trajectory to finish.",
    "export_close_button": "Close",

    # --- per-chart/per-table export icons (components/export_widgets.py) --- #
    "export_chart_aria": "Download this chart (PNG)",
    "export_table_aria": "Download this table (CSV)",
    "export_chart_label": "Export figure",
    "export_table_label": "Export table",

    # --- /recuperar (pages/recuperar.py) --- #
    "go_to_recover": "Restore",
    "go_to_analysis": "Back to the analysis",
    "rec_title": "Restoring native vegetation",
    "rec_notice": "Our own estimate, made from satellite maps. It does not replace the environmental agency, a field visit or a technician's report.",
    "rec_back": "See the full analysis of this property",
    "rec_choose": "Click a property on the map or use the search.",
    "rec_busy": "Dividing the property into squares…",
    "rec_large": "This area is too large for the squares, even the 25-hectare ones.",
    "rec_failed": "The calculation did not work this time.",
    "rec_retry": "Try again",
    "rec_h_native": "What is there today",
    "rec_native": "{ha} ha of native vegetation in {y}: {p}% of the area.",
    "rec_native_2008": "In {y} it was {ha} ha: {p}% of the area.",
    "rec_small": "Below 20 ha, 1-hectare squares give only a general idea.",
    "rec_square": "This is a reference square, not a property, so we do not compare it with the legal reserve.",
    "rec_h_reserve": "Compared with the legal reserve",
    "rec_usual": "Usual percentage in this place: {p}%.",
    "rec_why_out": "Outside the Legal Amazon, the law asks for 20% in every biome.",
    "rec_why_amazon": "It is in the Legal Amazon, where the percentage depends on the original vegetation: 80% in forest, 35% in cerrado, 20% in grassland. On IBGE's map, this place has: {v}.",
    "rec_why_mixed": "Where the vegetation is a transition, we follow the biome of the place ({b}).",
    "rec_veg_forest": "forest",
    "rec_veg_cerrado": "cerrado",
    "rec_veg_grassland": "grassland",
    "rec_veg_mixed": "transition",
    "rec_veg_other": "other vegetation",
    "rec_above": "That is {g} ha more than {p}% of the area ({t} ha).",
    "rec_below": "That is {g} ha less than {p}% of the area ({t} ha).",
    "rec_other_cases": "Compare with another percentage",
    "rec_other_note": "These are less common cases. The state environmental agency sets the percentage of a property.",
    "rec_ask": "What can change this",
    "rec_ask_1": "In some Amazon municipalities and states, the law allows 80% to go down to as little as 50%.",
    "rec_ask_2": "Land cleared under the law of its time may not have to be restored.",
    "rec_ask_3": "The fiscal modules are today's, in the CAR. The law looks at the property's size on 22 July 2008.",
    "rec_ask_4": "Compensation in another property, or a reserve shared with neighbours, does not appear here.",
    "rec_h_order": "Where to start",
    "rec_order_big": "We use squares larger than 1 ha because the area is large. River and spring strips are measured by their exact area, but the colour fills the whole square, so the river colour covers more than the strip and the sum differs more from the total.",
    "rec_order_note": "Each square on the map is {s} ha. The colours show the suggested order: riversides and springs first, then what was cleared after 2008, what joins two patches of vegetation, then what already touches one. A square counts as native when half of it or more is native vegetation, so the sum differs a little from the total.",
    "rec_col_kind": "Squares",
    "rec_col_squares": "How many",
    "rec_col_ha": "Area (ha)",
    "rec_kind_native": "Native vegetation",
    "rec_kind_river": "1st: riverside and spring",
    "rec_kind_link": "3rd: join patches",
    "rec_kind_edge": "4th: touching vegetation",
    "rec_kind_use": "Other uses",
    "rec_h_protect": "Areas to protect",
    "rec_strip": "To protect: 30 m on each side of rivers and 50 m around springs. That is {s} ha, of which {o} ha without native vegetation.",
    "rec_rivers": "Rivers: {k} km mapped in the property.",
    "rec_springs": "Springs: {n} mapped in the property. They are the blue dots on the map.",
    "rec_springs_one": "Springs: one mapped in the property. It is the blue dot on the map.",
    "rec_springs_none": "Springs: none mapped in the property. Only a field visit can confirm.",
    "rec_springs_failed": "Springs: the file did not open. They are left out of this calculation.",
    "rec_rivers_none": "Rivers: IBGE's map shows none in the property. There may be small streams.",
    "rec_rivers_failed": "Rivers: IBGE's river service did not answer. Riversides are left out of this calculation.",
    "rec_steep": "Slopes: {a} ha above 45° and {b} ha between 25° and 45°.",
    "rec_protect_note": "{s}Small streams may be missing. Springs were marked from satellite and relief, without a visit. Their place is approximate and must be checked in the field. Wide rivers need wider strips. The relief includes the tree tops, so the edge of a forest can look like a slope.",
    "rec_h_steps": "Ten years, in five steps",
    "rec_steps_below": "What was already missing in 2008 follows the law's minimum rhythm: a tenth every 2 years, in up to 20 years. What was cleared later and the river and spring strips fit whole in these ten years. The exact deadline comes from the state's programme.",
    "rec_steps_above": "No vegetation is missing to the reference. These steps only cover riversides, springs and the links between patches of vegetation.",
    "rec_col_years": "When",
    "rec_col_what": "Where",
    "rec_years": "Years {a} and {b}",
    "rec_h_cra": "Environmental Reserve Quota (CRA)",
    "rec_cra_above": "The vegetation above the percentage can be studied for CRA.",
    "rec_cra_below": "With this percentage, there is no vegetation above it to study as CRA.",
    "rec_cra_1": "Each quota is 1 hectare of native vegetation, standing or recovering.",
    "rec_cra_2": "It compensates the reserve of another property in the same biome.",
    "rec_cra_3": "It needs the CAR, the property's registry certificate and a report from the environmental agency, which decides.",
    "rec_h_sources": "Where the data come from",
    "rec_sources": "Vegetation: MapBiomas Collection 11 (2025 and 2008), 30 m. Original vegetation and biomes: IBGE, 1:250,000. Rivers: IBGE, the most detailed map of each state. Springs: FBDS, 1:25,000, images of 2013 to 2023. Species: GBIF; native plants: Flora e Funga do Brasil (CC BY 4.0). Relief: Copernicus GLO-30, 30 m. Property boundary: CAR, declared by whoever registered it.",
    "rec_law": "Law 12.651/2012, the Forest Code (in Portuguese)",
    "rec_rivers_scale": "The river map is at 1:{s},000. ",
    "rec_h_species": "Plants and animals nearby",
    "rec_sp_busy": "Looking for records nearby…",
    "rec_sp_failed": "The species service did not answer.",
    "rec_sp_where": "Records up to {k} km from the property. Plants are only those the official Brazilian list gives as native to {u} and to the {b} biome.",
    "rec_sp_open": "The {b} biome has much open vegetation, with grasses and shrubs. Where the original vegetation was grassland, planting trees is not restoring it.",
    "rec_sp_none": "We found no records of native plants nearby. That shows a lack of visits, not a lack of plants.",
    "rec_sp_tree": "Trees and palms",
    "rec_sp_small": "Shrubs, grasses and herbs",
    "rec_sp_animals": "Animals that eat fruit and spread seeds",
    "rec_sp_animals_note": "Joining patches of vegetation helps these animals move, and they help the forest come back.",
    "rec_sp_note": "One plant of each genus, among the most recorded. It is a starting point for talking to a technician or a nursery, not a planting list.",
    "rec_sp_col_name": "Species",
    "rec_sp_col_records": "Records",
    "rec_pdf_busy": "Making the file…",
    "rec_pdf_failed": "The file could not be made. Try again.",
    "rec_pdf_map": "The property in {s} ha squares, with the suggested order",
    "rec_pdf_boundary": "Property boundary",
    "rec_pdf_spring": "Mapped spring",
    "rec_pdf_cap_squares": "{s} ha squares, by kind",
    "rec_pdf_cap_steps": "Area to restore in each step",
    "rec_pdf_common": "Portuguese name",
    "rec_pdf_chosen": "In this report the comparison uses another percentage, chosen on the page: {p}.",
    "rec_change": "Since 2008, {a} ha of native vegetation were cleared and {b} ha grew back.",
    "rec_ref_small": "The property has {m} fiscal modules and, in 2008, had less than the percentage. Up to 4 modules, the law takes as reserve the vegetation that existed on 22 July 2008: {t} ha.",
    "rec_ref_small_no": "The property has {m} fiscal modules, but in 2008 it was already above the percentage. So the percentage applies: {t} ha.",
    "rec_col_date": "Area (ha)",
    "rec_col_then": "2008",
    "rec_col_now": "Today",
    "rec_row_native": "Native vegetation",
    "rec_row_ref": "Reference",
    "rec_row_missing": "Missing to the reference",
    "rec_missing": "Today {g} ha are missing to reach the reference.",
    "rec_missing_2008": "{g} ha were already missing in 2008.",
    "rec_missing_after": "{g} ha come from what was cleared after 2008.",
    "rec_missing_none": "Today no vegetation is missing compared with 2008.",
    "rec_law_2008": "What was already missing in 2008 can be restored in up to 20 years, grow back by itself or be compensated in another property (art. 66).",
    "rec_law_after": "If the clearing after 2008 had no permit, the law asks to stop the use and start restoring soon (art. 17). The satellite does not show permits.",
    "rec_ask_5": "The 2008 map is one for the whole year. It does not separate before and after 22 July.",
    "rec_ask_6": "In properties of up to 4 modules, the river and spring strips to restore have a limit: 10% of the area up to 2 modules and 20% up to 4 (art. 61-B).",
    "rec_kind_recent": "2nd: cleared after 2008",
    "rec_strip_2008": "Where the land was already farmed in 2008, the law asks for narrower strips: {w} by rivers and {q} m around springs (art. 61-A). That makes {x} ha to restore: {a} ha cleared after 2008 and {b} ha of earlier use.",
    "rec_strip_state": "20 to 100 m, as the state decides (we count 20 m),",
    "rec_springs_unknown": "Springs: this municipality is not in our file yet. They were left out of this count.",
    "rec_pdf_cap_dates": "Native vegetation in 2008 and today",
    "rec_lay_squares": "Squares",
    "rec_lay_show_squares": "Show the squares",
    "rec_lay_opacity": "Strength of the squares",
    "rec_lay_springs": "Springs",
    "rec_lay_images": "Image behind the squares",
    "rec_lay_near": "Only shown near the property. If it disappears, zoom in.",
    "rec_lay_image_opacity": "Strength of the image",
    "rec_img_none": "Only the background map",
    "rec_img_spot": "SPOT 2008",
    "rec_img_spot_nir": "SPOT 2008, vegetation in red",
    "rec_img_landsat": "Landsat, up to 22 July 2008",
    "rec_img_sentinel": "Sentinel-2, recent cloudless day",
    "rec_img_cover_2008": "MapBiomas 2008",
    "rec_img_cover_now": "MapBiomas 2025",
    "rec_img_loss": "Tree loss since 2009 (Hansen)",
    "rec_img_spot_text": "Photos from {a} to {b}. They cover {p}% of the property.",
    "rec_img_cover": "Classes inside the property, largest first:",
    "rec_img_loss_note": "Hansen measures trees, planted ones too. It is not the same as native vegetation.",
    "rec_img_loss_red": "Loss, 2009 to 2025",
    "rec_img_loss_green": "Gain, 2000 to 2012",
    "rec_img_empty_spot": "SPOT 2008 does not cover this place. It only has forest areas.",
    "rec_img_empty": "We found no cloudless day for this property.",
    "rec_img_failed": "The image did not open. Choose it again.",
    "rec_img_spot_day": "Photo of {a}. It covers {p}% of the property.",
    "rec_img_spot_after": "Note: there are photos from after 22 July 2008.",
}
