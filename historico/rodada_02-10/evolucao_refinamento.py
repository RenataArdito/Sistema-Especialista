"""
evolucao_refinamento.py
========================
Melhoria do modelo por meios LEGITIMOS, uma mudanca de cada vez, com o
efeito de cada uma medido antes/depois.

Passos (cumulativos; cada um so' e' mantido se a regra de decisao aprovar):
  0. Ponto de partida: 86 atributos, Random Forest padrao.
  1. Retirar num_caracteres (o tamanho do texto depende do nome das variaveis).
  2. Retirar tambem num_linhas (o outro atributo de tamanho do trecho).
  3. Acrescentar os 15 atributos especificos de comissao, computacao e dados.
  4. Acrescentar ao treino a base ampliada por mutacao (dados/gerar_ampliacao.py).
  4b. Reteste dos atributos especificos, agora com a base ampliada (passo
      incluido depois de observar o resultado do passo 3; mesma regra).
  5. Ajustar os parametros (5 configuracoes, ajuste_parametros.py).
  Analise complementar: taxonomia alternativa, unindo o par de categorias
  mais confundido (NAO substitui as 7 categorias do artigo).

Metricas de cada passo:
  - F1 na validacao: validacao cruzada 5 x 3 no treino (exemplos originais).
  - F1 com algoritmo nunca visto (no treino): o modelo e' treinado sem um dos
    10 algoritmos e testado nos exemplos de treino desse algoritmo.
  - Robustez a nomes: % das predicoes do teste que nao mudam quando todas as
    variaveis sao renomeadas com nomes longos.
  - Acuracia e F1 no teste: lidos UMA vez por configuracao, so' para relato.

REGRA DE DECISAO (usa apenas as duas primeiras metricas, calculadas no treino):
  a mudanca e' mantida se nenhuma das duas cair mais de 0,01 e a soma das duas
  variacoes for positiva. O passo 1 e' uma correcao de validade: e' mantido se
  tornar o modelo estavel a renomeacao sem perder mais de 0,02 em nenhuma delas.

Uso:
    python evolucao_refinamento.py
Gera (em ../resultados/):
    evolucao_refinamento.json, evolucao_refinamento.png,
    modelo_final_config.json, ajuste_parametros.json
"""

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold

import ajuste_parametros
from comum import (ARQ_MODELO_FINAL, CONFIG_RF_PADRAO, FEATURES_ESPECIFICOS, NOMES_FEATURES, RANDOM_STATE,
                   algoritmo_fora, carregar_ampliacao, carregar_features, cv_com_ampliacao, dividir_treino_teste,
                   plt, random_forest, salvar_figura, salvar_json, treinar)
from reescrita import features_de, renomear

TOLERANCIA = 0.01
TOLERANCIA_VALIDADE = 0.02
NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}


def medir(rotulo, treino, teste, X_teste_renomeado, colunas, ampliacao, config, taxonomia=None):
    fab = lambda: random_forest(**config)  # noqa: E731
    mapa = (lambda s: s.map(lambda c: taxonomia.get(c, c))) if taxonomia else (lambda s: s)
    cv = cv_com_ampliacao(fab, treino, colunas, ampliacao, taxonomia)
    pred_fora = algoritmo_fora(fab, treino, colunas, ampliacao, taxonomia)
    modelo = treinar(fab, treino, colunas, ampliacao, taxonomia)
    pred = modelo.predict(teste[colunas])
    pred_ren = modelo.predict(X_teste_renomeado[colunas])
    r = {
        "passo": rotulo, "n_atributos": len(colunas), "usa_ampliacao": ampliacao is not None,
        "config": config, "taxonomia": taxonomia,
        "f1_validacao": float(np.mean(cv)), "f1_validacao_desvio": float(np.std(cv, ddof=1)),
        "f1_algoritmo_nunca_visto": float(f1_score(mapa(treino["categoria"]), pred_fora, average="macro")),
        "robustez_nomes": float((pred == pred_ren).mean()),
        "teste_acuracia": float(accuracy_score(mapa(teste["categoria"]), pred)),
        "teste_f1": float(f1_score(mapa(teste["categoria"]), pred, average="macro")),
    }
    print(f"  {rotulo:58s} valid. {r['f1_validacao']:.3f} | nunca visto {r['f1_algoritmo_nunca_visto']:.3f} | "
          f"nomes {r['robustez_nomes']:.0%} | teste acc {r['teste_acuracia']:.3f} F1 {r['teste_f1']:.3f}")
    return r


