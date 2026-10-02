"""
ajuste_parametros.py
=====================
AJUSTE DOS PARAMETROS DO MODELO.

1. Busca em grade (GridSearchCV) dos hiperparametros do Random Forest, com
   validacao cruzada estratificada de 5 partes DENTRO do treino (336
   exemplos). O conjunto de teste nao participa da escolha.
2. Comparacao justa: a configuracao padrao e a ajustada sao reavaliadas na
   mesma validacao cruzada repetida (5 x 3) usada em comparacao_algoritmos.py
   e lidas uma unica vez no teste.
3. Curvas de sensibilidade: efeito isolado de cada hiperparametro (os demais
   fixos na melhor configuracao), para entender o que de fato importa.
4. Para que a comparacao com outros algoritmos continue justa depois do
   ajuste, os concorrentes mais fortes da comparacao recebem uma busca em
   grade menor, com o mesmo protocolo.

A melhor configuracao do Random Forest é gravada em ajuste_parametros.json
e usada pelas etapas seguintes (relevancia, analise por categoria e
generalizacao).

Uso:
    python ajuste_parametros.py
Gera (em ../resultados/):
    ajuste_parametros.json, ajuste_parametros_sensibilidade.png,
    ajuste_parametros_comparacao.png
"""

import time

import numpy as np
from sklearn.base import clone
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score, validation_curve
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from comparacao_algoritmos import teste_t_corrigido
from comum import (ARQ_AJUSTE, CONFIG_RF_PADRAO, CV_PARTES, RANDOM_STATE, carregar_features, cv_repetida,
                   dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, xy)

RS = RANDOM_STATE
GRADE_RF = {
    "n_estimators": [200, 500],
    "max_features": ["sqrt", "log2", 0.2, 0.35, 0.5],
    "max_depth": [None, 10, 20],
    "min_samples_leaf": [1, 2, 4],
    "class_weight": ["balanced", None],
    "criterion": ["gini", "entropy"],
}
SENSIBILIDADE = {
    "n_estimators": [10, 25, 50, 100, 200, 300, 500, 800],
    "max_features": [0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0],
    "max_depth": [2, 4, 6, 8, 12, 16, 24],
    "min_samples_leaf": [1, 2, 3, 4, 6, 8, 12],
}
TITULOS = {"n_estimators": "Número de árvores", "max_features": "Fração de atributos por divisão",
           "max_depth": "Profundidade máxima", "min_samples_leaf": "Mínimo de exemplos por folha"}

pipe = lambda modelo: Pipeline([("escala", StandardScaler()), ("modelo", modelo)])  # noqa: E731
CONCORRENTES = {
    "Regressão Logística": (pipe(LogisticRegression(max_iter=5000, random_state=RS)),
                            {"modelo__C": [0.01, 0.1, 1, 10, 100], "modelo__class_weight": [None, "balanced"]}),
    "Rede Neural (MLP)": (pipe(MLPClassifier(max_iter=3000, random_state=RS)),
                          {"modelo__hidden_layer_sizes": [(32,), (64,), (128,), (64, 32)],
                           "modelo__alpha": [1e-4, 1e-2, 1.0]}),
    "Gradient Boosting": (GradientBoostingClassifier(random_state=RS),
                          {"n_estimators": [100, 300], "learning_rate": [0.05, 0.1], "max_depth": [2, 3, 4],
                           "subsample": [0.8, 1.0]}),
    "Extra Trees": (ExtraTreesClassifier(n_estimators=500, random_state=RS),
                    {"max_features": ["sqrt", 0.35, 0.5], "min_samples_leaf": [1, 2],
                     "class_weight": [None, "balanced"]}),
    "SVM (kernel RBF)": (pipe(SVC(class_weight="balanced", random_state=RS)),
                         {"modelo__C": [0.1, 1, 10, 100], "modelo__gamma": ["scale", 0.01, 0.001]}),
}


def avaliar(modelo, X_tr, y_tr, X_te, y_te, cv):
    """F1-macro na validacao cruzada repetida (treino) e leitura unica no teste."""
    cv_f1 = cross_val_score(modelo, X_tr, y_tr, cv=cv, scoring="f1_macro", n_jobs=-1)
    pred = clone(modelo).fit(X_tr, y_tr).predict(X_te)
    return {"cv_f1_macro": cv_f1.tolist(), "cv_f1_media": float(cv_f1.mean()),
            "cv_f1_desvio": float(cv_f1.std(ddof=1)), "teste_acuracia": float(accuracy_score(y_te, pred)),
            "teste_f1_macro": float(f1_score(y_te, pred, average="macro"))}


