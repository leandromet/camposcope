# InovaCAR — respostas para o formulário de inscrição (Camposcope)

Respostas das páginas 2 (descrição da solução) e 4 (escolha do desafio e características da solução)
do formulário, revistas em 30/12/2026. Cada uma cabe em 1000 caracteres (contagem ao lado do título, com os colchetes).
**Só falta o que está entre colchetes.** As regras, as notas e o plano estão no repositório de
estudo, em `premio_inovacar/README.md`.

---

## Página 2: descreva a solução <!-- 944 caracteres -->

Problema: muitos produtores não corrigem o CAR porque não entendem o que o cadastro diz.

Como funciona: com o código do imóvel, no celular, o Camposcope abre o desenho do Sicar e o cartão "O que conferir no cadastro". Ele mostra, em frases simples, cadastros sobrepostos, área declarada e medida, situação e etapa da análise. Cada ponto diz o que fazer e leva ao canal oficial. Uma folha em PDF, com mapa e código QR, vai para o sindicato ou o técnico.

Quem se beneficia: o pequeno produtor; sindicatos e assistência técnica, que o orientam; e órgãos ambientais, que podem receber correções mais bem preparadas.

Diferenciais: linguagem simples; três medidas da área, para comparar com o documento da terra; imagem de perto de 22/07/2008, sempre com a data; uso da terra de 1985 a 2025, no imóvel e em volta. É gratuito, sem conta e de código aberto. Não diz se o imóvel está regular nem envia a retificação: isso segue com o órgão ambiental.

---

## Página 4: escolha do desafio

**Desafio 1 — Apoiando produtores rurais na retificação do CAR.**

Por quê: o produtor trava antes de corrigir, quando não entende o que o cadastro diz. O cartão
"O que conferir no cadastro" e a folha para imprimir respondem a isso.

O Desafio 3 (acesso aos dados do CAR) não foi escolhido: pediria uma cópia pública dos limites e uma
API, que o Camposcope não tem.

---

## Aderência da solução ao desafio <!-- 962 caracteres -->

O Camposcope ajuda o pequeno produtor a entender o próprio CAR antes de corrigir. Com o código do imóvel, no celular, ele vê o cartão "O que conferir no cadastro": vizinhos por cima do desenho, área declarada e área do desenho, situação, etapa da análise e módulos fiscais. Cada ponto vem em frase simples, com o que fazer e o caminho oficial: Central do Proprietário, "Retifique seu CAR" e contato do órgão. Uma folha em PDF leva o mapa, os pontos e um QR para o sindicato ou o técnico, e funciona sem internet. Quem quiser vê a terra perto de 22/07/2008, data de corte do Código Florestal, em imagem SPOT com as datas. As falhas de acessibilidade achadas em auditoria WCAG 2.2 AA foram corrigidas. O código é aberto. Propomos integrá-lo ao Meu Imóvel Rural como módulo: um endereço com o código do CAR já abre o imóvel, e pode ir junto da notificação. A ferramenta não dá parecer, não lê a notificação e não envia a retificação: isso segue nos canais oficiais.

## Capacidade para o desenvolvimento da solução <!-- 811 caracteres -->

O Camposcope já funciona, com busca, ficha do CAR, sobreposições, uso da terra de 1985 a 2025, perda de floresta, fogo, relatório e o cartão com a folha para o produtor. São 377 testes automáticos. Ele faz parte do portal UmaTerra, com outros três aplicativos de mapas do mesmo desenvolvedor (Naturametrics, Yvynation e Clima), que usam partes em comum. As áreas seguem métodos oficiais: Albers do IBGE nas análises, UTM SIRGAS 2000 na comparação com a área declarada e sistema geodésico local, exigido pelo Incra no georreferenciamento. Para a aceleração, o plano é: testar com produtores e técnicos, testar com leitor de tela, ligar ao Meu Imóvel Rural com o MGI e revisar os textos com quem usa. Equipe: Leandro Biondo (desenvolvimento e geoprocessamento), Clayton [papel], Carlos [papel] e Bernardo [papel].

## Criatividade e inovação da solução <!-- 893 caracteres -->

O Camposcope não dá nota nem semáforo ao imóvel. Ele parte de um fato: o CAR é declarado pelo próprio produtor, e o desenho é um dado a conferir. Por isso mostra as sobreposições, mede o desenho e repete a condição do cadastro como o órgão escreveu. O método tem quatro pontos. Primeiro, o mesmo dado serve a dois leitores: o cartão em frases simples para o produtor e as análises completas para o técnico. Segundo, a área aparece como declarada, em UTM e no método do Incra, para comparar com o documento da terra. Terceiro, a imagem de 2008 nunca aparece sem a data: o aplicativo lê o dia em que cada parte foi fotografada e avisa quando foi depois de 22/07/2008. Quarto, faixas de 500 m, 2 km e 5 km em volta do imóvel mostram se a mudança foi só ali ou na região toda. Quando um serviço não responde, a página diz isso, em vez de mostrar resultado vazio. Cada número leva a fonte e a data.

