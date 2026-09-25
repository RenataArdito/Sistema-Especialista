# Sistema Especialista para Inspeção de Código — Entrega de 20/09 a 26/09

Trabalho de Conclusão de Curso — Universidade Presbiteriana Mackenzie (FCI).
Artigo: *"Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de Defeitos de Software"*.

**Etapa do cronograma:** Extração de features e primeira avaliação do modelo — definição e extração dos atributos dos códigos, integração com o Random Forest e primeira avaliação com divisão 80/20, com análise preliminar de acurácia, precisão, recall, F1-score e matriz de confusão.

📄 Documentação completa: [`Relatorio_Implementacao.docx`](Relatorio_Implementacao.docx)

## O que esta entrega contém

| Etapa | Arquivo | O que faz |
| --- | --- | --- |
| Base de dados | `dados/erros.py`, `dados/construir_dataset.py` | 420 funções com defeito (10 algoritmos × 7 categorias × 6 variantes) convertidas em tabela rotulada |
| Pré-processamento (semana 13–19/09) | `preprocessamento/preprocessamento.py` | padronização do código por AST, remoção de comentários/nome da função (anti-vazamento de rótulo) |
| Extração de features | `preprocessamento/preprocessamento.py` | 86 atributos estruturais e sintáticos em 9 grupos |
| Primeira avaliação | `modelo/primeira_avaliacao.py`, `modelo/comum.py` | divisão 80/20, Random Forest, métricas e matriz de confusão |
| Relatório | `relatorio/gerar_relatorio_semanal.py` | gera o relatório técnico a partir dos resultados |

## Como executar

```bash
pip install pandas numpy scikit-learn matplotlib seaborn python-docx
python executar_pipeline.py
```

O comando executa, em ordem: base de dados → pré-processamento e extração de features → primeira avaliação (80/20) → relatório. Cada etapa também pode ser rodada isoladamente dentro da sua pasta (ex.: `cd modelo && python primeira_avaliacao.py`). Todos os resultados usam semente fixa (`random_state=42`) e são reprodutíveis.

## Resultados (gerados em `resultados/`)

- `dataset_codigos.csv` e `dataset_features.csv`: base rotulada e matriz de 86 atributos por função.
- `primeira_avaliacao.json` e `primeira_avaliacao_relatorio.txt`: métricas gerais e por categoria.
- `primeira_avaliacao_matriz_confusao.png` e `primeira_avaliacao_importancia_features.png`: gráficos.

## Autoria

**Integrantes:** Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito
**Orientador:** Luiz Carlos Machi Lozano
