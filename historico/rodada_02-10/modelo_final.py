"""
modelo_final.py
================
Treina o modelo final do refinamento (decisoes de resultados/modelo_final_config.json)
e prepara a camada de explicacao:

1. Treina o Random Forest final no treino (+ base ampliada, se adotada) e o
   grava em resultados/modelo_final.joblib.
2. Extrai dos dados os atributos-chave de cada categoria: relevancia por
   permutacao medida no F1 de cada categoria, em dados nao vistos (5 partes
   da validacao cruzada no treino). Entre os atributos que tem frase em
   explicacao.FRASES para aquela categoria, ficam os de relevancia positiva,
   em ordem. Resultado em resultados/explicacoes.json.
3. Classifica o conjunto de teste (lido uma vez) e grava cada previsao com a
   explicacao gerada: resultados/predicoes_teste.json.

Uso:
    python modelo_final.py
"""

import os

import joblib
import numpy as np
from sklearn.inspection import permutation_importance
from sklearn.metrics import f1_score, make_scorer
from sklearn.model_selection import StratifiedKFold

from comum import (DIR_RESULTADOS, RANDOM_STATE, TODAS_FEATURES, carregar_ampliacao, carregar_features, config_final,
                   dividir_treino_teste, random_forest, salvar_json, treinar)

ARQ_MODELO = os.path.join(DIR_RESULTADOS, "modelo_final.joblib")


def relevancia_por_categoria(fab, treino, cols, ampliacao, classes):
    pontuadores = {c: make_scorer(f1_score, labels=[c], average="macro", zero_division=0) for c in classes}
    soma = {c: np.zeros(len(cols)) for c in classes}
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    for tr, va in cv.split(treino, treino["categoria"]):
        modelo = treinar(fab, treino.iloc[tr], cols, ampliacao)
        r = permutation_importance(modelo, treino.iloc[va][cols], treino.iloc[va]["categoria"], scoring=pontuadores,
                                   n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1)
        for c in classes:
            soma[c] += r[c].importances_mean
    return {c: dict(zip(cols, (soma[c] / 5).tolist())) for c in classes}


def main():
    import explicacao
    final = config_final()
    cols, cfg = final["features"], final["config_rf"]
    treino, teste = dividir_treino_teste(carregar_features())
    ampliacao = carregar_ampliacao() if final["usar_ampliacao"] else None
    classes = sorted(treino["categoria"].unique())
    fab = lambda: random_forest(**cfg)  # noqa: E731

    modelo = treinar(fab, treino, cols, ampliacao)
    joblib.dump({"modelo": modelo, "features": cols, "config": final}, ARQ_MODELO)
    print(f"Modelo final gravado em {ARQ_MODELO}")

    print("Relevancia por categoria (permutacao, validacao cruzada no treino)...")
    rel = relevancia_por_categoria(fab, treino, cols, ampliacao, classes)
    chave = {}
    for c in classes:
        candidatos = [a for a, (cat, _) in explicacao.FRASES.items() if cat == c and a in cols and rel[c][a] > 0]
        chave[c] = sorted(candidatos, key=lambda a: -rel[c][a])
        print(f"  {c:14s} " + ", ".join(f"{a} ({rel[c][a]:.3f})" for a in chave[c][:4]))
    salvar_json("explicacoes.json", {"atributos_chave": chave, "relevancia_por_categoria": rel})
    explicacao._cache.clear()

    proba = modelo.predict_proba(teste[cols])
    ordem = np.argsort(-proba, axis=1)
    previsoes = []
    for i, linha in teste.iterrows():
        prevista = modelo.classes_[ordem[i, 0]]
        feats = {f: linha[f] for f in TODAS_FEATURES}
        previsoes.append({
            "id": linha["id"], "algoritmo": linha["algoritmo"], "codigo": linha["codigo_limpo"],
            "parametros": linha["parametros"], "real": linha["categoria"], "prevista": prevista,
            "confianca": float(proba[i, ordem[i, 0]]), "segunda": modelo.classes_[ordem[i, 1]],
            "acertou": bool(prevista == linha["categoria"]),
            "explicacao": explicacao.gerar_explicacao(prevista, feats),
        })
    salvar_json("predicoes_teste.json", previsoes)
    com_sinal = sum(1 for p in previsoes if "semelhança" not in p["explicacao"])
    print(f"Teste: {sum(p['acertou'] for p in previsoes)}/{len(previsoes)} acertos | "
          f"{com_sinal}/{len(previsoes)} previsoes com explicacao baseada em um sinal do codigo")


if __name__ == "__main__":
    main()
