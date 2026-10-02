"""
relevancia_features.py
=======================
A primeira avaliacao listou apenas a importancia de Gini (MDI) do Random
Forest. Essa medida é calculada no treino e favorece atributos com muitos
valores distintos (como num_caracteres), por isso aqui ela é confrontada
com outras quatro analises:

1. Importancia por permutacao (Breiman, 2001): queda do F1-macro quando os
   valores de um atributo sao embaralhados. Medida em dados NAO vistos: em
   cada uma das 5 partes da validacao cruzada no treino, o modelo é treinado
   em 4 partes e a permutacao é feita na parte separada (10 repeticoes).
2. Importancia por grupo: os atributos de um mesmo grupo sao embaralhados
   juntos, o que contorna a divisao de importancia entre atributos
   correlacionados.
3. Importancia por categoria: a mesma permutacao, medindo a queda do F1 de
   cada categoria isoladamente (quais atributos sustentam cada defeito).
4. Ablacao por grupo: o modelo é retreinado SEM cada grupo (e so com cada
   grupo) e reavaliado na validacao cruzada 5 x 3.
5. Curva de selecao: desempenho com os k atributos mais relevantes e o menor
   k a no maximo 0,01 de F1 do melhor (regra de parcimonia).

O conjunto de teste só é lido ao final, para o modelo com todos os
atributos e para o subconjunto escolhido na curva de selecao.

Uso:
    python relevancia_features.py
Gera (em ../resultados/):
    relevancia_features.json, relevancia_features_gini_permutacao.png,
    relevancia_features_grupos.png, relevancia_features_por_categoria.png,
    relevancia_features_selecao.png
"""

import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score, make_scorer
from sklearn.model_selection import StratifiedKFold, cross_val_score

from comum import (CV_PARTES, NOMES_FEATURES, RANDOM_STATE, carregar_features, config_refinada, cv_repetida,
                   dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, xy)

from preprocessamento import GRUPOS_FEATURES  # noqa: E402  (caminho ja inserido por comum)

REPETICOES_PERMUTACAO = 10
KS_SELECAO = [3, 5, 10, 15, 20, 30, 45, 60, 86]
TOLERANCIA_SELECAO = 0.01
NOMES_CATEGORIAS = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
                    "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}
NOMES_GRUPOS = {
    "tamanho do trecho": "Tamanho do trecho", "lacos e fluxo de execucao": "Laços e fluxo",
    "condicoes de controle": "Condições de controle", "inicializacao de variaveis": "Inicialização de variáveis",
    "operacoes aritmeticas": "Operações aritméticas", "acesso a dados": "Acesso a dados",
    "custo computacional": "Custo computacional", "codigo redundante": "Código redundante",
    "literais e constantes": "Literais e constantes",
}


def grupo_de(feature: str) -> str:
    return next(g for g, fs in GRUPOS_FEATURES.items() if feature in fs)


