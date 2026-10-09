# CHANGELOG — Refinamento do modelo

> **Leia primeiro a seção [Correções de simplicidade (03/10/2026)](#correções-de-simplicidade-03102026), no fim deste arquivo: ela descreve a versão atual do projeto.** As seções intermediárias registram a rodada de 02/10, cujas decisões foram em parte revistas em 03/10 (por exemplo, o modelo passou de 100 para 30 atributos).

## Rodada de 02/10/2026

Este documento registra o que mudou nesta rodada, por quê, e o efeito medido de cada mudança.
Todos os números vêm de `resultados/*.json` e são reproduzidos com `python executar_pipeline.py`
(semente fixa `random_state = 42`).

**Regras seguidas em toda a rodada**

- Nenhuma decisão olhou o conjunto de teste. Atributos, base de dados e parâmetros foram escolhidos só com os
  336 exemplos de treino: validação cruzada 5 partes × 3 repetições e teste de “algoritmo nunca visto” feito
  dentro do treino. O teste (84 exemplos) foi lido uma vez por configuração, apenas para registro.
- Não há vazamento de rótulo: o código usado para classificar continua sem nome de função e sem comentários,
  e os atributos novos dependem só da estrutura do código.
- Nenhum exemplo da base original foi removido ou alterado (inclusive os 6 exemplos de *dados* cujo código é
  idêntico à versão correta, identificados na análise de 27/09 a 03/10).
- Uma única semente, sem escolher “a melhor rodada”.

---

## Parte 1 — O que foi simplificado e por quê

| Análise | Antes | Agora | Motivo |
| --- | --- | --- | --- |
| Comparação de algoritmos | 9 algoritmos + referência, teste t corrigido de Nadeau-Bengio | 3 algoritmos (Random Forest, Regressão Logística, Árvore de Decisão), média ± desvio em tabela e gráfico de barras | o teste corrigido é difícil de justificar numa banca de graduação; 3 algoritmos contam a mesma história |
| Ajuste de parâmetros | busca em grade com 360 combinações (1.800 treinos) | 5 configurações plausíveis, cada uma com uma frase de justificativa | mais fácil de explicar; o ganho da grade já tinha sido pequeno e não significativo |
| Relevância dos atributos | Gini × permutação | **sem mudança** | já é intuitiva; mostra que o modelo usava `num_caracteres` (1º pelo Gini, 4º pela permutação), atributo que depende do nome das variáveis |
| Desempenho por categoria | intervalos de confiança por bootstrap, top-2, confiança, algoritmo × categoria | tabela por categoria, matriz de confusão e frases do tipo “27% dos exemplos de dados foram classificados como computação” | linguagem simples |
| Generalização | algoritmo nunca visto + curva de aprendizado + robustez a nomes | **mesma metodologia** do algoritmo nunca visto; apresentação em um gráfico “visto × nunca visto”, antes e depois; robustez a nomes mantida (justifica a Parte 3) | é o achado mais interessante do trabalho |

O relatório `Relatorio_Implementacao_27-09_a_03-10.docx` foi **mantido como registro** da versão anterior das
análises (os resultados que ele usa estão no commit `b3bc501`). O gerador dele agora apenas avisa que os
resultados atuais são os da versão simplificada. As figuras antigas que nenhum script gera mais foram apagadas
de `resultados/` (continuam no histórico do git e dentro do DOCX).

---

## Parte 2 — Camada de explicação

- `modelo/explicacao.py`: `gerar_explicacao(categoria_prevista, features)` devolve uma frase curta, por exemplo
  *“Classificado como Inicialização: uma variável é usada antes de receber qualquer valor.”*
- O dicionário `FRASES` liga cada atributo a uma frase. **Qual atributo é usado para cada categoria vem dos dados**:
  `modelo/modelo_final.py` mede, no modelo final, a relevância por permutação de cada atributo para o F1 de cada
  categoria (em dados não vistos, dentro do treino) e grava a ordem em `resultados/explicacoes.json`.
- Se nenhum sinal típico da categoria aparece no trecho, a explicação diz isso
  (“classificado por semelhança com exemplos de treino… vale uma revisão manual”) em vez de inventar um motivo.
  No teste, **43 das 84** previsões têm explicação baseada em um sinal presente no código.
- A explicação aparece no dashboard (cenários de uso e tabela de demonstração) e na ferramenta de linha de comando
  `python modelo/classificar.py arquivo.py`, que classifica cada função de um arquivo Python qualquer.

**Parágrafo sugerido para o referencial teórico** (pode ser colado e ajustado):

> Tradicionalmente, um sistema especialista representa o conhecimento de especialistas por meio de regras escritas
> manualmente. Neste trabalho, o conhecimento especializado é extraído dos dados: o modelo de aprendizado de máquina
> aprende, a partir de exemplos rotulados, quais características estruturais do código estão associadas a cada
> categoria de defeito, e a análise de importância dos atributos revela quais delas mais pesam em cada categoria.
> Esses atributos são então traduzidos em explicações legíveis que acompanham cada classificação (por exemplo,
> “a variável é usada antes de receber qualquer valor”). Por isso o sistema é descrito como um sistema especialista
> baseado em Machine Learning: o papel de base de conhecimento é cumprido pelo modelo treinado, e não por um
> conjunto de regras codificadas à mão.

---

## Parte 3 — Mudanças para melhorar a acurácia e efeito medido

Script: `modelo/evolucao_refinamento.py`. Cada passo foi testado sobre o anterior e só foi mantido pela
**regra de decisão**, fixada antes: nenhuma das duas métricas de treino (validação e algoritmo nunca visto)
pode cair mais de 0,01, e a soma das variações tem de ser positiva.

| Passo | F1 validação (treino) | F1 algoritmo nunca visto (treino) | Previsões estáveis ao renomear variáveis | Acurácia teste | F1 teste | Decisão |
| --- | --- | --- | --- | --- | --- | --- |
| 0. Ponto de partida (86 atributos, RF padrão) | 0,524 | 0,437 | 76% | 59,5% | 0,596 | — |
| 1. Sem `num_caracteres` | 0,538 | 0,454 | **100%** | 58,3% | 0,589 | mantido |
| 2. Sem `num_linhas` | 0,515 | 0,436 | 100% | 56,0% | 0,571 | descartado |
| 3. + 15 atributos específicos | 0,534 | 0,457 | 100% | 60,7% | 0,607 | descartado |
| 4. + base ampliada no treino (154 exemplos) | **0,605** | **0,490** | 100% | 64,3% | 0,637 | mantido |
| 4b. Reteste dos atributos específicos com a base ampliada | 0,609 | 0,487 | 100% | 67,9% | 0,671 | mantido (margem mínima) |
| 5. Ajuste de parâmetros | 0,609 | 0,487 | 100% | 67,9% | 0,671 | padrão mantida |

### 1. Correção do viés de `num_caracteres` (decisão de validade)
`num_caracteres` mede o tamanho do texto, que muda só por trocar o nome de uma variável. Com nomes longos,
24% das previsões do modelo inicial mudavam. Sem ele, **100% das previsões ficam iguais** e as duas métricas de
treino **melhoraram** (validação 0,524 → 0,538; nunca visto 0,437 → 0,454). A acurácia do teste oscilou um pouco
para baixo (59,5% → 58,3%, um exemplo), dentro da variação esperada para 84 exemplos.
Também foi testado retirar `num_linhas` (o outro atributo de tamanho): piorou as duas métricas e foi descartado.

### 2. Atributos específicos para comissão, computação e dados
`preprocessamento/atributos_especificos.py`, 15 heurísticas na AST, no mesmo padrão de `uso_antes_definicao`.
Alguns exemplos: `indice_constante_sem_guarda` (acessa `x[0]`/`x[-1]` sem checar se a coleção está vazia),
`acumulador_sobrescrito` (`soma = num` no lugar de `soma += num`), `retorno_booleano` (devolve `True`/`False`
no lugar do valor esperado). Nenhum dispara nas versões corretas, exceto o `// 2` da busca binária.
Os 86 atributos originais continuam idênticos; os novos são colunas extras.

- Testados sozinhos (passo 3): efeito nulo (−0,004 na validação, +0,003 no nunca visto) → descartados pela regra.
- **Reteste (passo 4b), incluído depois de ver o passo 3**: como a base ampliada contém exatamente os padrões que
  esses atributos descrevem, o efeito poderia depender dela. Pela mesma regra foram mantidos, mas por **margem
  mínima** (+0,004 e −0,003). O F1 do teste subiu de 0,637 para 0,671, mas, como o teste não decide nada, a
  leitura honesta é: **o efeito desses atributos nas métricas de treino é praticamente nulo**. A vantagem
  prática deles é alimentar as explicações de dados e computação.

### 3. Base ampliada por mutação
`dados/gerar_ampliacao.py` gera `dados/erros_ampliacao.py` aplicando operadores de mutação às 10 versões corretas.
Os operadores seguem os padrões que o grupo usou em cada categoria (omitir a inicialização, trocar o operador,
inverter a condição, laço além do limite, cópia da coleção dentro do laço, variável nunca usada, devolver outra
coisa…). Cada mutante é **executado** com entradas de teste e só é aceito se o comportamento bater com a definição
da categoria (dados: provoca `IndexError`/`ZeroDivisionError`; computação e comissão: valor diferente sem erro;
desempenho e excesso: resultado idêntico ao correto; etc.). Mutantes iguais a exemplos originais são descartados.

- Achado: boa parte das mutações simples **já existia na base do grupo** (por exemplo, 29 de 54 em inicialização).
- Resultado: 154 exemplos novos, **22 por categoria** (limitado pela categoria dados), usados **só no treino**.
  Em cada partição da validação e no teste de algoritmo nunca visto, os exemplos gerados a partir do algoritmo
  avaliado ficam de fora, e toda avaliação usa apenas os exemplos originais.
- Efeito: a maior melhora da rodada (validação 0,538 → 0,605; nunca visto 0,454 → 0,490).

### 4. Ajuste de parâmetros (validação cruzada no treino)

| Configuração | Por quê | F1 validação |
| --- | --- | --- |
| Padrão (300 árvores, classes com o mesmo peso) | configuração usada até aqui | 0,609 ± 0,039 |
| Mais árvores (500) | votação mais estável | 0,612 ± 0,039 |
| Árvores mais rasas (profundidade 10) | menos memorização | 0,600 ± 0,040 |
| Folhas com 2 ou mais exemplos | regras menos baseadas em um único exemplo | 0,609 ± 0,043 |
| Menos atributos por divisão (log2) | árvores mais diferentes entre si | 0,596 ± 0,051 |

A melhor alternativa ganhou só 0,003, abaixo do mínimo fixado (0,005), então **ficou a configuração padrão**.
O ganho com ajuste de parâmetros é pequeno, e isso é um resultado válido: o limite do modelo está nos dados e
nos atributos, não nos parâmetros.

### 5. Taxonomia de categorias (decisão metodológica)
Mesmo depois das mudanças, comissão e computação continuam se confundindo: **42%** dos exemplos dessas duas
categorias, somando os dois sentidos, vão para a outra. Como **análise complementar**, as duas foram unidas em
uma só categoria (6 no total): validação 0,662, nunca visto 0,572, acurácia no teste 70,2% (F1 0,697).
Com 6 categorias o problema também fica mais fácil por si só (o acaso sobe de 14% para 17%).

**Decisão: a taxonomia NÃO foi alterada.** O modelo final continua com as 7 categorias do artigo (Tabela 2).
A fusão é apresentada como **achado**: as definições de comissão e computação (“similar à comissão”, segundo a
própria tabela) se sobrepõem na forma do código, e separá-las depende da intenção do programador, que não está
no código. Se o grupo quiser adotar a fusão, ela precisa ser justificada no texto como contribuição, e nunca
apresentada como a definição original do artigo-base.

### Comparação de algoritmos (configuração final)

| Algoritmo | F1 validação (média ± desvio) | Acurácia teste | F1 teste |
| --- | --- | --- | --- |
| Random Forest | 0,609 ± 0,039 | 67,9% | 0,671 |
| Regressão Logística | 0,638 ± 0,031 | 67,9% | 0,672 |
| Árvore de Decisão | 0,535 ± 0,052 | 60,7% | 0,591 |

A Regressão Logística tem F1 de validação um pouco maior e empata no teste. O Random Forest foi mantido como
modelo do artigo porque fornece a relevância por categoria usada nas explicações; a diferença deve ser
mencionada no texto.

### Generalização (algoritmo-base nunca visto, 420 exemplos originais)

| | F1 com algoritmo visto | F1 com algoritmo nunca visto |
| --- | --- | --- |
| Modelo inicial | 0,580 | 0,469 |
| Modelo final | 0,659 | 0,500 |

A generalização melhorou, mas a distância entre “visto” e “nunca visto” **aumentou** (0,11 → 0,16): parte do
ganho do refinamento vem de reconhecer melhor programas já vistos. Essa limitação continua no relatório e no
dashboard. Busca binária é o algoritmo mais difícil quando fica de fora.

---

## Parte 4 — Dashboard

`dashboard.py` gera `dashboard.html`, uma página única e autocontida que abre direto no navegador. Não existia
dashboard anterior neste repositório, então ele foi escrito do zero, já em tom acadêmico: o que o sistema faz, como
funciona, resultados, evolução passo a passo, categorias, comparação, generalização, relevância, 3 cenários de uso
(código, classificação, explicação e como isso ajuda o revisor), demonstração com as 84 previsões do teste
(inclusive os erros), limitações e 3 próximos passos.

## Arquivos novos e alterados

| Arquivo | Situação |
| --- | --- |
| `preprocessamento/atributos_especificos.py` | novo — 15 atributos de comissão, computação e dados |
| `preprocessamento/preprocessamento.py` | grava os atributos novos em colunas extras; processa a base ampliada |
| `dados/gerar_ampliacao.py`, `dados/erros_ampliacao.py` | novos — base ampliada por mutação, validada por execução |
| `dados/construir_dataset.py` | exporta também `dataset_ampliacao_codigos.csv` |
| `modelo/comum.py` | avaliação com base ampliada só no treino; leitura das decisões finais |
| `modelo/evolucao_refinamento.py` | novo — passos, regra de decisão e taxonomia alternativa |
| `modelo/ajuste_parametros.py`, `comparacao_algoritmos.py`, `analise_por_categoria.py`, `generalizacao.py` | simplificados (Parte 1) |
| `modelo/reescrita.py` | novo — reescritas usadas nos testes de robustez |
| `modelo/explicacao.py`, `modelo/modelo_final.py`, `modelo/classificar.py` | novos — camada de explicação e ferramenta |
| `dashboard.py` → `dashboard.html` | novo |
| `executar_pipeline.py`, `README.md` | atualizados |
| `modelo/primeira_avaliacao.py`, `modelo/relevancia_features.py` | sem mudança (a primeira avaliação reproduz os mesmos números) |

---

## Resumo da rodada de 02/10 (substituído pelo resumo da seção “Correções de simplicidade”)

> O sistema classifica trechos de código Python com defeito em sete categorias e explica cada classificação com
> uma frase sobre o código. No conjunto de teste, com 84 trechos que o modelo não viu durante o treinamento, ele
> acertou a categoria em 68% dos casos (57 de 84), contra 60% na primeira avaliação e 14% esperados ao acaso.
> O F1-score médio das sete categorias passou de 0,60 para 0,67. Os maiores ganhos vieram de ampliar a base de
> treino com variantes geradas automaticamente e verificadas por execução, e de retirar um atributo que dependia
> do nome das variáveis; com isso, renomear variáveis deixou de alterar qualquer classificação (antes, 24% mudavam).
> O ajuste de parâmetros trouxe ganho desprezível.
>
> O modelo reconhece bem defeitos de inicialização (F1 de 0,91), controle (0,74) e excesso (0,73), e tem mais
> dificuldade com comissão (0,52), dados (0,57) e desempenho (0,59). Comissão e computação se confundem com
> frequência, porque dependem da intenção do programador, que não está escrita no código.
>
> A principal limitação aparece quando o modelo analisa um algoritmo que nunca viu no treino: o F1 cai de 0,66
> para 0,50. Isso mostra que parte do acerto ainda vem de reconhecer programas parecidos com os de treino.
> Uma regressão logística, mais simples, teve desempenho equivalente ao Random Forest. Os próximos passos são
> validar o sistema com código real de outros autores e ampliar a base com novos algoritmos.

---

## Correções de simplicidade (03/10/2026)

Objetivo: deixar o projeto tão simples quanto o resultado é bom, com cada análise explicável em até 30 segundos.
Mantido da rodada anterior, sem mudança: comparação com 3 algoritmos sem teste estatístico; análise por categoria sem
bootstrap; retirada de `num_caracteres`; exemplos gerados usados só no treino; teste lido uma vez por configuração.
As decisões abaixo foram tomadas no estudo `modelo/estudo_decisoes.py` (fora do pipeline, com todos os atributos
candidatos e as mesmas regras de antes: só métricas de treino). O estudo reproduz exatamente os números da rodada
de 02/10 nos passos 0 a 5, antes de acrescentar os passos novos.

### Tarefa 1 — De 101 para 30 atributos

O conjunto candidato (100 atributos após retirar `num_caracteres`) foi ordenado pela relevância por permutação medida no
treino, e o modelo foi avaliado com os k mais relevantes:

| k | 5 | 10 | 15 | 20 | 25 | **30** | 40 | 60 | 100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1 validação | 0,376 | 0,516 | 0,530 | 0,572 | 0,567 | **0,584** | 0,604 | 0,602 | 0,609 |
| F1 algoritmo nunca visto | 0,368 | 0,438 | 0,436 | 0,470 | 0,474 | **0,473** | 0,483 | 0,480 | 0,487 |

**Decisão: 30 atributos** (decidido com o grupo). Na faixa explicável de 20 a 30, nenhum k ficou a 0,01 do conjunto
completo; 30 é o melhor equilíbrio da faixa. **Custo, declarado:** −0,025 de F1 na validação e −0,014 com algoritmo
nunca visto; no teste (lido uma vez), o F1 foi de 0,671 (100 atributos) para 0,620, ainda acima do ponto de partida
(0,596). Foi uma troca consciente de um pouco de desempenho por um modelo que o grupo consegue explicar.
Limitação: a ordem de relevância foi medida no mesmo treino em que a curva é calculada, o que deixa a curva levemente
otimista.

Os 30 atributos, agrupados (lista em `preprocessamento/preprocessamento.py`, `ATRIBUTOS_FINAIS`; o que cada um mede em
`DESCRICAO_ATRIBUTOS`):

| Grupo | Atributos |
| --- | --- |
| Tamanho do trecho | `num_linhas` |
| Laços e fluxo de execução | `num_while`, `num_return`, `num_break`, `num_continue`, `profundidade_maxima`, `guardas_retorno_antecipado` |
| Condições de controle | `num_op_relacionais`, `num_op_logicos`, `num_op_not`, `if_constante` |
| Inicialização de variáveis | `uso_antes_definicao`, `reinit_em_laco`, `atrib_none`, `num_atribuicoes`, `razao_atribuicoes_por_linha` |
| Operações aritméticas | `op_mult`, `literal_aritmetico_atipico` |
| Acesso a dados | `num_subscript`, `razao_subscript_por_linha`, `num_fatias`, `indice_constante`, `indice_constante_sem_guarda` |
| Custo computacional | `num_chamadas_funcao`, `num_chamadas_recursivas`, `chamadas_em_lacos`, `custosas_em_lacos`, `fatias_em_lacos`, `num_defs_aninhadas` |
| Código redundante | `operandos_identicos` |

O dataset usado pelo modelo (`dataset_features.csv`) agora contém **só** esses 30 atributos. O extrator continua
calculando os candidatos internamente, porque o estudo das decisões precisa deles para ser reproduzível.

### Tarefa 2 — Gerador dos exemplos extras: opção (b), manter e documentar de forma simples

O ganho foi medido de novo, já com os 30 atributos: **sem** os exemplos extras, o F1 na validação cai de 0,584 para
0,527 e, com algoritmo nunca visto, de 0,473 para 0,454 (no teste: 0,620 → 0,604). É a mudança que mais trouxe ganho
ao projeto; retirá-la desfaria boa parte do resultado. Por isso o gerador foi mantido, com esta explicação para o
relatório e a defesa:

> Para ter mais exemplos de treino, um programa pega a versão correta de cada algoritmo e faz pequenas alterações, uma
> de cada vez, do mesmo tipo das que o grupo fez à mão (por exemplo, trocar um + por um −, ou apagar a linha que dá valor
> inicial a uma variável). Cada versão alterada é executada para confirmar que o defeito é mesmo daquela categoria, e
> versões repetidas são descartadas. Os 154 exemplos obtidos (22 por categoria) entram só no treino; toda avaliação usa
> apenas os 420 exemplos escritos pelo grupo.

### Tarefa 3 — Pipeline em 7 etapas e um único relatório

| Etapa | Script(s) |
| --- | --- |
| 1. Base de dados | `dados/gerar_ampliacao.py`, `dados/construir_dataset.py` |
| 2. Pré-processamento | `preprocessamento/preprocessamento.py` |
| 3. Treino e avaliação do modelo final | `modelo/treinar_avaliar.py` (novo; junta treino, teste e análise por categoria) |
| 4. Comparação com os outros 2 algoritmos | `modelo/comparacao_algoritmos.py` |
| 5. Relevância e camada de explicação | `modelo/relevancia_explicacao.py` (novo; junta relevância e explicações) |
| 6. Generalização | `modelo/generalizacao.py` |
| 7. Dashboard e relatório | `dashboard.py`, `relatorio/gerar_relatorio.py` |

- As decisões do modelo final viraram **constantes** no código (`ATRIBUTOS_FINAIS`; `USAR_AMPLIACAO` e `CONFIG_RF` em
  `modelo/comum.py`), sem arquivos de configuração intermediários.
- **Um único relatório atual:** `relatorio/gerar_relatorio.py` gera `Relatorio_do_Projeto.docx` sempre a partir dos
  resultados mais recentes. Ele substitui o guia de 02/10, mantendo o formato didático (explicação do zero, glossário,
  perguntas da banca).
- **Arquivado em `historico/`** (nada foi apagado): scripts e relatórios das semanas de 20–26/09 e 27/09–03/10, os
  scripts substituídos da rodada de 02/10 (evolução, ajuste, relevância com 86 atributos, modelo final), o guia de 02/10
  e os resultados que só eles geravam. O gerador antigo que apontava para um commit do git não faz mais parte do projeto
  atual. Ver `historico/README.md`.

### Tarefa 4 — Decisão sobre unir comissão e computação: **manter as 7 categorias**

Com o modelo final, unir as duas levaria o F1 de validação de 0,584 para 0,635 (teste: 0,620 → 0,654). A decisão é
**manter as 7 categorias** da Tabela 2 do artigo-base, porque:

1. parte do ganho vem apenas de o problema ter uma categoria a menos (o acaso sobe de 14% para 17%);
2. mudar a taxonomia do artigo de referência está fora do escopo deste TCC.

O teste fica registrado como **limitação discutida e não adotada**: as definições de comissão e computação se sobrepõem
na forma do código (a própria Tabela 2 descreve computação como “similar ao defeito de comissão”). A decisão é a mesma
em todo o projeto: modelo, dashboard e relatório usam 7 categorias.

### Tarefa 5 — Explicação só com indícios acima do ruído

`gerar_explicacao()` agora só usa um atributo como motivo se a relevância dele **para aquela categoria** passar de um
limiar. **Limiar: o maior entre 0,02 e o ruído típico dos dados**, isto é, a variação normal da relevância entre as 5
partes da validação. Nos dados atuais o ruído típico é 0,022, logo o limiar é **0,022**. Assim, o valor sugerido (0,02)
não fica abaixo da variação normal, e qualquer indício usado na explicação tem efeito maior que o acaso.

- Comissão, computação e dados não têm nenhum indício acima do limiar. A explicação delas passa a ser: *“Esta categoria
  não tem um único indício estrutural dominante nos dados atuais; a classificação se baseia no padrão geral do código.”*
  (Antes, comissão usava um atributo com relevância de 0,001, que era ruído.)
- Quando a categoria tem indícios, mas nenhum aparece no trecho, a frase diz isso e recomenda revisão manual.
- Indícios usados: inicialização (`uso_antes_definicao`, `atrib_none`, `reinit_em_laco`); desempenho (`custosas_em_lacos`,
  `chamadas_em_lacos`, `fatias_em_lacos`, `num_chamadas_recursivas`); controle (`num_while`, `num_op_logicos`,
  `num_op_not`, `num_break`, `num_continue`); excesso (`if_constante`).
- 32 das 84 previsões do teste são explicadas por um indício presente no código.

### Tarefa 6 — Tom do dashboard: confirmado e atualizado

- **Linguagem de vendas:** o dashboard foi escrito do zero na rodada de 02/10 (não existia um anterior no repositório) e
  não tem KPIs genéricos, roadmap de produto nem “100% on-premise”. Os próximos passos são 3 itens acadêmicos.
- **Cenários de uso:** 3 cenários (código → classificação → explicação → como ajuda o revisor), escolhidos entre os
  acertos com indício presente no código.
- **Comparação e generalização:** mostram os resultados do modelo final de 30 atributos; a generalização compara o modelo
  final com o ponto de partida.
- **Categorias:** 7 em todo o dashboard, com um quadro explicando a decisão da tarefa 4.
- Novidades: tabela com os 30 atributos e o que cada um mede, curva de seleção e tabela de indícios usados na explicação.

### Resultados da versão atual

| | Ponto de partida | Versão de 02/10 (100 atributos) | **Versão atual (30 atributos)** |
| --- | --- | --- | --- |
| F1 validação (treino) | 0,524 | 0,609 | **0,584** |
| F1 algoritmo nunca visto (treino) | 0,437 | 0,487 | **0,473** |
| Acurácia no teste | 59,5% | 67,9% | **63,1%** |
| F1 no teste | 0,596 | 0,671 | **0,620** |
| F1 algoritmo nunca visto (420 originais) | 0,469 | 0,500 | **0,505** |
| Previsões estáveis ao renomear variáveis | 76% | 100% | **100%** |

| Algoritmo (30 atributos) | F1 validação | Acurácia teste | F1 teste |
| --- | --- | --- | --- |
| Random Forest | 0,584 ± 0,037 | 63,1% | 0,620 |
| Regressão Logística | 0,548 ± 0,040 | 52,4% | 0,527 |
| Árvore de Decisão | 0,538 ± 0,030 | 59,5% | 0,581 |

Com 30 atributos, o Random Forest passa a ser o melhor dos três (na versão de 100 atributos, a Regressão Logística ficava
ligeiramente à frente).

### Resumo para a conclusão da monografia (texto simples, versão atual)

> O sistema classifica trechos de código Python com defeito em sete categorias e, quando há um indício claro no código,
> explica a classificação com uma frase. No conjunto de teste, com 84 trechos que o modelo não viu durante o treinamento,
> ele acertou a categoria em 63% dos casos (53 de 84), contra 60% no ponto de partida e 14% esperados ao acaso; o F1 médio
> das sete categorias foi de 0,60 para 0,62. Os ganhos vieram de duas mudanças: retirar um atributo que dependia do nome
> das variáveis (com isso, renomear variáveis deixou de alterar qualquer classificação) e acrescentar ao treino exemplos
> extras gerados a partir das versões corretas. Para que o modelo pudesse ser explicado, ele foi simplificado para 30
> atributos, o que custou um pouco de desempenho; o ajuste de parâmetros trouxe ganho desprezível.
>
> O modelo reconhece bem defeitos de inicialização (F1 de 0,87) e excesso (0,73), e tem mais dificuldade com comissão e
> desempenho (0,48) e dados (0,50). Comissão e computação se confundem com frequência, porque dependem da intenção do
> programador; unir as duas melhoraria os números, mas o trabalho manteve as sete categorias do artigo-base.
>
> A principal limitação aparece quando o modelo analisa um algoritmo que nunca viu no treino: o F1 cai de 0,61 para 0,50,
> o que mostra que parte do acerto vem de reconhecer programas parecidos com os de treino. Os próximos passos são validar o
> sistema com código real de outros autores e ampliar a base com novos algoritmos.
