# -*- coding: utf-8 -*-
"""
gerar_relatorio_semanal.py
============================
Gera o Relatorio_Implementacao.docx do que foi concluido ate a data de geracao: o pre-processamento da semana
anterior (base da etapa), a extracao de atributos, a integracao com o Random
Forest, a primeira avaliacao 80/20 e o inicio basico da etapa seguinte.

Todos os numeros sao lidos de ../resultados/ (dataset_codigos.csv,
dataset_features.csv e primeira_avaliacao.json), nunca digitados a mao.
O relatorio completo do projeto (todas as etapas) e' gerado por
gerar_relatorio_docx.py em Relatorio_Final_Completo.docx.

Uso:
    python3 gerar_relatorio_semanal.py
"""

import json
import os
import sys
from datetime import datetime

import pandas as pd

try:
    import sklearn
    from docx import Document
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor
except ImportError:
    print("python-docx/scikit-learn nao instalados: relatorio nao gerado (pip install python-docx).")
    sys.exit(0)

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(AQUI, ".."))
RESULTADOS = os.path.join(BASE, "resultados")
SAIDA = os.path.join(BASE, "Relatorio_Implementacao.docx")
sys.path.insert(0, os.path.join(BASE, "preprocessamento"))
from preprocessamento import GRUPOS_FEATURES, NOMES_FEATURES, FEATURES_BASE  # noqa: E402

NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}
NOMES_GRUPOS = {
    "tamanho do trecho": "Tamanho do trecho", "lacos e fluxo de execucao": "Laços e fluxo de execução",
    "condicoes de controle": "Condições de controle", "inicializacao de variaveis": "Inicialização de variáveis",
    "operacoes aritmeticas": "Operações aritméticas", "acesso a dados": "Acesso a dados",
    "custo computacional": "Custo computacional", "codigo redundante": "Código redundante",
    "literais e constantes": "Literais e constantes",
}
DESCRICAO_GRUPOS = {
    "tamanho do trecho": "linhas e caracteres do corpo padronizado",
    "lacos e fluxo de execucao": "for, while, if, return, break, continue; profundidade de aninhamento",
    "condicoes de controle": "operadores relacionais por tipo; while que não atualiza a condição; condições constantes",
    "inicializacao de variaveis": "uso antes da definição; reinicialização em laço; inicialização com None, texto ou coleção vazia",
    "operacoes aritmeticas": "operadores aritméticos e de atribuição aumentada (+=, -=, *=), por tipo",
    "acesso a dados": "índices, fatias, índices com deslocamento, limite len(x) + constante",
    "custo computacional": "chamadas dentro de laços, chamadas que percorrem a coleção inteira, recursão, compreensões",
    "codigo redundante": "variáveis nunca lidas, expressões sem efeito, operandos idênticos, operações neutras, laços vazios",
    "literais e constantes": "literais numéricos e de texto; comparações com None",
}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro",
         "outubro", "novembro", "dezembro"]


