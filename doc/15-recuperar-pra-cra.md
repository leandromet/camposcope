# 15 — "Recuperar": restoration, protection and surplus vegetation (PRA/CRA)

**Status: proposal, 30 December 2026. Nothing is built.** It needs the decision in §2 first.

A third page of the app, opened from the header like Canada, for the property already selected. It joins
what is now spread over the tabs (cover, landscape, fire, species, slope) into one map of 1 ha squares and
one plan: what is still native, where to recover first, what connects to the surroundings, and what is
above the percentage the user chose.

## 1. What the law says (text read on 30 December 2026)

Law 12.651/2012, [updated text, Chamber of Deputies](https://www2.camara.leg.br/legin/fed/lei/2012/lei-12651-25-maio-2012-613076-normaatualizada-pl.html);
Decree 9.640/2018, [Chamber of Deputies](https://www2.camara.leg.br/legin/fed/decret/2018/decreto-9640-27-dezembro-2018-787547-publicacaooriginal-157123-pe.html).

| Subject | Rule | Where |
|---|---|---|
| Legal reserve | Legal Amazon: 80% in forest, 35% in cerrado, 20% in open grassland. Elsewhere: 20% | Art. 12 |
| Exceptions | the state may reduce 80% to 50% in some cases; up to 4 fiscal modules, the reserve is what existed on 22 July 2008; clearing that followed the law of its time does not have to be recovered | Arts. 12 §§ 4–5, 67, 68 |
| Rivers | 30 m on each side up to 10 m wide; 50, 100, 200 and 500 m for wider ones | Art. 4, I |
| Springs | 50 m radius | Art. 4, IV |
| Slopes | above 45° | Art. 4, V |
| Recovery in areas used before 22 July 2008 | rivers: 5, 8 or 15 m by property size; above 4 modules, 20 to 100 m set by the PRA; springs: 15 m | Art. 61-A |
| Recovering the reserve | up to 20 years, at least 1/10 every 2 years; up to half with exotic species, mixed with natives | Art. 66 §§ 2–3 |
| Surplus | vegetation above the minimum can become CRA | Arts. 15 § 2, 44 |
| CRA | 1 quota = 1 ha of native vegetation, standing or recovering; same biome as the buyer; needs the CAR, a report from the environmental agency and the property's registry certificate | Arts. 44–48; Decree arts. 7 and 9 |

## 2. The decision this needs (D9)

[D9](10-open-decisions.md) says Camposcope never gives a compliance verdict, and [12](12-spot-2008.md) §4
forbids computing consolidated area or an obligation to restore. "This property has X ha to sell as CRA" or
"owes X ha" would be exactly that. The test in §4 shows why it would also often be wrong.

**Proposed: keep D9 and show scenarios.** The user picks the percentage (80, 50, 35 or 20%, with the
vegetation type of the place shown beside it) and the page answers "with 35%, there are X ha of native
vegetation above that". The exceptions are listed as questions to take to a technician, never decided.

- Allowed: "native vegetation above the chosen percentage", "could be studied for CRA", "suggested order".
- Not used: "regular", "irregular", "passivo", "déficit", "consolidada", "you may sell".
- Always visible: *estimate made by us from satellite maps; it does not replace the environmental agency,
  field work or a technician's report.*

## 3. The page

1. **Map of 1 ha squares** (100 × 100 m; larger for large properties, see the end; on the UTM SIRGAS 2000 grid). Each square has: share of native
   vegetation today and in 2008, river or spring strip, slope, distance to the nearest native patch, patch it
   belongs to, years since clearing, fire. Totals are summed by area, not by counting squares.
2. **Protect:** river and spring strips, slopes above 45°, and slopes of 25° to 45° as "restricted use, check".
3. **Recover first**, in this order: river and spring strips without vegetation; squares that join patches, in
   the property and up to 5 km around it; squares leaning on native vegetation; the rest is left as it is.
4. **Species:** plants and animals recorded nearby (GBIF, already in the app). Trees only when *Flora e Funga
   do Brasil* lists them as native to that biome; animals that spread seeds shown apart. Records are not a
   full list, and the page says so.
5. **Ten years, in five steps of two**, the law's own rhythm. Ten years is therefore half of its 20-year limit.
   Each step lists squares, hectares and a method: leave it to regrow where native vegetation is close and
   clearing is recent; enrich; plant where it is far. No costs until there is a source for them.
6. **Above the chosen percentage:** hectares, where they are, and the steps for a CRA.
7. **PDF and spreadsheet**, like the ones the app already makes.

## 4. Test on one real property

522 ha, Mato Grosso, Amazon biome, 5.8 fiscal modules, chosen because it was the one open on the map.

| | Satellite (MapBiomas C11, 2025) | Declared in the CAR (file of May 2025) |
|---|---|---|
| Native vegetation | 272.5 ha (52.2%) | 267.6 ha (51.2%) |
| Proposed legal reserve | – | 267.6 ha, the same area |
| River strips | – | 20.8 ha, 97% native by satellite |
| Consolidated area | – | 253.2 ha |

- **It works and is fast:** seven layers for 5,325 squares came from Earth Engine in 1.1 s.
- **Satellite and declaration agree:** 98% of the declared native vegetation is native in the 2025 map.
- **The percentage decides everything:** with 80% it is 145 ha below; with 50%, 11 ha above; with 35%, 90 ha
  above. IBGE maps the place as forest. Which exception applies depends on papers no image shows.
- **Little to connect here:** its vegetation is already one patch with the surroundings. 20 squares came up
  to recover, 1 by a river and 19 leaning on forest. The joining step still needs a test in a broken-up area.
- **No square is steep here,** so the slope rule is not tested either.

## 5. Data

| For | Source | State |
|---|---|---|
| Native vegetation, history, patches, fire, species | MapBiomas, GBIF | in the app |
| Vegetation type and biome | IBGE | in the app (Earth Engine) |
| Slope | Copernicus GLO-30, 30 m | Earth Engine, tested |
| Rivers | IBGE BC250 (1:250,000) | public service, tested; misses small streams |
| Rivers | ANA BHO 2017 | in the local database (`ana.tb_2017_curso_dagua`) |
| **Rivers with width, and springs** | **FBDS, one folder per municipality**, 3 MB of rivers and 9 KB of springs in the one checked | public; terms of use not found, to ask |
| Declared parts of the CAR: reserve, native vegetation, river strips, consolidated area | public CAR files of May 2025: Mato Grosso and Pará, and Maranhão, which also has rivers, restricted use and easements | on the local disks; property code only, no names |

At 1:250,000 small streams and springs are missing, so FBDS is what makes the protection part useful. The
Copernicus surface includes tree tops, so slopes at forest edges can be false.

**Declared parts (later).** One file per municipality in a Google bucket, read only for the open property. Mato
Grosso could be first, with the files already here. The date of the file goes beside every number.

## 6. Order of work

1. Squares, native vegetation and the chosen percentage, with the notice (§2).
2. Rivers, springs and slopes (after the FBDS terms are clear); suggested order and connections.
3. Species, ten-year plan, PDF.
4. Declared parts of the CAR, Mato Grosso first.

Before step 1 is published: test at least five properties, in different biomes and sizes, one of them in a
broken-up landscape and one steep.

## Feito em 30/12/2026: a primeira etapa

Página `/recuperar`, com ligação no alto da página principal e volta.
Código: `services/recover.py` (contas), `state/_recover.py` (frases), `pages/recuperar.py` (página). Testes: `tests/test_recover.py`.

**Decisão sobre o percentual (Leandro, 30/12/2026):** a página sugere o percentual usual do lugar.
Os outros ficam dentro de "Comparar com outro percentual".

| Lugar | Usual | Outros casos |
|---|---|---|
| Amazônia Legal, floresta | 80 % | 50 % |
| Amazônia Legal, cerrado | 35 % | |
| Amazônia Legal, campos | 20 % | |
| Amazônia Legal, transição | o do bioma: Cerrado 35 %, outro 80 % | 80 % ou 35 % |
| Fora da Amazônia Legal | 20 % | |

- Amazônia Legal: pelos estados e coordenadas do art. 3º, I. Vegetação original: mapa do IBGE. Com mais de um tipo, a média pesa a área de cada um (art. 12, § 2º).
- A página compara hectares e não dá veredito (D9). O aviso de estimativa fica sempre visível.
- O quadrado de 500 ha mostra os quadros, sem comparar com a reserva legal.
- O cálculo começa no servidor, quando a página abre e quando um imóvel é escolhido. `on_mount` com `key` não serve: o Reflex não o dispara de novo.
- Os quadros vão para o mapa como imagem (até 18 kB). Em polígonos eram 670 kB num imóvel de 5.800 ha.

**Rios:** o mapa mais detalhado que o IBGE publica para cada estado: 1:25.000 em RJ e SC; 1:100.000 em AC, AL, DF, ES,
GO, RS e SE; 1:250.000 (2023) nos outros. A faixa é sempre de 30 m. No teste de Petrópolis, o imóvel passou de nenhum rio para 3,5 km.

**Espécies** (`services/recover_species.py`): registros do GBIF até 10 km do imóvel, ou 50 km quando há poucos.
Plantas só entram se a Flora e Funga do Brasil as dá como nativas do estado e do bioma, uma por gênero.
Arbustos e capins aparecem no Pampa, Cerrado, Pantanal e Caatinga. Animais: famílias que comem frutos e espalham sementes.

**O que ainda falta saber:** rios pequenos na maior parte do país, e nascentes onde o arquivo não chegou.
O relevo do Copernicus inclui a copa das árvores.

## FBDS: vale a pena? (30/12/2026)

Vale, começando pelas nascentes. Os números abaixo vêm da lista de arquivos e do tamanho deles.

- **Uso:** os metadados da FBDS dizem "Restrições Legais: Irrestrito". Não há licença com nome.
- **Escala e datas:** 1:25.000, de 2013 a 2023, por município. A lista tem 5.481 municípios; 40 sorteados tinham todos a hidrografia.
- **Tamanho estimado pela amostra de 40:** nascentes, uns 130 MB só com os pontos (1,6 GB com as tabelas); rios, uns 14 GB.
- **Comparação com nascentes declaradas no CAR (maio de 2025):**

| Município (MT) | FBDS | CAR |
|---|---|---|
| Alta Floresta | 8.964 | 9.615 |
| Canarana | 2.509 | 2.013 |
| Santa Carmem | 318 | 525 |
| Sinop | 333 | 769 |

- **Limites:** a tabela compara quantidades (posição mais abaixo), e no CAR a mesma nascente pode aparecer em dois imóveis.
  A densidade varia muito entre municípios (Urubici tem 11.522). Não achamos conferência em campo.
  A pasta HIDROGRAFIA de Alegrete (RS) não abriu com esse nome.

## Hoje e 2008 (30/12/2026)

A proposta usa duas datas, como o Código Florestal: 22 de julho de 2008 e hoje. Lei lida no texto atualizado da Câmara.

| Situação | Referência | Artigo |
|---|---|---|
| Mais de 4 módulos fiscais | percentual usual | 12 |
| Até 4 módulos, abaixo do percentual em 2008 | vegetação de 2008 | 67 |
| Até 4 módulos, acima do percentual em 2008 | percentual usual | 12 |

- **Já faltava em 2008:** até 20 anos, um décimo a cada 2 anos, ou compensação (art. 66).
- **Aberto depois de 2008:** sem autorização, parar o uso e começar a recuperar (art. 17). Entra inteiro nos dez anos, por escolha nossa: o prazo é do PRA de cada estado.
- **Faixas com uso rural já em 2008:** rios 5, 8 ou 15 m (até 1, 2 e 4 módulos) e, acima de 4, de 20 a 100 m; contamos 20 m. Nascentes 15 m (art. 61-A). O limite de 10 % e 20 % (art. 61-B) é só citado.
- **CRA:** só a vegetação acima do percentual, em qualquer tamanho de imóvel.
- **Quadros:** entrou o tipo "aberto depois de 2008", em segundo lugar na ordem.
- **Limites:** o MapBiomas tem um mapa para 2008 inteiro. Não mostra autorizações. Os módulos são os de hoje, e a lei olha os de 2008.
- **Conferência:** 14 imóveis em cinco biomas; vegetação hoje, em 2008 e perda, refeitas direto nos pixels de 30 m. Diferença de até 6 ha nos imóveis de até 6.000 ha.

## Tamanho dos quadros (31/12/2026)

O tamanho depende do retângulo em volta do imóvel, com 2 km de folga. Passa para o seguinte acima de 100 mil quadros.

| Quadro | Lado | Imóveis rurais ativos |
|---|---|---|
| 1 ha | 100 m | todos os outros |
| 2,25 ha | 150 m | 252 |
| 4 ha | 200 m | 46 |
| 25 ha | 500 m | 16 (limite de 300 mil quadros) |

Contagem na cópia local do CAR, com 7.729.248 imóveis rurais ativos.

- **Por que 100 mil:** acima disso, 1 ha levou de 10 a 23 s e 2,25 ha de 4 a 6 s, com totais a menos de 1 % (oito imóveis).
- **Leitura sempre a cada 25 m.** A cada 83 m sumia um terço das encostas de 25° a 45°.
- **Faixas de rios e nascentes** nos quadros maiores: área exata, não pontos.
- **Trecho mínimo de 5 ha e ligação de até 1 km** valem em qualquer tamanho.
- **Rios:** o serviço do IBGE para em 8.000 linhas sem avisar. Quando isso acontece, a área é pedida em quartos. No maior caso, de 6.475 para 7.931 km.
- **Tempo:** imóveis de 25 ha por quadro levam de 6 a 55 s; o PDF de um imóvel de 69 mil ha, cerca de 1 minuto.
- **Limite:** em imóveis muito espalhados, os quadros de 25 ha mostram mal os pedaços pequenos. Os totais não mudam.

## Nascentes: o arquivo (30/12/2026)

- **Conteúdo:** 2.327.849 pontos de 2.329 municípios, em 9,4 MB. Completos: AC, AL, AM, AP, BA, CE, DF, ES, GO, MA, MG e MS. MT só em parte (53). Os outros 14 estados ainda não.
- **Por que parou:** o servidor da FBDS deixou de responder às 15h45, depois de umas 2.300 pastas com seis pedidos ao mesmo tempo. Paramos. Retomar devagar, um pedido por vez.
- **Município fora do arquivo:** a página diz isso e deixa as nascentes fora da conta.
- **Onde fica:** `gs://yvynation-bucket/camposcope/nascentes_fbds_v1.npz` (`CS_SPRINGS_FILE`). Arquivo novo, nome novo (`_v2`).
- **Como refazer:** `dados/01_reference/fbds_nascentes/scripts/`: `baixar.py` continua de onde parou; `empacotar.py` monta o arquivo.
- **Posição, contra as nascentes declaradas no CAR:** com ponto da FBDS a até 50 m, 29 % em Alta Floresta e 26 % em Canarana; a até 200 m, 59 % e 57 % (por acaso seriam 14 % e 6 %). O ponto é uma pista, não o lugar exato.

## PDF (30/12/2026)

`services/recover_report.py`, com o mesmo modelo do relatório do imóvel. Usa as frases prontas da página, então os dois dizem o mesmo.

## Camadas no mapa (30/12/2026)

Caixa "Camadas" sobre o mapa; no celular, no painel. Código: `services/recover_images.py`, `_layers` em `pages/recuperar.py`.

- **Quadros:** ligar, desligar e mudar a força da cor. A força muda só no navegador, sem passar pelo servidor.
- **Uma imagem por vez, atrás dos quadros:** SPOT 2008 (cor natural e infravermelho), Landsat até 22/07/2008, Sentinel-2 recente, MapBiomas 2008 e 2025, perda de árvores (Hansen).
- **Só de perto:** a partir do zoom 10 e até uns 10 km em volta do imóvel. De longe o mapa não pede nada ao Earth Engine.
- **SPOT:** só cobre áreas de floresta, e a foto pode ser de depois de 22/07/2008. A página mostra a data. Por isso existe o Landsat.

**Próximas etapas:** nascentes dos outros estados, partes declaradas do CAR.
