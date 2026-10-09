# Histórico (material de acompanhamento semanal)

Esta pasta guarda os scripts, relatórios e resultados das **entregas semanais anteriores**.
Eles registram como o projeto evoluiu, mas **não são a versão final do projeto** e não fazem parte do pipeline.

A versão atual está na raiz: `python executar_pipeline.py` gera todos os resultados em `resultados/`,
o `dashboard.html` e o relatório único atual (`Relatorio_do_Projeto.docx`).

| Pasta | O que guarda |
| --- | --- |
| `semana_20-26_09/` | extração de atributos e primeira avaliação (86 atributos, Random Forest padrão): script, relatório DOCX e resultados |
| `semana_27-09_03-10/` | relatório da primeira versão do aprofundamento (9 algoritmos, busca em grade, teste estatístico, bootstrap) e o script que o gerava |
| `rodada_02-10/` | scripts da rodada de refinamento de 02/10 (evolução, ajuste, relevância com 86 atributos, modelo final) e o guia daquela versão (101 atributos, 13 etapas), substituídos nas correções de simplicidade de 03/10 |

Os scripts daqui foram escritos para a estrutura de pastas e os dados da época (por exemplo, a primeira
avaliação usa os 86 atributos originais, que o pipeline atual não grava mais). Eles são mantidos como registro;
para reexecutá-los exatamente como eram, use o commit correspondente no histórico do git.
As decisões que levaram da versão anterior à atual estão em `CHANGELOG_REFINAMENTO.md`, na raiz.