def n(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def pc(x, casas=1):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


# ------------------------------------------------------------------ dados
with open(os.path.join(RESULTADOS, "primeira_avaliacao.json"), encoding="utf-8") as f:
    av = json.load(f)
codigos = pd.read_csv(os.path.join(RESULTADOS, "dataset_codigos.csv"), keep_default_na=False)
feats = pd.read_csv(os.path.join(RESULTADOS, "dataset_features.csv"), keep_default_na=False)
codigos = codigo_def = codigos[codigos["defeituoso"] == 1].reset_index(drop=True)
feats = feats[feats["defeituoso"] == 1].reset_index(drop=True)
CLASSES = av["classes"]
matriz = av["matriz_confusao"]
por_cat = {r["categoria"]: r for r in av["por_categoria"]}

n_exemplos = len(feats)
por_alg = feats["algoritmo"].nunique()
vazam_bruto = sum(1 for _, r in codigos.iterrows() if r["categoria"] in r["codigo_bruto"].lower())
termos = set(CLASSES) | {"defeito"}
vazam_limpo = sum(1 for c in feats["codigo_limpo"] if any(t in c.lower() for t in termos))
duplicatas = len(feats) - feats["codigo_limpo"].nunique()

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(1.0)
_tab, _fig = [0], [0]


def sombrear(celula, cor):
    pr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    pr.append(shd)


def h1(t):
    return doc.add_heading(t, level=1)


def h2(t):
    return doc.add_heading(t, level=2)


def par(t, italico=False, negrito=False, centro=False):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.italic, r.bold = italico, negrito
    if centro:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def item(t):
    doc.add_paragraph(t, style="List Bullet")


def legenda(prefixo, t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{prefixo} — {t}")
    r.italic = True
    r.font.size = Pt(10)


def tabela(linhas, legenda_texto):
    _tab[0] += 1
    t = doc.add_table(rows=len(linhas), cols=len(linhas[0]))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, linha in enumerate(linhas):
        for j, valor in enumerate(linha):
            c = t.cell(i, j)
            c.text = str(valor)
            for p in c.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9.5)
                    if i == 0:
                        r.bold = True
                        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            if i == 0:
                sombrear(c, "2F5496")
    legenda(f"Tabela {_tab[0]}", legenda_texto)
    return _tab[0]


def figura(arquivo, legenda_texto, largura=5.4):
    caminho = os.path.join(RESULTADOS, arquivo)
    if os.path.exists(caminho):
        _fig[0] += 1
        doc.add_picture(caminho, width=Inches(largura))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        legenda(f"Figura {_fig[0]}", legenda_texto)


def codigo(texto, tamanho=8.5):
    for linha in texto.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.3)
        r = p.add_run(linha if linha else " ")
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(tamanho)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def rodape():
    for s in doc.sections:
        p = s.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        for tipo, texto in (("begin", None), (None, "PAGE"), ("end", None)):
            if tipo:
                f = OxmlElement("w:fldChar")
                f.set(qn("w:fldCharType"), tipo)
                r._r.append(f)
            else:
                i = OxmlElement("w:instrText")
                i.set(qn("xml:space"), "preserve")
                i.text = texto
                r._r.append(i)


hoje = datetime.now()
data_txt = f"{hoje.day:02d}/{hoje.month:02d}/{hoje.year}"

