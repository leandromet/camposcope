# Camposcope

*[English](README.md) · Português*

**Histórico de cobertura do solo e contexto da paisagem para um imóvel rural inscrito no CAR.**

**No ar:** <https://camposcope.umaterra.com.br>, parte do portal [UmaTerra](https://umaterra.com.br).

| | |
|---|---|
| ![Cartão O que conferir no cadastro](doc/img/check_card.jpg) | ![O mesmo imóvel por volta de 2008 e hoje](doc/img/land_2008_today.jpg) |
| O cartão "O que conferir no cadastro", em frases simples, com o que fazer em cada ponto. | O mesmo imóvel por volta de 2008 (SPOT) e hoje. Dados públicos do CAR, sem dado pessoal. |

Encontre um imóvel — pelo `cod_imovel`, clicando no mapa ou navegando por município — e o
Camposcope busca o perímetro oficial no GeoServer do Serviço Florestal Brasileiro, traça
anéis de vizinhança ao redor dele e executa todo o conjunto de análises de uso do solo
dentro de ambos: trajetória MapBiomas 1985–2025, transições de cobertura do solo em
diagramas de Sankey, perda florestal Hansen dividida na data de inscrição do imóvel,
biomassa acima do solo ESA CCI, imagens de contexto Sentinel-2 / Landsat e o mosaico SPOT
2008 — as imagens mais próximas da data de referência do próprio Código Florestal, 22 de
julho de 2008.

O Camposcope é um aplicativo irmão do [Naturametrics](https://github.com/leandromet/naturametrics) e do
[Yvynation](https://github.com/leandromet/yvynation), não um fork de nenhum dos dois. Os três se
distinguem pelo **tipo de objeto que estudam**:

| Aplicativo | Objeto de análise | Origem do perímetro |
|---|---|---|
| Yvynation | Territórios protegidos e indígenas | Um cadastro curado |
| Naturametrics | Um lugar qualquer | Uma coordenada clicada |
| **Camposcope** | **Um imóvel rural** | **O CAR — um cadastro oficial e autodeclaratório** |

Eles compartilham a engenharia — acesso ao Earth Engine, cache de tiles, a estrutura de
estado do Reflex, o mapa Leaflet persistente — e não o produto.

---

## ⚠️ O que o CAR é, e o que ele não é

O Cadastro Ambiental Rural é **autodeclaratório**. Um polígono inscrito significa que
alguém desenhou um perímetro e o registrou. **Não** é levantamento topográfico, **não** é
título e **não** comprova propriedade, posse nem regularidade ambiental. Sobreposições entre
inscrições são comuns — o primeiro ponto aleatório testado durante o desenvolvimento estava
coberto por duas.

O Camposcope exibe cada campo cadastral exatamente como consta, mostra as sobreposições em
vez de dissolvê-las e **não emite nenhum parecer de regularidade de qualquer tipo**. Ver
[`doc/01-premises.md`](doc/01-premises.md) §5.

---

## O que ele faz

- **O que conferir:** sobreposições, área declarada e medida, situação e etapa da análise, com o caminho oficial para corrigir
- **Folha em PDF** de uma página, com o mapa, os pontos e um código QR, para levar ao sindicato ou ao técnico
- **Faixas** de 500 m, 2 km e 5 km em volta do imóvel
- **Cobertura da terra** de 1985 a 2025, com o que virou o quê entre dois anos (Sankey)
- **Perda de floresta** (Hansen) separada na data de inscrição, **fogo** (MapBiomas Fogo) e **biomassa** (ESA CCI)
- **Imagens:** SPOT por volta de 2008, sempre com a data, além de Landsat e Sentinel-2
- **Exportação:** relatório em PDF e HTML, planilhas e dados com as fontes

O plano por fases e o histórico estão em [`doc/03-roadmap.md`](doc/03-roadmap.md).

### Como encontrar um imóvel

Uma única caixa de busca reconhece quatro tipos de entrada, nesta ordem, parando na
primeira correspondência — um código CAR, uma coordenada (decimal, GMS ou uma URL do Google
Maps), um município e, só então, o nome de um lugar. Imóveis rurais em geral não têm
endereço com rua e número, por isso a busca por endereço é o último recurso, não o
destaque, e um resultado de lugar **enquadra o mapa sem selecionar nenhum imóvel**. Ver
[`doc/11-search-and-navigation.md`](doc/11-search-and-navigation.md).

---

## Primeiros passos

Requer **Python 3.12**, **Node ≥ 18** e acesso ao Earth Engine no projeto `ee-leandromet`
(necessário a partir da Fase 3; as Fases 0–2 funcionam sem ele).

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -r requirements.txt

cp .env.example .env        # depois edite

python scripts/fetch_uf_boundaries.py   # uma vez — clique → identificação da UF
python scripts/fetch_municipios.py      # uma vez — o seletor de municípios

reflex run
```

Depois abra **http://localhost:3020**. Link direto para um imóvel:

```
http://localhost:3020/?car=MT-5108501-CBE0F5EDD27A4D7888E7392EA7D44793
```

O primeiro `reflex run` compila as ferramentas do frontend e leva alguns minutos; as
inicializações seguintes levam segundos.

### Autenticação no Earth Engine

```bash
earthengine authenticate          # uma vez
export CS_GCP_PROJECT_ID=ee-leandromet
```

A cota de nível Partner está vinculada a esse projeto — com outro projeto, os limites caem
silenciosamente para o nível contributor.

---

## Testes

```bash
pytest              # padrão — sem rede, sem Earth Engine
pytest -m live      # opcional — consulta o GeoServer real do CAR
```

---

## Documentação

Tudo está em [`doc/`](doc/README.md) (em inglês). Comece por
[`doc/01-premises.md`](doc/01-premises.md) para escopo e restrições, e por
[`doc/05-sicar-geoserver.md`](doc/05-sicar-geoserver.md) para o GeoServer do CAR — suas
camadas, esquema, consultas e limites, todos verificados no serviço em produção.

---

## Fontes de dados

CAR/SICAR (Serviço Florestal Brasileiro) · MapBiomas Coleção 11 e Fogo, Coleção 5 (CC BY-SA 4.0) ·
Hansen Global Forest Change, Hansen/UMD/Google/USGS/NASA (CC BY 4.0) · ESA CCI Biomass v6.0,
Santoro & Cartus 2025 (CC BY 4.0) · Copernicus Sentinel-2 · USGS Landsat ·
Google LLC, Brazil Forest Imagery Dataset 2008, a partir de imagens SPOT de cerca de 2008 ·
IBGE — biomas e domínios 1:250.000, malhas territoriais e localidades ·
Busca de lugares © colaboradores do OpenStreetMap (ODbL) · Processado no Google Earth Engine.

Tabela completa com licenças e ressalvas: [`doc/04-data-sources.md`](doc/04-data-sources.md).

---

## Licença

**Código: GNU GPL v3** — ver [LICENSE](LICENSE). A mesma licença cobre o Naturametrics e o
Yvynation, os dois aplicativos irmãos com os quais esta base de código compartilha a
engenharia.

**Resultados: CC BY 4.0** — as análises de imóveis, figuras e arquivos exportados (planilhas
ODS, relatórios HTML, CSVs) gerados por este aplicativo são públicos, abertos e de uso livre
mediante atribuição, independentemente da licença de origem de cada conjunto de dados de
entrada (ver [Fontes de dados](#fontes-de-dados) acima; essas entradas mantêm suas
próprias licenças).
