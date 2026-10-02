"""
generalizacao.py
=================
A divisao 80/20 mede a generalizacao para exemplos novos, mas cada exemplo
de teste tem "irmaos" no treino: o mesmo algoritmo-base com a mesma
categoria de defeito, em outra variante. Os testes abaixo verificam se o
modelo aprendeu o DEFEITO ou apenas reconhece o PROGRAMA:

1. Deixar um algoritmo de fora (leave-one-group-out): o modelo é treinado
   com 9 dos 10 algoritmos-base (378 exemplos) e testado nos 42 exemplos do
   algoritmo que ficou de fora, que ele nunca viu. Repetido para os 10.
   Comparado com a validacao cruzada estratificada comum nos mesmos 420.
2. Curva de aprendizado: desempenho com 10% a 100% do treino, para avaliar
   se mais exemplos tenderiam a melhorar o modelo.
3. Robustez a formatacao e a nomes: o conjunto de teste é reescrito
   (a) com comentarios e linhas em branco extras e (b) com todas as
   variaveis e parametros renomeados (nomes curtos e nomes longos); os
   atributos sao extraidos de novo e o modelo treinado no original classifica
   as versoes reescritas. Um defeito nao muda quando se troca o nome de uma
   variavel; o ideal é que a predicao tambem nao mude.

Uso:
    python generalizacao.py
Gera (em ../resultados/):
    generalizacao.json, generalizacao_algoritmo_fora.png,
    generalizacao_curva_aprendizado.png
"""

import ast
import builtins

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_recall_fscore_support
from sklearn.model_selection import LeaveOneGroupOut, StratifiedKFold, cross_val_predict, cross_val_score, learning_curve

from comum import (CV_PARTES, NOMES_FEATURES, RANDOM_STATE, carregar_features, config_refinada, cv_repetida,
                   dividir_treino_teste, plt, random_forest, salvar_figura, salvar_json, xy)
from preprocessamento import analisar_corpo, parse_corpo, texto_corpo  # noqa: E402

EMBUTIDOS = frozenset(dir(builtins))
# atributo que muda quando so' os nomes das variaveis mudam (verificado no teste 3)
ATRIBUTOS_DEPENDENTES_DE_NOMES = ["num_caracteres"]
NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}


# ---------------------------------------------------------------- reescritas do codigo
class Renomeador(ast.NodeTransformer):
    """Renomeia parametros, variaveis locais e funcoes aninhadas (nunca nomes embutidos,
    a variavel descartavel '_' ou nomes globais, como a chamada recursiva ao proprio algoritmo)."""

    def __init__(self, mapa):
        self.mapa = mapa

    def visit_Name(self, no):
        no.id = self.mapa.get(no.id, no.id)
        return no

    def visit_arg(self, no):
        no.arg = self.mapa.get(no.arg, no.arg)
        return no

    def visit_FunctionDef(self, no):
        if no.name in self.mapa:
            no.name = self.mapa[no.name]
        self.generic_visit(no)
        return no


def nomes_locais(func: ast.FunctionDef):
    nomes = [a.arg for a in ast.walk(func) if isinstance(a, ast.arg)]
    for no in ast.walk(func):
        if isinstance(no, ast.Name) and isinstance(no.ctx, ast.Store):
            nomes.append(no.id)
        elif isinstance(no, ast.FunctionDef) and no is not func:
            nomes.append(no.name)
    # '_' e' a convencao do Python para valor descartado (o extrator a trata assim): nao e' renomeada
    return [n for n in dict.fromkeys(nomes) if n not in EMBUTIDOS and n != "_"]


def renomear(corpo: str, parametros: str, estilo: str):
    func = parse_corpo(corpo, parametros)
    locais = nomes_locais(func)
    if estilo == "curto":
        mapa = {n: f"v{i}" for i, n in enumerate(locais)}
    else:
        mapa = {n: f"variavel_de_trabalho_numero_{i}" for i, n in enumerate(locais)}
    func = Renomeador(mapa).visit(func)
    novos_parametros = ",".join(a.arg for a in func.args.args)
    return texto_corpo(func), novos_parametros


def comentar(corpo: str) -> str:
    """Insere comentarios e linhas em branco (o codigo continua o mesmo)."""
    saida = ["# trecho enviado para inspecao", ""]
    for i, linha in enumerate(corpo.split("\n")):
        saida.append(linha + ("  # comentario do desenvolvedor" if i % 2 == 0 and linha.strip() else ""))
        if i % 3 == 2:
            saida.append("")
    return "\n".join(saida)


def features_de(corpos_parametros):
    return pd.DataFrame([analisar_corpo(c, p)[0] for c, p in corpos_parametros])[NOMES_FEATURES]


