# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
O site tem três apps estáticas, cada uma num só ficheiro HTML, servidas pelo GitHub Pages:

- **App FPL** (`index.html`, https://brunomvcarmo.github.io): o Bruno (Brunorussia FC) e o Marco (Xarola Team) usam-na para decidir antes de cada jornada da Fantasy Premier League: que trocas fazer, quem é o capitão, quando usar as chips, como estão contra os rivais da liga privada (20 gestores, com H2H) e, durante a jornada, os pontos ao vivo.
- **Previsões** (`previsoes/`, https://brunomvcarmo.github.io/previsoes/): só o Bruno. Vê os resultados prováveis dos jogos de 14 competições de futebol europeu, as tabelas simuladas, a página de cada equipa e as apostas (múltipla, raspadinha, apostas guardadas).
- **Relógio** (`relogio/`, https://brunomvcarmo.github.io/relogio/): só o dono do relógio (Garmin Forerunner 265, iPhone). Quer perceber os dados do Garmin Connect sem termos técnicos: como está hoje e como correram as corridas. Os dados são de saúde: cifrados, abrem com uma frase-passe.
- Os dois usam tanto o telemóvel como o computador: os dois tamanhos contam o mesmo (confirmado pelo Bruno).
- Não são programadores: tudo tem de se perceber sem explicações técnicas.

## Product Purpose
- **FPL:** dar uma decisão clara para cada jornada (troca, capitão, chip), com os números que a justificam, e mostrar como ela compara com os rivais. A decisão é sempre do utilizador: a app sugere, nunca dá uma troca como feita sem confirmação.
- **Previsões:** dizer o que é mais provável em cada jogo (1X2, resultado exato, golos, palpite) e ser honesta sobre quanto acerta e sobre o facto de as casas de apostas, em média, ganharem.

## Positioning
- Feitas à medida de duas pessoas e de uma liga concreta: os plantéis reais, os 20 rivais, o histórico de cada jornada e o duelo Bruno contra Marco não existem noutro site.
- As Previsões medem o próprio acerto com previsões guardadas antes de cada jogo (o separador Acerto e um teste para trás honesto) e mostram-no sem o esconder.

## Operating Context
- Usadas sobretudo antes do deadline de cada jornada da FPL e, durante os jogos, para seguir os pontos e os resultados ao vivo.
- Os dados chegam sozinhos (GitHub Actions: `live.json`, `rivals.json`, `aovivo.json`, `previsoes/dados.json`); as recomendações semanais da FPL são escritas pelo Claude Code, muitas vezes numa sessão aberta no telemóvel.
- A app FPL guarda escolhas numa base de dados (Firebase) para valerem em todos os aparelhos; as Previsões guardam no próprio aparelho (`localStorage`).

## Capabilities and Constraints
- Sem framework nem passo de compilação: HTML, CSS e JavaScript simples num só ficheiro por app; tem de continuar a funcionar aberto no GitHub Pages.
- A app FPL tem 5 áreas e 15 separadores (Esta jornada, Jogos, Rivais, Jogadores, A minha época); as Previsões têm 5 separadores na barra de baixo (Jogos, Resultados, Apostas, Tabelas, Equipas) e o Acerto.
- Modo claro e escuro; testes Playwright no computador (1280 px) e no telemóvel (390 px) têm de dar `ERRORS 0` antes de publicar.
- Língua da interface: português de Portugal, com termos da FPL («jornada», «capitão», «chip», «troca»). (inferido do projeto, não indicado como restrição de design)
- O Bruno disse que, por agora, não há restrições de design que não se possam mudar.

## Evidence on Hand
- Dados reais da FPL (API oficial) e da ESPN, gerados no repositório; o acerto medido das Previsões (palpite certo ≈66% em 1803 jogos; o teste das apostas com 2298 jogos).
- Não há testemunhos, preços nem utilizadores externos: não inventar nenhum.

## Product Principles
- Uma decisão clara primeiro, os números que a justificam a seguir.
- Cada informação num só sítio; ir dar aos sítios tem de ser fácil.
- Honestidade nos números: mostrar o acerto e os riscos, também quando não são favoráveis.
- Nada do que a app sugere passa por feito sem o utilizador o confirmar.