## Potencial de escala <!-- 863 caracteres -->

A solução atende imóveis de todos os estados, porque lê o serviço público do Sicar e bases nacionais, como MapBiomas e IBGE. Não pede conta nem instalação. As consultas ao Sicar são guardadas por um tempo e feitas em fila, para não sobrecarregar o serviço. O aplicativo aumenta e reduz o número de máquinas conforme o uso. O limite de hoje é claro: imóvel novo depende de o serviço do Sicar responder. Para grande volume, propomos ler uma cópia oficial dos limites, mantida pelo MGI ou pelo SFB, e gerar as folhas em lote, por município ou por lista de notificados. O código aberto (GPL v3) deixa órgãos estaduais, assistência técnica e universidades instalarem e adaptarem. Os textos ficam separados do programa, o que facilita ajustar a orientação à regra de cada estado. APP e Reserva Legal entram quando houver acesso público ou institucional a essas camadas.

## Viabilidade financeira <!-- 980 caracteres -->

Implantação: o código é aberto, sem licença por usuário. Instalar leva cerca de duas semanas (80 horas) de um analista, que pode ser da própria equipe de TI do órgão. A ligação ao Meu Imóvel Rural e os testes com produtores ficam na aceleração. Operação: o servidor desliga quando ninguém usa e cobra só pelo uso. Hoje os quatro aplicativos do portal custam juntos cerca de US$ 120 por mês. As análises usam o Google Earth Engine. Hoje o projeto usa o acesso não comercial; em operação por um órgão público, é preciso licença comercial. Na tabela do Google lida em 30/12/2026, há plano só por uso, a US$ 0,40 por hora de processamento, e plano básico de US$ 500 por mês. O cartão e a folha não precisam dessas análises: leem o Sicar e saem mesmo sem a imagem de fundo. O órgão pode começar só com essa parte e depois usar mapas públicos do MapBiomas já baixados. Manutenção: atualizar os mapas uma vez por ano e acompanhar mudanças do Sicar, com um desenvolvedor em tempo parcial.

---

## Conferir antes de enviar

- **Publicar o aplicativo.** O cartão, a folha, a imagem de 2008 e a acessibilidade só estão no ar depois
  do envio do `main`. As respostas dizem que existem.
- **Imagem de 2008 no ar.** Ver se a conta do servidor publicado consegue abrir o conjunto SPOT
  ([12-spot-2008.md](12-spot-2008.md) §2). Se não conseguir, pedir o acesso ao Google ou tirar a frase.
- **Colchetes:** sobrenome, papel, experiência e horas por semana de Clayton, Carlos e Bernardo. De Leandro,
  confirmar o vínculo com a UBC e os trabalhos com dados do CAR. Sobra pouco espaço: o campo aceita 1000 caracteres.
- **Integração com o Meu Imóvel Rural** é proposta. Não há acordo com o MGI.
- **Acessibilidade:** verificada com programa (axe) e só com teclado. Não foi testada com leitor de tela
  nem com pessoas que o usam. Não escrever "em conformidade" antes disso.
- **Número de testes** (377): são os da rodada padrão; atualizar se mudar.

## De onde vêm os fatos

- Licença do Earth Engine para governo: https://earthengine.google.com/noncommercial/ e
  https://developers.google.com/earth-engine/guides/transition_to_commercial (lidas em 30/12/2026).
- Instalação em cerca de duas semanas de um analista (80 horas, a 40 por semana): estimativa do proponente, 30/12/2026.
- Custo atual, cerca de US$ 120 por mês para os quatro aplicativos juntos: informado pelo proponente em 30/12/2026.
- Preços: https://cloud.google.com/earth-engine/pricing (lida em 30/12/2026): plano "Limited" só por uso;
  "Basic" US$ 500 por mês; US$ 0,40 por hora de processamento (EECU) nas primeiras 10 mil horas do mês.
- Área em Albers: IBGE, Áreas Territoriais 2024, Apêndice B. Sistema geodésico local: Incra, Norma Técnica
  para Georreferenciamento de Imóveis Rurais, 3ª edição, item 4.6.
- Uso da terra de 1985 a 2025: MapBiomas, Coleção 11.
