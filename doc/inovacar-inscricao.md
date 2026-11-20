# InovaCAR — respostas para o formulário de inscrição (Camposcope)

Rascunho das respostas da página 4 do formulário (escolha do desafio e características da
solução). Cada resposta está dentro do limite de 1000 caracteres (contagem ao lado do título).


---

## Escolha do desafio

**Desafio 1 — Apoiando produtores/proprietários e possuidores rurais na retificação do CAR.**

Por quê: o Camposcope já faz o que o Desafio 1 pede no ponto em que o produtor trava —
entender o que o próprio cadastro diz e o que aconteceu na terra. Ele mostra as
sobreposições com outros imóveis, a diferença entre a área declarada e a área do polígono e
o histórico de uso do solo desde 1985, incluindo imagens de 2008 (marco do Código
Florestal). Ele não substitui a análise do órgão nem emite parecer, mas informa a
retificação.

Alternativa: o **Desafio 3** (acesso aos dados do CAR) também se aplica, porque o aplicativo
é uma forma de consulta pública ao acervo que não sobrecarrega o GeoServer do SFB (cache e
uma requisição por gesto do usuário). Se preferir esse enquadramento, as respostas abaixo
precisam ser reescritas com esse foco.

---

## Aderência da solução ao desafio <!-- ~960 caracteres -->

O Camposcope mostra ao produtor, em linguagem clara, o que o CAR registra sobre o imóvel e o que aconteceu na terra. Com o código do imóvel, um clique no mapa ou a busca por município, ele traz o perímetro oficial do SICAR e a ficha cadastral exatamente como consta (condição, status, datas), e aponta onde há trabalho de retificação: sobreposições com imóveis vizinhos, diferença entre a área declarada e a área do polígono, e o uso do solo de 1985 a 2024 (MapBiomas), a perda florestal antes e depois da inscrição (Hansen) e imagens SPOT de 2008, perto do marco de 22/07/2008 do Código Florestal. Um link direto por código de imóvel pode acompanhar uma notificação e levar o produtor ao mesmo mapa visto pelo analista. Os relatórios exportados (PDF, planilha, GeoJSON) citam as fontes e as datas de consulta e servem de apoio na conversa com técnicos de extensão. A ferramenta não emite parecer: informa, para que o produtor retifique com autonomia.

## Capacidade para o desenvolvimento da solução <!-- ~900 caracteres -->

O Camposcope está em funcionamento: as fases 0 a 4 (busca, ficha cadastral, sobreposições, anéis de vizinhança, MapBiomas e transições) estão concluídas, e a fase 5 (Hansen, biomassa, SPOT 2008) está quase pronta. Ele integra uma família de três aplicativos geoespaciais do mesmo desenvolvedor — Yvynation (terras indígenas e unidades de conservação), Naturametrics e Camposcope —, que compartilham código testado, acesso ao Google Earth Engine em nível Partner e publicação no Google Cloud Run. A equipe tem experiência com dados fundiários e socioambientais brasileiros (SICAR, SIGEF, INCRA, IBAMA, MapBiomas) e com relatórios de imóveis rurais para o setor privado [Terra Analytics], além de pesquisa acadêmica em sensoriamento remoto [UBC — confirmar vínculo e título]. O SICAR foi documentado a partir do serviço em produção (camadas, esquema, limites), e há testes automatizados com e sem acesso à rede. [Equipe: nomes, papéis e dedicação.]

## Criatividade e inovação da solução <!-- ~960 caracteres -->

As ferramentas usuais tratam o polígono do CAR como verdade e devolvem um semáforo de conformidade. O Camposcope parte de outro princípio: o CAR é autodeclaratório, e o perímetro é um dado a examinar, não um dado de entrada. Por isso ele mostra as sobreposições em vez de dissolvê-las, compara a área declarada com a área calculada e mantém a condição cadastral sem reescrevê-la. Três escolhas de método são novas: a data de inscrição do imóvel divide as séries históricas em antes e depois do CAR; anéis de vizinhança de 500 m, 2 km e 5 km servem de grupo de comparação, separando o que é do imóvel do que é da região; e as imagens SPOT de 2008 são mostradas com a data de aquisição de cada pixel, sem classificar área consolidada. Todo o processamento roda sob demanda no Earth Engine, em uma única consulta por imóvel para 40 anos e todas as zonas, sem baixar nem guardar dados, e cada resultado leva a procedência das fontes.

## Potencial de escala <!-- ~930 caracteres -->

A solução já cobre todo o Brasil: consulta o GeoServer público do SICAR em todas as UFs e usa bases nacionais (MapBiomas, IBGE) e globais (Hansen, ESA CCI, Sentinel-2, Landsat). Basta um código CAR, uma coordenada ou um município para usar; não exige cadastro, instalação nem treinamento em SIG, e funciona no celular. A interface tem português e inglês, e a arquitetura de traduções aceita outros idiomas. O código é aberto (GPL v3) e os resultados são CC BY 4.0, o que permite que órgãos estaduais, a ATER e universidades o hospedem e adaptem. O mesmo motor já roda em outros contextos — territórios indígenas e áreas protegidas no Brasil e no Canadá, e pontos arbitrários —, o que mostra que o método se transfere. Os próximos passos de escala são as camadas de APP e Reserva Legal, quando estiverem disponíveis em serviço público, e a análise em lote por município, com limite de requisições para proteger a infraestrutura do SICAR.

## Viabilidade financeira <!-- ~980 caracteres; o formulário não informa limite -->

O custo de operação é baixo e previsível. O aplicativo roda em contêiner no Google Cloud Run, que escala até zero: sem uso, não há instâncias cobradas, e o custo cresce com o número de consultas, não com uma licença. Não há base de dados própria para manter: o perímetro vem do SICAR no momento da consulta, com cache, e as análises são calculadas sob demanda no Earth Engine, sem armazenar acervos. O código é aberto (GPL v3), sem licença por usuário nem dependência de fornecedor; o órgão pode hospedá-lo em nuvem pública, na própria infraestrutura ou por meio de parceiro, e trocar de fornecedor quando quiser. O Earth Engine é gratuito para uso não comercial, governamental e de pesquisa, condição compatível com a gestão pública do CAR [confirmar enquadramento do órgão com o Google]. A manutenção limita-se à atualização anual das coleções (MapBiomas, Hansen) e a ajustes no SICAR, tarefas que exigem um desenvolvedor em tempo parcial, não uma equipe dedicada.

---
