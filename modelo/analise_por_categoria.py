"""
analise_por_categoria.py
=========================
ANALISE DO DESEMPENHO POR CATEGORIA (Random Forest refinado).

A primeira avaliacao mediu cada categoria com apenas 12 exemplos de teste,
o que torna cada numero instavel (um acerto a mais muda o recall em 8
pontos). Esta analise aprofunda a leitura por categoria de quatro formas:

1. Intervalos de confianca (bootstrap, 2000 reamostragens) para precisao,
   recall e F1 de cada categoria no conjunto de teste, e comparacao com a
   primeira avaliacao.
2. Predicoes fora da amostra no treino: validacao cruzada 5 partes repetida
   5 vezes; cada um dos 336 exemplos de treino recebe 5 predicoes feitas por
   modelos que nao o viram. Isso dá 48 exemplos por categoria (4x o teste)
   e permite medir, por exemplo, quais pares de categorias se confundem.
3. Desempenho por categoria x algoritmo-base (calcular_media, fatorial...),
   para saber se a dificuldade está na categoria ou no algoritmo.
4. Confianca do modelo: probabilidade atribuida a categoria escolhida,
   acerto entre as 2 categorias mais provaveis (top-2) e a relacao entre
   confianca e acerto, util para a ferramenta indicar quando duvidar.

Uso:
    python analise_por_categoria.py
Gera (em ../resultados/):
    analise_por_categoria.json, analise_por_categoria_ic.png,
    analise_por_categoria_confusao_oof.png, analise_por_categoria_algoritmos.png,
    analise_por_categoria_confianca.png
"""

import json
import os

import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold

from comum import (CV_PARTES, DIR_RESULTADOS, RANDOM_STATE, carregar_features, config_refinada,
                   dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, xy)

N_BOOTSTRAP = 2000
REPETICOES_OOF = 5
NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}


def metricas_categoria(y, pred, classes):
    p, r, f, _ = precision_recall_fscore_support(y, pred, labels=classes, zero_division=0)
    return p, r, f


def predicoes_fora_da_amostra(config, X, y, classes):
    """5 repeticoes de validacao cruzada 5 partes; devolve predicoes (n x rep) e probabilidades (rep x n x c)."""
    preds = np.empty((len(X), REPETICOES_OOF), dtype=object)
    probas = np.zeros((REPETICOES_OOF, len(X), len(classes)))
    for rep in range(REPETICOES_OOF):
        cv = StratifiedKFold(n_splits=CV_PARTES, shuffle=True, random_state=RANDOM_STATE + rep)
        for i_tr, i_va in cv.split(X, y):
            m = random_forest(**config, n_jobs=-1).fit(X.iloc[i_tr], y.iloc[i_tr])
            preds[i_va, rep] = m.predict(X.iloc[i_va])
            probas[rep, i_va] = m.predict_proba(X.iloc[i_va])
    return preds, probas


