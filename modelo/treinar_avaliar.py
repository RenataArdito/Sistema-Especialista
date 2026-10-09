"""
Etapa 3 do pipeline: treina o Random Forest final e avalia no conjunto de teste (lido uma vez só).
Também mede quais categorias se confundem, classificando cada exemplo de treino com um modelo que não o viu.
Grava modelo_final.joblib, avaliacao_final.json e avaliacao_confusao.png em resultados/.
Para rodar: python treinar_avaliar.py
"""

import os

import joblib
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold

from comum import (ATRIBUTOS, CONFIG_RF, DIR_RESULTADOS, NOMES, RANDOM_STATE, USAR_AMPLIACAO, carregar_ampliacao,
                   carregar_features, dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, treinar)


def main():
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if USAR_AMPLIACAO else None
    classes = sorted(treino["categoria"].unique())
    fab = lambda: random_forest(**CONFIG_RF)
    print(f"Modelo final: Random Forest com {CONFIG_RF['n_estimators']} árvores, {len(ATRIBUTOS)} atributos, "
          f"treino com {len(treino)} exemplos do grupo"
          + (f" e {len(ampliacao)} exemplos extras" if ampliacao is not None else ""))

    modelo = treinar(fab, treino, ATRIBUTOS, ampliacao)
    joblib.dump({"modelo": modelo, "atributos": ATRIBUTOS}, os.path.join(DIR_RESULTADOS, "modelo_final.joblib"))

    # teste, lido uma vez só
    proba = modelo.predict_proba(teste[ATRIBUTOS])
    ordem = np.argsort(-proba, axis=1)
    pred = modelo.classes_[ordem[:, 0]]
    p, r, f, s = precision_recall_fscore_support(teste["categoria"], pred, labels=classes, zero_division=0)
    por_cat = {c: {"precisao": float(p[i]), "recall": float(r[i]), "f1": float(f[i]), "suporte": int(s[i])}
               for i, c in enumerate(classes)}
    acc, f1 = accuracy_score(teste["categoria"], pred), f1_score(teste["categoria"], pred, average="macro")
    print(f"\nTeste (84 exemplos, lido uma vez): acurácia {acc:.3f}, F1 {f1:.3f}")
    for c, v in sorted(por_cat.items(), key=lambda kv: -kv[1]["f1"]):
        print(f"  {c:14s} precisão {v['precisao']:.2f}, recall {v['recall']:.2f}, F1 {v['f1']:.2f}")

    # confusões: o teste tem só 12 exemplos por categoria, então medimos no treino
    oof = pd.Series(index=treino.index, dtype=object)
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE).split(treino, treino["categoria"]):
        oof.iloc[va] = treinar(fab, treino.iloc[tr], ATRIBUTOS, ampliacao).predict(treino.iloc[va][ATRIBUTOS])
    m = confusion_matrix(treino["categoria"], oof, labels=classes, normalize="true")
    pares = sorted(({"real": a, "previsto": b, "fracao": float(m[i, j]),
                     "frase": f"{m[i, j]:.0%} dos exemplos de {NOMES[a].lower()} foram classificados como "
                              f"{NOMES[b].lower()}"}
                    for i, a in enumerate(classes) for j, b in enumerate(classes) if i != j and m[i, j] > 0),
                   key=lambda d: -d["fracao"])
    print("\nConfusões mais frequentes (treino, cada exemplo classificado por um modelo que não o viu):")
    for d in pares[:5]:
        print("  - " + d["frase"])

    previsoes = [{"id": linha["id"], "algoritmo": linha["algoritmo"], "codigo": linha["codigo_limpo"],
                  "parametros": linha["parametros"], "real": linha["categoria"], "prevista": modelo.classes_[ordem[i, 0]],
                  "confianca": float(proba[i, ordem[i, 0]]), "segunda": modelo.classes_[ordem[i, 1]],
                  "acertou": bool(modelo.classes_[ordem[i, 0]] == linha["categoria"])}
                 for i, linha in teste.iterrows()]
    salvar_json("avaliacao_final.json", {
        "atributos": ATRIBUTOS, "config_rf": CONFIG_RF, "usa_ampliacao": ampliacao is not None,
        "n_treino": len(treino), "n_ampliacao": 0 if ampliacao is None else len(ampliacao), "n_teste": len(teste),
        "classes": classes, "teste_acuracia": float(acc), "teste_f1": float(f1), "teste_por_categoria": por_cat,
        "teste_matriz_confusao": confusion_matrix(teste["categoria"], pred, labels=classes).tolist(),
        "matriz_confusao_treino": m.tolist(), "pares_confundidos": pares[:10], "previsoes": previsoes,
    })

    rot = [NOMES[c] for c in classes]
    fig, ax = plt.subplots(figsize=(7.5, 6))
    sns.heatmap(m * 100, annot=True, fmt=".0f", cmap="Blues", vmin=0, vmax=100, xticklabels=rot, yticklabels=rot,
                linewidths=1, linecolor="white", cbar_kws={"label": "% dos exemplos da categoria real"}, ax=ax)
    ax.set_xlabel("Categoria prevista pelo modelo")
    ax.set_ylabel("Categoria real")
    ax.set_title("Para onde vão os exemplos de cada categoria (%)", loc="left", fontsize=11)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "avaliacao_confusao.png")


if __name__ == "__main__":
    main()
