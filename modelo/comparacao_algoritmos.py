"""
Etapa 4 do pipeline: compara o Random Forest com a Regressão Logística, a Árvore de Decisão e dois baselines
(Dummy e regras sobre a AST). Todos usam as mesmas partições da validação cruzada (média e desvio de 15 medidas)
e são lidos uma vez no teste. As diferenças do Random Forest para os outros dois algoritmos passam por um teste
pareado nas 15 partições: t corrigido de Nadeau e Bengio (2003) e, como complemento, Wilcoxon.
Para rodar: python comparacao_algoritmos.py
"""

import numpy as np
from scipy.stats import t as dist_t, wilcoxon
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from comum import (ATRIBUTOS, CONFIG_RF, RANDOM_STATE, USAR_AMPLIACAO, carregar_ampliacao, carregar_features,
                   cv_com_ampliacao, cv_repetida, dividir_treino_teste, plt, random_forest, regras_ast,
                   salvar_figura, salvar_json, treinar)


def algoritmos(config_rf):
    return {
        "Random Forest": lambda: random_forest(**config_rf),
        "Regressão Logística": lambda: make_pipeline(StandardScaler(), LogisticRegression(
            max_iter=5000, class_weight="balanced", random_state=RANDOM_STATE)),
        "Árvore de Decisão": lambda: DecisionTreeClassifier(class_weight="balanced", random_state=RANDOM_STATE),
    }


def baselines_treinados():
    return {
        "Dummy (mais frequente)": lambda: DummyClassifier(strategy="most_frequent"),
        "Dummy (estratificado)": lambda: DummyClassifier(strategy="stratified", random_state=RANDOM_STATE),
    }


def resumo(f1_particoes, y_teste, pred_teste):
    return {"f1_media": float(np.mean(f1_particoes)), "f1_desvio": float(np.std(f1_particoes, ddof=1)),
            "teste_acuracia": float(accuracy_score(y_teste, pred_teste)),
            "teste_f1": float(f1_score(y_teste, pred_teste, average="macro")),
            "f1_particoes": [float(v) for v in f1_particoes]}


def teste_pareado(f1_rf, f1_outro, n_treino, n_validacao):
    # as 15 partições compartilham exemplos, então as medidas não são independentes; o t corrigido de
    # Nadeau e Bengio (2003) aumenta a variância da diferença para compensar
    d = np.array(f1_rf) - np.array(f1_outro)
    k = len(d)
    t = d.mean() / np.sqrt((1 / k + n_validacao / n_treino) * d.var(ddof=1))
    return {"diferenca_media": float(d.mean()), "vitorias_rf": int((d > 0).sum()), "particoes": k,
            "t_corrigido": float(t), "p_t_corrigido": float(2 * dist_t.sf(abs(t), k - 1)),
            "p_wilcoxon": float(wilcoxon(d).pvalue)}


def main():
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if USAR_AMPLIACAO else None
    cols = ATRIBUTOS
    print("Comparação (validação cruzada 5 x 3 no treino; teste lido uma vez):")

    resultados = {}
    for nome, fab in algoritmos(CONFIG_RF).items():
        f1 = cv_com_ampliacao(fab, treino, cols, ampliacao)
        resultados[nome] = resumo(f1, teste["categoria"], treinar(fab, treino, cols, ampliacao).predict(teste[cols]))

    baselines = {}
    for nome, fab in baselines_treinados().items():
        f1 = cv_com_ampliacao(fab, treino, cols, ampliacao)
        baselines[nome] = resumo(f1, teste["categoria"], treinar(fab, treino, cols, ampliacao).predict(teste[cols]))
    # as regras não aprendem: em cada partição, só são aplicadas à parte de validação
    particoes = list(cv_repetida().split(treino, treino["categoria"]))
    f1_regras = [f1_score(treino["categoria"].iloc[va], regras_ast(treino.iloc[va]), average="macro")
                 for _, va in particoes]
    baselines["Regras sobre a AST"] = resumo(f1_regras, teste["categoria"], regras_ast(teste))

    for nome, r in {**resultados, **baselines}.items():
        print(f"  {nome:24s} F1 = {r['f1_media']:.3f} +/- {r['f1_desvio']:.3f}, teste: acurácia "
              f"{r['teste_acuracia']:.3f}, F1 {r['teste_f1']:.3f}")

    n_extras = len(ampliacao) if ampliacao is not None else 0
    n_treino = float(np.mean([len(tr) for tr, _ in particoes])) + n_extras
    n_validacao = float(np.mean([len(va) for _, va in particoes]))
    pareado = {nome: teste_pareado(resultados["Random Forest"]["f1_particoes"], resultados[nome]["f1_particoes"],
                                   n_treino, n_validacao)
               for nome in resultados if nome != "Random Forest"}
    print("Teste pareado nas 15 partições (Random Forest contra cada algoritmo):")
    for nome, p in pareado.items():
        print(f"  {nome:24s} diferença {p['diferenca_media']:.3f}, RF melhor em {p['vitorias_rf']} de {p['particoes']}, "
              f"t corrigido p = {p['p_t_corrigido']:.3f}, Wilcoxon p = {p['p_wilcoxon']:.4f}")

    salvar_json("comparacao_algoritmos.json", {"protocolo": "validacao cruzada 5 x 3 no treino; teste lido uma vez",
                                               "n_atributos": len(cols), "usa_ampliacao": ampliacao is not None,
                                               "algoritmos": resultados, "baselines": baselines,
                                               "teste_pareado": pareado})

    todos = {**resultados, **baselines}
    nomes = ["Random Forest", "Regressão Logística", "Árvore de Decisão", "Regras sobre a AST", "Dummy (estratificado)"]
    rotulos = ["Random\nForest", "Regressão\nLogística", "Árvore de\nDecisão", "Regras\nsobre a AST", "Dummy\n(estratificado)"]
    cores = ["#2a78d6", "#b5b4ad", "#b5b4ad", "#dcdbd5", "#dcdbd5"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    medias = [todos[n]["f1_media"] for n in nomes]
    ax.bar(rotulos, medias, yerr=[todos[n]["f1_desvio"] for n in nomes], capsize=6, width=0.55, color=cores,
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
    ax.set_title("Comparação de algoritmos e baselines (validação cruzada no treino)", loc="left", fontsize=11)
    salvar_figura(fig, "comparacao_algoritmos.png")


if __name__ == "__main__":
    main()
