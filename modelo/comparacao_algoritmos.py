"""
Etapa 4 do pipeline: compara o Random Forest com a Regressão Logística e a Árvore de Decisão.
Os três usam os mesmos atributos e os mesmos exemplos extras no treino; cada um é medido na
validação cruzada (média e desvio de 15 medidas) e lido uma vez no teste.
Para rodar: python comparacao_algoritmos.py
"""

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from comum import (ATRIBUTOS, CONFIG_RF, RANDOM_STATE, USAR_AMPLIACAO, carregar_ampliacao, carregar_features,
                   cv_com_ampliacao, dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, treinar)


def algoritmos(config_rf):
    return {
        "Random Forest": lambda: random_forest(**config_rf),
        "Regressão Logística": lambda: make_pipeline(StandardScaler(), LogisticRegression(
            max_iter=5000, class_weight="balanced", random_state=RANDOM_STATE)),
        "Árvore de Decisão": lambda: DecisionTreeClassifier(class_weight="balanced", random_state=RANDOM_STATE),
    }


def main():
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if USAR_AMPLIACAO else None
    cols = ATRIBUTOS
    resultados = {}
    print("Comparação (validação cruzada 5 x 3 no treino; teste lido uma vez):")
    for nome, fab in algoritmos(CONFIG_RF).items():
        f1 = cv_com_ampliacao(fab, treino, cols, ampliacao)
        pred = treinar(fab, treino, cols, ampliacao).predict(teste[cols])
        resultados[nome] = {"f1_media": float(np.mean(f1)), "f1_desvio": float(np.std(f1, ddof=1)),
                            "teste_acuracia": float(accuracy_score(teste["categoria"], pred)),
                            "teste_f1": float(f1_score(teste["categoria"], pred, average="macro"))}
        r = resultados[nome]
        print(f"  {nome:22s} F1 = {r['f1_media']:.3f} +/- {r['f1_desvio']:.3f}, teste: acurácia "
              f"{r['teste_acuracia']:.3f}, F1 {r['teste_f1']:.3f}")
    salvar_json("comparacao_algoritmos.json", {"protocolo": "validacao cruzada 5 x 3 no treino; teste lido uma vez",
                                               "n_atributos": len(cols), "usa_ampliacao": ampliacao is not None,
                                               "algoritmos": resultados})

    nomes = list(resultados)
    fig, ax = plt.subplots(figsize=(7, 4))
    medias = [resultados[n]["f1_media"] for n in nomes]
    ax.bar(nomes, medias, yerr=[resultados[n]["f1_desvio"] for n in nomes], capsize=6, width=0.55,
           color=["#2a78d6" if n == "Random Forest" else "#b5b4ad" for n in nomes],
           error_kw={"ecolor": "#52514e", "lw": 1})
    for i, m in enumerate(medias):
        ax.text(i, m / 2, f"{m:.2f}".replace(".", ","), ha="center", color="white" if i == 0 else "#0b0b0b", fontsize=10)
    ax.axhline(1 / 7, color="#8a8984", ls="--", lw=1)
    ax.text(len(nomes) - 0.5, 1 / 7 + 0.01, "acaso (1/7)", ha="right", fontsize=8, color="#52514e")
    ax.set_ylabel("F1-score (média ± desvio)")
    ax.set_ylim(0, 1)
    ax.grid(axis="y", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Comparação de algoritmos (validação cruzada no treino)", loc="left", fontsize=11)
    salvar_figura(fig, "comparacao_algoritmos.png")


if __name__ == "__main__":
    main()
