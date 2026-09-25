"""
construir_dataset.py
=====================
Primeira etapa do fluxo (Base de Dados, conforme o diagrama de arquitetura do
artigo): percorre o modulo erros.py (420 funcoes com defeito, 7 categorias x 60),
extrai o codigo-fonte de cada funcao via `inspect` e organiza tudo em uma tabela
rotulada.

Colunas do CSV gerado:
    id           <algoritmo>_<categoria>_v<n>
    algoritmo    um dos 10 algoritmos-base
    categoria    uma das 7 categorias da Tabela 2 do artigo
    variante     numero da variante (1..6)
    defeituoso   1 (todas as funcoes desta base contem defeito)
    parametros   parametros da funcao (ex.: "lista,alvo"). O corpo e' guardado
                 SEM a linha 'def nome(...):' (o nome contem o rotulo); sem os
                 parametros nao haveria como saber que 'lista' e' uma entrada
                 e nao uma variavel esquecida.
    codigo_bruto funcao completa como escrita em erros.py
    codigo       apenas o corpo, desindentado (sem o nome da funcao)

Uso:
    python3 construir_dataset.py
Gera:
    ../resultados/dataset_codigos.csv
"""

import csv
import inspect
import os
import textwrap
from collections import Counter

import erros

CATEGORIAS_DEFEITO = ["inicializacao", "computacao", "desempenho", "controle", "excesso", "dados", "comissao"]
SAIDA_CSV = os.path.join(os.path.dirname(__file__), "..", "resultados", "dataset_codigos.csv")
CAMPOS = ["id", "algoritmo", "categoria", "variante", "defeituoso", "parametros", "codigo_bruto", "codigo"]


def normalizar_corpo(codigo_fonte: str) -> str:
    """Remove a linha 'def nome(...):' e desindenta o corpo da funcao, de modo que o
    nome (que contem o rotulo, ex. 'calcular_media_inicializacao_v1') NAO apareca no
    texto usado para extrair atributos: evita vazamento de rotulo na origem."""
    linhas = codigo_fonte.strip("\n").split("\n")
    return textwrap.dedent("\n".join(linhas[1:]))


def extrair_exemplos():
    exemplos = []
    for nome_funcao, funcao in inspect.getmembers(erros, inspect.isfunction):
        if funcao.__module__ != "erros" or nome_funcao.endswith("_correto"):
            continue  # as versoes corretas de referencia nao entram na base
        partes = nome_funcao.rsplit("_v", 1)  # <algoritmo>_<categoria>_v<numero>
        if len(partes) != 2 or not partes[1].isdigit():
            continue
        prefixo, variante = partes[0], int(partes[1])
        for cat in CATEGORIAS_DEFEITO:
            if prefixo.endswith(f"_{cat}"):
                algoritmo = prefixo[: -len(cat) - 1]
                codigo_fonte = inspect.getsource(funcao)
                exemplos.append({
                    "id": f"{algoritmo}_{cat}_v{variante}", "algoritmo": algoritmo, "categoria": cat,
                    "variante": variante, "defeituoso": 1,
                    "parametros": ",".join(inspect.signature(funcao).parameters),
                    "codigo_bruto": codigo_fonte.strip("\n"), "codigo": normalizar_corpo(codigo_fonte),
                })
                break
    return exemplos


def main():
    exemplos = extrair_exemplos()
    os.makedirs(os.path.dirname(SAIDA_CSV), exist_ok=True)
    with open(SAIDA_CSV, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(exemplos)

    print(f"Total de exemplos: {len(exemplos)}")
    print("\nDistribuicao por categoria:")
    for cat, qtd in sorted(Counter(e["categoria"] for e in exemplos).items()):
        print(f"  {cat:16s}: {qtd}")
    print("\nDistribuicao por algoritmo:")
    for alg, qtd in sorted(Counter(e["algoritmo"] for e in exemplos).items()):
        print(f"  {alg:20s}: {qtd}")
    print(f"\nDataset salvo em: {os.path.abspath(SAIDA_CSV)}")


if __name__ == "__main__":
    main()
