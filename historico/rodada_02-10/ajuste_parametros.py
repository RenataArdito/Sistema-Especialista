"""
ajuste_parametros.py
=====================
AJUSTE DOS PARAMETROS DO MODELO (versao simplificada do refinamento).

Em vez de uma busca em grade extensa, sao testadas 5 configuracoes
plausiveis do Random Forest, cada uma com uma justificativa simples. A
escolha e' feita SO' pela validacao cruzada no treino (5 partes x 3
repeticoes); o conjunto de teste nao participa. Se a melhor configuracao
ganhar menos de 0,005 de F1 da padrao, fica a padrao (mais simples).

A funcao ajustar() e' usada por evolucao_refinamento.py (passo "ajuste de
parametros"). Rodado sozinho, este script refaz o ajuste com as decisoes
ja gravadas em resultados/modelo_final_config.json.

Uso:
    python ajuste_parametros.py
Gera (em ../resultados/):
    ajuste_parametros.json
"""

import numpy as np

from comum import (ARQ_AJUSTE, CONFIG_RF_PADRAO, carregar_ampliacao, carregar_features, config_final,
                   cv_com_ampliacao, dividir_treino_teste, random_forest, salvar_json)

CONFIGURACOES = {
    "Padrão (primeira avaliação)": ({}, "configuração usada até aqui: 300 árvores, classes com o mesmo peso"),
    "Mais árvores (500)": ({"n_estimators": 500}, "mais árvores votando deixam a decisão mais estável"),
    "Árvores mais rasas (profundidade 10)": ({"max_depth": 10}, "limitar a profundidade reduz a memorização do treino"),
    "Folhas com 2 ou mais exemplos": ({"min_samples_leaf": 2}, "folhas maiores suavizam regras baseadas em um único exemplo"),
    "Menos atributos por divisão (log2)": ({"max_features": "log2"}, "sortear menos atributos deixa as árvores mais diferentes entre si"),
}
GANHO_MINIMO = 0.005


def ajustar(treino, colunas, ampliacao=None, taxonomia=None):
    """Avalia as CONFIGURACOES na validacao cruzada do treino. Retorna (resultados, nome_escolhido)."""
    resultados = {}
    for nome, (params, porque) in CONFIGURACOES.items():
        f1 = cv_com_ampliacao(lambda p=params: random_forest(**p), treino, colunas, ampliacao, taxonomia)
        resultados[nome] = {"parametros": params, "justificativa": porque,
                            "f1_media": float(np.mean(f1)), "f1_desvio": float(np.std(f1, ddof=1))}
        print(f"    {nome:40s} F1 = {np.mean(f1):.3f} +/- {np.std(f1, ddof=1):.3f}")
    padrao = "Padrão (primeira avaliação)"
    melhor = max(resultados, key=lambda k: resultados[k]["f1_media"])
    if resultados[melhor]["f1_media"] - resultados[padrao]["f1_media"] < GANHO_MINIMO:
        melhor = padrao
    return resultados, melhor


def salvar(resultados, escolhido):
    p = resultados["Padrão (primeira avaliação)"]["f1_media"]
    salvar_json(ARQ_AJUSTE, {
        "configuracoes": resultados, "escolhida": escolhido,
        "melhor_configuracao": {**CONFIG_RF_PADRAO, **resultados[escolhido]["parametros"]},
        "ganho_sobre_padrao": resultados[escolhido]["f1_media"] - p, "ganho_minimo_exigido": GANHO_MINIMO,
    })


def main():
    final = config_final()
    treino, _ = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if final["usar_ampliacao"] else None
    print("Ajuste de parametros (validacao cruzada 5 x 3 no treino):")
    resultados, escolhido = ajustar(treino, final["features"], ampliacao, final.get("taxonomia"))
    salvar(resultados, escolhido)
    print(f"Escolhida: {escolhido} ({resultados[escolhido]['justificativa']})")


if __name__ == "__main__":
    main()
