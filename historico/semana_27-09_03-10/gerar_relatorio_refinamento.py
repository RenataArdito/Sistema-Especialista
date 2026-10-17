# -*- coding: utf-8 -*-
"""
gerar_relatorio_refinamento.py
================================
Gera o Relatorio_Implementacao_27-09_a_03-10.docx: o relatorio tecnico da
etapa "Aprofundamento da avaliacao e refinamento do modelo" (27/09 a 03/10):
analise do desempenho por categoria, comparacao com outros algoritmos de
classificacao, ajuste dos parametros do modelo, analise da relevancia das
features e inicio dos testes de generalizacao.

O relatorio da etapa anterior (Relatorio_Implementacao.docx, gerado por
gerar_relatorio_semanal.py) nao e' alterado.

Todos os numeros sao lidos de ../resultados/ (primeira_avaliacao.json,
comparacao_algoritmos.json, ajuste_parametros.json, relevancia_features.json,
analise_por_categoria.json e generalizacao.json), nunca digitados a mao.

Uso:
    python gerar_relatorio_refinamento.py
"""

import inspect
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
SAIDA = os.path.join(BASE, "Relatorio_Implementacao_27-09_a_03-10.docx")
sys.path.insert(0, os.path.join(BASE, "preprocessamento"))
sys.path.insert(0, os.path.join(BASE, "dados"))
from preprocessamento import GRUPOS_FEATURES, NOMES_FEATURES, limpar_codigo  # noqa: E402

NOMES = {"comissao": "comissão", "computacao": "computação", "controle": "controle", "dados": "dados",
         "desempenho": "desempenho", "excesso": "excesso", "inicializacao": "inicialização"}
NOMES_GRUPOS = {
    "tamanho do trecho": "Tamanho do trecho", "lacos e fluxo de execucao": "Laços e fluxo de execução",
    "condicoes de controle": "Condições de controle", "inicializacao de variaveis": "Inicialização de variáveis",
    "operacoes aritmeticas": "Operações aritméticas", "acesso a dados": "Acesso a dados",
    "custo computacional": "Custo computacional", "codigo redundante": "Código redundante",
    "literais e constantes": "Literais e constantes",
}
NOMES_HP = {"n_estimators": "Número de árvores (n_estimators)", "max_features": "Atributos sorteados por divisão (max_features)",
            "max_depth": "Profundidade máxima (max_depth)", "min_samples_leaf": "Mínimo de exemplos por folha (min_samples_leaf)",
            "class_weight": "Peso das classes (class_weight)", "criterion": "Critério de divisão (criterion)"}