def aprova(novo, atual, tolerancia=TOLERANCIA):
    dv = novo["f1_validacao"] - atual["f1_validacao"]
    dg = novo["f1_algoritmo_nunca_visto"] - atual["f1_algoritmo_nunca_visto"]
    return dv >= -tolerancia and dg >= -tolerancia and (dv + dg) > 0


def par_mais_confundido(treino, colunas, ampliacao, config):
    """Matriz de confusao fora da amostra no treino (5 partes) e o par mais confundido."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    pred = pd.Series(index=treino.index, dtype=object)
    for tr, va in cv.split(treino, treino["categoria"]):
        base = pd.concat([treino.iloc[tr], ampliacao], ignore_index=True) if ampliacao is not None else treino.iloc[tr]
        pred.iloc[va] = random_forest(**config).fit(base[colunas], base["categoria"]).predict(treino.iloc[va][colunas])
    classes = sorted(treino["categoria"].unique())
    m = confusion_matrix(treino["categoria"], pred, labels=classes, normalize="true")
    pares = sorted(((m[i, j] + m[j, i], classes[i], classes[j]) for i in range(len(classes))
                    for j in range(i + 1, len(classes))), reverse=True)
    return pares[0], m.tolist(), classes


def main():
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    ampliacao_total = carregar_ampliacao()
    print(f"Treino: {len(treino)} originais (+ {len(ampliacao_total)} gerados por mutacao, quando usados) | "
          f"teste: {len(teste)} originais")
    X_ren = features_de(renomear(c, p, "longo") for c, p in zip(teste["codigo_limpo"], teste["parametros"]))
    print("\nPassos (validacao e 'nunca visto' sao medidos no treino; teste e' so' relato):")

    passos = []
    atual_cols, atual_amp, atual_cfg = list(NOMES_FEATURES), None, dict(CONFIG_RF_PADRAO)
    atual = medir("0. Ponto de partida (86 atributos, RF padrão)", treino, teste, X_ren, atual_cols, None, atual_cfg)
    atual["adotado"] = True
    passos.append(atual)

    def tentar(rotulo, cols, amp, cfg, regra):
        nonlocal atual, atual_cols, atual_amp, atual_cfg
        r = medir(rotulo, treino, teste, X_ren, cols, amp, cfg)
        r["adotado"] = bool(regra(r, atual))
        r["comparado_com"] = atual["passo"]
        passos.append(r)
        if r["adotado"]:
            atual, atual_cols, atual_amp, atual_cfg = r, cols, amp, cfg
        print(f"    -> {'MANTIDO' if r['adotado'] else 'descartado'}")

    def validade(n, a):
        """Correcao de validade: fica mais estavel a renomeacao sem perder mais de 0,02 em nada."""
        return (n["robustez_nomes"] > a["robustez_nomes"]
                and n["f1_validacao"] >= a["f1_validacao"] - TOLERANCIA_VALIDADE
                and n["f1_algoritmo_nunca_visto"] >= a["f1_algoritmo_nunca_visto"] - TOLERANCIA_VALIDADE)

    tentar("1. Sem num_caracteres", [c for c in atual_cols if c != "num_caracteres"], atual_amp, atual_cfg, validade)
    tentar("2. Sem num_linhas (outro atributo de tamanho)", [c for c in atual_cols if c != "num_linhas"], atual_amp, atual_cfg, aprova)
    tentar("3. + 15 atributos específicos (comissão/computação/dados)", atual_cols + FEATURES_ESPECIFICOS,
           atual_amp, atual_cfg, aprova)
    tentar(f"4. + base ampliada no treino ({len(ampliacao_total)} exemplos gerados)", atual_cols, ampliacao_total,
           atual_cfg, aprova)
    # Reteste incluido DEPOIS de observar o passo 3: os exemplos gerados contem justamente os padroes
    # que os atributos especificos descrevem, entao o efeito deles pode depender da base ampliada.
    # A decisao segue a mesma regra (so' metricas de treino).
    if not set(FEATURES_ESPECIFICOS) <= set(atual_cols):
        tentar("4b. Reteste: atributos específicos com a base ampliada", atual_cols + FEATURES_ESPECIFICOS,
               atual_amp, atual_cfg, aprova)

    print("\n  5. Ajuste de parametros (5 configuracoes, validacao cruzada no treino):")
    resultados_aj, escolhido = ajuste_parametros.ajustar(treino, atual_cols, atual_amp)
    ajuste_parametros.salvar(resultados_aj, escolhido)
    cfg_aj = {**CONFIG_RF_PADRAO, **resultados_aj[escolhido]["parametros"]}
    rotulo5 = ("5. Ajuste de parâmetros: nenhuma alternativa ganhou o mínimo, fica a padrão"
               if escolhido == "Padrão (primeira avaliação)" else f"5. Ajuste de parâmetros: {escolhido.lower()}")
    tentar(rotulo5, atual_cols, atual_amp, cfg_aj, lambda n, a: True)

    # ---- analise complementar: taxonomia alternativa
    (conf, a, b), matriz, classes = par_mais_confundido(treino, atual_cols, atual_amp, atual_cfg)
    rotulo_unido = f"{a}+{b}"
    taxonomia = {a: rotulo_unido, b: rotulo_unido}
    print(f"\n  Par mais confundido no treino: {a} x {b} ({conf:.0%} somando as duas direcoes)")
    alt = medir(f"Alternativa: unir {a} e {b} (6 categorias)", treino, teste, X_ren, atual_cols, atual_amp,
                atual_cfg, taxonomia)
    alt["adotado"] = False

    salvar_json(ARQ_MODELO_FINAL, {"features": atual_cols, "usar_ampliacao": atual_amp is not None,
                                   "config_rf": atual_cfg, "taxonomia": None,
                                   "passo_final": atual["passo"]})
    salvar_json("evolucao_refinamento.json", {
        "regra": {"tolerancia": TOLERANCIA, "tolerancia_validade": TOLERANCIA_VALIDADE},
        "passos": passos, "final": atual, "inicial": passos[0],
        "taxonomia_alternativa": {"par": [a, b], "confusao_par": float(conf), "resultado": alt,
                                  "matriz_confusao_treino": matriz, "classes": classes},
        "n_ampliacao": len(ampliacao_total),
    })

    # ---- figura: F1 na validacao e com algoritmo nunca visto, passo a passo
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(len(passos))
    val = [p["f1_validacao"] for p in passos]
    gen = [p["f1_algoritmo_nunca_visto"] for p in passos]
    ax.plot(x, val, color="#2a78d6", lw=2, marker="o", ms=6, label="F1 na validação (algoritmos vistos)")
    ax.plot(x, gen, color="#eb6834", lw=2, marker="s", ms=6, label="F1 com algoritmo nunca visto")
    for xi, p in zip(x, passos):
        if not p["adotado"]:
            ax.axvspan(xi - 0.4, xi + 0.4, color="#e6e5e0", zorder=0)
    ax.set_xticks(x, [p["passo"].split(".")[0] for p in passos])
    ax.set_xlabel("Passo (faixa cinza = mudança testada e descartada)")
    ax.set_ylabel("F1-score macro (treino)")
    ax.set_ylim(0, 1)
    ax.grid(axis="y", color="#e6e5e0", lw=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.set_title("Evolução do modelo, uma mudança por vez", loc="left", fontsize=11)
    salvar_figura(fig, "evolucao_refinamento.png")

    ini = passos[0]
    print(f"\nInicio -> final: validacao {ini['f1_validacao']:.3f} -> {atual['f1_validacao']:.3f} | "
          f"nunca visto {ini['f1_algoritmo_nunca_visto']:.3f} -> {atual['f1_algoritmo_nunca_visto']:.3f} | "
          f"teste F1 {ini['teste_f1']:.3f} -> {atual['teste_f1']:.3f}")
    print(f"Decisoes gravadas em resultados/{ARQ_MODELO_FINAL}")


if __name__ == "__main__":
    main()
