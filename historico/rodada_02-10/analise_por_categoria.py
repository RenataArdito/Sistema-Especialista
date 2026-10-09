"""
analise_por_categoria.py
=========================
DESEMPENHO POR CATEGORIA do modelo final (versao simplificada do refinamento).

1. Precisao, recall e F1 de cada categoria no conjunto de teste (12 exemplos
   por categoria), lido uma unica vez.
2. Matriz de confusao e pares de categorias mais confundidos. Como o teste tem
   so' 12 exemplos por categoria, as porcentagens de confusao sao calculadas no
   treino: cada um dos 336 exemplos e' classificado por um modelo que nao o viu
   (validacao cruzada de 5 partes), o que da' 48 exemplos por categoria.
   Os pares sao descritos em frases simples, por exemplo:
   "31% dos exemplos de dados foram classificados como computacao".

Uso:
    python analise_por_categoria.py
Gera (em ../resultados/):
    analise_por_categoria.json, analise_por_categoria_confusao.png
"""

import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold

from comum import (RANDOM_STATE, carregar_ampliacao, carregar_features, config_final, dividir_treino_teste, plt,
                   random_forest, salvar_figura, salvar_json, treinar)

NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}


def main():
    final = config_final()
    cols, cfg = final["features"], final["config_rf"]
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if final["usar_ampliacao"] else None
    classes = sorted(treino["categoria"].unique())
    fab = lambda: random_forest(**cfg)  # noqa: E731

    # ---- 1. por categoria no teste
    pred_te = treinar(fab, treino, cols, ampliacao).predict(teste[cols])
    p, r, f, s = precision_recall_fscore_support(teste["categoria"], pred_te, labels=classes, zero_division=0)
    por_categoria = {c: {"precisao": float(p[i]), "recall": float(r[i]), "f1": float(f[i]), "suporte": int(s[i])}
                     for i, c in enumerate(classes)}
    print(f"Teste: acuracia {accuracy_score(teste['categoria'], pred_te):.3f} | "
          f"F1 {f1_score(teste['categoria'], pred_te, average='macro'):.3f}")
    for c, v in sorted(por_categoria.items(), key=lambda kv: -kv[1]["f1"]):
        print(f"  {c:14s} precisao {v['precisao']:.2f} | recall {v['recall']:.2f} | F1 {v['f1']:.2f}")

    # ---- 2. confusao fora da amostra no treino
    pred_oof = pd.Series(index=treino.index, dtype=object)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    for tr, va in cv.split(treino, treino["categoria"]):
        modelo = treinar(fab, treino.iloc[tr], cols, ampliacao)
        pred_oof.iloc[va] = modelo.predict(treino.iloc[va][cols])
    m = confusion_matrix(treino["categoria"], pred_oof, labels=classes, normalize="true")
    pares = []
    for i, a in enumerate(classes):
        for j, b in enumerate(classes):
            if i != j and m[i, j] > 0:
                pares.append({"real": a, "previsto": b, "fracao": float(m[i, j]),
                              "frase": f"{m[i, j]:.0%} dos exemplos de {NOMES[a]} foram classificados como {NOMES[b]}"})
    pares.sort(key=lambda d: -d["fracao"])
    print("\nConfusoes mais frequentes (treino, cada exemplo classificado por um modelo que nao o viu):")
    for d in pares[:6]:
        print("  - " + d["frase"])

    salvar_json("analise_por_categoria.json", {
        "classes": classes, "teste_acuracia": float(accuracy_score(teste["categoria"], pred_te)),
        "teste_f1": float(f1_score(teste["categoria"], pred_te, average="macro")),
        "teste_por_categoria": por_categoria,
        "teste_matriz_confusao": confusion_matrix(teste["categoria"], pred_te, labels=classes).tolist(),
        "acerto_por_categoria_treino": {c: float(m[i, i]) for i, c in enumerate(classes)},
        "matriz_confusao_treino": m.tolist(), "pares_confundidos": pares[:10],
    })

    rot = [NOMES[c] for c in classes]
    fig, ax = plt.subplots(figsize=(7.5, 6))
    sns.heatmap(m * 100, annot=True, fmt=".0f", cmap="Blues", vmin=0, vmax=100, xticklabels=rot, yticklabels=rot,
                linewidths=1, linecolor="white", cbar_kws={"label": "% dos exemplos da categoria real"}, ax=ax)
    ax.set_xlabel("Categoria prevista pelo modelo")
    ax.set_ylabel("Categoria real")
    ax.set_title("Para onde vão os exemplos de cada categoria (%)", loc="left", fontsize=11)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "analise_por_categoria_confusao.png")


if __name__ == "__main__":
    main()
