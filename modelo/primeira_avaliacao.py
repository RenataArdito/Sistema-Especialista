"""
primeira_avaliacao.py
======================
Etapa "Extracao de features e primeira avaliacao do modelo". 
Integra os atributos extraidos (preprocessamento/) ao
Random Forest e executa a PRIMEIRA avaliacao com a divisao 80/20 do artigo:

  Base de dados (420 exemplos com defeito) -> divisao 80/20 estratificada
  -> treino do Random Forest -> avaliacao no teste
  -> acuracia, precisao, recall, F1-score e matriz de confusao.

O Random Forest usa a configuracao padrao (300 arvores, 
sem busca de hiperparametros) e todas as metricas sao lidas UMA vez
no conjunto de teste. 

Uso:
    python3 primeira_avaliacao.py
Gera (em ../resultados/):
    primeira_avaliacao.json, primeira_avaliacao_relatorio.txt,
    primeira_avaliacao_matriz_confusao.png, primeira_avaliacao_importancia_features.png
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix, f1_score,
                             precision_recall_fscore_support, precision_score, recall_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score

from comum import (DIR_RESULTADOS, NOMES_FEATURES, RANDOM_STATE, carregar_features,
                   dividir_treino_teste, salvar_json)


def main():
    df = carregar_features()
    treino, teste = dividir_treino_teste(df)
    colunas = list(NOMES_FEATURES)
    classes = sorted(treino["categoria"].unique())
    X_tr, y_tr = treino[colunas], treino["categoria"]
    X_te, y_te = teste[colunas], teste["categoria"]

    print(f"Exemplos: {len(treino) + len(teste)} | atributos: {len(colunas)} | classes: {len(classes)}")
    print(f"Treino (80%): {len(treino)} | Teste (20%): {len(teste)} ({len(teste) // len(classes)} por categoria)")

    modelo = RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=1,
                                    class_weight="balanced")
    modelo.fit(X_tr, y_tr)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_f1 = cross_val_score(modelo, X_tr, y_tr, cv=cv, scoring="f1_macro")

    pred = modelo.predict(X_te)
    metricas = {
        "acuracia": float(accuracy_score(y_te, pred)),
        "precisao_macro": float(precision_score(y_te, pred, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y_te, pred, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y_te, pred, average="macro", zero_division=0)),
        "f1_ponderado": float(f1_score(y_te, pred, average="weighted", zero_division=0)),
    }
    dummy = DummyClassifier(strategy="most_frequent").fit(X_tr, y_tr)
    acc_dummy = float(accuracy_score(y_te, dummy.predict(X_te)))

    p, r, f, s = precision_recall_fscore_support(y_te, pred, labels=classes, zero_division=0)
    por_categoria = [{"categoria": c, "precisao": float(p[i]), "recall": float(r[i]), "f1": float(f[i]),
                      "suporte": int(s[i])} for i, c in enumerate(classes)]
    matriz = confusion_matrix(y_te, pred, labels=classes)
    importancias = pd.Series(modelo.feature_importances_, index=colunas).sort_values(ascending=False)

    print("\n===== PRIMEIRA AVALIACAO (conjunto de teste, 20%) =====")
    print(f"Acuracia            : {metricas['acuracia']:.4f}")
    print(f"Precisao (macro)    : {metricas['precisao_macro']:.4f}")
    print(f"Recall (macro)      : {metricas['recall_macro']:.4f}")
    print(f"F1-score (macro)    : {metricas['f1_macro']:.4f}")
    print(f"F1-score (ponderado): {metricas['f1_ponderado']:.4f}")
    print(f"Validacao cruzada 5-fold no treino (F1-macro): {cv_f1.mean():.4f} +/- {cv_f1.std():.4f}")
    print(f"Referencias: acaso = {1 / len(classes):.4f} | classificador de maioria = {acc_dummy:.4f}")
    texto = classification_report(y_te, pred, labels=classes, zero_division=0)
    print("\n" + texto)

    salvar_json("primeira_avaliacao.json", {
        "n_exemplos": len(treino) + len(teste), "n_treino": len(treino), "n_teste": len(teste),
        "n_features": len(colunas), "classes": classes,
        "configuracao": {"n_estimators": 300, "class_weight": "balanced", "random_state": RANDOM_STATE},
        **metricas, "cv_f1_macro_media": float(cv_f1.mean()), "cv_f1_macro_desvio": float(cv_f1.std()),
        "acaso": 1 / len(classes), "acuracia_maioria": acc_dummy,
        "por_categoria": por_categoria, "matriz_confusao": matriz.tolist(),
        "importancia_features": {k: float(v) for k, v in importancias.head(10).items()},
    })
    with open(os.path.join(DIR_RESULTADOS, "primeira_avaliacao_relatorio.txt"), "w", encoding="utf-8") as fh:
        fh.write("PRIMEIRA AVALIACAO - Random Forest, divisao 80/20\n" + "=" * 52 + "\n\n")
        for k, v in metricas.items():
            fh.write(f"{k:20s}: {v:.4f}\n")
        fh.write(f"cv_f1_macro (treino): {cv_f1.mean():.4f} +/- {cv_f1.std():.4f}\n\n{texto}")

    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(matriz, annot=True, fmt="d", cmap="Blues", xticklabels=classes, yticklabels=classes, ax=ax)
    ax.set_xlabel("Categoria prevista")
    ax.set_ylabel("Categoria real")
    ax.set_title("Matriz de confusao - Random Forest (conjunto de teste, 84 exemplos)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_RESULTADOS, "primeira_avaliacao_matriz_confusao.png"), dpi=150)
    plt.close(fig)

    top = importancias.head(10).sort_values()
    fig, ax = plt.subplots(figsize=(8, 5))
    top.plot(kind="barh", ax=ax, color="#3B6FA0")
    ax.set_xlabel("Importancia (Gini)")
    ax.set_title("10 atributos mais importantes - Random Forest")
    plt.tight_layout()
    plt.savefig(os.path.join(DIR_RESULTADOS, "primeira_avaliacao_importancia_features.png"), dpi=150)
    plt.close(fig)
    print("Resultados salvos em resultados/primeira_avaliacao*.{json,txt,png}")


if __name__ == "__main__":
    main()