def main():
    config = config_refinada()
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    X_tr, y_tr = xy(treino)
    X_te, y_te = xy(teste)
    classes = sorted(y_tr.unique())
    cv5 = StratifiedKFold(n_splits=CV_PARTES, shuffle=True, random_state=RANDOM_STATE)
    rng = np.random.default_rng(RANDOM_STATE)
    print(f"Random Forest refinado: {config}")

    # ------------------------------------------------- 0. Gini (MDI) no treino completo
    modelo = random_forest(**config).fit(X_tr, y_tr)
    mdi = pd.Series(modelo.feature_importances_, index=NOMES_FEATURES)

    # ------------------------------------------------- 1-3. permutacao em dados nao vistos
    pontuadores = {"f1_macro": "f1_macro"}
    for c in classes:
        pontuadores[c] = make_scorer(f1_score, labels=[c], average="macro", zero_division=0)
    perm = {k: [] for k in pontuadores}
    perm_grupo = {g: [] for g in GRUPOS_FEATURES}
    for parte, (i_tr, i_va) in enumerate(cv5.split(X_tr, y_tr), 1):
        m = random_forest(**config).fit(X_tr.iloc[i_tr], y_tr.iloc[i_tr])
        X_va, y_va = X_tr.iloc[i_va], y_tr.iloc[i_va]
        r = permutation_importance(m, X_va, y_va, scoring=pontuadores, n_repeats=REPETICOES_PERMUTACAO,
                                   random_state=RANDOM_STATE, n_jobs=-1)
        for k in pontuadores:
            perm[k].append(r[k].importances_mean)
        base = f1_score(y_va, m.predict(X_va), average="macro")
        for g, cols in GRUPOS_FEATURES.items():
            quedas = []
            for _ in range(REPETICOES_PERMUTACAO):
                Xp = X_va.copy()
                Xp[cols] = X_va[cols].values[rng.permutation(len(X_va))]
                quedas.append(base - f1_score(y_va, m.predict(Xp), average="macro"))
            perm_grupo[g].append(np.mean(quedas))
        print(f"  permutacao: parte {parte}/{CV_PARTES} concluida")
    imp_perm = pd.Series(np.mean(perm["f1_macro"], axis=0), index=NOMES_FEATURES)
    imp_perm_dp = pd.Series(np.std(perm["f1_macro"], axis=0), index=NOMES_FEATURES)
    imp_cat = pd.DataFrame({c: np.mean(perm[c], axis=0) for c in classes}, index=NOMES_FEATURES)
    imp_grupo = pd.Series({g: float(np.mean(v)) for g, v in perm_grupo.items()})

    ranking = imp_perm.sort_values(ascending=False)
    rank_mdi = mdi.rank(ascending=False)
    rank_perm = imp_perm.rank(ascending=False)
    spearman = float(pd.Series(mdi).corr(imp_perm, method="spearman"))
    sem_efeito = [f for f in NOMES_FEATURES if imp_perm[f] <= 0]
    constantes = [f for f in NOMES_FEATURES if X_tr[f].nunique() <= 1]
    print(f"\nCorrelacao de Spearman entre os rankings MDI e permutacao: {spearman:.2f}")
    print(f"Atributos sem efeito na permutacao (queda <= 0): {len(sem_efeito)} | constantes no treino: {len(constantes)}")
    print("Top 10 por permutacao: " + ", ".join(f"{f} ({v:.3f})" for f, v in ranking.head(10).items()))

    # correlacao entre atributos: pares quase redundantes
    corr = X_tr.corr().abs()
    pares = [(a, b, float(corr.loc[a, b])) for i, a in enumerate(NOMES_FEATURES) for b in NOMES_FEATURES[i + 1:]
             if corr.loc[a, b] >= 0.9]
    pares.sort(key=lambda p: -p[2])
    print(f"Pares de atributos com |correlacao| >= 0,9: {len(pares)}")

    # ------------------------------------------------- 4. ablacao por grupo (CV 5 x 3)
    cv_rep = cv_repetida()
    f1_todos = cross_val_score(random_forest(**config), X_tr, y_tr, cv=cv_rep, scoring="f1_macro", n_jobs=-1)
    ablacao = {}
    print(f"\nAblacao (F1 com todos os atributos = {f1_todos.mean():.3f}):")
    for g, cols in GRUPOS_FEATURES.items():
        sem = [f for f in NOMES_FEATURES if f not in cols]
        f1_sem = cross_val_score(random_forest(**config), X_tr[sem], y_tr, cv=cv_rep, scoring="f1_macro", n_jobs=-1)
        f1_so = cross_val_score(random_forest(**config), X_tr[cols], y_tr, cv=cv_rep, scoring="f1_macro", n_jobs=-1)
        ablacao[g] = {"n_atributos": len(cols), "f1_sem_grupo": float(f1_sem.mean()),
                      "queda_sem_grupo": float(f1_todos.mean() - f1_sem.mean()), "f1_so_grupo": float(f1_so.mean())}
        print(f"  {g:28s} ({len(cols):2d}) sem: {f1_sem.mean():.3f} (queda {ablacao[g]['queda_sem_grupo']:+.3f}) | "
              f"so ele: {f1_so.mean():.3f}")

    # ------------------------------------------------- 5. curva de selecao
    print("\nCurva de selecao (k atributos mais relevantes por permutacao):")
    curva = []
    for k in KS_SELECAO:
        # mantem a ordem original das colunas: so' o CONJUNTO de atributos muda entre os k
        cols = [f for f in NOMES_FEATURES if f in set(ranking.index[:k])]
        s = cross_val_score(random_forest(**config), X_tr[cols], y_tr, cv=cv_rep, scoring="f1_macro", n_jobs=-1)
        curva.append({"k": k, "f1_media": float(s.mean()), "f1_desvio": float(s.std(ddof=1))})
        print(f"  k = {k:2d}: {s.mean():.3f} +/- {s.std(ddof=1):.3f}")
    melhor_k = max(curva, key=lambda c: c["f1_media"])
    # regra de parcimonia: menor k cujo F1 fica a no maximo TOLERANCIA_SELECAO do melhor
    k_parc = min((c for c in curva if c["f1_media"] >= melhor_k["f1_media"] - TOLERANCIA_SELECAO),
                 key=lambda c: c["k"])
    cols_parc = [f for f in NOMES_FEATURES if f in set(ranking.index[:k_parc["k"]])]
    teste_todos = f1_score(y_te, modelo.predict(X_te), average="macro")
    teste_parc = f1_score(y_te, random_forest(**config).fit(X_tr[cols_parc], y_tr).predict(X_te[cols_parc]),
                          average="macro")
    print(f"  melhor k = {melhor_k['k']} | k parcimonioso = {k_parc['k']} | teste F1: todos = {teste_todos:.3f}, "
          f"k = {k_parc['k']}: {teste_parc:.3f}")

    # ------------------------------------------------- figuras
    top = ranking.head(15).index[::-1]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 5.6), sharey=True)
    a1.barh(top, mdi[top], color="#b5b4ad", height=0.65)
    a1.set_title("Gini (MDI), medido no treino", loc="left", fontsize=10)
    a1.set_xlabel("Redução média de impureza")
    a2.barh(top, imp_perm[top], xerr=imp_perm_dp[top], color="#2a78d6", height=0.65,
            error_kw={"ecolor": "#52514e", "lw": 0.8})
    a2.set_title("Permutação, medida em dados não vistos", loc="left", fontsize=10)
    a2.set_xlabel("Queda do F1-score macro")
    for a in (a1, a2):
        a.grid(axis="x", color="#e6e5e0", lw=0.8)
        a.set_axisbelow(True)
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(axis="y", labelsize=8)
    fig.suptitle("15 atributos mais relevantes por permutação, comparados com a importância de Gini",
                 fontsize=10, x=0.01, ha="left")
    salvar_figura(fig, "relevancia_features_gini_permutacao.png")

    ordem_g = imp_grupo.sort_values().index
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    rot = [NOMES_GRUPOS[g] for g in ordem_g]
    a1.barh(rot, imp_grupo[ordem_g], color="#2a78d6", height=0.6)
    a1.set_title("Permutação do grupo inteiro", loc="left", fontsize=10)
    a1.set_xlabel("Queda do F1-score macro")
    a2.barh(rot, [ablacao[g]["queda_sem_grupo"] for g in ordem_g], color="#b5b4ad", height=0.6)
    a2.axvline(0, color="#52514e", lw=0.8)
    a2.set_title("Retreino sem o grupo (ablação)", loc="left", fontsize=10)
    a2.set_xlabel("Queda do F1-score macro (validação cruzada 5 × 3)")
    for a in (a1, a2):
        a.grid(axis="x", color="#e6e5e0", lw=0.8)
        a.set_axisbelow(True)
        a.spines[["top", "right"]].set_visible(False)
    salvar_figura(fig, "relevancia_features_grupos.png")

    top_cat = list(dict.fromkeys(f for c in classes for f in imp_cat[c].sort_values(ascending=False).index[:3]))
    fig, ax = plt.subplots(figsize=(8.5, 0.32 * len(top_cat) + 1.6))
    sns.heatmap(imp_cat.loc[top_cat, classes].clip(lower=0), annot=True, fmt=".2f", cmap="Blues",
                linewidths=1, linecolor="white", cbar_kws={"label": "Queda do F1 da categoria"},
                xticklabels=[NOMES_CATEGORIAS[c] for c in classes], ax=ax)
    ax.set_xlabel("Categoria")
    ax.set_ylabel("")
    ax.set_title("Atributos que sustentam cada categoria (3 mais relevantes de cada uma)", loc="left", fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "relevancia_features_por_categoria.png")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ks = [c["k"] for c in curva]
    med = np.array([c["f1_media"] for c in curva])
    dp = np.array([c["f1_desvio"] for c in curva])
    ax.plot(ks, med, color="#2a78d6", lw=2, marker="o", ms=5)
    ax.fill_between(ks, med - dp, med + dp, color="#2a78d6", alpha=0.12, lw=0)
    ax.axvline(k_parc["k"], color="#8a8984", ls="--", lw=1)
    ax.text(k_parc["k"] + 1, med.min(), f"k = {k_parc['k']}", fontsize=8, color="#52514e")
    ax.set_xlabel("Número de atributos (os mais relevantes por permutação)")
    ax.set_ylabel("F1-score macro (validação cruzada 5 × 3)")
    ax.grid(color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Curva de seleção de atributos", loc="left", fontsize=11)
    salvar_figura(fig, "relevancia_features_selecao.png")

    salvar_json("relevancia_features.json", {
        "configuracao": config, "repeticoes_permutacao": REPETICOES_PERMUTACAO,
        "spearman_mdi_permutacao": spearman,
        "atributos": [{"atributo": f, "grupo": grupo_de(f), "mdi": float(mdi[f]), "permutacao": float(imp_perm[f]),
                       "permutacao_desvio": float(imp_perm_dp[f]), "rank_mdi": int(rank_mdi[f]),
                       "rank_permutacao": int(rank_perm[f]),
                       "por_categoria": {c: float(imp_cat.loc[f, c]) for c in classes}}
                      for f in ranking.index],
        "sem_efeito": sem_efeito, "constantes_no_treino": constantes,
        "pares_correlacionados": [{"a": a, "b": b, "r": r} for a, b, r in pares],
        "grupos": {g: {"permutacao": float(imp_grupo[g]), **ablacao[g]} for g in GRUPOS_FEATURES},
        "f1_cv_todos": float(f1_todos.mean()), "curva_selecao": curva,
        "melhor_k": melhor_k, "tolerancia_selecao": TOLERANCIA_SELECAO, "k_parcimonioso": k_parc["k"], "atributos_k_parcimonioso": cols_parc,
        "teste_f1_todos": float(teste_todos), "teste_f1_k_parcimonioso": float(teste_parc),
    })
    print("Resultados salvos em resultados/relevancia_features*.{json,png}")


if __name__ == "__main__":
    main()
