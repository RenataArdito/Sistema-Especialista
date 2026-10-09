"""
Etapa 5 do pipeline: mede a relevância dos atributos (Gini e permutação) e monta a explicação.
Para cada categoria, só usamos como motivo os atributos cujo efeito passa do limiar (o maior entre
0,02 e a variação normal entre as partes da validação). Abaixo disso o efeito é ruído.
Grava relevancia.json, explicacoes.json e predicoes_teste.json. Para rodar: python relevancia_explicacao.py
"""

import joblib
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score, make_scorer
from sklearn.model_selection import StratifiedKFold

import explicacao
from comum import (ATRIBUTOS, CONFIG_RF, DIR_RESULTADOS, RANDOM_STATE, USAR_AMPLIACAO, carregar_ampliacao,
                   carregar_features, dividir_treino_teste, ler_json, plt, random_forest, salvar_figura, salvar_json,
                   treinar)

LIMIAR_MINIMO = 0.02  # queda mínima de 2 pontos no F1 da categoria


def main():
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if USAR_AMPLIACAO else None
    classes = sorted(treino["categoria"].unique())
    fab = lambda: random_forest(**CONFIG_RF)
    modelo = joblib.load(f"{DIR_RESULTADOS}/modelo_final.joblib")["modelo"]
    gini = dict(zip(ATRIBUTOS, modelo.feature_importances_.tolist()))

    pontuadores = {"geral": "f1_macro",
                   **{c: make_scorer(f1_score, labels=[c], average="macro", zero_division=0) for c in classes}}
    por_parte = {k: [] for k in pontuadores}
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE).split(treino, treino["categoria"]):
        m = treinar(fab, treino.iloc[tr], ATRIBUTOS, ampliacao)
        r = permutation_importance(m, treino.iloc[va][ATRIBUTOS], treino.iloc[va]["categoria"], scoring=pontuadores,
                                   n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1)
        for k in pontuadores:
            por_parte[k].append(r[k].importances_mean)
    perm = {k: dict(zip(ATRIBUTOS, np.mean(v, axis=0).tolist())) for k, v in por_parte.items()}
    # ruído: desvio típico (mediana) da relevância por categoria entre as 5 partes
    ruido = float(np.median([np.std(por_parte[c], axis=0) for c in classes]))
    limiar = round(max(LIMIAR_MINIMO, ruido), 3)

    ordem = sorted(ATRIBUTOS, key=lambda a: -perm["geral"][a])
    print("Relevância geral (permutação, Gini):")
    for a in ordem:
        print(f"  {a:30s} {perm['geral'][a]:.3f}, {gini[a]:.3f}")

    chave = {}
    print(f"\nIndícios por categoria (limiar: o maior entre 0,02 e o ruído típico {ruido:.3f}, ou seja {limiar}):")
    for c in classes:
        cand = [a for a, (cat, _) in explicacao.FRASES.items()
                if cat == c and a in ATRIBUTOS and perm[c][a] >= limiar]
        chave[c] = sorted(cand, key=lambda a: -perm[c][a])
        print(f"  {c:14s} " + (", ".join(f"{a} ({perm[c][a]:.3f})" for a in chave[c]) or
                               "nenhum acima do limiar, usa a frase genérica"))
    salvar_json("relevancia.json", {"gini": gini, "permutacao_geral": perm["geral"],
                                    "permutacao_por_categoria": {c: perm[c] for c in classes},
                                    "limiar": limiar, "limiar_minimo": LIMIAR_MINIMO, "ruido_tipico": ruido})
    salvar_json("explicacoes.json", {"limiar": limiar, "atributos_chave": chave})
    explicacao._cache.clear()

    # explicação de cada previsão do teste
    previsoes = ler_json("avaliacao_final.json")["previsoes"]
    for p, (_, linha) in zip(previsoes, teste.iterrows()):
        p["explicacao"] = explicacao.gerar_explicacao(p["prevista"], {a: linha[a] for a in ATRIBUTOS})
    salvar_json("predicoes_teste.json", previsoes)
    com_sinal = sum(explicacao.baseada_em_sinal(p["explicacao"]) for p in previsoes)
    print(f"\n{com_sinal}/{len(previsoes)} previsões do teste explicadas por um indício presente no código")

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 0.28 * len(ATRIBUTOS) + 1.6), sharey=True)
    ordem_inv = ordem[::-1]
    a1.barh(ordem_inv, [gini[a] for a in ordem_inv], color="#b5b4ad", height=0.65)
    a1.set_title("Gini: uso nas árvores (treino)", loc="left", fontsize=10)
    a2.barh(ordem_inv, [perm["geral"][a] for a in ordem_inv], color="#2a78d6", height=0.65)
    a2.set_title("Permutação: queda do F1 em dados não vistos", loc="left", fontsize=10)
    for a in (a1, a2):
        a.grid(axis="x", color="#e6e5e0", lw=0.8)
        a.set_axisbelow(True)
        a.spines[["top", "right"]].set_visible(False)
        a.tick_params(axis="y", labelsize=8)
    salvar_figura(fig, "relevancia_gini_permutacao.png")


if __name__ == "__main__":
    main()
