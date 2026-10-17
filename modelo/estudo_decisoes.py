"""
Estudo que embasou as decisões do modelo final (não faz parte do pipeline).
Testa uma mudança por vez com dados de treino (validação cruzada e algoritmo nunca visto) e só mantém a
mudança se as duas métricas não caírem mais de 0,01 e a soma melhorar. Os passos estão no diario_de_decisoes.md.
As decisões ficaram fixas em preprocessamento.py (ATRIBUTOS_FINAIS) e comum.py. Para rodar: python estudo_decisoes.py
"""

import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold

from comum import (CONFIG_RF_PADRAO, RANDOM_STATE, algoritmo_fora, cv_com_ampliacao, dividir_treino_teste, plt,
                   random_forest, salvar_figura, salvar_json, treinar, ENTRADA_CODIGOS, ENTRADA_AMPLIACAO_CODIGOS)
from preprocessamento import FEATURES_ESPECIFICOS, NOMES_FEATURES, processar
from reescrita import features_de, renomear

TOLERANCIA, TOLERANCIA_VALIDADE = 0.01, 0.02
KS = [5, 10, 15, 20, 25, 30, 40, 60]
FAIXA_SIMPLES = (20, 30)  # quantidade de atributos que o grupo consegue explicar um a um
CONFIGURACOES = {
    "Padrão (300 árvores)": ({}, "configuração usada até aqui"),
    "Mais árvores (500)": ({"n_estimators": 500}, "votação mais estável"),
    "Árvores mais rasas (profundidade 10)": ({"max_depth": 10}, "menos memorização do treino"),
    "Folhas com 2 ou mais exemplos": ({"min_samples_leaf": 2}, "regras menos baseadas em um único exemplo"),
    "Menos atributos por divisão (log2)": ({"max_features": "log2"}, "árvores mais diferentes entre si"),
}


def medir(rotulo, treino, teste, X_ren, cols, amp, cfg, taxonomia=None):
    fab = lambda: random_forest(**cfg)
    mapa = (lambda s: s.map(lambda c: taxonomia.get(c, c))) if taxonomia else (lambda s: s)
    cv = cv_com_ampliacao(fab, treino, cols, amp, taxonomia)
    fora = algoritmo_fora(fab, treino, cols, amp, taxonomia)
    modelo = treinar(fab, treino, cols, amp, taxonomia)
    pred = modelo.predict(teste[cols])
    r = {"passo": rotulo, "n_atributos": len(cols), "usa_ampliacao": amp is not None, "config": cfg,
         "f1_validacao": float(np.mean(cv)), "f1_validacao_desvio": float(np.std(cv, ddof=1)),
         "f1_algoritmo_nunca_visto": float(f1_score(mapa(treino["categoria"]), fora, average="macro")),
         "robustez_nomes": float((pred == modelo.predict(X_ren[cols])).mean()),
         "teste_acuracia": float(accuracy_score(mapa(teste["categoria"]), pred)),
         "teste_f1": float(f1_score(mapa(teste["categoria"]), pred, average="macro"))}
    print(f"  {rotulo:62s} validação {r['f1_validacao']:.3f}, nunca visto {r['f1_algoritmo_nunca_visto']:.3f}, "
          f"nomes {r['robustez_nomes']:.0%} | teste acc {r['teste_acuracia']:.3f} F1 {r['teste_f1']:.3f}", flush=True)
    return r


def aprova(novo, atual, tol=TOLERANCIA):
    dv = novo["f1_validacao"] - atual["f1_validacao"]
    dg = novo["f1_algoritmo_nunca_visto"] - atual["f1_algoritmo_nunca_visto"]
    return dv >= -tol and dg >= -tol and (dv + dg) > 0


