# Sistema Especialista para Inspeção de Código

TCC de Sistemas de Informação, Universidade Presbiteriana Mackenzie (FCI):
"Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de Defeitos de Software".
Grupo: Caroline Begiato Cabral, Guilherme Ponciano Voz e Renata Freire Ardito. Orientador: Luiz Carlos Machi Lozano.

## O que é

Um programa que recebe uma função Python com defeito e indica a qual de 7 categorias o defeito mais se parece
(comissão, inicialização, computação, desempenho, controle, excesso, dados). Quando há um indício claro no código,
mostra também uma frase explicando a classificação. O modelo é um Random Forest com 30 atributos tirados da
estrutura do código.

## Como instalar

Python 3.13 e as bibliotecas nas versões usadas para gerar os resultados:

```bash
pip install -r requirements.txt
```

## Como rodar

```bash
python executar_pipeline.py
```

Roda as 7 etapas e gera os resultados em `resultados/`, o `dashboard.html` e o
`Relatorio_do_Projeto.docx`. No fim, o `dashboard.html` (o relatório completo em HTML) abre sozinho no
navegador. Para não abrir, use `python executar_pipeline.py --sem-abrir`.

Para classificar as funções de um arquivo qualquer, depois do pipeline:

```bash
python modelo/classificar.py caminho/do/arquivo.py
```

## Estrutura de pastas

| Pasta ou arquivo | Conteúdo |
| --- | --- |
| `dados/` | as 420 funções com defeito (`erros.py`), o gerador dos exemplos extras de treino e a montagem da tabela |
| `preprocessamento/` | padronização do código e cálculo dos atributos |
| `modelo/` | treino e avaliação, comparação com outros algoritmos e baselines (com teste estatístico), relevância e explicação, generalização, estudo das decisões e a ferramenta `classificar.py` |
| `relatorio/` | gerador do `Relatorio_do_Projeto.docx` |
| `resultados/` | tudo o que o pipeline gera |
| `historico/` | material das entregas semanais anteriores |
| `docs/` | declaração de uso de IA |
| `dashboard.py` | gera o `dashboard.html` |
| `executar_pipeline.py` | roda as 7 etapas |
| `requirements.txt` | bibliotecas e versões usadas |
| `diario_de_decisoes.md` | o que testamos, decidimos e por quê |
