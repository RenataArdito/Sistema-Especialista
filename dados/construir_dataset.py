"""
Monta a tabela de exemplos (resultados/dataset_codigos.csv) a partir das 420 funções de erros.py.
Também exporta os exemplos extras de erros_ampliacao.py, usados só no treino.
Para rodar: python construir_dataset.py
"""

import csv
import inspect
import os
import textwrap
from collections import Counter

import erros

CATEGORIAS_DEFEITO = ["inicializacao", "computacao", "desempenho", "controle", "excesso", "dados", "comissao"]
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA_CSV = os.path.join(AQUI, "..", "resultados", "dataset_codigos.csv")
SAIDA_AMPLIACAO_CSV = os.path.join(AQUI, "..", "resultados", "dataset_ampliacao_codigos.csv")
CAMPOS = ["id", "algoritmo", "categoria", "variante", "defeituoso", "parametros", "codigo_bruto", "codigo"]


def normalizar_corpo(codigo_fonte):
    # tira a linha "def nome(...):", porque o nome da função contém a categoria (seria cola para o modelo)
    linhas = codigo_fonte.strip("\n").split("\n")
    return textwrap.dedent("\n".join(linhas[1:]))


def extrair_exemplos(modulo=erros, sufixo="_v"):
    exemplos = []
    for nome_funcao, funcao in inspect.getmembers(modulo, inspect.isfunction):
        if funcao.__module__ != modulo.__name__ or nome_funcao.endswith("_correto"):
            continue  # as versões corretas não entram na base
        partes = nome_funcao.rsplit(sufixo, 1)  # <algoritmo>_<categoria>_v<número> (ou _a<número>)
        if len(partes) != 2 or not partes[1].isdigit():
            continue
        prefixo, variante = partes[0], int(partes[1])
        for cat in CATEGORIAS_DEFEITO:
            if prefixo.endswith(f"_{cat}"):
                algoritmo = prefixo[: -len(cat) - 1]
                codigo_fonte = inspect.getsource(funcao)
                exemplos.append({
                    "id": f"{algoritmo}_{cat}{sufixo}{variante}", "algoritmo": algoritmo, "categoria": cat,
                    "variante": variante, "defeituoso": 1,
                    # os parâmetros ficam à parte; sem eles "lista" pareceria uma variável sem valor
                    "parametros": ",".join(inspect.signature(funcao).parameters),
                    "codigo_bruto": codigo_fonte.strip("\n"), "codigo": normalizar_corpo(codigo_fonte),
                })
                break
    return exemplos


def salvar(exemplos, caminho):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(exemplos)


def main():
    exemplos = extrair_exemplos()
    salvar(exemplos, SAIDA_CSV)

    print(f"Total de exemplos: {len(exemplos)}")
    print("\nDistribuição por categoria:")
    for cat, qtd in sorted(Counter(e["categoria"] for e in exemplos).items()):
        print(f"  {cat:16s}: {qtd}")
    print("\nDistribuição por algoritmo:")
    for alg, qtd in sorted(Counter(e["algoritmo"] for e in exemplos).items()):
        print(f"  {alg:20s}: {qtd}")
    print(f"\nTabela salva em: {os.path.abspath(SAIDA_CSV)}")

    if not os.path.exists(os.path.join(AQUI, "erros_ampliacao.py")):
        print("\nAviso: erros_ampliacao.py não existe. Rode antes python gerar_ampliacao.py.")
        return
    import erros_ampliacao
    ampliacao = extrair_exemplos(erros_ampliacao, "_a")
    salvar(ampliacao, SAIDA_AMPLIACAO_CSV)
    print(f"\nExemplos extras (só treino): {len(ampliacao)} "
          f"{dict(sorted(Counter(e['categoria'] for e in ampliacao).items()))}")
    print(f"Salvos em: {os.path.abspath(SAIDA_AMPLIACAO_CSV)}")


if __name__ == "__main__":
    main()
