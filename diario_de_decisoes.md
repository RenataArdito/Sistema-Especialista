# Diário de decisões

O que testamos, o que decidimos e por quê. As datas são as dos commits no git; o que ainda não foi
registrado em commit está marcado como tal. Os números vêm de `resultados/` e se repetem ao rodar
`python executar_pipeline.py` (semente fixa 42).

Regras que seguimos em todas as etapas:

- Toda escolha (atributos, exemplos de treino, parâmetros) foi feita só com os 336 exemplos de treino,
  por validação cruzada (5 partes, 3 repetições) e pelo teste de algoritmo nunca visto dentro do treino.
- O conjunto de teste (84 exemplos) foi lido uma vez por configuração, só para registro.
- O nome da função e os comentários são removidos antes de calcular os atributos, para que a resposta
  não vaze para o modelo.
- Nenhum exemplo escrito por nós foi removido da base.

## 25/09/2026, commit c108160: base de dados e primeira avaliação

- Escrevemos as 420 funções com defeito (10 algoritmos, 7 categorias, 6 variantes) em `dados/erros.py`.
- Montamos o pré-processamento pela AST e 86 atributos estruturais.
- Primeira avaliação com Random Forest (300 árvores, divisão 80/20): acurácia de 59,5% e F1 de 0,596 no
  teste. O atributo mais usado pelo modelo era `num_caracteres` (tamanho do texto), o que chamou nossa atenção.

## 28/09/2026, commit 8e299b4: atualização dos resultados da primeira avaliação

- Rodamos de novo o pipeline da primeira avaliação e atualizamos o relatório e as figuras.
  Os dados da base não mudaram (só a quebra de linha do CSV).

## 02/10/2026, commits 38e5ef2 e b3bc501: aprofundamento da avaliação

- Primeira versão do aprofundamento: comparação com 9 algoritmos, busca em grade de parâmetros, teste
  estatístico pareado, intervalos de confiança por bootstrap e teste de algoritmo nunca visto.
- Gerado o relatório da semana de 27/09 a 03/10 (hoje em `historico/semana_27-09_03-10/`).
- Achados: o ajuste de parâmetros quase não mudou o resultado, e com algoritmo nunca visto o F1 caía bastante.

## Depois do commit b3bc501 (ainda sem commit): simplificação e melhoria do modelo

Achamos as análises pesadas demais para o nível do curso e simplificamos:

- Comparação reduzida a 3 algoritmos (Random Forest, Regressão Logística, Árvore de Decisão), sem teste
  estatístico.
- Ajuste de parâmetros com 5 configurações testadas à mão, no lugar da busca em grade.
- Análise por categoria sem bootstrap: matriz de confusão e frases como "27% dos exemplos de dados foram
  classificados como computação".

Testamos uma mudança por vez e só mantivemos as que não pioravam nenhuma das duas métricas de treino em
mais de 0,01 e melhoravam a soma das duas (`modelo/estudo_decisoes.py`):

| Passo | F1 validação | F1 nunca visto (treino) | Decisão |
| --- | --- | --- | --- |
| 0. Ponto de partida (86 atributos) | 0,524 | 0,437 | |
| 1. Sem `num_caracteres` | 0,538 | 0,454 | mantido |
| 2. Sem `num_linhas` | 0,515 | 0,436 | não adotado |
| 3. Mais 15 atributos para comissão, computação e dados | 0,534 | 0,457 | não adotado |
| 4. Exemplos extras no treino (154) | 0,605 | 0,490 | mantido |
| 4b. Reteste dos 15 atributos com os exemplos extras | 0,609 | 0,487 | mantido por margem mínima |
| 6. Só os 30 atributos mais relevantes | 0,584 | 0,473 | mantido |
| 7. Os mesmos 30 sem os exemplos extras | 0,527 | 0,454 | não adotado |

Por quê:

- `num_caracteres`: o tamanho do texto muda só por trocar o nome de uma variável. Com nomes longos, 24% das
  previsões mudavam. Sem ele nenhuma muda, e as duas métricas melhoraram.
- Exemplos extras: um programa faz pequenas alterações nas versões corretas dos algoritmos, do mesmo tipo das
  que fizemos à mão, executa cada versão para conferir se o defeito é da categoria certa e descarta repetidas.
  Eles entram só no treino. Foi o maior ganho na validação (0,527 para 0,584), mas com algoritmo nunca visto
  o ganho é pequeno (0,454 para 0,473): ajudam em código parecido com o da base e pouco em programas novos.
- Ajuste de parâmetros: a melhor alternativa (500 árvores) ganhou 0,003, abaixo do mínimo de 0,005. Ficou a
  configuração padrão.
- 30 atributos: queríamos um conjunto que pudéssemos explicar um a um. Na faixa de 20 a 30, nenhum tamanho ficou
  a 0,01 do conjunto completo; 30 foi o melhor equilíbrio. Custou 0,025 de F1 na validação.
- 7 categorias: unir comissão e computação, as que mais se confundem, levaria a validação de 0,584 para 0,635.
  Não adotamos, porque parte do ganho vem só de ter uma categoria a menos (o acaso sobe de 14% para 17%) e
  porque mudar a taxonomia do artigo de referência está fora do escopo. Fica como limitação discutida.
- Explicação: só usamos um atributo como motivo se o efeito dele na categoria passar do limiar, que é o maior
  entre 0,02 e a variação normal entre as partes da validação (0,022 nos dados atuais). Comissão, computação e
  dados não têm atributo acima do limiar e recebem uma frase genérica, que diz isso.
- Organização: o pipeline ficou com 7 etapas e um único relatório; o material das semanas anteriores foi para
  `historico/`.

## Depois do commit b3bc501 (ainda sem commit): acabamento

- Revisamos textos, comentários e mensagens (acentuação, sem símbolos decorativos), sem mudar nenhum número.
- Os comentários das 420 funções passaram a trazer só a descrição do defeito.
- Acrescentamos ao relatório a leitura cautelosa do teste (cada acerto vale cerca de 1,2 ponto percentual), a
  origem do ganho, a ressalva sobre `num_linhas` e a seção sobre o uso do sistema no processo de inspeção.
- A checagem com código real (QuixBugs) ficou como trabalho futuro.
- Comparação com dois baselines nas mesmas partições (Dummy e regras sobre a AST, escritas a partir das definições
  das categorias) e teste pareado nas 15 partições (t corrigido de Nadeau e Bengio; Wilcoxon como complemento), na
  etapa 4. As regras também são aplicadas às 420 funções na etapa 6, como referência para o algoritmo nunca visto.
- Versões das bibliotecas fixadas em `requirements.txt`.

## Resultado atual

| | Ponto de partida | Modelo final |
| --- | --- | --- |
| Acurácia no teste | 59,5% | 63,1% |
| F1 no teste | 0,596 | 0,620 |
| F1 na validação cruzada | 0,524 | 0,584 |
| F1 com algoritmo nunca visto (420 exemplos) | 0,469 | 0,505 |
| Previsões iguais ao renomear variáveis | 76% | 100% |

A melhora é modesta. O teste tem 12 exemplos por categoria, então a diferença no teste é indício, não prova;
a evidência principal está na validação cruzada. Comparação final: Random Forest 0,584, Regressão Logística
0,548, Árvore de Decisão 0,538 (F1 na validação). Baselines: regras sobre a AST 0,296 e Dummy entre 0,034 e 0,139.
O teste t corrigido indica diferença significativa contra a Árvore de Decisão (p = 0,001), mas não contra a
Regressão Logística (p = 0,07). Com algoritmo nunca visto, as regras ficam em 0,318, contra 0,505 do modelo.