def ranking_permutacao(treino, cols, amp, cfg):
    # relevância por permutação em dados não vistos (5 partes do treino), da maior para a menor
    soma = np.zeros(len(cols))
    for tr, va in StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE).split(treino, treino["categoria"]):
        m = treinar(lambda: random_forest(**cfg), treino.iloc[tr], cols, amp)
        soma += permutation_importance(m, treino.iloc[va][cols], treino.iloc[va]["categoria"], scoring="f1_macro",
                                       n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1).importances_mean
    return pd.Series(soma / 5, index=cols).sort_values(ascending=False)


def generalizacao_420(df, cols, amp, cfg):
    # F1 com algoritmo visto (validação de 10 partes) e nunca visto, nos 420 exemplos do grupo
    fab = lambda: random_forest(**cfg)
    visto = pd.Series(index=df.index, dtype=object)
    for tr, va in StratifiedKFold(10, shuffle=True, random_state=RANDOM_STATE).split(df, df["categoria"]):
        visto.iloc[va] = treinar(fab, df.iloc[tr], cols, amp).predict(df.iloc[va][cols])
    fora = algoritmo_fora(fab, df, cols, amp)
    return {"f1_visto": float(f1_score(df["categoria"], visto, average="macro")),
            "f1_nunca_visto": float(f1_score(df["categoria"], fora, average="macro"))}