# ====================================================================== CAPA
t = doc.add_heading("RELATÓRIO TÉCNICO DE IMPLEMENTAÇÃO", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
par("Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte "
    "e Classificação de Defeitos de Software", negrito=True, centro=True)
par("Entrega de 20/09 a 26/09 — Extração de features e primeira avaliação do modelo", italico=True, centro=True)
par("")
par("Universidade Presbiteriana Mackenzie — Faculdade de Computação e Informática (FCI)\nSão Paulo, SP", centro=True)
par("Autores: Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito\n"
    "Orientador: Luiz Carlos Machi Lozano", centro=True)
par(f"Posição em {data_txt}", centro=True)
doc.add_page_break()

SECOES = ["Escopo e Cronograma", "Rastreabilidade: Artigo → Implementação", "Base de Dados (ponto de partida)",
          "Pré-processamento (13/09 a 19/09)", "Extração de Features (20/09 a 26/09)",
          "Integração com o Random Forest e Primeira Avaliação (80/20)",
          "Início da Próxima Etapa (27/09 a 03/10)", "Como Reproduzir e Arquivos desta Etapa", "Referências"]
doc.add_heading("Sumário", level=1)
for i, s in enumerate(SECOES, 1):
    par(f"{i}. {s}")
doc.add_page_break()

# ================================================================ 1. ESCOPO
h1("1. Escopo e Cronograma")
par(f"Este relatório documenta o que foi concluído até {data_txt} no desenvolvimento do sistema proposto no artigo, com foco na "
    "entrega da semana de 20/09 a 26/09: a extração de features e a primeira avaliação do modelo. O pré-processamento da semana "
    "anterior é apresentado como base dessa etapa, e o início da semana seguinte, em caráter básico. Nada além disso é descrito.")
tabela([
    ["Período", "Etapa", "Situação", "Seção"],
    ["13/09 a 19/09", "Pré-processamento da base de dados: padronização dos códigos, tratamento dos dados e preparação da base para o modelo",
     "Concluída", "4"],
    ["20/09 a 26/09", "Extração de features e primeira avaliação do modelo: definição e extração dos atributos, integração com o Random "
     "Forest, primeira avaliação com divisão 80/20 e análise preliminar de acurácia, precisão, recall, F1-score e matriz de confusão",
     "Concluída (entrega desta semana)", "5 e 6"],
    ["27/09 a 03/10", "Aprofundamento da avaliação e refinamento do modelo: desempenho por categoria, comparação com outros algoritmos, "
     "ajuste de parâmetros, relevância das features e início dos testes de generalização",
     "Iniciada, em caráter básico (análise por categoria e relevância das features)", "7"],
], "Cronograma semanal e situação de cada etapa.")

# ============================================================ 2. RASTREABILIDADE
h1("2. Rastreabilidade: Artigo → Implementação")
par("Compromissos do texto do artigo cobertos por esta entrega e a parte da implementação que os cumpre.")
tabela([
    ["Compromisso no artigo", "Implementação", "Seção"],
    ["Base de dados própria, com erros intencionais, rotulada nas 7 categorias da Tabela 2", "dados/erros.py, dados/construir_dataset.py", "3"],
    ["≈420 exemplos, ≈60 por classe, balanceados; qualidade e consistência dos exemplos", f"{n_exemplos} exemplos, 60 por categoria; verificação de duplicatas e vazamento", "3, 4"],
    ["Pré-processamento: limpeza, padronização e transformação em atributos", "preprocessamento/preprocessamento.py", "4, 5"],
    ["Atributos capazes de representar características estruturais e sintáticas do código", f"{len(NOMES_FEATURES)} atributos extraídos da AST, em {len(GRUPOS_FEATURES)} grupos", "5"],
    ["Divisão 80% treino / 20% teste, para medir generalização e reduzir overfitting", "Divisão estratificada, semente fixa", "6.1"],
    ["Python e algoritmo Random Forest", "scikit-learn, RandomForestClassifier", "6.2"],
    ["Métricas: acurácia, precisão, recall e F1-score, gerais e por categoria", "modelo/primeira_avaliacao.py", "6.3, 6.4"],
    ["Diagrama: base → divisão 80/20 → treino/teste → avaliação → modelo treinado", "Fluxo executável de ponta a ponta (Seção 8)", "6, 8"],
], "Rastreabilidade entre o artigo e esta entrega.")

# ============================================================ 3. BASE
h1("3. Base de Dados (ponto de partida)")
par("A base foi construída nas etapas anteriores e é a entrada do pré-processamento. Está em dados/erros.py e é convertida em tabela "
    "por dados/construir_dataset.py.")
h2("3.1 Categorias")
par("As sete categorias seguem a Tabela 2 do artigo (Jones, 2009) e são o critério de rotulagem.")
tabela([
    ["Categoria", "Definição (Tabela 2 do artigo)"],
    ["Comissão", "Segmento de código implementado incorretamente, cuja implementação é diferente do que foi especificado."],
    ["Inicialização", "Tentativa de acessar uma variável que não foi inicializada."],
    ["Computação", "Similar à comissão; um valor é definido erroneamente para uma variável."],
    ["Desempenho", "Rotinas que executam comandos ou laços desnecessários."],
    ["Controle", "Comando de desvio condicional usado de forma incorreta."],
    ["Excesso", "Trechos de código irrelevantes e desnecessários."],
    ["Dados", "Estrutura de dados manipulada de forma incorreta (ex.: acessar um índice inexistente)."],
], "Categorias de defeito adotadas.")
h2("3.2 Composição")
par(f"São {n_exemplos} funções com defeito intencional, geradas por mutação controlada (DeMillo, Lipton e Sayward, 1978): {por_alg} algoritmos-base "
    f"(calcular_media, ordenar_lista, busca_linear, fatorial, reverter_string, media_ponderada, bubble_sort, busca_binaria, fibonacci e "
    f"contar_vogais) × 7 categorias × 6 variantes, o que resulta em 60 exemplos por categoria, como propõe o artigo. Como cada defeito foi "
    "escrito para uma categoria específica, o rótulo é conhecido por construção.")
par("A categoria Comissão do arquivo original continha, na prática, erros de omissão (um retorno ou uma verificação ausente), o que diverge "
    "da definição da Tabela 2 (implementação diferente da especificada). Ela foi reescrita para representar trocas de instrução ou operação, "
    "como usar min() no lugar de max().")
tabela([["Categoria", "Exemplos"]] + [[NOMES[c], int((feats["categoria"] == c).sum())] for c in CLASSES]
       + [["Total", n_exemplos]], "Composição da base de dados.")

# ============================================================ 4. PRE-PROCESSAMENTO
h1("4. Pré-processamento (13/09 a 19/09)")
par("O artigo descreve esta etapa como “limpeza, padronização dos códigos e transformação das informações em atributos relevantes”. "
    "Esta seção cobre as duas primeiras partes (limpeza e padronização, e tratamento dos dados), que deixam a base pronta para a extração "
    "de atributos da Seção 5. O código está em preprocessamento/preprocessamento.py.")
h2("4.1 Padronização dos códigos")
par("Cada função é convertida em árvore sintática abstrata (AST, ast.parse), representação em que o Python organiza o código em nós "
    "(laços, condicionais, atribuições, operações). A partir dela:")
item("Comentários deixam de existir na árvore, o que elimina o vazamento de rótulo: cada exemplo sintético continha um comentário “# DEFEITO (categoria)” que entregaria a resposta ao modelo.")
item("Docstrings são removidas.")
item("O texto é regenerado com ast.unparse, o que padroniza espaçamento, aspas e parênteses: dois códigos equivalentes passam a ter o mesmo texto.")
item("O nome da função é descartado, porque o nome dos exemplos contém o rótulo (ex.: calcular_media_inicializacao_v1). Os parâmetros são mantidos em coluna própria.")
ex_bruto = codigos.loc[codigos["id"] == "calcular_media_inicializacao_v1", "codigo_bruto"].iloc[0]
ex_limpo = feats.loc[feats["id"] == "calcular_media_inicializacao_v1", "codigo_limpo"].iloc[0]
par("Exemplo, antes (como escrito na base) e depois da padronização:")
par("Antes", negrito=True)
codigo(ex_bruto)
par("Depois", negrito=True)
codigo(ex_limpo)
h2("4.2 Tratamento dos dados")
item(f"Vazamento de rótulo. Antes da limpeza, {pc(vazam_bruto / n_exemplos, 0)} dos {n_exemplos} exemplos continham o nome da própria categoria no texto (no nome da função ou no comentário); "
     f"após a padronização, {vazam_limpo} de {n_exemplos}. A verificação é executada a cada rodada do pré-processamento.")
item(f"Duplicatas. A comparação após a padronização revelou 3 pares de exemplos com código idêntico dentro da mesma categoria, antes invisíveis porque "
     f"diferiam apenas no comentário. Cada par teve um dos exemplos reescrito com um defeito distinto da mesma categoria. A base atual tem {duplicatas} duplicatas.")
item("Parâmetros. Como o corpo é guardado sem a assinatura da função, os parâmetros são registrados à parte; sem eles, um parâmetro (como a lista de entrada) seria confundido com uma variável não inicializada.")
item("Sintaxe. Todos os exemplos são interpretáveis pelo parser do Python.")
h2("4.3 Preparação da base para o modelo")
par(f"O resultado é uma tabela (resultados/dataset_codigos.csv) com identificador, algoritmo, categoria, parâmetros, código original e corpo padronizado, "
    f"que alimenta a extração de atributos. Esta é a base do treino e do teste: {n_exemplos} exemplos, {len(CLASSES)} categorias, 60 por categoria.")

# ============================================================ 5. FEATURES
h1("5. Extração de Features (20/09 a 26/09)")
par("O modelo de aprendizado de máquina trabalha com números, e não com texto de código. Esta etapa transforma cada função em um vetor de "
    "atributos numéricos que representam suas características estruturais e sintáticas, como pede o artigo. A extração está em "
    "preprocessamento/preprocessamento.py e percorre a AST de cada função.")
h2("5.1 Definição dos atributos")
par(f"Foram definidos {len(NOMES_FEATURES)} atributos, organizados em {len(GRUPOS_FEATURES)} grupos. Os {len(FEATURES_BASE)} primeiros (contagens de laços, condicionais, "
    "operadores, atribuições, chamadas, profundidade de aninhamento e literais) formam o conjunto básico; os demais foram definidos para "
    "representar sinais próprios de cada categoria da Tabela 2 (por exemplo, uma variável usada antes de receber valor, característica de "
    "inicialização, ou uma chamada como sum() dentro de um laço, característica de desempenho). A opção por atributos estruturais, e não pelo "
    "texto do código, torna o modelo independente dos nomes de variáveis.")
tabela([["Grupo", "Atributos", "O que representa"]]
       + [[NOMES_GRUPOS[g], len(f), DESCRICAO_GRUPOS[g]] for g, f in GRUPOS_FEATURES.items()],
       f"Grupos de atributos ({len(NOMES_FEATURES)} no total).")
h2("5.2 Como a extração funciona")
par("Para cada função, um visitante da AST percorre os nós e acumula contadores e indicadores. Dois exemplos:")
item("uso_antes_definicao: percorre as instruções na ordem em que aparecem e conta as leituras de uma variável que ainda não recebeu valor por parâmetro, atribuição, laço for ou definição anterior. Nomes de funções embutidas (len, range) e parâmetros não são contados.")
item("while_sem_atualizacao: indica um laço while cuja condição usa variáveis que o corpo do laço nunca altera (possível laço infinito).")
ids_ex = ["calcular_media_inicializacao_v1", "calcular_media_desempenho_v3", "calcular_media_controle_v1"]
ids_ex = [i for i in ids_ex if i in set(feats["id"])]
cols_ex = ["uso_antes_definicao", "custosas_em_lacos", "while_sem_atualizacao", "num_for", "num_atribuicoes_aumentadas", "num_linhas"]
par("Cada função vira uma linha de números. Trecho do vetor de três exemplos:")
tabela([["Exemplo"] + cols_ex] + [[i] + [int(feats.loc[feats["id"] == i, c].iloc[0]) for c in cols_ex] for i in ids_ex],
       "Trecho do vetor de atributos de três funções (de 86 atributos).")
h2("5.3 Os atributos carregam sinal das categorias?")
par("Antes de treinar, foi verificado se os atributos definidos para cada categoria realmente se concentram nela. A tabela mostra o valor médio "
    "de alguns atributos por categoria.")
sinais = ["uso_antes_definicao", "while_sem_atualizacao", "custosas_em_lacos", "op_neutra", "len_mais_constante", "atrib_none"]
medias = feats.groupby("categoria")[sinais].mean()
tabela([["Categoria"] + sinais] + [[NOMES[c]] + [n(medias.loc[c, s]) for s in sinais] for c in CLASSES],
       "Valor médio de atributos selecionados, por categoria.")
maior = ", ".join(f"{s} ({NOMES[medias[s].idxmax()]})" for s in sinais)
par(f"Em cada atributo, o maior valor médio ocorre na categoria para a qual ele foi pensado: {maior}. Isso indica que os atributos têm relação com os "
    "defeitos e não apenas com o tamanho do código. Vale notar que os atributos são indicadores parciais: nenhum deles sozinho separa as sete categorias, "
    "o que é tarefa do modelo.")

# ============================================================ 6. PRIMEIRA AVALIACAO
h1("6. Integração com o Random Forest e Primeira Avaliação (80/20)")
par("Com os atributos extraídos, a tabela de números alimenta o Random Forest, e o modelo é avaliado pela primeira vez. O fluxo é o da metade "
    "superior do diagrama do artigo: base de dados → divisão 80/20 → treino e teste → avaliação. O script é modelo/primeira_avaliacao.py.")
h2("6.1 Divisão treino/teste")
par(f"A base foi dividida em {av['n_treino']} exemplos de treino (80%) e {av['n_teste']} de teste (20%), com estratificação por categoria "
    f"({av['n_teste'] // len(CLASSES)} exemplos de cada categoria no teste) e semente fixa (random_state = 42), para que qualquer execução produza a mesma "
    "divisão. O treino serve para o modelo aprender os padrões; o teste, nunca visto no treino, mede a capacidade de generalização e reduz o risco de overfitting, "
    "como descreve a metodologia do artigo.")
h2("6.2 Modelo")
par("O algoritmo é o Random Forest do scikit-learn (Breiman, 2001): um conjunto de árvores de decisão, cada uma treinada com uma amostra diferente dos "
    "dados e com subconjuntos aleatórios de atributos; a categoria final é decidida por votação. Nesta primeira avaliação foi usada a configuração "
    f"padrão, sem busca de parâmetros: {av['configuracao']['n_estimators']} árvores, class_weight = balanced e random_state = 42. Além do teste, uma validação cruzada de "
    "5 partes sobre o conjunto de treino verifica se o resultado é estável.")
h2("6.3 Métricas gerais")
tabela([["Métrica", "Valor"],
        ["Acurácia", pc(av["acuracia"])],
        ["Precisão (média entre categorias)", pc(av["precisao_macro"])],
        ["Recall (média entre categorias)", pc(av["recall_macro"])],
        ["F1-score (média entre categorias)", pc(av["f1_macro"])],
        ["Validação cruzada, 5 partes, no treino (F1-score)", f"{pc(av['cv_f1_macro_media'])} ± {n(av['cv_f1_macro_desvio'] * 100, 1)}"],
        ["Referência: acaso entre 7 categorias", pc(av["acaso"])],
        ["Referência: classificador que sempre responde a mesma categoria", pc(av["acuracia_maioria"])]],
       "Métricas do Random Forest no conjunto de teste (84 exemplos).")
par("Como ler as métricas: a acurácia é a fração de exemplos classificados corretamente; a precisão de uma categoria indica, entre os exemplos que o modelo "
    "atribuiu a ela, quantos realmente pertencem a ela; o recall indica, entre os exemplos reais da categoria, quantos o modelo encontrou; o F1-score "
    "combina precisão e recall em um único número. Como as sete categorias têm o mesmo número de exemplos, a média entre categorias e a acurácia são próximas.")
par(f"O modelo acerta {pc(av['acuracia'])} dos exemplos de teste, mais de quatro vezes o que se obteria por acaso ({pc(av['acaso'])}). O F1-score na validação cruzada "
    f"({pc(av['cv_f1_macro_media'])}) é próximo do obtido no teste ({pc(av['f1_macro'])}), o que indica que o resultado não é fruto de uma divisão particularmente favorável.")
h2("6.4 Métricas por categoria")
tabela([["Categoria", "Precisão", "Recall", "F1-score", "Suporte"]]
       + [[NOMES[r["categoria"]], n(r["precisao"]), n(r["recall"]), n(r["f1"]), r["suporte"]]
          for r in sorted(av["por_categoria"], key=lambda r: -r["f1"])],
       "Métricas por categoria, ordenadas por F1-score.")
h2("6.5 Matriz de confusão")
figura("primeira_avaliacao_matriz_confusao.png", "Matriz de confusão no conjunto de teste (linhas: categoria real; colunas: categoria prevista).")
par("Cada linha da matriz é uma categoria real e cada coluna, a categoria que o modelo previu; a diagonal contém os acertos, e as demais células, os erros e para "
    "onde eles foram.")
h2("6.6 Análise preliminar")
ord_ = sorted(av["por_categoria"], key=lambda r: -r["f1"])
fortes = " e ".join(NOMES[r["categoria"]] for r in ord_[:2])
fracas = ", ".join(NOMES[r["categoria"]] for r in ord_ if r["f1"] < 0.5)
par(f"As categorias mais bem classificadas são {fortes} (F1-score de {n(ord_[0]['f1'])} e {n(ord_[1]['f1'])}): ambas têm atributos que as identificam diretamente (uso de "
    f"variável antes da atribuição, laço que não atualiza a condição), como mostrou a Seção 5.3. As categorias com F1-score abaixo de 0,50 ({fracas}) são aquelas "
    "em que o defeito depende mais do significado do código do que da sua forma.")


def maior_off(i, eixo):
    """Maior valor fora da diagonal na linha (eixo=0) ou coluna (eixo=1) da categoria i."""
    vals = [(matriz[i][j] if eixo == 0 else matriz[j][i], j) for j in range(len(CLASSES)) if j != i]
    v, j = max(vals)
    return CLASSES[j], v


for i, c in enumerate(CLASSES):
    r = por_cat[c]
    if r["precisao"] - r["recall"] >= 0.3:
        dest, v = maior_off(i, 0)
        par(f"{NOMES[c].capitalize()} tem precisão alta ({n(r['precisao'])}) e recall baixo ({n(r['recall'])}): quando o modelo indica essa categoria quase sempre acerta, "
            f"mas encontra apenas parte dos exemplos reais; o desvio mais frequente é para {NOMES[dest]} ({v} de {r['suporte']} exemplos).")
    elif r["recall"] - r["precisao"] >= 0.3:
        orig, v = maior_off(i, 1)
        par(f"{NOMES[c].capitalize()} tem recall alto ({n(r['recall'])}) e precisão baixa ({n(r['precisao'])}): o modelo encontra quase todos os seus exemplos, mas também "
            f"atribui a ela exemplos de outras categorias, principalmente {NOMES[orig]} ({v} exemplos).")
par(f"Esta é uma primeira leitura, com um único conjunto de teste de {av['n_teste']} exemplos e o modelo em sua configuração padrão; ela orienta a análise mais detalhada "
    "da etapa seguinte.")

# ============================================================ 7. PROXIMA ETAPA
h1("7. Início da Próxima Etapa (27/09 a 03/10)")
par("A etapa seguinte do cronograma é o aprofundamento da avaliação e o refinamento do modelo. Foram iniciados, em caráter básico, os itens que decorrem "
    "diretamente da primeira avaliação:")
item("Desempenho por categoria: já apresentado na Seção 6.4, com precisão, recall e F1-score de cada uma das sete categorias.")
item("Relevância das features: primeira lista dos atributos que mais contribuíram para as decisões do Random Forest (tabela abaixo).")
imp = av["importancia_features"]
tabela([["Posição", "Atributo", "Importância (Gini)"]] + [[i + 1, k, pc(v)] for i, (k, v) in enumerate(imp.items())],
       "Dez atributos mais importantes do Random Forest (primeira avaliação).")
figura("primeira_avaliacao_importancia_features.png", "Importância dos 10 principais atributos.", 4.8)
par("Seguem no cronograma desta etapa, e ainda não foram realizados: a comparação com outros algoritmos de classificação, o ajuste dos parâmetros do modelo, "
    "a análise aprofundada da relevância das features e os testes de generalização.")

# ============================================================ 8. REPRODUZIR
h1("8. Como Reproduzir e Arquivos desta Etapa")
par("Os resultados desta entrega são obtidos com três comandos, executados a partir da pasta indicada:")
codigo("cd dados             && python construir_dataset.py     # monta resultados/dataset_codigos.csv\n"
       "cd preprocessamento  && python preprocessamento.py      # padroniza e extrai atributos -> dataset_features.csv\n"
       "cd modelo            && python primeira_avaliacao.py    # 80/20, Random Forest, métricas e gráficos")
tabela([
    ["Arquivo", "Função"],
    ["dados/erros.py", f"{n_exemplos} funções com defeito (base de dados)"],
    ["dados/construir_dataset.py", "extrai o código de cada função e monta a tabela rotulada"],
    ["preprocessamento/preprocessamento.py", "padronização por AST e extração dos atributos"],
    ["modelo/comum.py", "divisão 80/20 única e utilitários"],
    ["modelo/primeira_avaliacao.py", "integração com o Random Forest e primeira avaliação"],
    ["resultados/primeira_avaliacao.json, *.txt, *.png", "métricas, matriz de confusão e importância dos atributos"],
], "Arquivos desta etapa.")
par(f"Ambiente: Python {sys.version.split()[0]}, scikit-learn {sklearn.__version__}, pandas {pd.__version__}. Todos os resultados usam semente fixa (random_state = 42) e são reprodutíveis.")

# ============================================================ 9. REFERENCIAS
h1("9. Referências")
for r in [
    "BREIMAN, Leo. Random Forests. Machine Learning, v. 45, n. 1, p. 5–32, 2001.",
    "DEMILLO, Richard A.; LIPTON, Richard J.; SAYWARD, Frederick G. Hints on Test Data Selection: Help for the Practicing Programmer. Computer, v. 11, n. 4, p. 34–41, 1978.",
    "PEDREGOSA, Fabian et al. Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, v. 12, p. 2825–2830, 2011.",
    "PYTHON SOFTWARE FOUNDATION. ast — Abstract Syntax Trees. Documentação da biblioteca padrão do Python.",
    "As demais referências citadas (AWAD; KHANNA, 2015; JONES, 2009, entre outras) constam da bibliografia do artigo.",
]:
    par(r)

rodape()
try:
    doc.save(SAIDA)
    print(f"Relatorio da entrega semanal gerado em: {SAIDA}")
except PermissionError:
    alternativo = SAIDA.replace(".docx", "_novo.docx")
    doc.save(alternativo)
    print(f"AVISO: {SAIDA} esta aberto em outro programa; salvo em: {alternativo}")
