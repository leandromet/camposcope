"""Portuguese — canonical key set. Every other language falls back to this.

Values are the exact strings the UI already showed before this table existed
— PT text moved here verbatim from each component, not rewritten, so porting
a component to ``AppState.tr`` never changes what a Portuguese-reading user
sees.
"""

from __future__ import annotations

TRANSLATIONS_PT: dict[str, str] = {
    "region_usa": "EUA",
    "region_canada": "Canadá",
    "region_brazil": "Brasil",
    "go_to_usa": "Ir para os EUA",
    "go_to_brazil": "Ir para o Brasil",
    # --- header --------------------------------------------------------- #
    "app_name": "Camposcope - Earth Engine para o CAR",
    "go_to_canada": "Ir para o Canadá",
    "start_hint": "Clique em algum local do Brasil para começar",
    "clear_property": "Limpar o imóvel",
    "link_place_hint": "Clique em um imóvel perto do marcador",
    "address_notice": (
        "O endereço desta página agora identifica este imóvel. "
        "Quem o tiver pode ver esta análise."
    ),

    # --- search panel (components/search.py) ---------------------------- #
    "search_title": "Busca",
    "search_clear": "Limpar a busca",
    "chart_aria": "Gráfico. Os números principais estão na tabela desta aba.",
    "language_label": "Idioma",
    "search_placeholder": "código CAR, CEP, endereço, coordenada, município…",
    "search_read_as": "lido como:",
    "search_button": "Buscar",
    "search_button_busy": "Buscando…",
    "search_municipios_heading": "Municípios",
    "search_territorios_heading": "Terras indígenas e unidades de conservação",
    "search_territorios_note": (
        "Um território apenas enquadra o mapa e liga a camada correspondente. "
        "Clique sobre um imóvel para analisá-lo."
    ),
    "search_places_heading": "Lugares e endereços",
    "search_places_note": (
        "Um lugar apenas enquadra o mapa. Clique sobre um imóvel para "
        "analisá-lo."
    ),
    "search_places_attribution": (
        "Busca de lugares © colaboradores do OpenStreetMap (ODbL)"
    ),
    "search_candidates_note": "Este ponto tem mais de um cadastro. Abrimos o maior; você pode trocar:",
    "candidates_open": "aberto agora",
    "echo_codigo": "código CAR",
    "echo_coordenada": "coordenada",
    "echo_municipio": "município",
    "echo_territorio": "território",
    "echo_lugar": "lugar",
    "echo_cep": "CEP",
    "search_as_place": "Buscar como endereço ou lugar",
    "search_place_hint": "clique no imóvel no mapa para analisá-lo",
    "precision_endereco": "endereço",
    "precision_rua": "rua",
    "precision_cep": "CEP",
    "precision_bairro": "bairro",
    "precision_cidade": "cidade",
    "precision_regiao": "região",
    "precision_lugar": "lugar",
    "erro_cep_nao_encontrado": (
        "CEP {cep} não encontrado. Tente o endereço ou o nome do município."
    ),

    # --- quick start (components/quickstart.py) ------------------------- #
    "qs_title": "Comece em 30 segundos",
    "qs_step1_lead": "Busque",
    "qs_step1_body": (
        "um código CAR, CEP, endereço, coordenada, município ou terra "
        "indígena — ou simplesmente navegue pelo mapa."
    ),
    "qs_step2_lead": "Clique em um imóvel",
    "qs_step2_body": (
        "para selecioná-lo. Se houver mais de um, abre o maior, e você pode trocar."
    ),
    "qs_step3_lead": "Leia os resultados",
    "qs_step3_body": (
        "no painel do mapa: cobertura do solo desde 1985, perda de floresta, "
        "biomassa e fogo."
    ),
    "qs_step4_lead": "Exporte",
    "qs_step4_body": "um relatório PDF ou os dados, pelo botão Exportar.",
    "qs_more": (
        "Há muito mais: anéis de entorno, comparação entre anos, validação "
        "com imagens de 2008 e registros de espécies."
    ),
    "qs_got_it": "Entendi",
    "qs_full_howto": "Ver o guia completo",
    "qs_close_aria": "Fechar o início rápido",

    # --- full how-to (components/help.py) ------------------------------- #
    "help_trigger": "Como usar",
    "help_demo_link": "Prefere ver funcionando? Abra a demonstração passo a passo, com um imóvel real →",
    "help_dialog_title": "Como usar o Camposcope",
    "help_dialog_desc": (
        "Do imóvel rural à análise da sua paisagem — e o que esta página não "
        "pode afirmar."
    ),
    "help_step1_title": "Encontre o lugar",
    "help_step1_body": (
        "A busca aceita código CAR, CEP, endereço, coordenada (decimal, graus-"
        "minutos-segundos ou um link do Google Maps), município, terra "
        "indígena ou unidade de conservação. Antes de agir, ela mostra como "
        "leu o texto («lido como»). Quando um nome é também município, use "
        "«Buscar como endereço ou lugar». Um lugar apenas enquadra o mapa e "
        "marca um alfinete azul — não seleciona imóvel."
    ),
    "help_step2_title": "Selecione um imóvel",
    "help_step2_body": (
        "Clique no mapa. Se mais de um registro cobre o ponto — sobreposições "
        "são comuns no CAR —, abre o maior, e um aviso no mapa oferece os "
        "outros. Cadastros cancelados ou retificados não aparecem. Fora de qualquer imóvel, a análise usa um quadrado de "
        "referência de 500 ha. Ao escolher um município, a lista dos seus "
        "imóveis aparece no painel."
    ),
    "help_step3_title": "Leia a ficha cadastral",
    "help_step3_body": (
        "Condição, status e área declarada aparecem exatamente como no SICAR. "
        "O CAR é autodeclaratório: o Camposcope não emite parecer de "
        "conformidade nem classifica o imóvel."
    ),
    "help_step4_title": "Escolha a zona",
    "help_step4_body": (
        "O imóvel e três anéis — 500 m, 2 km e 5 km — medidos para fora do "
        "limite declarado. Os gráficos mostram a zona ativa; troque-a para "
        "comparar o imóvel com o seu entorno."
    ),
    "help_step5_title": "Percorra as abas de resultados",
    "help_step5_body": (
        "Cobertura (MapBiomas desde 1985), Transições entre dois anos, "
        "Floresta (perda Hansen até 2008, de 2008 ao registro e depois), "
        "Biomassa, Paisagem, Fogo, Validação e GBIF. O mapa mostra a camada "
        "da aba ativa, com sua própria legenda."
    ),
    "help_step6_title": "Ligue as camadas de referência",
    "help_step6_body": (
        "No painel Camadas: mapa base, biomas, terras indígenas e unidades de "
        "conservação."
    ),
    "help_step7_title": "Exporte e compartilhe",
    "help_step7_body": (
        "«Exportar» gera um relatório PDF ou HTML e as planilhas de dados; "
        "cada gráfico baixa como PNG e cada tabela como CSV, pelo ícone ao "
        "lado. Para compartilhar um imóvel, use «Copiar link» no "
        "mapa."
    ),
    "help_step8_title": "Cite",
    "help_step8_body": (
        "«Como citar» no cabeçalho traz a referência do aplicativo e de cada "
        "conjunto de dados."
    ),
    "help_show_quickstart": "Mostrar o início rápido de novo",
    "help_close": "Fechar",
    "municipio_browser_title": "Imóveis no município",
    "municipio_browser_total": "registros",
    "municipio_browser_prev": "‹ anterior",
    "municipio_browser_next": "próxima ›",

    # --- cadastral card (components/cadastro.py) ------------------------ #
    "cadastro_title": "Imóvel",
    "cadastro_codigo": "Código",
    "cadastro_municipio": "Município",
    "cadastro_area_declarada": "Área declarada",
    "cadastro_area_utm": "Área do desenho, em UTM fuso",
    "cadastro_area_local": "Área do desenho, no sistema local",
    "cadastro_area_note": (
        "A área em UTM é a que se compara com a declarada. O sistema local é o método que o Incra "
        "exige no georreferenciamento: se a terra é certificada, essa área pode ser a mais próxima da matrícula."
    ),
    "cadastro_area_disagreement_prefix": (
        "A área declarada e a área do desenho em UTM diferem em"
    ),
    "cadastro_area_disagreement_suffix": "Ambas são exibidas como estão.",
    "cadastro_modulos_fiscais": "Módulos fiscais",
    "cadastro_tipo": "Tipo",
    "cadastro_status": "Status",
    "cadastro_condicao": "Condição",
    "cadastro_registrado_em": "Registrado em",
    "cadastro_atualizado_em": "Atualizado em",
    "cadastro_nao_informada": "não informada",
    "cadastro_sobreposicoes": "Sobreposições com outros registros",
    "cadastro_details_toggle": "Detalhes do cadastro",
    "zonas_title": "Zonas",
    "zonas_note": "Anéis medidos a partir da divisa do imóvel, não do meio dele.",

    # --- synthetic 500 ha fallback card (components/cadastro.py) -------- #
    "square_area": "Área do quadrado",
    "square_title": "Área de análise",
    "square_note": (
        "Nenhum registro CAR neste ponto — este é um quadrado sintético de "
        "500 ha centrado onde você clicou, para que as abas de cobertura, "
        "floresta, biomassa e fogo ainda tenham algo para analisar."
    ),
    "square_offline_note": (
        "O serviço do CAR não respondeu. Mostramos um quadrado de 500 ha em volta do ponto, "
        "não um imóvel: pode haver um cadastro aqui."
    ),
    "square_offline_retry": "Perguntar ao CAR de novo",
    "square_coordinate": "Ponto central",
    "square_disclosure": (
        "Este limite não é um registro do CAR nem registro oficial de qualquer tipo — é um "
        "quadrado de tamanho fixo desenhado ao redor de uma coordenada, "
        "para manter a análise possível mesmo sem cadastro."
    ),

    # --- results: shared (components/results.py) ------------------------ #
    "calcular": "Calcular",
    "calculando": "Calculando…",
    "map_layer_note": (
        "A camada correspondente aparece no mapa — use a legenda no canto do "
        "mapa para ligar/desligar ou trocar o ano."
    ),
    "tab_cobertura": "Cobertura",
    "tab_cobertura_hint": (
        "Histórico de uso e cobertura da terra, 1985–2025, por classe "
        "MapBiomas — a mesma série do gráfico principal."
    ),
    "tab_transicoes": "Transições",
    "tab_transicoes_hint": (
        "Para onde uma classe foi entre dois anos escolhidos — o que virou "
        "pasto, o que regenerou, etc."
    ),
    "tab_floresta": "Floresta",
    "tab_floresta_hint": (
        "Perda de floresta (Hansen), dividida em três períodos relativos a "
        "2008 e ao registro do CAR do imóvel."
    ),
    "tab_biomassa": "Biomassa",
    "tab_biomassa_hint": (
        "Biomassa acima do solo (ESA CCI) ao longo do tempo, para a área "
        "selecionada."
    ),
    "tab_paisagem": "Paisagem",
    "tab_paisagem_hint": (
        "Métricas de fragmentação da vegetação natural — número de "
        "manchas, borda, tamanho efetivo de malha — para o imóvel e suas "
        "zonas."
    ),
    "tab_fogo": "Fogo",
    "tab_fogo_hint": "Histórico de cicatrizes de queimadas na área selecionada.",
    "tab_validacao": "Validação",
    "tab_validacao_hint": (
        "Confronta a classificação do MapBiomas com imagens SPOT 2008 ou "
        "com o mapa de vegetação do IBGE, para checar a classificação em "
        "2008."
    ),
    "tab_gbif": "GBIF",
    "tab_gbif_hint": (
        "Ocorrências de espécies registradas na região — observações, "
        "espécimes de coleção e outras fontes agregadas pela rede mundial "
        "de biodiversidade (GBIF)."
    ),
    "gbif_zoom_note": (
        "No mapa: aproxime (zoom 10 ou mais) para ver os pontos de "
        "ocorrência — em zoom de país, uma única vista pode conter dezenas "
        "de milhares de registros. \"Calcular\" busca algo diferente: a "
        "contagem exata de espécies em cada zona, sem esse limite de zoom."
    ),
    "gbif_attribution": "GBIF.org — Global Biodiversity Information Facility",
    "gbif_col_species": "Espécie",
    "gbif_col_records": "Registros",
    "gbif_records_word": "registros",
    "gbif_species_word": "espécies",
    "gbif_zone_empty": "Nenhuma espécie registrada nesta zona.",
    "gbif_empty": (
        "Ainda sem resultado. Clique em Calcular para buscar as espécies "
        "já registradas no GBIF em cada zona ao redor do imóvel."
    ),
    "gbif_cumulative_note": (
        "É uma consulta agregada — conta os registros sem baixá-los. Os "
        "totais de cada zona abaixo são cumulativos: a zona \"2 km – 5 "
        "km\" já inclui tudo que está no imóvel e nos anéis mais internos, "
        "não apenas o que está exclusivamente entre 2 e 5 km."
    ),
    "gbif_export_ods_hint": (
        "Planilha ODS: uma aba de metadados (imóvel, ressalvas e licenças) "
        "e uma aba por zona, com as espécies e seus registros."
    ),
    "gbif_export_csv_hint": (
        "CSV único com todas as zonas (zona, espécie, registros, % da "
        "zona). Sem os metadados — as ressalvas da planilha valem igual."
    ),
    "gbif_export_nothing": "Calcule as espécies antes de exportar.",

    # --- Cobertura tab ---------------------------------------------------- #
    "cover_detail": "Classes na tabela e no gráfico",
    "cover_simple": "Simples",
    "cover_full": "Completa",
    "then_now_title": "Antes e agora, em % da área mostrada",
    "see_numbers": "Ver os números",
    "then_now_caption": "Parte da área mostrada e hectares, no começo e no fim da série",
    "then_now_change": "Diferença em pontos",
    "scene_title": "Imagem de um dia sem nuvens",
    "scene_clearest": "Dia mais limpo",
    "scene_pair": "Antes e depois",
    "scene_running": "Procurando dias sem nuvens…",
    "scene_none": "Nenhum dia sem nuvens foi encontrado nos últimos três anos.",
    "scene_no_pair": "Não há imagem antiga sem nuvens na mesma época do ano. O mapa mostra só a recente.",
    "scene_failed": "A busca de imagens falhou. Tente de novo.",
    "scene_hint": "Um dia real, escolhido por ter menos nuvem e sombra no imóvel e nos 500 m em volta. Antes e depois são da mesma época do ano.",
    "scene_snow": "com neve",
    "scene_hide": "Tirar a imagem do mapa",
    "tab_calor": "Calor",
    "tab_calor_hint": "Temperatura da superfície do chão, de dia e de noite, desde 2003.",
    "heat_what": "Temperatura da superfície do chão, medida por satélite. Não é a temperatura do ar: ao sol, o chão nu fica muito mais quente que o ar.",
    "heat_run": "Calcular o calor do chão",
    "heat_failed": "Não foi possível ler os dados de temperatura. Tente de novo.",
    "heat_too_small": "Cada medida cobre cerca de 1 km. O imóvel é pequeno demais para uma medida só dele, por isso mostramos apenas o entorno de 5 km.",
    "heat_caption": "Média do ano, em °C, da superfície do chão. O traço indica ano com nuvem demais.",
    "heat_day_property": "Dia, área",
    "heat_day_around": "Dia, entorno",
    "heat_night_property": "Noite, área",
    "heat_night_around": "Noite, entorno",
    "heat_source": "MODIS Aqua MYD11A2 v6.1 (NASA) · células de cerca de 1 km · médias de oito dias com céu limpo, com erro de até 2 °C · as células na divisa ficam de fora.",
    "cobertura_ano": "Ano",
    "cobertura_classe": "Classe",
    "cobertura_hectares": "hectares",
    "cobertura_percentual": "percentual",
    "cobertura_degraded": (
        "Resultado calculado em resolução reduzida após uma falha temporária "
        "do Earth Engine."
    ),
    "cobertura_running": "Calculando trajetória MapBiomas…",
    "cobertura_empty": "Selecione um imóvel para ver a trajetória de uso da terra.",
    "cobertura_attribution": (
        "MapBiomas Coleção 11 (CC BY-SA 4.0) · escala 30 m · reduceRegions "
        "em lote por zona."
    ),

    # --- Floresta tab ----------------------------------------------------- #
    "floresta_intro": (
        "Perda de cobertura florestal por período: até 2008 (data de corte "
        "do Código Florestal), de 2008 até o registro no CAR, e depois do "
        "registro. Ganho é uma camada única, sem data (2000–2012), nunca "
        "somado à perda."
    ),
    "floresta_ate_2008": "Até 2008",
    "floresta_2008_ate_registro": "2008 até o registro",
    "floresta_depois_registro": "Depois do registro",
    "floresta_ganho_sem_data": "Ganho (sem data)",
    "floresta_col_ano": "Ano",
    "floresta_col_perda": "Perda (ha)",
    "floresta_col_periodo": "Período",
    "floresta_attribution": "Hansen/UMD/Google/USGS/NASA — Global Forest Change · escala 30 m.",

    # --- Biomassa tab ------------------------------------------------------ #
    "biomassa_intro": (
        "Biomassa acima do solo, em dez anos de referência: 2007, 2010 e "
        "anual a partir de 2015. O intervalo entre eles é uma lacuna real da fonte, não um "
        "dado ausente — não interpolado."
    ),
    "biomassa_col_ano": "Ano",
    "biomassa_col_mg_ha": "Mg/ha",
    "biomassa_col_total_mg": "Total (Mg)",
    "biomassa_attribution": "ESA CCI Biomass v6.0 — Santoro & Cartus (2025) · escala 100 m.",

    # --- Paisagem tab ------------------------------------------------------ #
    "paisagem_ano": "Ano",
    "paisagem_col_zona": "Zona",
    "paisagem_col_area": "Área (ha)",
    "paisagem_col_fragmentos": "Fragmentos",
    "paisagem_col_densidade": "Densidade",
    "paisagem_col_maior": "Maior fragmento (%)",
    "paisagem_col_borda": "Densidade de borda",
    "paisagem_col_meff": "Meff (ha)",
    "paisagem_col_shannon": "Shannon",
    "paisagem_col_simpson": "Simpson",
    "paisagem_col_evenness": "Equitabilidade",
    "paisagem_empty": "Métricas ainda não calculadas.",
    "paisagem_attribution": (
        "MapBiomas Coleção 11 — métricas de fragmentação (NP, PD, LPI, ED, "
        "Meff) por zona, escala 30 m."
    ),
    "connectivity_hint": (
        "Distância ao fragmento de floresta mais próximo — mais lento "
        "(vetorização + busca local), calculado só quando solicitado."
    ),
    "connectivity_run_button": "Calcular conectividade (mais lento)",
    "connectivity_empty": "Ainda não calculada — clique para rodar.",
    "connectivity_n_fragments": "Fragmentos",
    "connectivity_enn_mean": "Dist. média ao vizinho mais próx. (m)",
    "connectivity_enn_median": "Mediana (m)",
    "connectivity_degraded": (
        "Uma ou mais zonas tinham mais fragmentos de floresta do que o "
        "limite processado; a distância considerou apenas os primeiros "
        "retornados pelo Earth Engine, não a totalidade."
    ),

    # --- Fogo tab --------------------------------------------------------------- #
    "fogo_intro": (
        "Análise de histórico de fogo (% de anos com fogo detectado), frequência de "
        "ocorrências de queimadas e ano da última queimada."
    ),
    "fogo_col_ano": "Ano",
    "fogo_col_cicatrizes": "Cicatrizes (%)",
    "fogo_col_frequencia": "Frequência",
    "fogo_historio_anos": "Anos com fogo",
    "fogo_frequencia_ocorrencias": "Frequência (ocorrências)",
    "fogo_ultima_queimada": "Última queimada",
    "fogo_attribution": "MapBiomas Fogo Coleção 5 (CC BY-SA 4.0) · escala 30 m · classificação Landsat (NBR) com aprendizado profundo.",

    # --- Transições tab (components/sankey.py) ---------------------------- #
    "transicoes_intro": (
        "Transições de cobertura da terra pixel a pixel — a soja que virou "
        "floresta continua contada como soja em ambos os pontos da "
        "comparação."
    ),
    "transicoes_multi_stage_title": "Antes · registro do CAR · hoje",
    "transicoes_multi_stage_running": "Calculando transições…",
    "transicoes_de": "De",
    "transicoes_para": "Para",
    "transicoes_maiores": "Maiores transições",
    "transicoes_min_gap_note_prefix": "MapBiomas Coleção 11 · pares de anos com menos de",
    "transicoes_min_gap_note_suffix": (
        "anos de diferença são recusados — nesse intervalo, a maior parte "
        "das \"transições\" é ruído de classificação, não mudança real."
    ),

    # --- Validação tab (components/validacao.py) -------------------------- #
    "validacao_mode_spot": "SPOT × MapBiomas 2008",
    "validacao_mode_ibge": "IBGE × MapBiomas 2022",
    "validacao_spot_mosaic": "Mosaico SPOT",
    "validacao_spot_visual": "Visual",
    "validacao_spot_analytic": "Falsa-cor (NIR)",
    "validacao_spot_analytic_short": "Falsa-cor",
    "validacao_spot_note": (
        "Imagens SPOT de aproximadamente 2008 ao lado da classificação "
        "MapBiomas para o mesmo ano — a referência visual mais próxima da "
        "data de corte do Código Florestal (22/07/2008)."
    ),
    "validacao_no_verdict": "Não classifica área consolidada nem avalia regularidade.",
    "validacao_no_verdict_short": "Não classifica área consolidada.",
    "validacao_floresta": "Floresta",
    "validacao_natural": "Natural",
    "validacao_col_ibge": "IBGE (esquerda)",
    "validacao_col_mapbiomas": "MapBiomas (direita)",
    "validacao_ibge_intro": (
        "IBGE Vegetação (1:250.000, 2022) contra a classificação MapBiomas "
        "do mesmo ano, reduzidas a uma taxonomia comum de 6 grupos — os "
        "dois mapas não compartilham classes."
    ),
    "validacao_ibge_caveat": (
        "'Vegetação Secundária' do IBGE não tem equivalente direto no "
        "MapBiomas por definição; a tabela mostra o que o MapBiomas lê hoje "
        "nesses polígonos."
    ),
    "validacao_attribution": (
        "IBGE — Mapa de Vegetação do Brasil 1:250.000 (2022) · Google Brazil "
        "Forest Imagery Dataset 2008."
    ),

    # --- on-map legend (components/map_legend.py) -------------------------- #
    "legend_mapbiomas": "MapBiomas",
    "legend_title": "Legenda",
    "legend_layer_switch": "Mostrar a camada no mapa",
    "legend_collapse_aria": "Recolher a legenda",
    "legend_expand_aria": "Expandir a legenda",
    "legend_mapbiomas_palette": "Cores: paleta oficial MapBiomas",
    "legend_floresta_hansen": "Floresta — Hansen",
    "legend_hansen_since_2008": "desde 2008",
    "legend_hansen_since_registro": "desde o registro",
    "legend_perda": "Perda",
    "legend_ganho_sem_data": "Ganho (sem data)",
    "legend_spot_2008": "Imagem SPOT 2008",
    "legend_loading": "Carregando…",
    "legend_verifying": "Verificando…",
    "legend_verify_coverage": "Verificar cobertura",
    "legend_no_coverage": "Sem cobertura SPOT nesta zona.",
    "legend_spot_before_cutoff": "antes de 22/07/2008",
    "legend_biomassa_esa": "Biomassa — ESA CCI",
    "legend_paisagem_fragmentos": "Fragmentos da paisagem",
    "legend_fogo_frequencia": "Fogo — Frequência",
    "legend_fogo_ocorrencias": "ocorrências (1985–2025)",
    "legend_mapbiomas_comparacao": "MapBiomas — comparação",
    "legend_choose_years": "Escolha os anos na aba Transições.",
    "legend_drag_to_compare": "Arraste a barra no mapa para comparar.",
    "legend_gbif": "GBIF — Ocorrências",
    "legend_gbif_zoom_note": "Aproxime o mapa para ver os pontos.",
    "legend_choose_mode": "Escolha o modo na aba Validação.",
    "legend_run_calcular": "Clique em Calcular na aba Validação para ver as classes.",
    "legend_run_cobertura": "Rode a aba Cobertura (ano 2008) para ver as classes.",
    "legend_visual": "Visual",
    "legend_falsa_cor": "Falsa-cor",

    # --- layers panel (pages/index.py) -------------------------------------- #
    "layers_title": "Camadas",
    "candidates_close": "Fechar",
    "map_layers_title": "Camadas",
    "fold_more": "Ver tudo",
    "fold_less": "Ver menos",
    "layers_basemap": "Imagem de fundo do mapa",
    "layers_loading": "Carregando camada…",
    "layers_spot_hint": "Verificação de cobertura e datas: aba Floresta.",
    "layers_car_wms": "Imóveis do CAR (WMS)",
    "layers_car_wms_note": "Aparece a partir do zoom 8.",
    "layers_biomes": "Biomas e domínios (IBGE)",
    "layers_biomes_note": (
        "Limites aproximados (~1 km) — orientação, não decide o bioma de um "
        "imóvel específico."
    ),
    "layers_terras_indigenas": "Terras indígenas (Funai)",
    "layers_unidades_conservacao": "Unidades de conservação (ICMBio)",
    "layers_territorios_labels": "Nomes dos territórios",
    "layers_territorios_note": (
        "Limites aproximados (~200 m) — orientação, não decide se um imóvel "
        "está dentro de uma terra indígena ou unidade de conservação. Os nomes "
        "aparecem a partir do zoom 8."
    ),
    "sidebar_hide_aria": "Esconder painel",
    "sidebar_show_aria": "Mostrar painel",
    "sheet_handle_aria": "Redimensionar painel — arraste ou use as setas",
    "results_resize_aria": "Redimensionar o painel de resultados",
    "results_resize_label": "Redimensionar",
    "results_resize_hint": "Alterna a altura do painel entre compacto, médio e expandido.",
    "mobile_options_toggle": "Opções de busca",
    "mobile_panel_toggle": "Dados e opções",
    "mobile_cadastro_zonas_toggle": "Cadastro e zonas",

    # --- runtime errors (state/*.py — set from background event handlers,
    # not JSX, so they read through get_translations() directly rather
    # than the AppState.tr computed var) ------------------------------- #
    "erro_fora_brasil": (
        "Este ponto está fora do território brasileiro coberto pelo CAR."
    ),
    "erro_lugar_nao_encontrado": (
        "Nenhum lugar encontrado para “{query}”. Tente um "
        "município, uma coordenada ou um código CAR."
    ),
    "erro_zonas": "Não foi possível construir as zonas: {detail}",
    "erro_camada_aba": "Não foi possível carregar a camada desta aba no mapa.",
    "erro_camadas_comparacao": "Não foi possível carregar as camadas de comparação.",
    "erro_camadas_comparacao_spot": (
        "Não foi possível carregar as camadas de comparação. SPOT pode "
        "exigir CS_SPOT_ENABLED=true."
    ),
    "erro_basemap": (
        "Não foi possível carregar a camada '{name}'. Ela pode exigir uma "
        "licença que esta instalação não tem (CS_SPOT_ENABLED)."
    ),
    "erro_transicao": "Não foi possível calcular a transição: {detail}",
    "erro_transicoes_multi": "Não foi possível calcular as transições: {detail}",
    "erro_transicao_dados_insuficientes": (
        "Sem dados de transição suficientes para o diagrama."
    ),
    "erro_trajetoria_mapbiomas": (
        "Não foi possível calcular a trajetória MapBiomas: {detail}"
    ),
    "erro_mapbiomas_sem_classes": (
        "A consulta ao MapBiomas não retornou classes para esta geometria."
    ),
    "erro_perda_florestal": "Não foi possível calcular a perda florestal: {detail}",
    "erro_biomassa": "Não foi possível calcular a biomassa: {detail}",
    "erro_paisagem": "Não foi possível calcular as métricas de paisagem: {detail}",
    "erro_connectivity": "Não foi possível calcular a conectividade: {detail}",
    "erro_fogo": "Não foi possível calcular a análise de fogo: {detail}",
    "erro_spot_cobertura": "Não foi possível verificar a cobertura SPOT: {detail}",
    "erro_comparacao_ibge": "Não foi possível calcular a comparação: {detail}",

    # --- disclosure (constraint C4, config/sicar.py DISCLOSURE_PT mirror) -- #
    # Not read from here — AppState.disclosure reads config/sicar.py's own
    # DISCLOSURE_PT/DISCLOSURE_EN constants directly (one canonical legal
    # statement, not duplicated into this table).

    # --- citation dialog (components/citation.py) --------------------------- #
    # Already bilingual via its own rx.cond(lang==...) pairs; not migrated
    # here to avoid a second source of truth for the same strings.

    # --- export dialog (components/exports.py) ------------------------------ #
    "download_button": "Baixar dados",
    "share_image_title": "Imagem para compartilhar",
    "share_image_desc": "A frase principal, os números de antes e agora e um mapa da região. A imagem não identifica o lugar, a menos que você escolha isso aqui.",
    "share_image_named": "Incluir o código, o limite e o link do imóvel",
    "share_image_phone": "Para o celular",
    "share_image_link": "Imagem larga",
    "share_image_map": "Só o mapa",
    "share_image_wait": "Fazendo a imagem. Leva alguns segundos…",
    "share_image_failed": "Não foi possível fazer a imagem. Tente de novo.",
    "export_dialog_title": "Baixar dados",
    "export_dialog_desc": (
        "Uma planilha com tudo o que já foi calculado para este imóvel, ou um "
        "relatório diagramado (PDF ou HTML)."
    ),
    "export_choose_imovel_first": "Selecione um imóvel primeiro.",
    "export_stage_waiting": "Aguardando a trajetória MapBiomas terminar…",
    "export_stage_building": "Montando o arquivo…",
    "export_workbook_failed": "Falha ao gerar a planilha: {exc}",
    "export_report_failed": "Falha ao gerar o relatório: {exc}",
    "download_workbook_button": "Baixar planilha (.ods)",
    "download_workbook_hint": "Selecione um imóvel no mapa ou na busca para habilitar.",
    "workbook_desc": (
        "Uma planilha com a cobertura por zona e ano, a perda florestal, a "
        "biomassa, as transições e o fogo já calculados, a validação IBGE "
        "(se calculada), o dicionário de classes do MapBiomas e uma aba de "
        "metadados com a proveniência de cada consulta."
    ),
    "check_gbif_label": "Espécies (GBIF)",
    "check_gbif_detail": (
        "Inclui as tabelas de espécies por zona (GBIF) na planilha e no "
        "relatório abaixo. Desmarcado por padrão — a lista de espécies pode "
        "ser extensa e exige ter calculado a aba GBIF antes."
    ),
    # --- the laid-out report (doc/13 §7; shared anatomy doc/13 §2.9) ------- #
    "report_section_title": "Relatório",
    "report_section_desc": (
        "Um documento diagramado: identificação, aviso do CAR, mapas, "
        "gráficos e tabelas com explicações curtas. Idioma: o da interface. "
        "Abas não calculadas aparecem como «não calculado»."
    ),
    "report_check_maps_label": "Mapas",
    "report_check_maps_detail": (
        "Sentinel-2, MapBiomas, Hansen e — se houver cobertura — SPOT 2008, "
        "com o limite declarado e os anéis."
    ),
    "report_check_figures_label": "Gráficos",
    "report_check_figures_detail": (
        "Os mesmos gráficos da tela, para a zona ativa, gerados pelo navegador."
    ),
    "report_check_tables_label": "Tabelas-resumo",
    "report_check_tables_detail": (
        "Uma tabela por seção, com os números citados no texto."
    ),
    "report_check_appendix_label": "Apêndice",
    "report_check_appendix_detail": (
        "Tabelas completas de cobertura e fogo por zona (várias páginas)."
    ),
    "report_pdf_button": "Baixar PDF",
    "report_html_button": "HTML",
    "report_stage_charts": "Gráficos {got}/{total}…",
    "report_stage_maps": "Mapas: consultando o Earth Engine…",
    "report_stage_building": "Montando o relatório…",
    "report_reason_no_property": "Selecione um imóvel primeiro.",
    "report_reason_busy": "Um relatório já está sendo gerado.",
    "report_reason_history": "Aguarde a trajetória MapBiomas terminar.",
    "export_close_button": "Fechar",

    # --- per-chart/per-table export icons (components/export_widgets.py) --- #
    "export_chart_aria": "Baixar este gráfico (PNG)",
    "export_table_aria": "Baixar esta tabela (CSV)",
    "export_chart_label": "Exportar figura",
    "export_table_label": "Exportar tabela",

    # --- /recuperar (pages/recuperar.py) --- #
    "go_to_recover": "Recuperar",
    "go_to_analysis": "Voltar à análise",
    "rec_title": "Recuperar a vegetação nativa",
    "rec_notice": "Estimativa nossa, feita com mapas de satélite. Não substitui o órgão ambiental, a visita ao campo nem o laudo de um técnico.",
    "rec_back": "Ver a análise completa deste imóvel",
    "rec_choose": "Clique em um imóvel no mapa ou use a busca.",
    "rec_busy": "Dividindo o imóvel em quadros…",
    "rec_large": "Esta área é grande demais para os quadros, mesmo os de 25 hectares.",
    "rec_failed": "Não foi possível calcular agora.",
    "rec_retry": "Tentar de novo",
    "rec_h_native": "O que existe hoje",
    "rec_native": "{ha} ha de vegetação nativa em {y}: {p} % da área.",
    "rec_native_2008": "Em {y}, eram {ha} ha: {p} % da área.",
    "rec_small": "Em áreas com menos de 20 ha, quadros de 1 ha dão só uma ideia geral.",
    "rec_square": "Este é um quadrado de referência, não um imóvel. Por isso não comparamos com a reserva legal.",
    "rec_h_reserve": "Comparação com a reserva legal",
    "rec_usual": "Percentual usual neste lugar: {p} %.",
    "rec_why_out": "Fora da Amazônia Legal, a lei pede 20 % em todos os biomas.",
    "rec_why_amazon": "Fica na Amazônia Legal, onde o percentual depende da vegetação original: 80 % em floresta, 35 % em cerrado, 20 % em campos. No mapa do IBGE, aqui há: {v}.",
    "rec_why_mixed": "Onde a vegetação é de transição, seguimos o bioma do lugar ({b}).",
    "rec_veg_forest": "floresta",
    "rec_veg_cerrado": "cerrado",
    "rec_veg_grassland": "campos",
    "rec_veg_mixed": "transição",
    "rec_veg_other": "outra vegetação",
    "rec_above": "São {g} ha a mais que {p} % da área ({t} ha).",
    "rec_below": "São {g} ha a menos que {p} % da área ({t} ha).",
    "rec_other_cases": "Comparar com outro percentual",
    "rec_other_note": "São casos menos comuns. Quem define o percentual de um imóvel é o órgão ambiental do estado.",
    "rec_ask": "O que pode mudar essa conta",
    "rec_ask_1": "Em alguns municípios e estados da Amazônia, a lei permite baixar de 80 % para até 50 %.",
    "rec_ask_2": "Quem desmatou seguindo a lei da época pode não precisar recuperar.",
    "rec_ask_3": "Os módulos fiscais são os de hoje, no CAR. A lei olha o tamanho do imóvel em 22 de julho de 2008.",
    "rec_ask_4": "A compensação em outro imóvel e a reserva em conjunto com vizinhos não aparecem aqui.",
    "rec_h_order": "Por onde começar",
    "rec_order_big": "Usamos quadros maiores que 1 ha porque a área é grande. As faixas de rios e nascentes são medidas pela área exata, mas a cor pinta o quadro inteiro; por isso a cor dos rios cobre mais do que a faixa e a soma difere mais do total.",
    "rec_order_note": "Cada quadro do mapa tem {s} ha. As cores mostram a ordem sugerida: primeiro a beira dos rios e as nascentes, depois o que foi aberto depois de 2008, o que liga dois trechos de vegetação, depois o que já encosta nela. Um quadro conta como nativo quando metade dele ou mais tem vegetação nativa; por isso a soma difere um pouco do total.",
    "rec_col_kind": "Quadros",
    "rec_col_squares": "Quantos",
    "rec_col_ha": "Área (ha)",
    "rec_kind_native": "Vegetação nativa",
    "rec_kind_river": "1º: beira de rio e nascente",
    "rec_kind_link": "3º: ligar trechos",
    "rec_kind_edge": "4º: encostado na vegetação",
    "rec_kind_use": "Outros usos",
    "rec_h_protect": "Áreas para proteger",
    "rec_strip": "Para proteger: 30 m de cada lado dos rios e 50 m em volta das nascentes. São {s} ha, dos quais {o} ha sem vegetação nativa.",
    "rec_rivers": "Rios: {k} km mapeados no imóvel.",
    "rec_springs": "Nascentes: {n} mapeadas no imóvel. São os pontos azuis no mapa.",
    "rec_springs_one": "Nascentes: uma mapeada no imóvel. É o ponto azul no mapa.",
    "rec_springs_none": "Nascentes: nenhuma mapeada no imóvel. Só a visita ao campo confirma.",
    "rec_springs_failed": "Nascentes: o arquivo não abriu. Elas ficaram fora desta conta.",
    "rec_rivers_none": "Rios: o mapa do IBGE não mostra nenhum no imóvel. Pode haver rios pequenos.",
    "rec_rivers_failed": "Rios: o serviço de rios do IBGE não respondeu. A beira de rio ficou fora desta conta.",
    "rec_steep": "Encostas: {a} ha com mais de 45° e {b} ha entre 25° e 45°.",
    "rec_protect_note": "{s}Podem faltar rios pequenos. As nascentes foram marcadas por satélite e relevo, sem visita. O lugar é aproximado e precisa ser visto no campo. Rios largos pedem faixas maiores. O relevo inclui a copa das árvores, então a borda da mata pode parecer encosta.",
    "rec_h_steps": "Dez anos, em cinco etapas",
    "rec_steps_below": "O que já faltava em 2008 segue o ritmo mínimo da lei: um décimo a cada 2 anos, em até 20 anos. O que foi aberto depois e as faixas de rio e nascente entram inteiros nestes dez anos. O prazo exato é do programa do estado.",
    "rec_steps_above": "Não falta vegetação para a referência. Estas etapas cuidam só da beira de rio, das nascentes e das ligações entre trechos de vegetação.",
    "rec_col_years": "Quando",
    "rec_col_what": "Onde",
    "rec_years": "Anos {a} e {b}",
    "rec_h_cra": "Cota de Reserva Ambiental (CRA)",
    "rec_cra_above": "A vegetação acima do percentual pode ser estudada para CRA.",
    "rec_cra_below": "Com este percentual, não há vegetação acima dele para estudar como CRA.",
    "rec_cra_1": "Cada cota vale 1 hectare de vegetação nativa, em pé ou em recuperação.",
    "rec_cra_2": "Serve para compensar a reserva de outro imóvel do mesmo bioma.",
    "rec_cra_3": "Precisa do CAR, da matrícula do imóvel e do laudo do órgão ambiental, que decide.",
    "rec_h_sources": "De onde vêm os dados",
    "rec_sources": "Vegetação: MapBiomas Coleção 11 (2025 e 2008), 30 m. Vegetação original e biomas: IBGE, 1:250.000. Rios: IBGE, no mapa mais detalhado de cada estado. Nascentes: FBDS, 1:25.000, imagens de 2013 a 2023. Espécies: GBIF; plantas nativas: Flora e Funga do Brasil (CC BY 4.0). Relevo: Copernicus GLO-30, 30 m. Limite do imóvel: CAR, declarado por quem cadastrou.",
    "rec_law": "Lei 12.651/2012, o Código Florestal",
    "rec_rivers_scale": "A escala do mapa de rios é 1:{s}.000. ",
    "rec_h_species": "Plantas e animais por perto",
    "rec_sp_busy": "Procurando registros por perto…",
    "rec_sp_failed": "O serviço de espécies não respondeu.",
    "rec_sp_where": "Registros até {k} km do imóvel. As plantas são só as que a lista oficial brasileira dá como nativas de {u} e do bioma {b}.",
    "rec_sp_open": "No bioma {b} há muita vegetação aberta, com capins e arbustos. Onde a vegetação original era campo, plantar árvores não é recuperar.",
    "rec_sp_none": "Não achamos registros de plantas nativas por perto. Isso mostra falta de visitas, não falta de plantas.",
    "rec_sp_tree": "Árvores e palmeiras",
    "rec_sp_small": "Arbustos, capins e ervas",
    "rec_sp_animals": "Animais que comem frutos e espalham sementes",
    "rec_sp_animals_note": "Ligar trechos de vegetação ajuda esses animais a passar, e eles ajudam a mata a voltar.",
    "rec_sp_note": "Uma planta de cada gênero, das mais registradas. É um ponto de partida para a conversa com um técnico ou viveiro, não uma lista de plantio.",
    "rec_sp_col_name": "Espécie",
    "rec_sp_col_records": "Registros",
    "rec_pdf_busy": "Montando o arquivo…",
    "rec_pdf_failed": "Não foi possível montar o arquivo. Tente de novo.",
    "rec_pdf_map": "O imóvel em quadros de {s} ha, com a ordem sugerida",
    "rec_pdf_boundary": "Limite do imóvel",
    "rec_pdf_spring": "Nascente mapeada",
    "rec_pdf_cap_squares": "Quadros de {s} ha, por tipo",
    "rec_pdf_cap_steps": "Área a recuperar em cada etapa",
    "rec_pdf_common": "Nome comum",
    "rec_pdf_chosen": "Neste relatório, a comparação usa outro percentual, escolhido na página: {p}.",
    "rec_change": "Desde 2008, {a} ha de vegetação nativa foram abertos e {b} ha cresceram.",
    "rec_ref_small": "O imóvel tem {m} módulos fiscais e, em 2008, tinha menos que o percentual. Até 4 módulos, a lei toma como reserva a vegetação que existia em 22 de julho de 2008: {t} ha.",
    "rec_ref_small_no": "O imóvel tem {m} módulos fiscais, mas em 2008 já passava do percentual. Por isso vale o percentual: {t} ha.",
    "rec_col_date": "Área (ha)",
    "rec_col_then": "2008",
    "rec_col_now": "Hoje",
    "rec_row_native": "Vegetação nativa",
    "rec_row_ref": "Referência",
    "rec_row_missing": "Falta para a referência",
    "rec_missing": "Hoje faltam {g} ha para a referência.",
    "rec_missing_2008": "{g} ha já faltavam em 2008.",
    "rec_missing_after": "{g} ha vêm do que foi aberto depois de 2008.",
    "rec_missing_none": "Hoje não falta vegetação em relação a 2008.",
    "rec_law_2008": "O que já faltava em 2008 pode ser recuperado em até 20 anos, pode crescer sozinho ou ser compensado em outro imóvel (art. 66).",
    "rec_law_after": "Se a abertura depois de 2008 não teve autorização, a lei pede parar o uso e começar logo a recuperar (art. 17). O satélite não mostra autorizações.",
    "rec_ask_5": "O mapa de 2008 é um só para o ano todo. Ele não separa antes e depois de 22 de julho.",
    "rec_ask_6": "Em imóveis de até 4 módulos, as faixas de rio e nascente a recuperar têm um limite: 10 % da área até 2 módulos e 20 % até 4 (art. 61-B).",
    "rec_kind_recent": "2º: aberto depois de 2008",
    "rec_strip_2008": "Onde já havia uso rural em 2008, a lei pede faixas menores: {w} nos rios e {q} m nas nascentes (art. 61-A). Assim, são {x} ha a recuperar: {a} ha abertos depois de 2008 e {b} ha de uso anterior.",
    "rec_strip_state": "de 20 a 100 m, como o estado definir (contamos 20 m),",
    "rec_springs_unknown": "Nascentes: este município ainda não está no nosso arquivo. Elas ficaram fora desta conta.",
    "rec_pdf_cap_dates": "Vegetação nativa em 2008 e hoje",
    "rec_lay_squares": "Quadros",
    "rec_lay_show_squares": "Mostrar os quadros",
    "rec_lay_opacity": "Força da cor dos quadros",
    "rec_lay_springs": "Nascentes",
    "rec_lay_images": "Imagem atrás dos quadros",
    "rec_lay_near": "Aparece só perto do imóvel. Se sumir, aproxime o mapa.",
    "rec_lay_image_opacity": "Força da cor da imagem",
    "rec_img_none": "Só o fundo do mapa",
    "rec_img_spot": "SPOT 2008",
    "rec_img_spot_nir": "SPOT 2008, vegetação em vermelho",
    "rec_img_landsat": "Landsat, até 22 de julho de 2008",
    "rec_img_sentinel": "Sentinel-2, dia recente sem nuvem",
    "rec_img_cover_2008": "MapBiomas 2008",
    "rec_img_cover_now": "MapBiomas 2025",
    "rec_img_loss": "Perda de árvores desde 2009 (Hansen)",
    "rec_img_spot_text": "Fotos de {a} a {b}. Cobrem {p} % do imóvel.",
    "rec_img_cover": "Classes dentro do imóvel, da maior para a menor:",
    "rec_img_loss_note": "Hansen mede árvores, também as plantadas. Não é o mesmo que vegetação nativa.",
    "rec_img_loss_red": "Perda, 2009 a 2025",
    "rec_img_loss_green": "Ganho, 2000 a 2012",
    "rec_img_empty_spot": "O SPOT 2008 não cobre este lugar. Ele só tem áreas de floresta.",
    "rec_img_empty": "Não achamos um dia sem nuvem para este imóvel.",
    "rec_img_failed": "A imagem não abriu. Escolha de novo.",
    "rec_img_spot_day": "Foto de {a}. Cobre {p} % do imóvel.",
    "rec_img_spot_after": "Atenção: há foto de depois de 22 de julho de 2008.",
}