def main():
    print("Calculando todos os atributos candidatos a partir do código...", flush=True)
    df, _ = processar(pd.read_csv(ENTRADA_CODIGOS, keep_default_na=False))
    amp_total, _ = processar(pd.read_csv(ENTRADA_AMPLIACAO_CODIGOS, keep_default_na=False))
    treino, teste = dividir_treino_teste(df)
    X_ren = features_de((renomear(c, p, "longo") for c, p in zip(teste["codigo_limpo"], teste["parametros"])))
    print(f"Treino {len(treino)}, teste {len(teste)}, exemplos extras {len(amp_total)} (só treino)\n", flush=True)

    passos = []
    estado = {"cols": list(NOMES_FEATURES), "amp": None, "cfg": dict(CONFIG_RF_PADRAO)}
    atual = medir("0. Ponto de partida (86 atributos, RF padrão)", treino, teste, X_ren, estado["cols"], None,
                  estado["cfg"])
    atual["adotado"] = True
    passos.append(atual)

    def tentar(rotulo, cols, amp, cfg, regra):
        nonlocal atual
        r = medir(rotulo, treino, teste, X_ren, cols, amp, cfg)
        r["adotado"] = bool(regra(r, atual))
        passos.append(r)
        if r["adotado"]:
            atual = r
            estado.update(cols=cols, amp=amp, cfg=cfg)
        print(f"      {'mantido' if r['adotado'] else 'descartado'}", flush=True)

    def validade(n, a):
        return (n["robustez_nomes"] > a["robustez_nomes"]
                and n["f1_validacao"] >= a["f1_validacao"] - TOLERANCIA_VALIDADE
                and n["f1_algoritmo_nunca_visto"] >= a["f1_algoritmo_nunca_visto"] - TOLERANCIA_VALIDADE)

    tentar("1. Sem num_caracteres", [c for c in estado["cols"] if c != "num_caracteres"], None, estado["cfg"], validade)
    tentar("2. Sem num_linhas", [c for c in estado["cols"] if c != "num_linhas"], None, estado["cfg"], aprova)
    tentar("3. + 15 atributos específicos", estado["cols"] + FEATURES_ESPECIFICOS, None, estado["cfg"], aprova)
    tentar(f"4. + base ampliada no treino ({len(amp_total)} exemplos)", estado["cols"], amp_total, estado["cfg"], aprova)
    if not set(FEATURES_ESPECIFICOS) <= set(estado["cols"]):
        tentar("4b. Reteste: atributos específicos com a base ampliada", estado["cols"] + FEATURES_ESPECIFICOS,
               estado["amp"], estado["cfg"], aprova)

    print("\n  5. Ajuste de parâmetros:", flush=True)
    ajuste = {}
    for nome, (params, porque) in CONFIGURACOES.items():
        cv = cv_com_ampliacao(lambda p=params: random_forest(**{**CONFIG_RF_PADRAO, **p}), treino, estado["cols"],
                              estado["amp"])
        ajuste[nome] = {"parametros": params, "justificativa": porque, "f1_media": float(np.mean(cv)),
                        "f1_desvio": float(np.std(cv, ddof=1))}
        print(f"      {nome:40s} {np.mean(cv):.3f} +/- {np.std(cv, ddof=1):.3f}", flush=True)
    padrao = ajuste["Padrão (300 árvores)"]["f1_media"]
    melhor = max(ajuste, key=lambda k: ajuste[k]["f1_media"])
    if ajuste[melhor]["f1_media"] - padrao < 0.005:
        melhor = "Padrão (300 árvores)"
    print(f"      escolhida: {melhor}", flush=True)
    estado["cfg"] = {**CONFIG_RF_PADRAO, **ajuste[melhor]["parametros"]}

    # 6. redução do número de atributos
    print(f"\n  6. Curva de seleção ({len(estado['cols'])} atributos candidatos, ordenados por permutação no treino):",
          flush=True)
    ranking = ranking_permutacao(treino, estado["cols"], estado["amp"], estado["cfg"])
    curva = []
    for k in KS + [len(estado["cols"])]:
        cols_k = [c for c in estado["cols"] if c in set(ranking.index[:k])]
        cv = cv_com_ampliacao(lambda: random_forest(**estado["cfg"]), treino, cols_k, estado["amp"])
        fora = algoritmo_fora(lambda: random_forest(**estado["cfg"]), treino, cols_k, estado["amp"])
        curva.append({"k": k, "f1_validacao": float(np.mean(cv)), "f1_validacao_desvio": float(np.std(cv, ddof=1)),
                      "f1_algoritmo_nunca_visto": float(f1_score(treino["categoria"], fora, average="macro"))})
        print(f"      k = {k:3d}: validação {np.mean(cv):.3f}, nunca visto {curva[-1]['f1_algoritmo_nunca_visto']:.3f}",
              flush=True)
    completo = curva[-1]
    # regra de equilíbrio: o menor k da faixa de 20 a 30 que não perde mais de 0,01 em nenhuma métrica
    # em relação ao conjunto completo; se nenhum passar, o k da faixa com maior soma das duas métricas
    faixa = [c for c in curva if FAIXA_SIMPLES[0] <= c["k"] <= FAIXA_SIMPLES[1]]
    ok = [c for c in faixa if c["f1_validacao"] >= completo["f1_validacao"] - TOLERANCIA
          and c["f1_algoritmo_nunca_visto"] >= completo["f1_algoritmo_nunca_visto"] - TOLERANCIA]
    escolha = min(ok, key=lambda c: c["k"]) if ok else max(
        faixa, key=lambda c: c["f1_validacao"] + c["f1_algoritmo_nunca_visto"])
    cols_final = [c for c in estado["cols"] if c in set(ranking.index[:escolha["k"]])]
    print(f"      escolhido k = {escolha['k']} ({'dentro da tolerância' if ok else 'melhor equilíbrio da faixa'})",
          flush=True)
    r6 = medir(f"6. Só os {escolha['k']} atributos mais relevantes", treino, teste, X_ren, cols_final, estado["amp"],
               estado["cfg"])
    r6["adotado"] = True
    passos.append(r6)
    estado["cols"] = cols_final

    # 7. os exemplos extras ainda compensam com poucos atributos?
    r7 = medir(f"7. Conferência: os mesmos {len(cols_final)} atributos SEM base ampliada", treino, teste, X_ren,
               cols_final, None, estado["cfg"])
    r7["adotado"] = not aprova(r6, r7)   # sem a base só fica se a base não melhorar as métricas de treino
    passos.append(r7)
    usar_amp = not r7["adotado"]
    print(f"      exemplos extras {'mantidos' if usar_amp else 'retirados'}", flush=True)

    # teste de unir comissão e computação
    amp_final = estado["amp"] if usar_amp else None
    taxonomia = {"comissao": "comissao+computacao", "computacao": "comissao+computacao"}
    alt = medir("Alternativa: comissão e computação unidas (6 categorias)", treino, teste, X_ren, cols_final,
                amp_final, estado["cfg"], taxonomia)

    # antes e depois na generalização (420 exemplos do grupo)
    print("\n  Generalização nos 420 exemplos do grupo (antes e depois):", flush=True)
    gen = {"inicial": generalizacao_420(df, list(NOMES_FEATURES), None, dict(CONFIG_RF_PADRAO)),
           "final": generalizacao_420(df, cols_final, amp_final, estado["cfg"])}
    for k, v in gen.items():
        print(f"      {k:8s} visto {v['f1_visto']:.3f}, nunca visto {v['f1_nunca_visto']:.3f}", flush=True)

    salvar_json("estudo_decisoes.json", {
        "regra": {"tolerancia": TOLERANCIA, "tolerancia_validade": TOLERANCIA_VALIDADE, "faixa_simples": FAIXA_SIMPLES},
        "passos": passos, "ajuste": ajuste, "config_escolhida": melhor,
        "ranking_permutacao": {k: float(v) for k, v in ranking.items()},
        "curva_selecao": curva, "k_escolhido": escolha["k"], "atributos_finais": cols_final,
        "usar_ampliacao": usar_amp, "config_final": estado["cfg"],
        "taxonomia_alternativa": alt, "generalizacao_420": gen,
        "robustez_inicial": passos[0]["robustez_nomes"],
    })

    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    x = np.arange(len(passos))
    ax.plot(x, [p["f1_validacao"] for p in passos], color="#2a78d6", lw=2, marker="o", ms=6,
            label="F1 na validação (algoritmos vistos)")
    ax.plot(x, [p["f1_algoritmo_nunca_visto"] for p in passos], color="#eb6834", lw=2, marker="s", ms=6,
            label="F1 com algoritmo nunca visto")
    for xi, p in zip(x, passos):
        if not p["adotado"]:
            ax.axvspan(xi - 0.4, xi + 0.4, color="#e6e5e0", zorder=0)
    ax.set_xticks(x, [p["passo"].split(".")[0] for p in passos])
    ax.set_xlabel("Passo (faixa cinza = mudança testada e não adotada)")
    ax.set_ylabel("F1-score (treino)")
    ax.set_ylim(0, 1)
    ax.grid(axis="y", color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Evolução do modelo, uma mudança por vez", loc="left", fontsize=11)
    salvar_figura(fig, "estudo_evolucao.png")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    ks = [c["k"] for c in curva]
    ax.plot(ks, [c["f1_validacao"] for c in curva], color="#2a78d6", lw=2, marker="o", label="validação")
    ax.plot(ks, [c["f1_algoritmo_nunca_visto"] for c in curva], color="#eb6834", lw=2, marker="s",
            label="algoritmo nunca visto")
    ax.axvspan(*FAIXA_SIMPLES, color="#e6e5e0", zorder=0)
    ax.axvline(escolha["k"], color="#52514e", ls="--", lw=1)
    ax.text(escolha["k"] + 1, 0.05, f"escolhido: {escolha['k']}", fontsize=8, color="#52514e")
    ax.set_xlabel("Número de atributos (os mais relevantes primeiro)")
    ax.set_ylabel("F1-score (treino)")
    ax.set_ylim(0, 1)
    ax.grid(color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Quantos atributos são necessários? (faixa cinza: 20 a 30)", loc="left", fontsize=11)
    salvar_figura(fig, "estudo_curva_selecao.png")
    print(f"\nAtributos finais ({len(cols_final)}): {cols_final}")
    print(f"Exemplos extras: {'sim' if usar_amp else 'não'}, configuração: {estado['cfg']}")


if __name__ == "__main__":
    main()