def main():
    config = config_refinada()
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    X_tr, y_tr = xy(treino)
    X_te, y_te = xy(teste)
    classes = sorted(y_tr.unique())
    with open(os.path.join(DIR_RESULTADOS, "primeira_avaliacao.json"), encoding="utf-8") as f:
        primeira = {r["categoria"]: r for r in json.load(f)["por_categoria"]}

    # ------------------------------------------------------- 1. teste + bootstrap
    modelo = random_forest(**config).fit(X_tr, y_tr)
    pred_te = modelo.predict(X_te)
    p, r, f = metricas_categoria(y_te, pred_te, classes)
    rng = np.random.default_rng(RANDOM_STATE)
    y_arr, pred_arr = y_te.to_numpy(), np.asarray(pred_te)
    boot = np.zeros((N_BOOTSTRAP, 3, len(classes)))
    for b in range(N_BOOTSTRAP):
        idx = rng.integers(0, len(y_arr), len(y_arr))
        boot[b] = metricas_categoria(y_arr[idx], pred_arr[idx], classes)
    ic_inf, ic_sup = np.percentile(boot, 2.5, axis=0), np.percentile(boot, 97.5, axis=0)
    teste_cat = {c: {"precisao": float(p[i]), "recall": float(r[i]), "f1": float(f[i]),
                     "f1_ic95": [float(ic_inf[2, i]), float(ic_sup[2, i])],
                     "recall_ic95": [float(ic_inf[1, i]), float(ic_sup[1, i])],
                     "f1_primeira_avaliacao": primeira[c]["f1"],
                     "variacao_f1": float(f[i] - primeira[c]["f1"])} for i, c in enumerate(classes)}
    print(f"Random Forest refinado: {config}")
    print(f"Teste: acuracia = {accuracy_score(y_te, pred_te):.3f} | F1-macro = {f1_score(y_te, pred_te, average='macro'):.3f}")
    print("Por categoria no teste (F1 e IC 95% bootstrap; variacao em relacao a primeira avaliacao):")
    for c, v in teste_cat.items():
        print(f"  {c:14s} F1 = {v['f1']:.2f} [{v['f1_ic95'][0]:.2f}; {v['f1_ic95'][1]:.2f}] ({v['variacao_f1']:+.2f})")

    # ------------------------------------------------------- 2. fora da amostra no treino
    print(f"\nPredicoes fora da amostra: validacao cruzada {CV_PARTES} partes x {REPETICOES_OOF} repeticoes no treino")
    preds, probas = predicoes_fora_da_amostra(config, X_tr, y_tr, classes)
    y_rep = np.repeat(y_tr.to_numpy()[:, None], REPETICOES_OOF, axis=1)
    p_o, r_o, f_o = metricas_categoria(y_rep.ravel(), preds.ravel().astype(str), classes)
    acc_oof = float((preds == y_rep).mean())
    mat_oof = np.mean([confusion_matrix(y_tr, preds[:, k].astype(str), labels=classes, normalize="true")
                       for k in range(REPETICOES_OOF)], axis=0)
    oof_cat = {c: {"precisao": float(p_o[i]), "recall": float(r_o[i]), "f1": float(f_o[i])}
               for i, c in enumerate(classes)}
    print(f"  acuracia fora da amostra = {acc_oof:.3f}")
    for c, v in oof_cat.items():
        print(f"  {c:14s} P = {v['precisao']:.2f} R = {v['recall']:.2f} F1 = {v['f1']:.2f}")

    # pares confundidos: soma das duas direcoes (fracao dos exemplos reais)
    pares = []
    for i in range(len(classes)):
        for j in range(i + 1, len(classes)):
            pares.append({"a": classes[i], "b": classes[j], "a_como_b": float(mat_oof[i, j]),
                          "b_como_a": float(mat_oof[j, i]), "total": float(mat_oof[i, j] + mat_oof[j, i])})
    pares.sort(key=lambda d: -d["total"])
    print("  pares mais confundidos: " + "; ".join(f"{d['a']}<->{d['b']} ({d['total']:.2f})" for d in pares[:4]))

    # ------------------------------------------------------- 3. categoria x algoritmo-base
    acerto_ex = (preds == y_rep).mean(axis=1)
    tab = treino.assign(acerto=acerto_ex)
    mat_alg = tab.pivot_table(index="algoritmo", columns="categoria", values="acerto", aggfunc="mean")[classes]
    por_alg = tab.groupby("algoritmo")["acerto"].mean().sort_values()
    print("  acerto por algoritmo-base: " + ", ".join(f"{a} {v:.2f}" for a, v in por_alg.items()))

    # exemplos nunca acertados: o que o modelo responde no lugar
    dificeis = []
    for i in np.where(acerto_ex == 0)[0]:
        valores, contagens = np.unique(preds[i].astype(str), return_counts=True)
        dificeis.append({"id": treino.loc[i, "id"], "categoria": y_tr.iloc[i],
                         "previsto": str(valores[np.argmax(contagens)]), "codigo": treino.loc[i, "codigo_limpo"]})
    print(f"  exemplos nunca acertados em {REPETICOES_OOF} repeticoes: {len(dificeis)} de {len(treino)}")

    # ------------------------------------------------------- 4. confianca e top-2
    idx_real = np.array([classes.index(c) for c in y_tr])
    conf = probas.max(axis=2).ravel()
    acertou = (np.asarray(classes)[probas.argmax(axis=2)] == y_rep.T).ravel()
    top2 = np.argsort(-probas, axis=2)[:, :, :2]
    acerto_top2 = (top2 == idx_real[None, :, None]).any(axis=2)
    top2_cat = {c: float(acerto_top2[:, idx_real == i].mean()) for i, c in enumerate(classes)}
    limiares = [0.0, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    cobertura = [{"limiar": t, "cobertura": float((conf >= t).mean()),
                  "acuracia": float(acertou[conf >= t].mean()) if (conf >= t).any() else None} for t in limiares]
    print(f"  confianca media: acertos {conf[acertou].mean():.2f} | erros {conf[~acertou].mean():.2f}")
    print(f"  acerto top-1 = {acertou.mean():.3f} | top-2 = {acerto_top2.mean():.3f}")
    for c_ in cobertura:
        print(f"    confianca >= {c_['limiar']:.1f}: cobre {c_['cobertura']:.0%} dos exemplos, acuracia {c_['acuracia']:.3f}")

    # ------------------------------------------------------- figuras
    ordem = sorted(classes, key=lambda c: teste_cat[c]["f1"])
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    y = np.arange(len(ordem))
    f_te = np.array([teste_cat[c]["f1"] for c in ordem])
    lo = np.array([teste_cat[c]["f1_ic95"][0] for c in ordem])
    hi = np.array([teste_cat[c]["f1_ic95"][1] for c in ordem])
    ax.hlines(y, lo, hi, color="#2a78d6", lw=2, alpha=0.35)
    ax.scatter(f_te, y, color="#2a78d6", s=50, zorder=4, label="teste (IC 95% bootstrap)")
    ax.scatter([oof_cat[c]["f1"] for c in ordem], y + 0.22, marker="s", color="#0b0b0b", s=24, zorder=4,
               label="fora da amostra no treino (48 por categoria)")
    ax.scatter([teste_cat[c]["f1_primeira_avaliacao"] for c in ordem], y - 0.22, marker="|", color="#8a8984",
               s=120, zorder=4, label="primeira avaliação (teste)")
    ax.set_yticks(y, [NOMES[c] for c in ordem])
    ax.set_xlim(0, 1.02)
    ax.set_xlabel("F1-score")
    ax.grid(axis="x", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3)
    ax.set_title("F1-score por categoria com intervalo de confiança", loc="left", fontsize=11)
    salvar_figura(fig, "analise_por_categoria_ic.png")

    fig, ax = plt.subplots(figsize=(8, 6.5))
    rot = [NOMES[c] for c in classes]
    sns.heatmap(mat_oof, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, xticklabels=rot, yticklabels=rot,
                linewidths=1, linecolor="white", cbar_kws={"label": "Fração dos exemplos reais"}, ax=ax)
    ax.set_xlabel("Categoria prevista")
    ax.set_ylabel("Categoria real")
    ax.set_title("Matriz de confusão normalizada, fora da amostra no treino (5 × 5)", loc="left", fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "analise_por_categoria_confusao_oof.png")

    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    sns.heatmap(mat_alg, annot=True, fmt=".2f", cmap="Blues", vmin=0, vmax=1, linewidths=1, linecolor="white",
                xticklabels=rot, cbar_kws={"label": "Taxa de acerto"}, ax=ax)
    ax.set_xlabel("Categoria")
    ax.set_ylabel("Algoritmo-base")
    ax.set_title("Taxa de acerto por algoritmo-base e categoria (fora da amostra no treino)", loc="left", fontsize=10)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    salvar_figura(fig, "analise_por_categoria_algoritmos.png")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    lim = [c_["limiar"] for c_ in cobertura]
    ax.plot(lim, [c_["acuracia"] for c_ in cobertura], color="#2a78d6", lw=2, marker="o", ms=5, label="acurácia")
    ax.plot(lim, [c_["cobertura"] for c_ in cobertura], color="#8a8984", lw=2, marker="s", ms=5, ls="--",
            label="cobertura (fração de exemplos)")
    ax.set_xlabel("Confiança mínima exigida (probabilidade da categoria escolhida)")
    ax.set_ylim(0, 1.02)
    ax.grid(color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Confiança do modelo × acerto (fora da amostra no treino)", loc="left", fontsize=11)
    salvar_figura(fig, "analise_por_categoria_confianca.png")

    salvar_json("analise_por_categoria.json", {
        "configuracao": config, "n_bootstrap": N_BOOTSTRAP, "repeticoes_oof": REPETICOES_OOF, "classes": classes,
        "teste_acuracia": float(accuracy_score(y_te, pred_te)),
        "teste_f1_macro": float(f1_score(y_te, pred_te, average="macro")),
        "teste_matriz_confusao": confusion_matrix(y_te, pred_te, labels=classes).tolist(),
        "teste_por_categoria": teste_cat,
        "oof_acuracia": acc_oof, "oof_por_categoria": oof_cat, "oof_matriz_normalizada": mat_oof.tolist(),
        "pares_confundidos": pares, "acerto_por_algoritmo": por_alg.to_dict(),
        "acerto_algoritmo_categoria": {a: mat_alg.loc[a].to_dict() for a in mat_alg.index},
        "exemplos_nunca_acertados": dificeis,
        "nunca_acertados_por_categoria": pd.Series([d["categoria"] for d in dificeis]).value_counts().to_dict(),
        "confianca_media_acertos": float(conf[acertou].mean()), "confianca_media_erros": float(conf[~acertou].mean()),
        "acerto_top1": float(acertou.mean()), "acerto_top2": float(acerto_top2.mean()), "top2_por_categoria": top2_cat,
        "cobertura_por_confianca": cobertura,
    })
    print("Resultados salvos em resultados/analise_por_categoria*.{json,png}")


if __name__ == "__main__":
    main()
