"""
Classifica cada função de um arquivo Python qualquer com o modelo final e mostra a explicação.
O modelo diz o tipo de defeito mais provável, não se o código tem defeito.
Para rodar (depois do pipeline): python classificar.py caminho/do/arquivo.py
"""

import sys

import joblib
import numpy as np
import pandas as pd

from comum import DIR_RESULTADOS
from explicacao import NOMES, gerar_explicacao
from preprocessamento import analisar_funcao, extrair_funcoes


def classificar_fonte(fonte):
    pacote = joblib.load(f"{DIR_RESULTADOS}/modelo_final.joblib")
    modelo, cols = pacote["modelo"], pacote["atributos"]
    funcoes, globais = extrair_funcoes(fonte)
    saida = []
    for func in funcoes:
        feats, evidencias, _ = analisar_funcao(func, globais)
        proba = modelo.predict_proba(pd.DataFrame([feats])[cols])[0]
        ordem = np.argsort(-proba)
        prevista = modelo.classes_[ordem[0]]
        saida.append({"funcao": func.name, "prevista": prevista, "confianca": float(proba[ordem[0]]),
                      "segunda": modelo.classes_[ordem[1]], "explicacao": gerar_explicacao(prevista, feats),
                      "evidencias": evidencias})
    return saida


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        resultados = classificar_fonte(f.read())
    for r in resultados:
        print(f"\n{r['funcao']}(): {NOMES[r['prevista']]} (confiança {r['confianca']:.0%}; "
              f"segunda opção: {NOMES[r['segunda']]})")
        print(f"  {r['explicacao']}")
        for e in r["evidencias"][:3]:
            print(f"  - linha {e['linha']}: {e['mensagem']}")


if __name__ == "__main__":
    main()