def para_json(params: dict) -> dict:
    return {k.replace("modelo__", ""): (list(v) if isinstance(v, tuple) else v) for k, v in params.items()}


def figura_comparacao(todos: dict) -> None:
    """Barras do F1 na validacao cruzada (media +/- desvio) e losango do F1 no teste."""
    ordem = sorted(todos, key=lambda k: todos[k]["cv_f1_media"])
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    y = np.arange(len(ordem))
    medias = [todos[k]["cv_f1_media"] for k in ordem]
    desvios = [todos[k]["cv_f1_desvio"] for k in ordem]
    cores = ["#2a78d6" if k.startswith("Random Forest") else "#b5b4ad" for k in ordem]
    ax.barh(y, medias, xerr=desvios, color=cores, height=0.6, error_kw={"ecolor": "#52514e", "lw": 1})
    ax.scatter([todos[k]["teste_f1_macro"] for k in ordem], y, marker="D", s=30, color="#0b0b0b", zorder=5,
               label="F1-macro no teste")
    for yi, m, k in zip(y, medias, ordem):
        cor_texto = "white" if k.startswith("Random Forest") else "#0b0b0b"
        ax.text(0.01, yi, f"{m:.3f}".replace(".", ","), va="center", fontsize=8, color=cor_texto)
    ax.set_yticks(y, ordem)
    ax.set_xlim(0, 1)
    ax.set_xlabel("F1-score macro (média ± desvio na validação cruzada 5 × 3)")
    ax.grid(axis="x", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Algoritmos após o ajuste de parâmetros", loc="left", fontsize=11)
    salvar_figura(fig, "ajuste_parametros_comparacao.png")


def main():
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    X_tr, y_tr = xy(treino)
    X_te, y_te = xy(teste)
    cv_busca = StratifiedKFold(n_splits=CV_PARTES, shuffle=True, random_state=RS)
    cv_rep = cv_repetida()
    n_val = len(treino) // CV_PARTES

    # ---------------------------------------------------- 1. busca em grade do RF
    n_comb = int(np.prod([len(v) for v in GRADE_RF.values()]))
    print(f"Busca em grade do Random Forest: {n_comb} combinacoes x {CV_PARTES} partes = {n_comb * CV_PARTES} treinos")
    inicio = time.time()
    busca = GridSearchCV(random_forest(), GRADE_RF, cv=cv_busca, scoring="f1_macro", n_jobs=-1)
    busca.fit(X_tr, y_tr)
    melhor = dict(busca.best_params_)
    print(f"  concluida em {time.time() - inicio:.0f}s | melhor F1 na busca = {busca.best_score_:.3f}")
    print(f"  melhor configuracao: {melhor}")

    tabela_busca = sorted(
        ({"params": para_json(p), "f1_media": float(m), "f1_desvio": float(s)}
         for p, m, s in zip(busca.cv_results_["params"], busca.cv_results_["mean_test_score"],
                            busca.cv_results_["std_test_score"])), key=lambda r: -r["f1_media"])
    # efeito marginal de cada hiperparametro: media do F1 sobre todas as combinacoes com aquele valor
    marginal = {}
    for hp, valores in GRADE_RF.items():
        marginal[hp] = {str(v): float(np.mean([r["f1_media"] for r in tabela_busca if r["params"][hp] == v]))
                        for v in valores}

    # ---------------------------------------------------- 2. padrao x ajustado
    print("\nReavaliacao na validacao cruzada repetida (5 x 3) e no teste:")
    rf_padrao = avaliar(random_forest(), X_tr, y_tr, X_te, y_te, cv_rep)
    rf_ajustado = avaliar(random_forest(**melhor), X_tr, y_tr, X_te, y_te, cv_rep)
    t, p = teste_t_corrigido(rf_ajustado["cv_f1_macro"], rf_padrao["cv_f1_macro"], len(treino) - n_val, n_val)
    for nome, r in (("RF padrao", rf_padrao), ("RF ajustado", rf_ajustado)):
        print(f"  {nome:12s} CV F1 = {r['cv_f1_media']:.3f} +/- {r['cv_f1_desvio']:.3f} | "
              f"teste F1 = {r['teste_f1_macro']:.3f} | acuracia = {r['teste_acuracia']:.3f}")
    print(f"  ganho na validacao cruzada = {rf_ajustado['cv_f1_media'] - rf_padrao['cv_f1_media']:+.3f} (p = {p:.3f})")

    # ---------------------------------------------------- 3. curvas de sensibilidade
    print("\nCurvas de sensibilidade (validacao cruzada 5 partes no treino):")
    curvas = {}
    for hp, valores in SENSIBILIDADE.items():
        base = {k: v for k, v in melhor.items() if k != hp}
        tr, va = validation_curve(random_forest(**base), X_tr, y_tr, param_name=hp, param_range=valores,
                                  cv=cv_busca, scoring="f1_macro", n_jobs=-1)
        curvas[hp] = {"valores": [str(v) for v in valores],
                      "treino_media": tr.mean(1).tolist(), "validacao_media": va.mean(1).tolist(),
                      "validacao_desvio": va.std(1).tolist()}
        print(f"  {hp:17s} " + "  ".join(f"{v}:{s:.3f}" for v, s in zip(valores, va.mean(1))))

    fig, eixos = plt.subplots(2, 2, figsize=(9.5, 6.5), sharey=True)
    for ax, (hp, c) in zip(eixos.ravel(), curvas.items()):
        x = np.arange(len(c["valores"]))
        va, dp = np.array(c["validacao_media"]), np.array(c["validacao_desvio"])
        ax.plot(x, c["treino_media"], color="#b5b4ad", lw=2, marker="o", ms=4, label="treino")
        ax.plot(x, va, color="#2a78d6", lw=2, marker="o", ms=5, label="validação")
        ax.fill_between(x, va - dp, va + dp, color="#2a78d6", alpha=0.12, lw=0)
        ax.set_xticks(x, c["valores"], fontsize=8)
        ax.set_title(TITULOS[hp], loc="left", fontsize=10)
        ax.grid(axis="y", color="#e6e5e0", lw=0.8)
        ax.spines[["top", "right"]].set_visible(False)
    eixos[0, 0].set_ylabel("F1-score macro")
    eixos[1, 0].set_ylabel("F1-score macro")
    eixos[0, 0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Sensibilidade do Random Forest a cada hiperparâmetro (demais fixos na melhor configuração)",
                 fontsize=10, x=0.01, ha="left")
    salvar_figura(fig, "ajuste_parametros_sensibilidade.png")

    # ---------------------------------------------------- 4. concorrentes ajustados
    print("\nAjuste dos concorrentes (mesmo protocolo):")
    concorrentes = {}
    for nome, (modelo, grade) in CONCORRENTES.items():
        inicio = time.time()
        b = GridSearchCV(modelo, grade, cv=cv_busca, scoring="f1_macro", n_jobs=-1).fit(X_tr, y_tr)
        r = avaliar(b.best_estimator_, X_tr, y_tr, X_te, y_te, cv_rep)
        t_c, p_c = teste_t_corrigido(rf_ajustado["cv_f1_macro"], r["cv_f1_macro"], len(treino) - n_val, n_val)
        concorrentes[nome] = {**r, "melhor_configuracao": para_json(b.best_params_),
                              "rf_menos_este": rf_ajustado["cv_f1_media"] - r["cv_f1_media"], "p_valor": p_c}
        print(f"  {nome:22s} CV F1 = {r['cv_f1_media']:.3f} | teste F1 = {r['teste_f1_macro']:.3f} | "
              f"RF ajustado - este = {concorrentes[nome]['rf_menos_este']:+.3f} (p = {p_c:.3f}) "
              f"[{time.time() - inicio:.0f}s] {para_json(b.best_params_)}")

    todos = {"Random Forest (ajustado)": rf_ajustado, **concorrentes}
    figura_comparacao(todos)

    salvar_json(ARQ_AJUSTE, {
        "configuracao_padrao": CONFIG_RF_PADRAO, "melhor_configuracao": melhor,
        "grade": {k: [str(v) for v in vs] for k, vs in GRADE_RF.items()}, "n_combinacoes": n_comb,
        "cv_busca_partes": CV_PARTES, "melhor_f1_busca": float(busca.best_score_),
        "top10_busca": tabela_busca[:10], "efeito_marginal": marginal,
        "rf_padrao": rf_padrao, "rf_ajustado": rf_ajustado,
        "ganho_cv": rf_ajustado["cv_f1_media"] - rf_padrao["cv_f1_media"], "p_valor_ganho": p, "t_ganho": t,
        "sensibilidade": curvas, "concorrentes_ajustados": concorrentes,
    })
    print(f"Configuracao refinada salva em resultados/{ARQ_AJUSTE}")


if __name__ == "__main__":
    main()