def main():
    config = config_refinada()
    df = carregar_features()
    X_all, y_all = xy(df)
    classes = sorted(y_all.unique())
    print(f"Random Forest refinado: {config}")

    # ------------------------------------------------ 1. deixar um algoritmo de fora
    grupos = df["algoritmo"]
    pred_logo = cross_val_predict(random_forest(**config), X_all, y_all, groups=grupos, cv=LeaveOneGroupOut(),
                                  n_jobs=-1)
    cv_estr = StratifiedKFold(n_splits=10, shuffle=True, random_state=RANDOM_STATE)
    pred_estr = cross_val_predict(random_forest(**config), X_all, y_all, cv=cv_estr, n_jobs=-1)
    por_alg = {}
    for alg in sorted(grupos.unique()):
        m = (grupos == alg).to_numpy()
        por_alg[alg] = {"acuracia_fora": float(accuracy_score(y_all[m], pred_logo[m])),
                        "acuracia_estratificada": float(accuracy_score(y_all[m], pred_estr[m]))}
    _, _, f_logo, _ = precision_recall_fscore_support(y_all, pred_logo, labels=classes, zero_division=0)
    _, _, f_estr, _ = precision_recall_fscore_support(y_all, pred_estr, labels=classes, zero_division=0)
    logo = {
        "acuracia": float(accuracy_score(y_all, pred_logo)), "f1_macro": float(f1_score(y_all, pred_logo, average="macro")),
        "acuracia_estratificada": float(accuracy_score(y_all, pred_estr)),
        "f1_macro_estratificada": float(f1_score(y_all, pred_estr, average="macro")),
        "por_algoritmo": por_alg,
        "f1_por_categoria": {c: {"fora": float(f_logo[i]), "estratificada": float(f_estr[i])}
                             for i, c in enumerate(classes)},
    }
    print("\n1. Deixar um algoritmo-base de fora (10 rodadas, 378 treino / 42 teste):")
    print(f"   F1-macro: algoritmo nunca visto = {logo['f1_macro']:.3f} | validacao estratificada (10 partes) = "
          f"{logo['f1_macro_estratificada']:.3f}")
    for alg, v in sorted(por_alg.items(), key=lambda kv: kv[1]["acuracia_fora"]):
        print(f"   {alg:18s} fora = {v['acuracia_fora']:.2f} | estratificada = {v['acuracia_estratificada']:.2f}")

    # ------------------------------------------------ 2. curva de aprendizado
    treino, teste = dividir_treino_teste(df)
    X_tr, y_tr = xy(treino)
    X_te, y_te = xy(teste)
    fracoes = np.linspace(0.1, 1.0, 10)
    tamanhos, s_tr, s_va = learning_curve(
        random_forest(**config), X_tr, y_tr, train_sizes=fracoes, scoring="f1_macro", n_jobs=-1,
        cv=StratifiedKFold(n_splits=CV_PARTES, shuffle=True, random_state=RANDOM_STATE), shuffle=True,
        random_state=RANDOM_STATE)
    curva = [{"n_treino": int(n), "f1_treino": float(a), "f1_validacao": float(b), "desvio_validacao": float(d)}
             for n, a, b, d in zip(tamanhos, s_tr.mean(1), s_va.mean(1), s_va.std(1))]
    ganho_final = curva[-1]["f1_validacao"] - curva[-3]["f1_validacao"]
    print("\n2. Curva de aprendizado (F1-macro na validacao):")
    print("   " + "  ".join(f"{c['n_treino']}:{c['f1_validacao']:.3f}" for c in curva))

    # ------------------------------------------------ 3. robustez a formatacao e nomes
    modelo = random_forest(**config).fit(X_tr, y_tr)
    pred_orig = modelo.predict(X_te)
    # variante do modelo sem o unico atributo que depende do comprimento dos nomes
    sem_nomes = [f for f in NOMES_FEATURES if f not in ATRIBUTOS_DEPENDENTES_DE_NOMES]
    modelo_sn = random_forest(**config).fit(X_tr[sem_nomes], y_tr)
    pred_orig_sn = modelo_sn.predict(X_te[sem_nomes])
    reconstruido = features_de(zip(teste["codigo_limpo"], teste["parametros"]))
    identico = bool(np.allclose(reconstruido.to_numpy(float), X_te.to_numpy(float)))
    variantes = {
        "comentarios e linhas em branco": [(comentar(c), p) for c, p in zip(teste["codigo_limpo"], teste["parametros"])],
        "nomes curtos (v0, v1, ...)": [renomear(c, p, "curto") for c, p in zip(teste["codigo_limpo"], teste["parametros"])],
        "nomes longos": [renomear(c, p, "longo") for c, p in zip(teste["codigo_limpo"], teste["parametros"])],
    }
    exemplo_id = "calcular_media_inicializacao_v1"
    i_ex = int(np.where(teste["id"] == exemplo_id)[0][0]) if exemplo_id in set(teste["id"]) else 0
    robustez = {}
    print(f"\n3. Robustez (conjunto de teste, {len(teste)} exemplos; atributos reextraidos identicos ao original: {identico})")
    print(f"   original: acuracia = {accuracy_score(y_te, pred_orig):.3f} | "
          f"sem num_caracteres: {accuracy_score(y_te, pred_orig_sn):.3f}")
    for nome, pares in variantes.items():
        X_v = features_de(pares)
        pred_v = modelo.predict(X_v)
        mudaram = (X_v.to_numpy(float) != X_te.to_numpy(float)).any(axis=0)
        pred_sn = modelo_sn.predict(X_v[sem_nomes])
        robustez[nome] = {
            "acuracia": float(accuracy_score(y_te, pred_v)), "f1_macro": float(f1_score(y_te, pred_v, average="macro")),
            "predicoes_inalteradas": float((pred_v == pred_orig).mean()),
            "sem_num_caracteres_acuracia": float(accuracy_score(y_te, pred_sn)),
            "sem_num_caracteres_inalteradas": float((pred_sn == pred_orig_sn).mean()),
            "atributos_alterados": [f for f, m in zip(NOMES_FEATURES, mudaram) if m],
            "exemplo": {"id": teste["id"].iloc[i_ex], "codigo": pares[i_ex][0], "parametros": pares[i_ex][1]},
        }
        r = robustez[nome]
        print(f"   {nome:32s} acuracia = {r['acuracia']:.3f} | predicoes iguais = {r['predicoes_inalteradas']:.1%} | "
              f"atributos alterados: {r['atributos_alterados'] or 'nenhum'}")
        print(f"   {'':32s} sem num_caracteres: acuracia = {r['sem_num_caracteres_acuracia']:.3f} | "
              f"predicoes iguais = {r['sem_num_caracteres_inalteradas']:.1%}")

    # ------------------------------------------------ figuras
    ordem = sorted(por_alg, key=lambda a: por_alg[a]["acuracia_fora"])
    fig, ax = plt.subplots(figsize=(8.5, 5))
    y = np.arange(len(ordem))
    for yi, a in zip(y, ordem):
        ax.plot([por_alg[a]["acuracia_fora"], por_alg[a]["acuracia_estratificada"]], [yi, yi], color="#d6d5cf", lw=2,
                zorder=1)
    ax.scatter([por_alg[a]["acuracia_estratificada"] for a in ordem], y, color="#8a8984", s=40, zorder=3,
               label="algoritmo visto no treino (outras variantes)")
    ax.scatter([por_alg[a]["acuracia_fora"] for a in ordem], y, color="#2a78d6", s=55, zorder=4,
               label="algoritmo nunca visto (deixado de fora)")
    ax.axvline(1 / len(classes), color="#8a8984", ls="--", lw=1)
    ax.set_yticks(y, ordem)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Acurácia nos 42 exemplos do algoritmo-base")
    ax.grid(axis="x", color="#e6e5e0", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2)
    ax.set_title("Generalização para algoritmos que o modelo nunca viu", loc="left", fontsize=11)
    salvar_figura(fig, "generalizacao_algoritmo_fora.png")

    fig, ax = plt.subplots(figsize=(7.5, 4))
    n_ = [c["n_treino"] for c in curva]
    va = np.array([c["f1_validacao"] for c in curva])
    dp = np.array([c["desvio_validacao"] for c in curva])
    ax.plot(n_, [c["f1_treino"] for c in curva], color="#b5b4ad", lw=2, marker="o", ms=4, label="treino")
    ax.plot(n_, va, color="#2a78d6", lw=2, marker="o", ms=5, label="validação")
    ax.fill_between(n_, va - dp, va + dp, color="#2a78d6", alpha=0.12, lw=0)
    ax.set_xlabel("Exemplos de treino usados")
    ax.set_ylabel("F1-score macro")
    ax.set_ylim(0, 1.02)
    ax.grid(color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    ax.set_title("Curva de aprendizado do Random Forest refinado", loc="left", fontsize=11)
    salvar_figura(fig, "generalizacao_curva_aprendizado.png")

    salvar_json("generalizacao.json", {
        "configuracao": config, "algoritmo_fora": logo, "curva_aprendizado": curva,
        "ganho_ultimos_20pct": float(ganho_final), "atributos_reextraidos_identicos": identico,
        "robustez_original_acuracia": float(accuracy_score(y_te, pred_orig)),
        "robustez_original_f1": float(f1_score(y_te, pred_orig, average="macro")),
        "sem_num_caracteres_original_acuracia": float(accuracy_score(y_te, pred_orig_sn)),
        "sem_num_caracteres_original_f1": float(f1_score(y_te, pred_orig_sn, average="macro")),
        "sem_num_caracteres_cv_f1": float(cross_val_score(random_forest(**config), X_tr[sem_nomes], y_tr, n_jobs=-1,
                                                          cv=cv_repetida(), scoring="f1_macro").mean()),
        "robustez": robustez,
    })
    print("Resultados salvos em resultados/generalizacao*.{json,png}")


if __name__ == "__main__":
    main()
