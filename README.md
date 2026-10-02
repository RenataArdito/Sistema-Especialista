# Sistema Especialista para Inspeção de Código — Entrega de 27/09 a 03/10

Trabalho de Conclusão de Curso — Universidade Presbiteriana Mackenzie (FCI).
Artigo: *"Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de Defeitos de Software"*.

**Etapa do cronograma:** Aprofundamento da avaliação e refinamento do modelo — análise do desempenho por categoria, comparação com outros algoritmos de classificação, ajuste dos parâmetros do modelo, análise da relevância das features e início dos testes de generalização.

📄 Documentação desta etapa: [`Relatorio_Implementacao_27-09_a_03-10.docx`](Relatorio_Implementacao_27-09_a_03-10.docx)
📄 Etapa anterior (20/09 a 26/09, extração de features e primeira avaliação): [`Relatorio_Implementacao.docx`](Relatorio_Implementacao.docx)

## O que o projeto contém

| Etapa | Arquivo | O que faz |
| --- | --- | --- |
| Base de dados | `dados/erros.py`, `dados/construir_dataset.py` | 420 funções com defeito (10 algoritmos × 7 categorias × 6 variantes) convertidas em tabela rotulada |
| Pré-processamento (13–19/09) | `preprocessamento/preprocessamento.py` | padronização do código por AST, remoção de comentários/nome da função (anti-vazamento de rótulo) |
| Extração de features (20–26/09) | `preprocessamento/preprocessamento.py` | 86 atributos estruturais e sintáticos em 9 grupos |
| Primeira avaliação (20–26/09) | `modelo/primeira_avaliacao.py`, `modelo/comum.py` | divisão 80/20, Random Forest, métricas e matriz de confusão |
| Comparação de algoritmos (27/09–03/10) | `modelo/comparacao_algoritmos.py` | RF × 8 algoritmos + referência; validação cruzada 5 × 3 no treino e teste t corrigido |
| Ajuste de parâmetros (27/09–03/10) | `modelo/ajuste_parametros.py` | busca em grade do RF, sensibilidade e ajuste dos concorrentes; grava a configuração refinada |
| Relevância das features (27/09–03/10) | `modelo/relevancia_features.py` | Gini × permutação, relevância por grupo e por categoria, ablação, curva de seleção |
| Desempenho por categoria (27/09–03/10) | `modelo/analise_por_categoria.py` | IC bootstrap, predições fora da amostra, pares confundidos, algoritmo × categoria, confiança |
| Testes de generalização (27/09–03/10) | `modelo/generalizacao.py` | algoritmo-base nunca visto, curva de aprendizado, robustez a formatação e nomes |
| Relatórios | `relatorio/gerar_relatorio_semanal.py`, `relatorio/gerar_relatorio_refinamento.py` | geram os relatórios técnicos a partir dos resultados |

## Como executar

```bash
pip install pandas numpy scipy scikit-learn matplotlib seaborn python-docx
python executar_pipeline.py
```

O comando executa todas as etapas em ordem. Para rodar apenas esta etapa (com a base e os atributos já gerados):

```bash
cd modelo
python comparacao_algoritmos.py
python ajuste_parametros.py        # o mais demorado (10–20 min); grava resultados/ajuste_parametros.json
python relevancia_features.py      # os três seguintes usam a configuração gravada acima
python analise_por_categoria.py
python generalizacao.py
cd ../relatorio && python gerar_relatorio_refinamento.py
```

Toda escolha (algoritmo, parâmetros, atributos) é feita por validação cruzada dentro do treino; o conjunto de teste é lido uma única vez por configuração. Todos os resultados usam semente fixa (`random_state=42`) e são reprodutíveis.

## Principais resultados desta etapa (detalhes no relatório)

- **Ajuste:** o RF ajustado vai de F1-macro 0,524 para 0,546 na validação cruzada (teste: 0,596 → 0,615), um ganho sem significância estatística.
- **Comparação:** após o ajuste de todos, a regressão logística (0,604) e a MLP (0,600) superam o RF com significância a 5%.
- **Categorias:** inicialização, excesso, controle e desempenho são bem reconhecidas; comissão, computação e dados se confundem entre si.
- **Features:** os atributos específicos de defeito (`uso_antes_definicao`, `custosas_em_lacos`, `atrib_none`) são os mais relevantes; `num_caracteres` tem pouca relevância real e torna o modelo sensível ao nome das variáveis.
- **Generalização:** F1 cai de 0,593 para 0,472 em algoritmos nunca vistos; a curva de aprendizado ainda sobe.

## Resultados (gerados em `resultados/`)

- Etapa anterior: `dataset_codigos.csv`, `dataset_features.csv`, `primeira_avaliacao.*`.
- Esta etapa: `comparacao_algoritmos.*`, `ajuste_parametros.*`, `relevancia_features.*`, `analise_por_categoria.*`, `generalizacao.*` (JSON com todos os números e PNG com os gráficos).

## Autoria

**Integrantes:** Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito
**Orientador:** Luiz Carlos Machi Lozano
