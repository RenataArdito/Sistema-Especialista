"""
comum.py
=========
Utilitarios da etapa de modelagem: caminhos, carregamento do dataset de
atributos e a DIVISAO 80/20 do artigo.

Divisao (random_state=42, estratificada por categoria):
  420 exemplos -> 336 treino (80%) / 84 teste (20%), 12 exemplos de cada
  categoria no teste. Nenhum exemplo de teste e' visto durante o treino.
"""

import json
import os
import sys

import pandas as pd
from sklearn.model_selection import train_test_split

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(AQUI, "..")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
sys.path.insert(0, os.path.join(BASE_DIR, "preprocessamento"))

from preprocessamento import NOMES_FEATURES  # noqa: E402,F401

ENTRADA_FEATURES = os.path.join(DIR_RESULTADOS, "dataset_features.csv")
RANDOM_STATE = 42


def carregar_features() -> pd.DataFrame:
    return pd.read_csv(ENTRADA_FEATURES, keep_default_na=False)


def dividir_treino_teste(df: pd.DataFrame):
    """Divisao 80/20 estratificada. Retorna (treino, teste)."""
    treino, teste = train_test_split(df, test_size=0.20, random_state=RANDOM_STATE, stratify=df["categoria"])
    return treino.reset_index(drop=True), teste.reset_index(drop=True)


def salvar_json(nome_arquivo: str, conteudo) -> str:
    os.makedirs(DIR_RESULTADOS, exist_ok=True)
    caminho = os.path.join(DIR_RESULTADOS, nome_arquivo)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)
    return caminho
