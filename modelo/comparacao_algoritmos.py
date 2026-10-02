"""
comparacao_algoritmos.py
=========================
COMPARACAO DO RANDOM FOREST COM OUTROS ALGORITMOS DE CLASSIFICACAO.

O artigo (Secao 2.3.1) cita arvores de decisao, KNN, SVM e metodos ensemble
como alternativas ao Random Forest. Todos sao comparados nas MESMAS condicoes:

  - mesmos 86 atributos e mesma divisao 80/20 da primeira avaliacao;
  - configuracao padrao de cada algoritmo (nenhum recebe ajuste fino aqui,
    para que a comparacao nao favoreca nenhum deles);
  - padronizacao (media 0, desvio 1) para os algoritmos sensiveis a escala
    (KNN, SVM, regressao logistica, rede neural), ajustada dentro de cada
    particao de treino por meio de Pipeline (sem vazamento do teste);
  - validacao cruzada 5 partes x 3 repeticoes SOMENTE no treino (15 medidas
    por algoritmo) e uma unica leitura no conjunto de teste.

A diferenca entre o Random Forest e cada concorrente é testada com o teste t
corrigido para reamostragem (Nadeau e Bengio, 2003), adequado a medidas de
validacao cruzada, que nao sao independentes entre si.

Uso:
    python comparacao_algoritmos.py
Gera (em ../resultados/):
    comparacao_algoritmos.json, comparacao_algoritmos.png,
    comparacao_algoritmos_por_categoria.png
"""

import time

import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.base import clone
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import cross_validate
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from comum import (CV_PARTES, CV_REPETICOES, RANDOM_STATE, carregar_features, cv_repetida,
                   dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, xy)

RS = RANDOM_STATE
ALGORITMOS = {
    "Random Forest": random_forest(),
    "Extra Trees": ExtraTreesClassifier(n_estimators=300, class_weight="balanced", random_state=RS),
    "Gradient Boosting": GradientBoostingClassifier(random_state=RS),
    "Árvore de Decisão": DecisionTreeClassifier(class_weight="balanced", random_state=RS),
    "SVM (kernel RBF)": make_pipeline(StandardScaler(), SVC(class_weight="balanced", random_state=RS)),
    "Regressão Logística": make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000, random_state=RS)),
    "Rede Neural (MLP)": make_pipeline(StandardScaler(), MLPClassifier(hidden_layer_sizes=(64,), max_iter=3000,
                                                                       random_state=RS)),
    "KNN (k = 5)": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
    "Naive Bayes Gaussiano": GaussianNB(),
    "Classificador de maioria": DummyClassifier(strategy="most_frequent"),
}
FAMILIA = {
    "Random Forest": "ensemble (bagging de árvores)", "Extra Trees": "ensemble (árvores aleatorizadas)",
    "Gradient Boosting": "ensemble (boosting de árvores)", "Árvore de Decisão": "árvore única",
    "SVM (kernel RBF)": "margem máxima", "Regressão Logística": "linear",
    "Rede Neural (MLP)": "rede neural", "KNN (k = 5)": "vizinhança",
    "Naive Bayes Gaussiano": "probabilístico", "Classificador de maioria": "referência (sem aprendizado)",
}


def teste_t_corrigido(a, b, n_treino, n_validacao):
    """Teste t pareado corrigido para validacao cruzada repetida (Nadeau e Bengio, 2003).
    A variancia e' inflada por n_validacao/n_treino porque as particoes se sobrepoem."""
    d = np.asarray(a) - np.asarray(b)
    k = len(d)
    var = d.var(ddof=1)
    if var == 0:
        return 0.0, 1.0
    t = d.mean() / np.sqrt((1 / k + n_validacao / n_treino) * var)
    p = 2 * stats.t.sf(abs(t), df=k - 1)
    return float(t), float(p)


def main():
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    X_tr, y_tr = xy(treino)
    X_te, y_te = xy(teste)
    classes = sorted(y_tr.unique())
    cv = cv_repetida()
    n_val = len(treino) // CV_PARTES
    n_tr_cv = len(treino) - n_val
    print(f"Treino: {len(treino)} | Teste: {len(teste)} | validacao cruzada {CV_PARTES} partes x {CV_REPETICOES} repeticoes")

    resultados = {}
    for nome, modelo in ALGORITMOS.items():
        inicio = time.time()
        cv_res = cross_validate(modelo, X_tr, y_tr, cv=cv, scoring=["f1_macro", "accuracy"], n_jobs=-1)
        final = clone(modelo).fit(X_tr, y_tr)
        pred = final.predict(X_te)
        f1_cat = f1_score(y_te, pred, labels=classes, average=None, zero_division=0)
        resultados[nome] = {
            "familia": FAMILIA[nome],
            "cv_f1_macro": cv_res["test_f1_macro"].tolist(),
            "cv_f1_media": float(cv_res["test_f1_macro"].mean()),
            "cv_f1_desvio": float(cv_res["test_f1_macro"].std(ddof=1)),
            "cv_acuracia_media": float(cv_res["test_accuracy"].mean()),
            "teste_acuracia": float(accuracy_score(y_te, pred)),
            "teste_f1_macro": float(f1_score(y_te, pred, average="macro", zero_division=0)),
            "teste_f1_por_categoria": dict(zip(classes, map(float, f1_cat))),
            "tempo_treino_s": float(np.mean(cv_res["fit_time"])),
        }
        r = resultados[nome]
        print(f"  {nome:26s} CV F1 = {r['cv_f1_media']:.3f} +/- {r['cv_f1_desvio']:.3f} | "
              f"teste F1 = {r['teste_f1_macro']:.3f} | acuracia teste = {r['teste_acuracia']:.3f} "
              f"({time.time() - inicio:.1f}s)")

    rf = resultados["Random Forest"]["cv_f1_macro"]
    for nome, r in resultados.items():
        if nome == "Random Forest":
            continue
        t, p = teste_t_corrigido(rf, r["cv_f1_macro"], n_tr_cv, n_val)
        r["diferenca_rf"] = float(np.mean(rf) - r["cv_f1_media"])
        r["t_corrigido"], r["p_valor"] = t, p

    ranking = sorted(resultados, key=lambda k: -resultados[k]["cv_f1_media"])
    print("\nRanking (F1-macro medio na validacao cruzada):")
    for i, nome in enumerate(ranking, 1):
        r = resultados[nome]
        extra = "" if nome == "Random Forest" else f" | RF - este = {r['diferenca_rf']:+.3f} (p = {r['p_valor']:.3f})"
        print(f"  {i:2d}. {nome:26s} {r['cv_f1_media']:.3f}{extra}")

    salvar_json("comparacao_algoritmos.json", {
        "protocolo": {"cv_partes": CV_PARTES, "cv_repeticoes": CV_REPETICOES, "n_treino": len(treino),
                      "n_teste": len(teste), "teste_estatistico": "t corrigido de Nadeau e Bengio (2003)",
                      "metrica_principal": "f1_macro"},
        "classes": classes, "ranking": ranking, "algoritmos": resultados,
    })

    # ---- Figura 1: distribuicao do F1 na validacao cruzada (boxplot), RF destacado
    ordem = [n for n in ranking if n != "Classificador de maioria"]
    longo = pd.DataFrame([(n, v) for n in ordem for v in resultados[n]["cv_f1_macro"]],
                         columns=["algoritmo", "f1"])
    cores = {n: ("#2a78d6" if n == "Random Forest" else "#b5b4ad") for n in ordem}
    fig, ax = plt.subplots(figsize=(8.5, 5))
    sns.boxplot(data=longo, y="algoritmo", x="f1", hue="algoritmo", order=ordem, palette=cores, legend=False,
                width=0.55, linewidth=1, fliersize=3, ax=ax)
    teste_f1 = [resultados[n]["teste_f1_macro"] for n in ordem]
    ax.scatter(teste_f1, range(len(ordem)), marker="D", s=36, color="#0b0b0b", zorder=5,
               label="F1-macro no conjunto de teste")
    ax.axvline(1 / len(classes), color="#8a8984", ls="--", lw=1)
    ax.text(1 / len(classes) + 0.005, len(ordem) - 0.6, "acaso (1/7)", color="#52514e", fontsize=8)
    ax.set_xlabel("F1-score macro (15 medidas de validação cruzada no treino)")
    ax.set_ylabel("")
    ax.set_xlim(0, 1)
    ax.grid(axis="x", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.set_title("Comparação de algoritmos de classificação", loc="left", fontsize=11)
    sns.despine(ax=ax)
    salvar_figura(fig, "comparacao_algoritmos.png")

    # ---- Figura 2: F1 por categoria no teste, algoritmo x categoria
    mat = pd.DataFrame({n: resultados[n]["teste_f1_por_categoria"] for n in ordem}).T[classes]
    fig, ax = plt.subplots(figsize=(9, 5.2))
    sns.heatmap(mat, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, linewidths=1.5, linecolor="white",
                cbar_kws={"label": "F1-score (teste)"}, ax=ax)
    ax.set_xlabel("Categoria de defeito")
    ax.set_ylabel("")
    ax.set_title("F1-score por categoria e algoritmo (conjunto de teste, 12 exemplos por categoria)",
                 loc="left", fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "comparacao_algoritmos_por_categoria.png")
    print("Resultados salvos em resultados/comparacao_algoritmos*.{json,png}")


if __name__ == "__main__":
    main()
