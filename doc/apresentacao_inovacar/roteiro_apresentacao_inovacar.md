# Camposcope — roteiro de leitura (InovaCAR, ~3 minutos)

Texto para ler em voz alta enquanto passam os slides de
[camposcope_inovacar_ptbr.tex](camposcope_inovacar_ptbr.tex). São cerca de 420 palavras,
o que dá perto de 3 minutos em ritmo calmo. As marcas **[slide N]** indicam quando
avançar. O vídeo do protótipo já foi mostrado; o texto se apoia nele em vez de repeti-lo.

---

**[slide 1]**

Boa tarde. Eu sou Leandro Biondo, e vou apresentar o Camposcope, uma das aplicações do
portal UmaTerra.

A pergunta que ele responde é simples: o que o CAR diz sobre este imóvel, e o que aconteceu,
de fato, nesta terra?

**[slide 2]**

O Cadastro Ambiental Rural é autodeclaratório. O polígono foi desenhado e registrado pelo
próprio declarante. Ele não é levantamento topográfico, não é título e não prova posse.
Por isso mesmo, ele precisa ser revisto — e é aí que o pequeno produtor trava.

Para retificar, ele precisa enxergar duas coisas ao mesmo tempo: o que o cadastro registra
e o que a terra mostra. Essas informações existem, mas estão espalhadas: o SICAR de um lado,
o MapBiomas de outro, as imagens de satélite em um terceiro lugar, e a data de 22 de julho
de 2008, do Código Florestal, sem nenhuma imagem ao lado.

O Camposcope junta tudo em uma tela. Basta o código do imóvel, uma coordenada ou o nome do
município. Não há cadastro, não há nada para instalar, e não é preciso saber
geoprocessamento.

**[slide 3]**

Este é um imóvel em Canarana, no Mato Grosso, que vocês viram no vídeo. A ficha aparece
exatamente como está no CAR: condição "em análise", inscrito em fevereiro de 2021. Ao lado,
a área declarada e a área calculada a partir do polígono. Quando elas não batem, ou quando o
imóvel se sobrepõe a um vizinho, a ferramenta mostra — não esconde.

Em volta do imóvel, três anéis, de quinhentos metros, dois e cinco quilômetros. Eles
permitem comparar: o que mudou dentro do imóvel também mudou na região?

Depois vem a história da terra: uso do solo desde 1985, as transições entre classes, e a
perda florestal separada em antes e depois da inscrição no CAR. E, nesta aba, a imagem SPOT
de 2008, a mais próxima do marco do Código Florestal, lado a lado com a classificação do
mesmo ano.

**[slide 4]**

Tudo isso vira um relatório em PDF, com mapas, gráficos e tabelas. Cada um vem com um
parágrafo que descreve o que mostra. O aviso de autodeclaração está na primeira página, e a
fonte de cada dado está no final. É um documento para levar à conversa com o técnico de
extensão ou com o órgão estadual.

**[slide 5]**

Por que dá para adotar? Primeiro, já funciona no Brasil inteiro, consultando o GeoServer
público do SICAR, com cache, sem sobrecarregar o Serviço Florestal. Segundo, não emite
parecer: informa, para que o produtor corrija com autonomia, e a análise continua com o
órgão. Terceiro, o custo é baixo: sem uso, não há servidor cobrado, e não há base própria
para manter. E o código é aberto, para que o poder público possa hospedar e adaptar.

**[slide 6]**

Ver a terra antes de corrigir o mapa. O Camposcope está em camposcope ponto umaterra ponto
com ponto br. Obrigado.

---

## Antes de apresentar

- **Os números de Canarana** (área declarada 19.056,05 ha; calculada 19.054,98 ha; condição
  "Em análise"; inscrição 23/02/2021) foram tirados da captura de tela. Se o vídeo mostrou
  outro imóvel, troque o slide 3 e o parágrafo correspondente.
- **"Uso do solo desde 1985"**: o README diz 1985–2024 e o deck do doutorado diz
  1985–2025. Por isso o texto evita o ano final.
- **Custo**: "sem uso, não há servidor cobrado" vale para o Cloud Run com `min-instances=0`.
  O Earth Engine continua sob registro não comercial (ver
  [../inovacar-inscricao.md](../inovacar-inscricao.md)).
- Para ganhar tempo, o slide 5 pode ser cortado para dois pontos (Brasil inteiro + custo
  baixo) — cerca de 20 segundos a menos.
