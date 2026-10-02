"""
comum.py
=========
Utilitarios da etapa de modelagem: caminhos, carregamento do dataset de
atributos e a DIVISAO 80/20 do artigo.

Divisao (random_state=42, estratificada por categoria):
  420 exemplos -> 336 treino (80%) / 84 teste (20%), 12 exemplos de cada
  categoria no teste. Nenhum exemplo de teste e' visto durante o treino.

Nessa etapa é feita por validacao cruzada DENTRO dos 336 exemplos de treino;
o teste continua reservado para a leitura final de cada configuracao.
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import RandomForestClassifier  # noqa: E402
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(AQUI, "..")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
sys.path.insert(0, os.path.join(BASE_DIR, "preprocessamento"))

from preprocessamento import NOMES_FEATURES  # noqa: E402,F401

ENTRADA_FEATURES = os.path.join(DIR_RESULTADOS, "dataset_features.csv")
RANDOM_STATE = 42

# Configuracao do Random Forest usada na primeira avaliacao (20/09 a 26/09)
CONFIG_RF_PADRAO = {"n_estimators": 300, "class_weight": "balanced"}
# Arquivo em que ajuste_parametros.py grava a configuracao refinada
ARQ_AJUSTE = "ajuste_parametros.json"

# Validacao cruzada usada na etapa de refinamento (27/09 a 03/10): 5 partes
# estratificadas, repetidas 3 vezes com embaralhamentos diferentes = 15 medidas
CV_PARTES, CV_REPETICOES = 5, 3


def carregar_features() -> pd.DataFrame:
    return pd.read_csv(ENTRADA_FEATURES, keep_default_na=False)


def dividir_treino_teste(df: pd.DataFrame):
    """Divisao 80/20 estratificada. Retorna (treino, teste)."""
    treino, teste = train_test_split(df, test_size=0.20, random_state=RANDOM_STATE, stratify=df["categoria"])
    return treino.reset_index(drop=True), teste.reset_index(drop=True)


def xy(df: pd.DataFrame, colunas=None):
    """Matriz de atributos e vetor de rotulos."""
    return df[list(colunas or NOMES_FEATURES)], df["categoria"]


def cv_repetida(partes: int = CV_PARTES, repeticoes: int = CV_REPETICOES):
    return RepeatedStratifiedKFold(n_splits=partes, n_repeats=repeticoes, random_state=RANDOM_STATE)


def random_forest(**parametros) -> RandomForestClassifier:
    """Random Forest com semente fixa; parametros sobrescrevem CONFIG_RF_PADRAO."""
    config = {"n_jobs": 1, **CONFIG_RF_PADRAO, **parametros}
    return RandomForestClassifier(random_state=RANDOM_STATE, **config)


def config_refinada() -> dict:
    """Configuracao do Random Forest escolhida por ajuste_parametros.py."""
    caminho = os.path.join(DIR_RESULTADOS, ARQ_AJUSTE)
    if not os.path.exists(caminho):
        sys.exit(f"ERRO: {ARQ_AJUSTE} nao encontrado. Execute antes: python ajuste_parametros.py")
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)["melhor_configuracao"]


def salvar_json(nome_arquivo: str, conteudo) -> str:
    os.makedirs(DIR_RESULTADOS, exist_ok=True)
    caminho = os.path.join(DIR_RESULTADOS, nome_arquivo)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)
    return caminho


def salvar_figura(fig, nome_arquivo: str) -> str:
    caminho = os.path.join(DIR_RESULTADOS, nome_arquivo)
    fig.tight_layout()
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho
