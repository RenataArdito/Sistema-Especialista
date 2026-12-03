"""
Funções e decisões usadas por todos os scripts da pasta modelo.
Aqui ficam a divisão 80/20 (336 treino, 84 teste), a validação cruzada e o Random Forest final:
30 atributos, exemplos extras no treino, 300 árvores e as 7 categorias do artigo.
Não roda sozinho; é importado pelos outros scripts.
"""

import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from joblib import Parallel, delayed
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(AQUI, "..")
DIR_RESULTADOS = os.path.join(BASE_DIR, "resultados")
sys.path.insert(0, os.path.join(BASE_DIR, "preprocessamento"))

from preprocessamento import ATRIBUTOS_FINAIS

ENTRADA_FEATURES = os.path.join(DIR_RESULTADOS, "dataset_features.csv")
ENTRADA_AMPLIACAO = os.path.join(DIR_RESULTADOS, "dataset_ampliacao_features.csv")
ENTRADA_CODIGOS = os.path.join(DIR_RESULTADOS, "dataset_codigos.csv")
ENTRADA_AMPLIACAO_CODIGOS = os.path.join(DIR_RESULTADOS, "dataset_ampliacao_codigos.csv")
RANDOM_STATE = 42
NOMES = {"comissao": "Comissão", "computacao": "Computação", "controle": "Controle", "dados": "Dados",
         "desempenho": "Desempenho", "excesso": "Excesso", "inicializacao": "Inicialização"}

# decisões do modelo final (tomadas em estudo_decisoes.py)
ATRIBUTOS = list(ATRIBUTOS_FINAIS)
USAR_AMPLIACAO = True
CONFIG_RF_PADRAO = {"n_estimators": 300, "class_weight": "balanced"}
CONFIG_RF = dict(CONFIG_RF_PADRAO)

# validação cruzada: 5 partes, repetidas 3 vezes = 15 medidas
CV_PARTES, CV_REPETICOES = 5, 3


def carregar_features():
    return pd.read_csv(ENTRADA_FEATURES, keep_default_na=False)


def carregar_ampliacao():
    # exemplos extras gerados na etapa 1; entram só no treino
    if not os.path.exists(ENTRADA_AMPLIACAO):
        sys.exit("Erro: exemplos extras não encontrados. Rode antes as etapas 1 e 2 do pipeline.")
    return pd.read_csv(ENTRADA_AMPLIACAO, keep_default_na=False)


def dividir_treino_teste(df):
    treino, teste = train_test_split(df, test_size=0.20, random_state=RANDOM_STATE, stratify=df["categoria"])
    return treino.reset_index(drop=True), teste.reset_index(drop=True)


def cv_repetida(partes=CV_PARTES, repeticoes=CV_REPETICOES):
    return RepeatedStratifiedKFold(n_splits=partes, n_repeats=repeticoes, random_state=RANDOM_STATE)


def random_forest(**parametros):
    config = {"n_jobs": 1, **CONFIG_RF_PADRAO, **parametros}
    return RandomForestClassifier(random_state=RANDOM_STATE, **config)


def _rotulos(y, taxonomia):
    # taxonomia só é usada no estudo que testou unir duas categorias
    return y if not taxonomia else y.map(lambda c: taxonomia.get(c, c))


def _treino_com_ampliacao(parte, ampliacao, algoritmos_excluidos=()):
    if ampliacao is None or len(ampliacao) == 0:
        return parte
    extra = ampliacao[~ampliacao["algoritmo"].isin(algoritmos_excluidos)]
    return pd.concat([parte, extra], ignore_index=True)


def _ajustar_e_prever(fabrica, treino, validacao, colunas, taxonomia):
    modelo = fabrica().fit(treino[colunas], _rotulos(treino["categoria"], taxonomia))
    return modelo.predict(validacao[colunas])


def cv_com_ampliacao(fabrica, treino, colunas, ampliacao=None, taxonomia=None, cv=None):
    # F1 de cada parte da validação cruzada; os exemplos extras entram só na parte de treino
    cv = cv or cv_repetida()
    y = _rotulos(treino["categoria"], taxonomia)
    particoes = list(cv.split(treino, treino["categoria"]))
    preds = Parallel(n_jobs=-1)(
        delayed(_ajustar_e_prever)(fabrica, _treino_com_ampliacao(treino.iloc[tr], ampliacao),
                                   treino.iloc[va], colunas, taxonomia) for tr, va in particoes)
    return [float(f1_score(y.iloc[va], p, average="macro")) for (_, va), p in zip(particoes, preds)]


def algoritmo_fora(fabrica, df, colunas, ampliacao=None, taxonomia=None):
    # treina sem um algoritmo-base (e sem os extras gerados dele) e testa nos exemplos originais dele
    algoritmos = sorted(df["algoritmo"].unique())
    preds = Parallel(n_jobs=-1)(
        delayed(_ajustar_e_prever)(fabrica, _treino_com_ampliacao(df[df["algoritmo"] != a], ampliacao, [a]),
                                   df[df["algoritmo"] == a], colunas, taxonomia) for a in algoritmos)
    saida = pd.Series(index=df.index, dtype=object)
    for a, p in zip(algoritmos, preds):
        saida[df.index[df["algoritmo"] == a]] = p
    return saida


def regras_ast(df):
    # baseline por regras: uma regra fixa por categoria, escrita a partir das definições das categorias e aplicada
    # em ordem, sem aprender com os dados; o que nenhuma regra pega fica como comissão
    regras = [
        ("inicializacao", (df["uso_antes_definicao"] > 0) | (df["atrib_none"] > 0)),
        ("desempenho", (df["custosas_em_lacos"] > 0) | (df["fatias_em_lacos"] > 0)),
        ("excesso", (df["if_constante"] > 0) | (df["operandos_identicos"] > 0) | (df["num_defs_aninhadas"] > 0)),
        ("dados", df["indice_constante_sem_guarda"] > 0),
    ]
    previsto = pd.Series("comissao", index=df.index, dtype=object)
    for categoria, condicao in reversed(regras):
        previsto[condicao] = categoria
    return previsto.to_numpy()


def treinar(fabrica, treino, colunas, ampliacao=None, taxonomia=None):
    base = _treino_com_ampliacao(treino, ampliacao)
    return fabrica().fit(base[colunas], _rotulos(base["categoria"], taxonomia))


def ler_json(nome_arquivo):
    with open(os.path.join(DIR_RESULTADOS, nome_arquivo), encoding="utf-8") as f:
        return json.load(f)


def salvar_json(nome_arquivo, conteudo):
    os.makedirs(DIR_RESULTADOS, exist_ok=True)
    caminho = os.path.join(DIR_RESULTADOS, nome_arquivo)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(conteudo, f, ensure_ascii=False, indent=2)
    return caminho


def salvar_figura(fig, nome_arquivo):
    caminho = os.path.join(DIR_RESULTADOS, nome_arquivo)
    fig.tight_layout()
    fig.savefig(caminho, dpi=150)
    plt.close(fig)
    return caminho