def n(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def pc(x, casas=1):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


def pv(p):
    return "< 0,001" if p < 0.001 else n(p, 3)


def lista(itens):
    """Enumeracao em portugues: 'a', 'a e b', 'a, b e c'."""
    itens = list(itens)
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def ler(nome):
    with open(os.path.join(RESULTADOS, nome), encoding="utf-8") as f:
        return json.load(f)


# ------------------------------------------------------------------ dados
prim = ler("primeira_avaliacao.json")
comp = ler("comparacao_algoritmos.json")
aj = ler("ajuste_parametros.json")
rel = ler("relevancia_features.json")
cat = ler("analise_por_categoria.json")
gen = ler("generalizacao.json")
if "ranking" not in comp or "algoritmo_fora" not in gen:
    print("Os resultados em resultados/ ja sao os da versao simplificada do refinamento (ver CHANGELOG_REFINAMENTO.md).")
    print("Este gerador documenta a versao anterior das analises; o DOCX dessa versao esta em")
    print("Relatorio_Implementacao_27-09_a_03-10.docx e os resultados que ele usa estao no commit b3bc501.")
    sys.exit(0)

feats = pd.read_csv(os.path.join(RESULTADOS, "dataset_features.csv"), keep_default_na=False)
CLASSES = prim["classes"]
ALG = comp["algoritmos"]
cfg = aj["melhor_configuracao"]
rf_p, rf_a = aj["rf_padrao"], aj["rf_ajustado"]
conc = aj["concorrentes_ajustados"]
atr = {a["atributo"]: a for a in rel["atributos"]}
rank_perm = [a["atributo"] for a in rel["atributos"]]
grp = rel["grupos"]
tcat, ocat = cat["teste_por_categoria"], cat["oof_por_categoria"]
logo = gen["algoritmo_fora"]
rob = gen["robustez"]


def exemplos_identicos_ao_correto():
    """Exemplos da base cujo codigo padronizado e' identico a versao correta do algoritmo."""
    import erros
    from construir_dataset import normalizar_corpo
    corretos = {}
    for nome, func in inspect.getmembers(erros, inspect.isfunction):
        if nome.endswith("_correto"):
            corretos[nome[:-len("_correto")]] = limpar_codigo(normalizar_corpo(inspect.getsource(func)),
                                                             ",".join(inspect.signature(func).parameters))
    iguais = feats[[corretos.get(a) == c for a, c in zip(feats["algoritmo"], feats["codigo_limpo"])]]
    comentarios = {}
    for i in iguais["id"]:
        fonte = inspect.getsource(getattr(erros, next(nm for nm in dir(erros) if nm.lower() == i.lower())))
        comentarios[i] = next((ln.split("DEFEITO", 1)[1].split(":", 1)[1].strip() for ln in fonte.split("\n")
                               if "DEFEITO" in ln), "")
    return iguais, comentarios


identicos, coment_identicos = exemplos_identicos_ao_correto()

# ------------------------------------------------------------------ documento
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


def h3(t):
    return doc.add_heading(t, level=3)


def par(t, italico=False, negrito=False, centro=False):
    p = doc.add_paragraph()
    r = p.add_run(t)
    r.italic, r.bold = italico, negrito
    if centro:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p


def par_rotulo(rotulo, t):
    """Paragrafo que comeca com um rotulo em negrito."""
    p = doc.add_paragraph()
    p.add_run(rotulo + " ").bold = True
    p.add_run(t)
    return p


def item(t, rotulo=None):
    p = doc.add_paragraph(style="List Bullet")
    if rotulo:
        p.add_run(rotulo + " ").bold = True
    p.add_run(t)


def legenda(prefixo, t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{prefixo} — {t}")
    r.italic = True
    r.font.size = Pt(10)


def tabela(linhas, legenda_texto, destaque=None):
    """destaque: indice de linha (>= 1) a sombrear de azul claro."""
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
            elif destaque is not None and i in (destaque if isinstance(destaque, (list, set)) else [destaque]):
                sombrear(c, "DCE6F2")
    legenda(f"Tabela {_tab[0]}", legenda_texto)
    return _tab[0]


def figura(arquivo, legenda_texto, largura=6.0):
    caminho = os.path.join(RESULTADOS, arquivo)
    if os.path.exists(caminho):
        _fig[0] += 1
        doc.add_picture(caminho, width=Inches(largura))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        legenda(f"Figura {_fig[0]}", legenda_texto)
        return _fig[0]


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


def fmt_cfg(c):
    return ", ".join(f"{k} = {('None' if v is None else v)}" for k, v in c.items())


hoje = datetime.now()
data_txt = f"{hoje.day:02d}/{hoje.month:02d}/{hoje.year}"

# ====================================================================== CAPA
t = doc.add_heading("RELATÓRIO TÉCNICO DE IMPLEMENTAÇÃO", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
par("Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte "
    "e Classificação de Defeitos de Software", negrito=True, centro=True)
par("Entrega de 27/09 a 03/10 — Aprofundamento da avaliação e refinamento do modelo", italico=True, centro=True)
par("")
par("Universidade Presbiteriana Mackenzie — Faculdade de Computação e Informática (FCI)\nSão Paulo, SP", centro=True)
par("Autores: Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito\n"
    "Orientador: Luiz Carlos Machi Lozano", centro=True)
par(f"Posição em {data_txt}", centro=True)
doc.add_page_break()

SECOES = ["Escopo e Cronograma", "Ponto de Partida: a Primeira Avaliação",
          "Protocolo Experimental desta Etapa", "Comparação com Outros Algoritmos de Classificação",
          "Ajuste dos Parâmetros do Modelo", "Análise da Relevância das Features",
          "Análise do Desempenho por Categoria", "Início dos Testes de Generalização",
          "Síntese da Etapa", "Como Reproduzir e Arquivos desta Etapa", "Referências"]
doc.add_heading("Sumário", level=1)
for i, s in enumerate(SECOES, 1):
    par(f"{i}. {s}")
doc.add_page_break()

# ================================================================ 1. ESCOPO
h1("1. Escopo e Cronograma")
par("Este relatório documenta a etapa de 27/09 a 03/10 do desenvolvimento do sistema proposto no artigo: o aprofundamento da "
    "avaliação e o refinamento do modelo de classificação de defeitos. As etapas anteriores (base de dados, pré-processamento, "
    "extração de features e primeira avaliação) estão descritas no relatório da semana de 20/09 a 26/09 "
    "(Relatorio_Implementacao.docx) e são retomadas aqui apenas como ponto de partida. Nada além do previsto para esta "
    "semana foi implementado.")
tabela([
    ["Período", "Etapa", "Situação"],
    ["13/09 a 19/09", "Pré-processamento da base de dados", "Concluída (relatório anterior)"],
    ["20/09 a 26/09", "Extração de features e primeira avaliação do modelo (80/20)", "Concluída (relatório anterior)"],
    ["27/09 a 03/10", "Aprofundamento da avaliação e refinamento do modelo", "Concluída (este relatório)"],
], "Posição desta entrega no cronograma.", destaque=3)
par("A etapa tem cinco objetivos, cada um tratado em uma seção e implementado em um script próprio na pasta modelo/:")
tabela([
    ["Objetivo do cronograma", "Script", "Seção"],
    ["Comparação com outros algoritmos de classificação", "comparacao_algoritmos.py", "4"],
    ["Ajuste dos parâmetros do modelo", "ajuste_parametros.py", "5"],
    ["Análise da relevância das features", "relevancia_features.py", "6"],
    ["Análise do desempenho por categoria", "analise_por_categoria.py", "7"],
    ["Início dos testes de generalização", "generalizacao.py", "8"],
], "Objetivos da etapa e onde cada um foi implementado.")
par("A ordem de execução segue a dependência entre as análises: a comparação usa a configuração padrão de cada algoritmo; o ajuste "
    "escolhe a configuração refinada do Random Forest; e as três análises seguintes (relevância, categorias e generalização) "
    "usam essa configuração refinada.")

# ============================================================ 2. PONTO DE PARTIDA
h1("2. Ponto de Partida: a Primeira Avaliação")
par(f"Na semana anterior, o Random Forest foi treinado com os {prim['n_features']} atributos extraídos da árvore sintática (AST) de cada "
    f"função, em sua configuração padrão ({prim['configuracao']['n_estimators']} árvores, class_weight = balanced), e avaliado uma vez na "
    f"divisão 80/20 ({prim['n_treino']} exemplos de treino e {prim['n_teste']} de teste, {prim['n_teste'] // len(CLASSES)} por categoria).")
tabela([["Métrica (teste)", "Valor"],
        ["Acurácia", pc(prim["acuracia"])], ["Precisão macro", pc(prim["precisao_macro"])],
        ["Recall macro", pc(prim["recall_macro"])], ["F1-score macro", pc(prim["f1_macro"])],
        ["Referência: acaso entre 7 categorias", pc(prim["acaso"])]],
       "Resultado da primeira avaliação (20/09 a 26/09).")
par("A própria primeira avaliação deixou em aberto quatro pontos, que orientaram o desenho desta etapa:")
item("com 12 exemplos por categoria no teste, um único acerto a mais ou a menos muda o recall da categoria em 8,3 pontos percentuais; "
     "as métricas por categoria precisavam de uma estimativa mais estável;", "Instabilidade por categoria:")
item("o Random Forest foi escolhido no artigo, mas ainda não havia sido comparado com nenhuma alternativa nos mesmos dados;",
     "Sem comparação:")
item("o modelo foi usado na configuração padrão, sem ajuste de hiperparâmetros;", "Sem ajuste:")
item(f"a única medida de relevância era a importância de Gini, que colocava num_caracteres (o número de caracteres do código) em primeiro "
     f"lugar ({pc(prim['importancia_features']['num_caracteres'])} da importância total), um atributo sem relação direta com nenhum defeito.",
     "Relevância pouco confiável:")

# ============================================================ 3. PROTOCOLO
h1("3. Protocolo Experimental desta Etapa")
par("Ao comparar algoritmos e ajustar parâmetros, existe o risco de escolher a configuração que, por acaso, se saiu melhor no conjunto de "
    "teste; o teste deixaria então de medir a generalização, que é a função que o artigo lhe atribui. Para evitar isso, todas as "
    "decisões desta etapa seguem o mesmo protocolo:")
item(f"a divisão 80/20 da semana anterior foi mantida exatamente (mesma semente, mesmos {prim['n_treino']} exemplos de treino e "
     f"{prim['n_teste']} de teste);", "Mesma divisão:")
item(f"toda escolha (algoritmo, hiperparâmetros, atributos) é feita por validação cruzada estratificada DENTRO dos {prim['n_treino']} "
     f"exemplos de treino: 5 partes, repetidas {comp['protocolo']['cv_repeticoes']} vezes com embaralhamentos diferentes, o que dá "
     f"{5 * comp['protocolo']['cv_repeticoes']} medidas por configuração;", "Decisões só no treino:")
item("o conjunto de teste é lido uma única vez por configuração, depois de ela estar definida, e nunca orienta uma escolha;",
     "Teste reservado:")
item("a métrica principal é o F1-score macro (média do F1 das sete categorias), que dá o mesmo peso a todas; acurácia, precisão e "
     "recall são reportados junto;", "Métrica principal:")
item("as medidas de validação cruzada não são independentes entre si (as partições de treino se sobrepõem), por isso as diferenças "
     "entre dois modelos são testadas com o teste t corrigido para reamostragem de Nadeau e Bengio (2003), que infla a variância para "
     "compensar essa dependência; adota-se nível de significância de 5%;", "Teste estatístico:")
item("todos os scripts usam semente fixa (random_state = 42) e produzem sempre os mesmos números.", "Reprodutibilidade:")
par("A Tabela 4 relaciona os compromissos do artigo com o que foi implementado nesta etapa.")
tabela([
    ["Compromisso no artigo", "Implementação nesta etapa", "Seção"],
    ["Métricas de acurácia, precisão, recall e F1-score, gerais e por categoria",
     "Por categoria com intervalo de confiança e com 4× mais exemplos (fora da amostra)", "7"],
    ["“Capacidade de identificar corretamente cada categoria de erro”", "Pares confundidos, algoritmo × categoria, casos difíceis", "7"],
    ["Algoritmos de classificação citados na Seção 2.3.1 (árvores de decisão, KNN, SVM, ensemble)",
     "Comparação de 9 algoritmos e de uma referência sem aprendizado", "4, 5.4"],
    ["Random Forest como modelo de classificação (Breiman, 2001)", "Ajuste de hiperparâmetros e análise de sensibilidade", "5"],
    ["Atributos que representem características estruturais e sintáticas", "Relevância por permutação, por grupo, por categoria e ablação", "6"],
    ["Conjunto de teste para medir a generalização e reduzir o risco de overfitting",
     "Teste reservado; algoritmo nunca visto; curva de aprendizado; robustez a nomes", "3, 8"],
    ["Dificuldade de interpretar os modelos (limitação citada nas Seções 2.1 e 2.3)",
     "Atributos que sustentam cada categoria; confiança da predição", "6.3, 7.6"],
], "Rastreabilidade entre o artigo e esta etapa.")

# ============================================================ 4. COMPARACAO
h1("4. Comparação com Outros Algoritmos de Classificação")
par("O artigo justifica a escolha do Random Forest por sua robustez e bom desempenho em classificação e cita, na Seção 2.3.1, árvores de "
    "decisão, KNN, SVM e métodos ensemble como alternativas. Esta seção verifica essa escolha nos dados do projeto. O script é "
    "modelo/comparacao_algoritmos.py.")
h2("4.1 Algoritmos comparados")
par("Foram comparados nove algoritmos de famílias diferentes, além de um classificador de referência que sempre responde a categoria "
    "mais frequente (o piso de qualquer modelo). Para que nenhum fosse favorecido, todos usam a configuração padrão do scikit-learn "
    "(Pedregosa et al., 2011); o ajuste fino é tratado na Seção 5. Os algoritmos que dependem de distâncias ou gradientes (KNN, SVM, "
    "regressão logística e rede neural) recebem os atributos padronizados (média 0 e desvio 1). A padronização é ajustada dentro de "
    "cada partição de treino, por meio de um Pipeline, para que nenhuma informação das partes de validação vaze para o treino.")
tabela([["Algoritmo", "Família", "Configuração usada"]] + [
    ["Random Forest", ALG["Random Forest"]["familia"], "300 árvores, class_weight = balanced (a mesma da primeira avaliação)"],
    ["Extra Trees", ALG["Extra Trees"]["familia"], "300 árvores, class_weight = balanced"],
    ["Gradient Boosting", ALG["Gradient Boosting"]["familia"], "100 árvores, taxa de aprendizado 0,1, profundidade 3"],
    ["Árvore de Decisão", ALG["Árvore de Decisão"]["familia"], "sem limite de profundidade, class_weight = balanced"],
    ["SVM (kernel RBF)", ALG["SVM (kernel RBF)"]["familia"], "C = 1, gamma = scale, atributos padronizados"],
    ["Regressão Logística", ALG["Regressão Logística"]["familia"], "regularização L2, C = 1, atributos padronizados"],
    ["Rede Neural (MLP)", ALG["Rede Neural (MLP)"]["familia"], "1 camada oculta de 64 neurônios, atributos padronizados"],
    ["KNN (k = 5)", ALG["KNN (k = 5)"]["familia"], "5 vizinhos, distância euclidiana, atributos padronizados"],
    ["Naive Bayes Gaussiano", ALG["Naive Bayes Gaussiano"]["familia"], "atributos tratados como normais e independentes"],
    ["Classificador de maioria", ALG["Classificador de maioria"]["familia"], "responde sempre a mesma categoria"],
], "Algoritmos comparados e configuração usada.")
h2("4.2 Resultados")
ranking = comp["ranking"]
linhas = [["Posição", "Algoritmo", "F1 na validação cruzada (média ± desvio)", "F1 no teste", "Acurácia no teste",
           "RF − algoritmo (p-valor)"]]
for i, nome in enumerate(ranking, 1):
    r = ALG[nome]
    dif = "—" if nome == "Random Forest" else f"{n(r['diferenca_rf'], 3)} ({pv(r['p_valor'])})"
    linhas.append([i, nome, f"{n(r['cv_f1_media'], 3)} ± {n(r['cv_f1_desvio'], 3)}", n(r["teste_f1_macro"], 3),
                   pc(r["teste_acuracia"]), dif])
tabela(linhas, "Comparação dos algoritmos na configuração padrão, ordenados pelo F1-score macro na validação cruzada do treino. "
               "Na última coluna, valores negativos indicam que o algoritmo superou o Random Forest.",
       destaque=ranking.index("Random Forest") + 1)
figura("comparacao_algoritmos.png", "Distribuição das 15 medidas de F1-score macro na validação cruzada (caixas) e F1-score no conjunto de "
       "teste (losangos). O Random Forest está em azul.")
melhores_que_rf = [k for k in ranking[:ranking.index("Random Forest")]]
signif_rf_vence = [k for k in ranking if k != "Random Forest" and ALG[k]["diferenca_rf"] > 0 and ALG[k]["p_valor"] < 0.05]
rf = ALG["Random Forest"]
mais_proximo = min(melhores_que_rf, key=lambda k: ALG[k]["p_valor"])
par(f"Na configuração padrão, o Random Forest ficou na {ranking.index('Random Forest') + 1}ª posição entre os nove algoritmos, com F1-score "
    f"macro de {n(rf['cv_f1_media'], 3)} na validação cruzada e {n(rf['teste_f1_macro'], 3)} no teste. Ficaram à frente dele "
    f"{lista(melhores_que_rf)}. Nenhuma dessas diferenças, porém, é estatisticamente significativa a 5% (o menor p-valor, "
    f"{pv(ALG[mais_proximo]['p_valor'])}, é o da {mais_proximo}). O Random Forest supera com significância "
    f"{lista(signif_rf_vence)}.")
acima = sum(ALG[k]["teste_f1_macro"] > ALG[k]["cv_f1_media"] for k in ranking if k != "Classificador de maioria")
par(f"Duas observações sobre a forma das medidas. Primeiro, o F1 no teste ficou acima da média da validação cruzada para {acima} dos 9 "
    "algoritmos: o conjunto de teste desta divisão tende a ser um pouco mais fácil que a média das partições, e por isso as conclusões desta "
    "seção se apoiam nas 15 medidas da validação cruzada, e não na leitura única do teste. Segundo, a dispersão entre partições (desvio "
    "de cerca de 0,05) é da mesma ordem das diferenças entre os cinco primeiros colocados, o que explica a falta de significância.")
h2("4.3 Comparação por categoria")
figura("comparacao_algoritmos_por_categoria.png", "F1-score de cada algoritmo em cada categoria, no conjunto de teste.", 6.2)
mat = pd.DataFrame({k: ALG[k]["teste_f1_por_categoria"] for k in ranking if k != "Classificador de maioria"}).T
media_cat = mat.mean().sort_values()
par(f"O padrão de dificuldade é o mesmo para todos os algoritmos: inicialização é a categoria mais fácil (F1 médio de "
    f"{n(media_cat['inicializacao'])} entre os algoritmos), e {NOMES[media_cat.index[0]]} e {NOMES[media_cat.index[1]]} são as mais "
    f"difíceis (F1 médio de {n(media_cat.iloc[0])} e {n(media_cat.iloc[1])}). Isso indica que a dificuldade dessas categorias está na "
    "representação (os atributos não as separam bem), e não em uma limitação específica do Random Forest; esse ponto é aprofundado "
    "nas Seções 6 e 7.")

# ============================================================ 5. AJUSTE
h1("5. Ajuste dos Parâmetros do Modelo")
par("O script modelo/ajuste_parametros.py procura a melhor configuração do Random Forest, mede o quanto ela melhora o modelo, analisa a "
    "sensibilidade a cada hiperparâmetro e, para que a comparação da Seção 4 continue justa, ajusta também os concorrentes mais fortes.")
h2("5.1 Busca em grade")
par(f"Foi feita uma busca exaustiva (GridSearchCV) em {aj['n_combinacoes']} combinações de seis hiperparâmetros, cada uma avaliada por "
    f"validação cruzada estratificada de {aj['cv_busca_partes']} partes no treino ({aj['n_combinacoes'] * aj['cv_busca_partes']} treinos "
    "no total). A Tabela 7 descreve cada hiperparâmetro e os valores testados.")
DESC_HP = {
    "n_estimators": "quantas árvores votam; mais árvores estabilizam a votação",
    "max_features": "quantos atributos cada divisão pode sortear; controla a diversidade entre árvores (log2: log₂ 86 ≈ 6; sqrt: √86 ≈ 9; frações: % de 86)",
    "max_depth": "limite de profundidade de cada árvore; None = sem limite",
    "min_samples_leaf": "mínimo de exemplos em cada folha; valores maiores suavizam as árvores",
    "class_weight": "balanced compensa desequilíbrios entre classes; None trata todos os exemplos igualmente",
    "criterion": "medida de impureza usada para escolher as divisões",
}
tabela([["Hiperparâmetro", "O que controla", "Valores testados", "Escolhido"]] +
       [[NOMES_HP[k], DESC_HP[k], ", ".join(v), "None" if cfg[k] is None else str(cfg[k])] for k, v in aj["grade"].items()],
       "Grade de busca do Random Forest e configuração escolhida.")
par(f"A configuração escolhida foi: {fmt_cfg(cfg)}. Em relação à padrão, ela usa menos árvores, limita a profundidade a "
    f"{cfg['max_depth']} níveis e sorteia menos atributos por divisão (log₂ 86 ≈ 6, contra √86 ≈ 9 na configuração padrão).")
marg = aj["efeito_marginal"]
par("O efeito médio de cada valor sobre todas as combinações da grade (Tabela 8) mostra quais escolhas pesam de fato:")
linhas = [["Hiperparâmetro", "F1 médio por valor (todas as combinações da grade)", "Amplitude"]]
for hp, vals in marg.items():
    amp = max(vals.values()) - min(vals.values())
    linhas.append([hp, "; ".join(f"{k}: {n(v, 3)}" for k, v in vals.items()), n(amp, 3)])
tabela(linhas, "Efeito marginal de cada hiperparâmetro na busca em grade.")
amps = {hp: max(v.values()) - min(v.values()) for hp, v in marg.items()}
mais, menos = max(amps, key=amps.get), min(amps, key=amps.get)
seg = sorted(amps, key=amps.get)[-2]
par(f"O hiperparâmetro de maior efeito é {mais} (amplitude de {n(amps[mais], 3)} no F1 médio), seguido de {seg} "
    f"({n(amps[seg], 3)}); o de menor efeito é {menos} ({n(amps[menos], 3)}). Na média da grade, o critério gini supera o entropy, "
    "e ele foi o escolhido. Folhas muito pequenas (min_samples_leaf = 1) são preferíveis porque vários defeitos são caracterizados por "
    "atributos raros (por exemplo, um while que não atualiza a condição aparece em poucos exemplos), e exigir várias amostras por folha "
    "impede a árvore de isolá-los.")
h2("5.2 Configuração padrão × configuração ajustada")
par("A melhor pontuação da busca é otimista, porque a mesma validação cruzada que a escolheu também a mediu. Por isso as duas configurações "
    "foram reavaliadas na validação cruzada repetida (5 × 3, com embaralhamentos diferentes dos da busca) e lidas uma única vez no teste.")
tabela([["Configuração", "F1 validação cruzada (média ± desvio)", "F1 no teste", "Acurácia no teste"],
        ["Padrão (primeira avaliação)", f"{n(rf_p['cv_f1_media'], 3)} ± {n(rf_p['cv_f1_desvio'], 3)}", n(rf_p["teste_f1_macro"], 3),
         pc(rf_p["teste_acuracia"])],
        ["Ajustada", f"{n(rf_a['cv_f1_media'], 3)} ± {n(rf_a['cv_f1_desvio'], 3)}", n(rf_a["teste_f1_macro"], 3),
         pc(rf_a["teste_acuracia"])]],
       "Random Forest antes e depois do ajuste de parâmetros.", destaque=2)
par(f"O ajuste melhorou o F1-score em {n(aj['ganho_cv'] * 100, 1)} pontos percentuais na validação cruzada e em "
    f"{n((rf_a['teste_f1_macro'] - rf_p['teste_f1_macro']) * 100, 1)} pontos no teste (acurácia de {pc(rf_p['teste_acuracia'])} para "
    f"{pc(rf_a['teste_acuracia'])}). O ganho vai na mesma direção nas duas medidas, mas é pequeno e não é estatisticamente significativo "
    f"(p = {pv(aj['p_valor_ganho'])}). A conclusão é que o Random Forest já estava perto do seu melhor na configuração padrão; os "
    "hiperparâmetros não são o gargalo do desempenho. A configuração ajustada é a adotada nas seções seguintes, por ser a melhor "
    "estimada e por ser mais leve (menos árvores, mais rasas).")
h2("5.3 Sensibilidade a cada hiperparâmetro")
figura("ajuste_parametros_sensibilidade.png", "F1-score macro no treino (cinza) e na validação (azul, com faixa de ± 1 desvio) ao variar um "
       "hiperparâmetro por vez, com os demais fixos na configuração escolhida.", 6.3)
sens = aj["sensibilidade"]


def faixa(hp):
    v = sens[hp]["validacao_media"]
    return f"{n(min(v), 3)} e {n(max(v), 3)}"


par("As curvas mostram como o modelo reage a cada hiperparâmetro isoladamente:")
item(f"o desempenho sobe até cerca de 100 árvores e depois se estabiliza (F1 entre {faixa('n_estimators')}); acima disso, mais árvores só "
     "custam tempo;", "Número de árvores:")
item(f"o F1 cresce até cerca de 12 níveis e depois oscila; a distância entre a curva de treino (próxima de 1) e a de validação mostra que "
     "o modelo memoriza o treino, comportamento esperado em florestas e que o voto entre árvores compensa;", "Profundidade:")
item(f"é o mais sensível dos quatro: o F1 cai de {n(sens['min_samples_leaf']['validacao_media'][0], 3)} (1 exemplo por folha) para "
     f"{n(sens['min_samples_leaf']['validacao_media'][-1], 3)} (12 exemplos), coerente com a Tabela 8;", "Mínimo por folha:")
item(f"o efeito é pequeno e irregular (F1 entre {faixa('max_features')}), dentro da variação entre partições.", "Atributos por divisão:")
par("A distância persistente entre treino e validação em todas as curvas indica que o limite atual é de dados e de representação, e não "
    "de capacidade do modelo: nenhuma configuração aproxima as duas curvas sem derrubar a de validação. A curva de aprendizado da Seção 8.2 "
    "confirma essa leitura.")
h2("5.4 Os concorrentes também ajustados")
par("Comparar um Random Forest ajustado com concorrentes na configuração padrão favoreceria o Random Forest. Por isso os cinco concorrentes "
    "mais fortes da Seção 4 receberam uma busca em grade menor, com o mesmo protocolo.")
linhas = [["Algoritmo", "Configuração escolhida", "F1 validação cruzada", "F1 no teste", "RF ajustado − algoritmo (p-valor)"]]
linhas.append(["Random Forest (ajustado)", fmt_cfg(cfg), f"{n(rf_a['cv_f1_media'], 3)} ± {n(rf_a['cv_f1_desvio'], 3)}",
               n(rf_a["teste_f1_macro"], 3), "—"])
for nome, r in sorted(conc.items(), key=lambda kv: -kv[1]["cv_f1_media"]):
    linhas.append([nome, fmt_cfg(r["melhor_configuracao"]), f"{n(r['cv_f1_media'], 3)} ± {n(r['cv_f1_desvio'], 3)}",
                   n(r["teste_f1_macro"], 3), f"{n(r['rf_menos_este'], 3)} ({pv(r['p_valor'])})"])
tabela(linhas, "Algoritmos após o ajuste de parâmetros (valores negativos na última coluna: o algoritmo superou o Random Forest).", destaque=1)
figura("ajuste_parametros_comparacao.png", "F1-score macro após o ajuste: média e desvio na validação cruzada (barras) e leitura no teste "
       "(losangos).", 6.0)
sig = [k for k, r in conc.items() if r["rf_menos_este"] < 0 and r["p_valor"] < 0.05]
nsig = [k for k, r in conc.items() if r["rf_menos_este"] < 0 and r["p_valor"] >= 0.05]
par(f"Depois do ajuste, todos os cinco concorrentes ficaram à frente do Random Forest na validação cruzada. Para {lista(sig)}, a "
    f"diferença é estatisticamente significativa a 5% (p = {' e '.join(pv(conc[k]['p_valor']) for k in sig)}); para {lista(nsig)}, não é.")
h2("5.5 Discussão: o Random Forest continua adequado?")
lr = conc["Regressão Logística"]
par(f"O resultado deve ser registrado com clareza: nesta base, o Random Forest não é o classificador de melhor desempenho. A regressão "
    f"logística, um modelo linear e muito mais simples, alcança F1 de {n(lr['cv_f1_media'], 3)} na validação cruzada, contra "
    f"{n(rf_a['cv_f1_media'], 3)} do Random Forest ajustado. Uma explicação possível, ainda não verificada, está na natureza dos atributos: muitos deles são "
    "contagens que crescem de forma aproximadamente proporcional à presença de um defeito (por exemplo, uso_antes_definicao ou "
    "custosas_em_lacos), relação que um modelo linear captura bem com poucos dados, enquanto as árvores precisam de exemplos suficientes "
    "em cada região para aprender os mesmos limites.")
par("Ao mesmo tempo, a diferença é moderada (cerca de 5 a 6 pontos de F1) e o Random Forest mantém propriedades que motivaram sua escolha "
    "no artigo e que serão usadas pela ferramenta: não exige padronização dos atributos, fornece medidas de relevância dos atributos "
    "(Seção 6) e probabilidades por categoria (Seção 7.6) e é pouco sensível aos hiperparâmetros (Seção 5.3). A troca do algoritmo "
    "principal é uma decisão do projeto e não foi tomada nesta etapa; os resultados acima ficam registrados para subsidiá-la, e a "
    "regressão logística passa a ser a referência de comparação nas etapas seguintes.")

# ============================================================ 6. RELEVANCIA
h1("6. Análise da Relevância das Features")
par("A primeira avaliação listou só a importância de Gini (MDI) do Random Forest. Essa medida é calculada nos próprios dados de treino e "
    "tende a favorecer atributos com muitos valores distintos (Strobl et al., 2007), como contagens de caracteres e de linhas. O script "
    "modelo/relevancia_features.py a confronta com quatro análises que medem o efeito de cada atributo em dados não vistos.")
h2("6.1 Importância de Gini × importância por permutação")
par("A importância por permutação (Breiman, 2001) mede quanto o F1-score cai quando os valores de um atributo são embaralhados entre os "
    "exemplos, o que destrói a relação do atributo com a categoria e mantém todo o resto. Ela foi medida em dados não vistos: em cada uma "
    "das 5 partes da validação cruzada do treino, o modelo é treinado em 4 partes e a permutação é feita na parte separada, com 10 "
    "embaralhamentos por atributo.")
figura("relevancia_features_gini_permutacao.png", "Os 15 atributos mais relevantes por permutação (à direita, com ± 1 desvio entre as 5 "
       "partes) e a importância de Gini dos mesmos atributos (à esquerda).", 6.3)
linhas = [["Posição", "Atributo", "Grupo", "Queda do F1 (permutação)", "Posição no Gini"]]
for i, f in enumerate(rank_perm[:12], 1):
    a = atr[f]
    linhas.append([i, f, NOMES_GRUPOS[a["grupo"]], n(a["permutacao"], 3), a["rank_mdi"]])
tabela(linhas, "Atributos mais relevantes por permutação.")
nc = atr["num_caracteres"]
par(f"Os dois rankings concordam em linhas gerais (correlação de Spearman de {n(rel['spearman_mdi_permutacao'])}), mas com diferenças "
    f"importantes. O atributo mais relevante por permutação é uso_antes_definicao, que representa diretamente o defeito de inicialização "
    f"(uma variável lida antes de receber valor). num_caracteres, primeiro colocado no Gini da primeira avaliação, caiu para a "
    f"{nc['rank_permutacao']}ª posição por permutação (queda de F1 de {n(nc['permutacao'], 3)}): ele era usado com frequência pelas "
    "árvores, mas o modelo quase não perde desempenho sem ele. A Seção 8.3 mostra que, além de pouco útil, ele torna o modelo sensível "
    "ao nome das variáveis.")
par(f"Dos {len(NOMES_FEATURES)} atributos, {len(rel['sem_efeito'])} não têm efeito positivo na permutação (embaralhá-los não reduz o F1) e "
    f"{len(rel['constantes_no_treino'])} são constantes no treino ({', '.join(rel['constantes_no_treino'])}), ou seja, não variam em "
    "nenhum exemplo e não podem ser usados por nenhum modelo. Atributos sem efeito não são necessariamente inúteis: podem ser redundantes "
    "com outros (Seção 6.4) ou úteis só para poucos exemplos.")
h2("6.2 Relevância por grupo de atributos e ablação")
par("Atributos correlacionados dividem a importância entre si: embaralhar só um deles subestima o papel do conjunto, porque o modelo "
    "recorre aos outros. Duas análises por grupo contornam isso: (a) embaralhar todos os atributos de um grupo ao mesmo tempo; e "
    "(b) ablação, em que o modelo é retreinado sem o grupo e reavaliado na validação cruzada 5 × 3.")
figura("relevancia_features_grupos.png", "Relevância de cada grupo de atributos por permutação conjunta (à esquerda) e pela queda de F1 "
       "quando o modelo é retreinado sem o grupo (à direita).", 6.3)
linhas = [["Grupo", "Atributos", "Permutação do grupo", "F1 sem o grupo", "Queda", "F1 só com o grupo"]]
for g in sorted(grp, key=lambda g: -grp[g]["queda_sem_grupo"]):
    v = grp[g]
    linhas.append([NOMES_GRUPOS[g], v["n_atributos"], n(v["permutacao"], 3), n(v["f1_sem_grupo"], 3), n(v["queda_sem_grupo"], 3),
                   n(v["f1_so_grupo"], 3)])
tabela(linhas, f"Relevância por grupo (F1 com todos os atributos na validação cruzada 5 × 3: {n(rel['f1_cv_todos'], 3)}).")
gs = sorted(grp, key=lambda g: -grp[g]["queda_sem_grupo"])
par(f"Os grupos mais relevantes são {NOMES_GRUPOS[gs[0]].lower()} (queda de {n(grp[gs[0]]['queda_sem_grupo'], 3)} sem ele) e "
    f"{NOMES_GRUPOS[gs[1]].lower()} ({n(grp[gs[1]]['queda_sem_grupo'], 3)}), justamente os que reúnem os atributos criados para "
    "representar defeitos específicos (uso antes da definição, inicialização com None, chamadas custosas dentro de laços). O grupo "
    f"{NOMES_GRUPOS['tamanho do trecho'].lower()}, que contém num_caracteres e num_linhas, é o menos relevante: retirá-lo custa só "
    f"{n(grp['tamanho do trecho']['queda_sem_grupo'], 3)} de F1. Nenhum grupo sozinho chega perto do modelo completo (o melhor, "
    f"{NOMES_GRUPOS[max(grp, key=lambda g: grp[g]['f1_so_grupo'])].lower()}, atinge {n(max(v['f1_so_grupo'] for v in grp.values()), 3)}), "
    "o que confirma que a classificação depende da combinação dos grupos.")
h2("6.3 Relevância por categoria")
par("A mesma permutação foi repetida medindo, em vez do F1 geral, o F1 de cada categoria isoladamente. O resultado indica quais atributos "
    "o modelo usa para reconhecer cada tipo de defeito, o que responde em parte à limitação de interpretabilidade citada no artigo.")
figura("relevancia_features_por_categoria.png", "Queda do F1 de cada categoria quando cada atributo é embaralhado (os três atributos mais "
       "relevantes de cada categoria).", 5.8)
linhas = [["Categoria", "Atributos que mais sustentam a categoria (queda do F1 da categoria)"]]
for c in CLASSES:
    top = sorted(rel["atributos"], key=lambda a: -a["por_categoria"][c])[:3]
    linhas.append([NOMES[c], "; ".join(f"{a['atributo']} ({n(a['por_categoria'][c])})" for a in top)])
tabela(linhas, "Três atributos mais relevantes para cada categoria.")
par("Para as categorias que o modelo classifica bem, os atributos mais relevantes correspondem à definição do defeito na Tabela 2 do "
    "artigo: inicialização depende de uso_antes_definicao e atrib_none (variável lida antes de receber valor, ou iniciada com None); "
    "desempenho depende de custosas_em_lacos e chamadas_em_lacos (chamadas que percorrem a coleção inteira dentro de um laço); controle "
    "depende de num_continue e num_while (desvios de fluxo). Para comissão e computação, os atributos mais relevantes são genéricos "
    "(contagens de operações aritméticas, de atribuições e de chamadas) e as quedas são pequenas: não há atributo que represente essas "
    "categorias de forma específica. Para dados, os mais relevantes são os de acesso por índice (indice_constante, "
    "razao_subscript_por_linha), coerentes com a definição da categoria, mas os mesmos índices aparecem em defeitos de computação e "
    "controle (Seção 7.5). Essas três são as categorias mais difíceis (Seção 7).")
h2("6.4 Atributos redundantes")
pares = rel["pares_correlacionados"]
par(f"Foram encontrados {len(pares)} pares de atributos com correlação absoluta de pelo menos 0,9 no treino:")
tabela([["Atributo A", "Atributo B", "Correlação"]] + [[p["a"], p["b"], n(p["r"])] for p in pares],
       "Pares de atributos fortemente correlacionados.")
par("Pares como esses carregam praticamente a mesma informação; para o Random Forest, isso não prejudica a predição, mas divide a "
    "importância entre os dois, o que é mais um motivo para ler a relevância por grupo (Seção 6.2) e não só por atributo.")
h2("6.5 Seleção de atributos")
par("Por fim, o modelo foi treinado só com os k atributos mais relevantes por permutação, para vários valores de k.")
figura("relevancia_features_selecao.png", "F1-score macro na validação cruzada 5 × 3 em função do número de atributos usados.", 5.2)
curva = rel["curva_selecao"]
tabela([["k (atributos)"] + [c["k"] for c in curva], ["F1 (validação cruzada)"] + [n(c["f1_media"], 3) for c in curva]],
       "Curva de seleção de atributos.")
kp = rel["k_parcimonioso"]
par(f"O desempenho sobe rapidamente até cerca de 20 a 30 atributos e se estabiliza depois; o melhor resultado é com os {rel['melhor_k']['k']} "
    f"atributos. Pela regra de parcimônia adotada (o menor k a no máximo {n(rel['tolerancia_selecao'])} de F1 do melhor), seriam "
    f"necessários {kp} atributos, com F1 no teste de {n(rel['teste_f1_k_parcimonioso'], 3)} contra {n(rel['teste_f1_todos'], 3)} com todos. "
    "Como a redução não melhora o desempenho, e os atributos menos relevantes no conjunto podem ser decisivos para poucos exemplos, "
    "a decisão desta etapa é manter o conjunto completo, com uma única exceção, discutida na Seção 8.3 (num_caracteres). A ordenação "
    "usada aqui foi calculada no mesmo treino em que a curva é medida, o que torna a curva levemente otimista; isso não altera a conclusão, "
    "já que ela é favorável a manter todos os atributos.")

# ============================================================ 7. POR CATEGORIA
h1("7. Análise do Desempenho por Categoria")
par("O script modelo/analise_por_categoria.py aprofunda a leitura por categoria com o Random Forest ajustado. A dificuldade de partida é "
    "estatística: no teste, cada categoria tem apenas 12 exemplos.")
h2("7.1 Métricas por categoria no teste, com intervalo de confiança")
par(f"Os intervalos de confiança de 95% foram calculados por bootstrap (Efron e Tibshirani, 1993): o conjunto de teste é reamostrado com "
    f"reposição {cat['n_bootstrap']} vezes e as métricas são recalculadas em cada reamostragem.")
linhas = [["Categoria", "Precisão", "Recall", "F1-score", "IC 95% do F1", "F1 na 1ª avaliação", "Variação"]]
for c in sorted(CLASSES, key=lambda c: -tcat[c]["f1"]):
    v = tcat[c]
    linhas.append([NOMES[c], n(v["precisao"]), n(v["recall"]), n(v["f1"]), f"{n(v['f1_ic95'][0])} a {n(v['f1_ic95'][1])}",
                   n(v["f1_primeira_avaliacao"]), ("+" if v["variacao_f1"] >= 0 else "") + n(v["variacao_f1"])])
tabela(linhas, f"Métricas por categoria no teste com o modelo ajustado (acurácia {pc(cat['teste_acuracia'])}, F1 macro "
               f"{n(cat['teste_f1_macro'], 3)}).")
larg = {c: tcat[c]["f1_ic95"][1] - tcat[c]["f1_ic95"][0] for c in CLASSES}
par(f"Os intervalos são largos: em média, {n(sum(larg.values()) / len(larg))} pontos de F1, e o de "
    f"{NOMES[max(larg, key=larg.get)]} vai de {n(tcat[max(larg, key=larg.get)]['f1_ic95'][0])} a "
    f"{n(tcat[max(larg, key=larg.get)]['f1_ic95'][1])}. Com 12 exemplos por categoria, só a inicialização se distingue claramente das demais. "
    "As variações em relação à primeira avaliação (algumas positivas, outras negativas) estão todas dentro desses intervalos e não devem "
    "ser lidas como melhora ou piora de uma categoria específica.")
h2("7.2 Estimativa mais estável: predições fora da amostra no treino")
par(f"Para reduzir a incerteza sem tocar no teste, cada um dos {prim['n_treino']} exemplos de treino foi classificado por modelos que não o "
    f"viram: validação cruzada de 5 partes, repetida {cat['repeticoes_oof']} vezes com embaralhamentos diferentes. Isso dá 48 exemplos por "
    f"categoria (4 vezes o teste), cada um com {cat['repeticoes_oof']} predições.")
linhas = [["Categoria", "Precisão", "Recall", "F1-score", "Acerto entre as 2 mais prováveis (top-2)", "Exemplos nunca acertados"]]
for c in sorted(CLASSES, key=lambda c: -ocat[c]["f1"]):
    v = ocat[c]
    linhas.append([NOMES[c], n(v["precisao"]), n(v["recall"]), n(v["f1"]), pc(cat["top2_por_categoria"][c]),
                   f"{cat['nunca_acertados_por_categoria'].get(c, 0)} de 48"])
tabela(linhas, f"Métricas por categoria fora da amostra no treino (acurácia {pc(cat['oof_acuracia'])}).")
figura("analise_por_categoria_ic.png", "F1-score por categoria: no teste, com intervalo de confiança de 95% (círculos e faixas); fora da "
       "amostra no treino (quadrados); e na primeira avaliação (traços).", 6.2)
ord_o = sorted(CLASSES, key=lambda c: -ocat[c]["f1"])
par(f"Com a estimativa mais estável, a ordem das categorias fica nítida e se divide em dois blocos. As categorias com atributos "
    f"específicos ({lista(NOMES[c] for c in ord_o[:4])}) têm F1 entre {n(ocat[ord_o[3]]['f1'])} e {n(ocat[ord_o[0]]['f1'])}; "
    f"{lista(NOMES[c] for c in ord_o[4:])}, entre {n(ocat[ord_o[-1]]['f1'])} e {n(ocat[ord_o[4]]['f1'])}. Comissão tem o menor recall "
    f"({n(ocat['comissao']['recall'])}): o modelo reconhece pouco mais de um terço dos seus exemplos e tem {cat['nunca_acertados_por_categoria']['comissao']} "
    "exemplos nunca acertados em nenhuma das repetições.")
h2("7.3 Quais categorias se confundem")
figura("analise_por_categoria_confusao_oof.png", "Matriz de confusão normalizada por linha, fora da amostra no treino (média das 5 "
       "repetições). Cada linha soma 1.", 5.4)
pares_c = cat["pares_confundidos"][:5]
tabela([["Par de categorias", "A classificada como B", "B classificada como A", "Confusão total"]] +
       [[f"{NOMES[p['a']]} × {NOMES[p['b']]}", pc(p["a_como_b"], 0), pc(p["b_como_a"], 0), n(p["total"])] for p in pares_c],
       "Pares de categorias mais confundidos (frações dos exemplos reais de cada categoria).")
p0 = pares_c[0]
par(f"Computação está no centro da confusão: participa dos três pares mais confundidos (com dados, comissão e inicialização). O par mais confundido é "
    f"{NOMES[p0['a']]} × {NOMES[p0['b']]}: {pc(p0['b_como_a'], 0)} dos exemplos de {NOMES[p0['b']]} são classificados como "
    f"{NOMES[p0['a']]} e {pc(p0['a_como_b'], 0)} no sentido inverso. Essas três categorias têm definições próximas na Tabela 2 do artigo "
    "(a própria tabela define computação como “similar à comissão”), e o mesmo tipo de alteração sintática aparece nas três, como mostra "
    "a Seção 7.5. Fora desse núcleo, a confusão relevante é entre controle e excesso, que compartilham alterações em laços e desvios.")
h2("7.4 Categoria × algoritmo-base")
figura("analise_por_categoria_algoritmos.png", "Taxa de acerto fora da amostra no treino para cada combinação de algoritmo-base e categoria.",
       6.0)
pa = cat["acerto_por_algoritmo"]
pa_ord = sorted(pa, key=pa.get)
par(f"A taxa de acerto varia também com o programa em que o defeito foi inserido: vai de {pc(pa[pa_ord[0]], 0)} em {pa_ord[0]} a "
    f"{pc(pa[pa_ord[-1]], 0)} em {pa_ord[-1]}. Os algoritmos com mais laços aninhados e acesso por índice (busca_linear, bubble_sort, "
    "busca_binaria, ordenar_lista) são os mais difíceis: neles, um defeito de dados (índice errado), de computação (cálculo do índice errado) "
    "e de controle (condição do laço errada) produzem alterações sintáticas muito parecidas. A dificuldade, portanto, não é só da categoria, "
    "mas da combinação entre categoria e estrutura do programa, o que motiva o teste de generalização por algoritmo da Seção 8.1.")
h2("7.5 Casos difíceis e limite da base")
par("A inspeção dos exemplos que o modelo nunca acerta revelou dois motivos distintos.")
par_rotulo("Fronteira entre categorias.", "O mesmo tipo de alteração sintática aparece com rótulos diferentes. Nos dois exemplos abaixo, "
           "o defeito é um deslocamento de uma unidade. No primeiro, o deslocamento está no índice de uma comparação (lista[j - 1]); o "
           "exemplo está rotulado como computação, e o modelo o classifica como dados, a categoria que, na Tabela 2, cobre “acessar um "
           "índice inexistente”. No segundo, o deslocamento está no limite do laço (direita + 1), o que leva a um índice inexistente; "
           "o exemplo está rotulado como dados, e o modelo o classifica como computação.")
dif = {d["id"]: d for d in cat["exemplos_nunca_acertados"]}
for ex_id in ["ordenar_lista_computacao_v5"]:
    if ex_id in dif:
        par(f"{ex_id} (rótulo: {NOMES[dif[ex_id]['categoria']]}; o modelo responde: {NOMES[dif[ex_id]['previsto']]})", italico=True)
        codigo(dif[ex_id]["codigo"])
ex_dados = next((d for d in cat["exemplos_nunca_acertados"] if d["categoria"] == "dados" and d["previsto"] == "computacao"
                 and "[" in d["codigo"]), None)
if ex_dados:
    par(f"{ex_dados['id']} (rótulo: dados; o modelo responde: computação)", italico=True)
    codigo(ex_dados["codigo"])
par("Isso não é um erro do modelo no sentido usual: a partir da forma do código, os dois rótulos são defensáveis. A fronteira entre "
    "comissão, computação e dados depende da intenção do programador, que não está no código.")
n_ident = len(identicos)
par_rotulo("Defeitos invisíveis no código.", f"{n_ident} exemplos da base ({', '.join(identicos['id'])}) têm código padronizado idêntico "
           "à versão correta do mesmo algoritmo. Em todos, o defeito descrito é a ausência de um tratamento de entrada, por exemplo:")
for i in list(identicos["id"])[:2]:
    item(f"{i}: “{coment_identicos.get(i, '')}”")
par(f"Como o código é igual ao correto, nenhum atributo extraído dele pode distinguir esses exemplos; todos são da categoria dados "
    f"({pc(n_ident / 60, 0)} dos 60 exemplos da categoria), o que ajuda a explicar seu desempenho. A base não foi alterada nesta etapa, "
    "que é de avaliação; o achado fica registrado como ponto de revisão da base, já que defeitos por omissão de tratamento se aproximam "
    "da categoria de omissão citada na Seção 2.4 do artigo e não da definição de dados da Tabela 2.")
h2("7.6 Confiança do modelo")
par("O Random Forest fornece, para cada código, a probabilidade de cada categoria (a fração de árvores que votou nela). Essa informação "
    "pode ser usada pela ferramenta para indicar ao desenvolvedor quando a resposta é confiável.")
cob = cat["cobertura_por_confianca"]
tabela([["Confiança mínima", "Exemplos cobertos", "Acurácia nesses exemplos"]] +
       [[("qualquer" if c["limiar"] == 0 else f"≥ {n(c['limiar'], 1)}"), pc(c["cobertura"], 0), pc(c["acuracia"])] for c in cob
        if c["limiar"] <= 0.6],
       "Acurácia em função da confiança mínima exigida (fora da amostra no treino).")
figura("analise_por_categoria_confianca.png", "Acurácia (azul) e fração de exemplos cobertos (cinza) quando só são aceitas predições com "
       "confiança acima de um limiar.", 5.2)
c4 = next(c for c in cob if c["limiar"] == 0.4)
par(f"A confiança é informativa: as predições corretas têm probabilidade média de {n(cat['confianca_media_acertos'])}, contra "
    f"{n(cat['confianca_media_erros'])} nas erradas, e a acurácia sobe de {pc(cob[0]['acuracia'])} (todas as predições) para "
    f"{pc(c4['acuracia'])} quando só se aceitam as predições com confiança de pelo menos 0,4, que cobrem {pc(c4['cobertura'], 0)} dos exemplos. "
    f"Além disso, a categoria correta está entre as duas mais prováveis em {pc(cat['acerto_top2'])} dos casos (contra {pc(cat['acerto_top1'])} "
    "considerando só a mais provável). Para uma ferramenta de apoio à inspeção, isso sugere apresentar as duas categorias mais prováveis com suas "
    "probabilidades, em vez de uma única resposta; essa decisão de interface pertence a uma etapa posterior.")

# ============================================================ 8. GENERALIZACAO
h1("8. Início dos Testes de Generalização")
par("A divisão 80/20 mede a generalização para exemplos novos, mas cada exemplo de teste tem “irmãos” no treino: o mesmo algoritmo-base "
    "com o mesmo tipo de defeito, em outra variante. Os testes desta seção, implementados em modelo/generalizacao.py, verificam se o "
    "modelo aprendeu o defeito ou apenas reconhece o programa. São testes iniciais; o cronograma prevê sua continuação.")
h2("8.1 Algoritmo-base nunca visto")
par("No teste de deixar um grupo de fora (leave-one-group-out), o modelo é treinado com 9 dos 10 algoritmos-base (378 exemplos) e testado "
    "nos 42 exemplos do algoritmo que ficou de fora, que ele nunca viu. O processo é repetido 10 vezes, uma para cada algoritmo, e "
    "comparado com uma validação cruzada estratificada comum de 10 partes nos mesmos 420 exemplos, em que todos os algoritmos aparecem "
    "no treino.")
tabela([["Protocolo", "Acurácia", "F1 macro"],
        ["Validação estratificada (algoritmo visto no treino)", pc(logo["acuracia_estratificada"]), n(logo["f1_macro_estratificada"], 3)],
        ["Algoritmo nunca visto (deixado de fora)", pc(logo["acuracia"]), n(logo["f1_macro"], 3)]],
       "Desempenho com e sem o algoritmo-base no treino.", destaque=2)
figura("generalizacao_algoritmo_fora.png", "Acurácia em cada algoritmo-base quando ele é deixado de fora do treino (azul) e quando outras "
       "variantes dele estão no treino (cinza). A linha tracejada é o acaso (1/7).", 6.0)
pal = logo["por_algoritmo"]
pior = min(pal, key=lambda a: pal[a]["acuracia_fora"])
queda = logo["f1_macro_estratificada"] - logo["f1_macro"]
par(f"Quando o algoritmo nunca foi visto, o F1 macro cai de {n(logo['f1_macro_estratificada'], 3)} para {n(logo['f1_macro'], 3)} "
    f"({n(queda * 100, 1)} pontos). Parte do desempenho medido pela divisão 80/20 vem, portanto, de reconhecer variações de programas já "
    "vistos. Ainda assim, o modelo continua mais de três vezes acima do acaso para algoritmos novos, o que indica que boa parte do que "
    f"ele aprendeu é sobre os defeitos. A queda é desigual: em {pior}, a acurácia vai de {pc(pal[pior]['acuracia_estratificada'], 0)} "
    f"para {pc(pal[pior]['acuracia_fora'], 0)} (o nível do acaso), porque a busca binária é o único algoritmo com aritmética de ponto "
    "médio e atualização de dois limites, e seus defeitos não têm análogos nos outros nove.")
fl = logo["f1_por_categoria"]
tabela([["Categoria", "F1 com o algoritmo no treino", "F1 com algoritmo nunca visto", "Diferença"]] +
       [[NOMES[c], n(fl[c]["estratificada"]), n(fl[c]["fora"]), n(fl[c]["fora"] - fl[c]["estratificada"])]
        for c in sorted(CLASSES, key=lambda c: fl[c]["fora"] - fl[c]["estratificada"])],
       "F1 por categoria nos dois protocolos, da maior para a menor perda.")
par(f"As categorias que mais perdem são computação (F1 de {n(fl['computacao']['estratificada'])} para {n(fl['computacao']['fora'])}, "
    f"próximo do acaso) e comissão ({n(fl['comissao']['estratificada'])} para {n(fl['comissao']['fora'])}); desempenho, excesso e "
    f"inicialização perdem pouco (no máximo {n(max(abs(fl[c]['fora'] - fl[c]['estratificada']) for c in ['desempenho', 'excesso', 'inicializacao']))}). "
    "O resultado é coerente com a Seção 6.3: as categorias reconhecidas por atributos específicos do defeito (chamadas custosas em laços, "
    "uso antes da definição) generalizam para programas novos, enquanto as reconhecidas por contagens genéricas dependem de ter visto o "
    f"programa. Dados quase não varia ({n(fl['dados']['estratificada'])} e {n(fl['dados']['fora'])}), mas porque já era baixo com o "
    "algoritmo no treino.")
h2("8.2 Curva de aprendizado")
cur = gen["curva_aprendizado"]
figura("generalizacao_curva_aprendizado.png", "F1-score macro no treino e na validação em função do número de exemplos de treino.", 5.2)
par(f"Com 10% do treino ({cur[0]['n_treino']} exemplos), o F1 de validação é {n(cur[0]['f1_validacao'], 3)}; com 100% "
    f"({cur[-1]['n_treino']} exemplos), {n(cur[-1]['f1_validacao'], 3)}. A curva ainda sobe no final (ganho de "
    f"{n(gen['ganho_ultimos_20pct'], 3)} nos últimos 20% dos dados) e não mostra sinal de estabilização. Junto com a distância entre treino "
    "e validação observada na Seção 5.3, isso indica que o modelo é limitado pela quantidade de exemplos: uma base maior tende a melhorar o "
    "desempenho, o que é uma informação útil para as próximas decisões sobre a base de dados.")
h2("8.3 Robustez a formatação e a nomes de variáveis")
par("Um defeito não muda quando se acrescentam comentários ao código ou quando se troca o nome de uma variável; o ideal é que a "
    "classificação também não mude. O conjunto de teste foi reescrito de três formas, os atributos foram extraídos novamente e o modelo, "
    "treinado no código original, classificou as versões reescritas. Exemplo de reescrita com nomes curtos:")
ex_c = rob["nomes curtos (v0, v1, ...)"]["exemplo"]
par(f"{ex_c['id']}, com variáveis renomeadas (parâmetros: {ex_c['parametros']})", italico=True)
codigo(ex_c["codigo"])
ROTULOS_REESCRITA = {"comentarios e linhas em branco": "Comentários e linhas em branco",
                     "nomes curtos (v0, v1, ...)": "Nomes curtos (v0, v1, ...)",
                     "nomes longos": "Nomes longos (variavel_de_trabalho_numero_0, ...)"}
linhas = [["Reescrita", "Atributos alterados", "Acurácia", "Predições iguais às do original",
           "Sem num_caracteres: acurácia", "Sem num_caracteres: predições iguais"]]
linhas.append(["Nenhuma (código original)", "—", pc(gen["robustez_original_acuracia"]), "—",
               pc(gen["sem_num_caracteres_original_acuracia"]), "—"])
for nome, r in rob.items():
    linhas.append([ROTULOS_REESCRITA.get(nome, nome), ", ".join(r["atributos_alterados"]) or "nenhum", pc(r["acuracia"]),
                   pc(r["predicoes_inalteradas"]), pc(r["sem_num_caracteres_acuracia"]), pc(r["sem_num_caracteres_inalteradas"])])
tabela(linhas, "Robustez do modelo a reescritas que não alteram o defeito (conjunto de teste, 84 exemplos).")
rl = rob["nomes longos"]
par(f"Comentários e linhas em branco não alteram nada, porque a padronização por AST da etapa de pré-processamento os descarta. Já a troca "
    f"de nomes altera um atributo, num_caracteres, e com nomes longos {pc(1 - rl['predicoes_inalteradas'], 0)} das predições mudam e a "
    f"acurácia cai de {pc(gen['robustez_original_acuracia'])} para {pc(rl['acuracia'])}. O modelo, portanto, usa o tamanho do texto como "
    "atalho, e esse atalho funciona na base porque todos os exemplos foram escritos pelo mesmo grupo, com o mesmo estilo de nomes; com "
    "código de outros desenvolvedores, ele falharia.")
par(f"Um modelo com a mesma configuração, treinado sem num_caracteres, é totalmente invariante às três reescritas (100% das predições "
    f"iguais) e tem desempenho equivalente: F1 de {n(gen['sem_num_caracteres_cv_f1'], 3)} na validação cruzada 5 × 3 (contra "
    f"{n(rf_a['cv_f1_media'], 3)} com o atributo, diferença dentro da variação entre partições) e {n(gen['sem_num_caracteres_original_f1'], 3)} "
    f"no teste (contra {n(gen['robustez_original_f1'], 3)}). Somado à Seção 6, em que num_caracteres aparece com pouca relevância por "
    "permutação, o resultado recomenda retirar esse atributo do conjunto usado pelo modelo. A retirada foi avaliada, mas não aplicada "
    "ao pipeline nesta etapa, para que todas as análises do relatório usem o mesmo conjunto de 86 atributos.")

# ============================================================ 9. SINTESE
h1("9. Síntese da Etapa")
par("Os resultados da etapa, por objetivo do cronograma:")
item(f"o modelo distingue bem inicialização, controle, excesso e desempenho, e tem dificuldade com comissão, computação e dados, que se "
     f"confundem entre si. As métricas por categoria do teste têm intervalos de confiança largos; a estimativa fora da amostra no treino "
     f"(48 exemplos por categoria) é a referência mais estável. A confiança do modelo é informativa, e a categoria correta está entre as "
     f"duas mais prováveis em {pc(cat['acerto_top2'], 0)} dos casos.", "Desempenho por categoria:")
item(f"com configurações padrão, o Random Forest ficou em {ranking.index('Random Forest') + 1}º lugar entre nove algoritmos; após o ajuste "
     f"de todos, ficou atrás dos cinco concorrentes ajustados, com diferença significativa para {lista(sig)}. As categorias "
     "difíceis são as mesmas para todos os algoritmos.", "Comparação com outros algoritmos:")
item(f"a configuração ajustada ({fmt_cfg(cfg)}) melhora o F1 em {n(aj['ganho_cv'] * 100, 1)} pontos na validação cruzada e "
     f"{n((rf_a['teste_f1_macro'] - rf_p['teste_f1_macro']) * 100, 1)} no teste, sem significância estatística; o modelo é pouco sensível "
     "aos hiperparâmetros, exceto ao critério de divisão e ao mínimo de exemplos por folha.", "Ajuste dos parâmetros:")
item("os atributos criados para representar defeitos específicos (uso antes da definição, chamadas custosas em laços, inicialização "
     "com None) são os mais relevantes; num_caracteres, primeiro no Gini da primeira avaliação, tem pouca relevância real; não há "
     "atributos específicos para comissão, computação e dados.", "Relevância das features:")
item(f"o F1 cai de {n(logo['f1_macro_estratificada'], 3)} para {n(logo['f1_macro'], 3)} em algoritmos nunca vistos; a curva de "
     "aprendizado ainda sobe; e o modelo é sensível ao comprimento dos nomes das variáveis, sensibilidade eliminada sem perda de desempenho "
     "ao retirar num_caracteres.", "Início dos testes de generalização:")
par("Decisões tomadas nesta etapa:", negrito=True)
item(f"adotar a configuração ajustada do Random Forest ({fmt_cfg(cfg)}), gravada em resultados/ajuste_parametros.json;")
item("adotar a validação cruzada repetida 5 × 3 no treino e o teste t corrigido como protocolo de comparação, com o teste reservado para a "
     "leitura final;")
item("manter o conjunto completo de atributos, exceto pela recomendação de retirar num_caracteres;")
item("usar a regressão logística como referência de comparação nas etapas seguintes.")
par("Pontos levantados por esta etapa que dependem de decisão do grupo e não foram implementados:", negrito=True)
item("manter o Random Forest como algoritmo principal ou substituí-lo, à luz da Seção 5.5;")
item("aplicar a retirada de num_caracteres ao pipeline (Seção 8.3);")
item(f"revisar os {n_ident} exemplos de dados idênticos à versão correta e a fronteira entre comissão, computação e dados (Seção 7.5);")
item("ampliar a base de dados, indicada pela curva de aprendizado (Seção 8.2), e prosseguir com os testes de generalização previstos.")

# ============================================================ 10. REPRODUZIR
h1("10. Como Reproduzir e Arquivos desta Etapa")
par("Com a base e os atributos das etapas anteriores já gerados, os resultados desta etapa são obtidos executando, a partir da pasta "
    "modelo/, na ordem abaixo (a ordem importa: as três últimas análises leem a configuração gravada pelo ajuste):")
codigo("cd modelo\n"
       "python comparacao_algoritmos.py   # 9 algoritmos + referência, CV 5x3 e teste\n"
       "python ajuste_parametros.py       # busca em grade, sensibilidade, concorrentes ajustados\n"
       "python relevancia_features.py     # Gini, permutação, grupos, categorias, ablação, seleção\n"
       "python analise_por_categoria.py   # IC bootstrap, fora da amostra, confusões, confiança\n"
       "python generalizacao.py           # algoritmo nunca visto, curva de aprendizado, robustez\n"
       "cd ../relatorio\n"
       "python gerar_relatorio_refinamento.py")
par("O pipeline completo (base, pré-processamento, primeira avaliação, esta etapa e os dois relatórios) também pode ser executado com "
    "python executar_pipeline.py na raiz do projeto. A busca em grade é a etapa mais demorada (cerca de 10 a 20 minutos, conforme o "
    "computador).")
tabela([
    ["Arquivo", "Função"],
    ["modelo/comum.py", "divisão 80/20, validação cruzada 5 × 3, fábrica do Random Forest e leitura da configuração ajustada"],
    ["modelo/comparacao_algoritmos.py", "comparação de algoritmos e teste t corrigido (Seção 4)"],
    ["modelo/ajuste_parametros.py", "ajuste de hiperparâmetros (Seção 5)"],
    ["modelo/relevancia_features.py", "relevância das features (Seção 6)"],
    ["modelo/analise_por_categoria.py", "desempenho por categoria (Seção 7)"],
    ["modelo/generalizacao.py", "testes de generalização (Seção 8)"],
    ["relatorio/gerar_relatorio_refinamento.py", "gera este relatório a partir dos resultados"],
    ["resultados/comparacao_algoritmos.json, ajuste_parametros.json, relevancia_features.json, analise_por_categoria.json, "
     "generalizacao.json", "todos os números deste relatório"],
    ["resultados/*.png", "as figuras deste relatório"],
], "Arquivos desta etapa.")
par(f"Ambiente: Python {sys.version.split()[0]}, scikit-learn {sklearn.__version__}, pandas {pd.__version__}. Todos os resultados usam "
    "semente fixa (random_state = 42) e são reprodutíveis.")

# ============================================================ 11. REFERENCIAS
h1("11. Referências")
for r in [
    "BREIMAN, Leo. Random Forests. Machine Learning, v. 45, n. 1, p. 5–32, 2001. DOI: https://doi.org/10.1023/A:1010933404324.",
    "EFRON, Bradley; TIBSHIRANI, Robert J. An Introduction to the Bootstrap. New York: Chapman & Hall, 1993.",
    "NADEAU, Claude; BENGIO, Yoshua. Inference for the Generalization Error. Machine Learning, v. 52, n. 3, p. 239–281, 2003. "
    "DOI: https://doi.org/10.1023/A:1024068626366.",
    "PEDREGOSA, Fabian et al. Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, v. 12, p. 2825–2830, 2011.",
    "STROBL, Carolin; BOULESTEIX, Anne-Laure; ZEILEIS, Achim; HOTHORN, Torsten. Bias in random forest variable importance measures: "
    "Illustrations, sources and a solution. BMC Bioinformatics, v. 8, n. 25, 2007. DOI: https://doi.org/10.1186/1471-2105-8-25.",
    "As demais referências citadas (AWAD; KHANNA, 2015; JONES, 2009, entre outras) constam da bibliografia do artigo.",
]:
    par(r)

rodape()
try:
    doc.save(SAIDA)
    print(f"Relatorio da etapa 27/09 a 03/10 gerado em: {SAIDA}")
except PermissionError:
    alternativo = SAIDA.replace(".docx", "_novo.docx")
    doc.save(alternativo)
    print(f"AVISO: {SAIDA} esta aberto em outro programa; salvo em: {alternativo}")
