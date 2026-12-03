"""
Etapa 6 do pipeline: testa se o modelo reconhece o defeito ou só o programa.
Treina sem um dos 10 algoritmos-base e testa nos 42 exemplos dele (repetido para os 10), e compara com
uma validação em que todo algoritmo aparece no treino e com o baseline por regras sobre a AST, que não
aprende com os dados. Também mede se renomear variáveis muda as previsões.
Grava generalizacao.json e o gráfico. Para rodar: python generalizacao.py
"""

import os

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold

from comum import (ATRIBUTOS, CONFIG_RF, DIR_RESULTADOS, NOMES, RANDOM_STATE, USAR_AMPLIACAO, algoritmo_fora,
                   carregar_ampliacao, carregar_features, dividir_treino_teste, ler_json, plt, random_forest,
                   regras_ast, salvar_figura, salvar_json, treinar)
from reescrita import comentar, features_de, renomear


def main():
    df = carregar_features()
    ampliacao = carregar_ampliacao() if USAR_AMPLIACAO else None
    fab = lambda: random_forest(**CONFIG_RF)
    y = df["categoria"]

    visto = pd.Series(index=df.index, dtype=object)
    for tr, va in StratifiedKFold(10, shuffle=True, random_state=RANDOM_STATE).split(df, y):
        visto.iloc[va] = treinar(fab, df.iloc[tr], ATRIBUTOS, ampliacao).predict(df.iloc[va][ATRIBUTOS])
    fora = algoritmo_fora(fab, df, ATRIBUTOS, ampliacao)
    por_alg = {a: {"visto": float(accuracy_score(y[df.algoritmo == a], visto[df.algoritmo == a])),
                   "nunca_visto": float(accuracy_score(y[df.algoritmo == a], fora[df.algoritmo == a]))}
               for a in sorted(df["algoritmo"].unique())}
    r = {"f1_visto": float(f1_score(y, visto, average="macro")), "f1_nunca_visto": float(f1_score(y, fora, average="macro")),
         "acuracia_visto": float(accuracy_score(y, visto)), "acuracia_nunca_visto": float(accuracy_score(y, fora)),
         "por_algoritmo": por_alg}
    print(f"Generalização (420 exemplos do grupo): F1 com algoritmo visto {r['f1_visto']:.3f}, nunca visto {r['f1_nunca_visto']:.3f}")
    for a, v in sorted(por_alg.items(), key=lambda kv: kv[1]["nunca_visto"]):
        print(f"  {a:18s} acurácia visto {v['visto']:.2f}, nunca visto {v['nunca_visto']:.2f}")

    # as regras não aprendem com os dados: aplicá-las às 420 funções equivale a testar com todo algoritmo fora
    pred_regras = regras_ast(df)
    categorias = sorted(y.unique())
    f1_cat = f1_score(y, pred_regras, labels=categorias, average=None, zero_division=0)
    regras = {"f1_macro": float(f1_score(y, pred_regras, average="macro")),
              "acuracia": float(accuracy_score(y, pred_regras)),
              "f1_por_categoria": {c: float(v) for c, v in zip(categorias, f1_cat)}}
    print(f"Regras sobre a AST nas 420 funções: F1 {regras['f1_macro']:.3f} ("
          + ", ".join(f"{NOMES[c]} {v:.2f}" for c, v in regras["f1_por_categoria"].items()) + ")")

    # robustez a reescritas que não mudam o defeito (teste, 84 exemplos)
    treino, teste = dividir_treino_teste(df)
    modelo = treinar(fab, treino, ATRIBUTOS, ampliacao)
    original = modelo.predict(teste[ATRIBUTOS])
    pares = list(zip(teste["codigo_limpo"], teste["parametros"]))
    robustez = {}
    for rotulo, gerar in (("comentarios", lambda c, p: (comentar(c), p)), ("nomes curtos", lambda c, p: renomear(c, p, "curto")),
                          ("nomes longos", lambda c, p: renomear(c, p, "longo"))):
        pred = modelo.predict(features_de((gerar(c, p) for c, p in pares), ATRIBUTOS))
        robustez[rotulo] = float((pred == original).mean())
    print("Robustez no teste: " + ", ".join(f"{k}: {v:.0%} das previsões iguais" for k, v in robustez.items()))

    inicial = None
    if os.path.exists(os.path.join(DIR_RESULTADOS, "estudo_decisoes.json")):
        inicial = ler_json("estudo_decisoes.json")["generalizacao_420"]["inicial"]
    salvar_json("generalizacao.json", {"final": r, "inicial": inicial, "regras_ast": regras, "robustez": robustez})

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    x = np.arange(2)
    grupos = ([("Antes do refinamento", inicial, "#b5b4ad")] if inicial else []) + [("Modelo final", r, "#2a78d6")]
    largura = 0.36
    for k, (nome, dados, cor) in enumerate(grupos):
        valores = [dados["f1_visto"], dados["f1_nunca_visto"]]
        desloc = (k - (len(grupos) - 1) / 2) * largura
        barras = ax.bar(x + desloc, valores, largura * 0.92, color=cor, label=nome)
        for b, v in zip(barras, valores):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.2f}".replace(".", ","), ha="center", fontsize=9)
    ax.axhline(1 / 7, color="#8a8984", ls="--", lw=1)
    ax.text(1.55, 1 / 7 + 0.01, "acaso", ha="right", fontsize=8, color="#52514e")
    ax.set_xticks(x, ["Algoritmo visto no treino", "Algoritmo nunca visto"])
    ax.set_ylabel("F1-score")
    ax.set_ylim(0, 1)
    ax.grid(axis="y", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    ax.set_title("O modelo reconhece o defeito ou o programa?", loc="left", fontsize=11)
    salvar_figura(fig, "generalizacao_visto_nao_visto.png")


if __name__ == "__main__":
    main()
