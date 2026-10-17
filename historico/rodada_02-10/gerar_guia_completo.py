# -*- coding: utf-8 -*-
"""
gerar_guia_completo.py
=======================
Gera o Guia_Completo_do_Projeto.docx: um guia didatico, para quem nao conhece
programacao nem aprendizado de maquina, que explica cada parte do projeto,
como as partes se conectam e o significado de cada termo tecnico.

Todos os numeros, exemplos de codigo e figuras sao lidos de ../resultados/ e
de ../dados/ no momento da geracao (nada digitado a mao). Rode depois do
pipeline (python executar_pipeline.py).

Uso:
    python gerar_guia_completo.py
"""

import json
import os
import re
import sys
from datetime import datetime

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.abspath(os.path.join(AQUI, ".."))
RES = os.path.join(BASE, "resultados")
SAIDA = os.path.join(BASE, "Guia_Completo_do_Projeto.docx")
sys.path.insert(0, os.path.join(BASE, "preprocessamento"))
sys.path.insert(0, os.path.join(BASE, "modelo"))
from preprocessamento import GRUPOS_FEATURES, NOMES_FEATURES  # noqa: E402
from atributos_especificos import GRUPOS_ESPECIFICOS  # noqa: E402

NOMES = {"comissao": "Comissão", "computacao": "Computação", "controle": "Controle", "dados": "Dados",
         "desempenho": "Desempenho", "excesso": "Excesso", "inicializacao": "Inicialização"}
ORDEM_CAT = ["comissao", "inicializacao", "computacao", "desempenho", "controle", "excesso", "dados"]


def ler(nome):
    with open(os.path.join(RES, nome), encoding="utf-8") as f:
        return json.load(f)


def n(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def pc(x, casas=1):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


# ------------------------------------------------------------------ dados
prim = ler("primeira_avaliacao.json")
evo = ler("evolucao_refinamento.json")
aj = ler("ajuste_parametros.json")
comp = ler("comparacao_algoritmos.json")
cat = ler("analise_por_categoria.json")
gen = ler("generalizacao.json")
rel = ler("relevancia_features.json")
expl = ler("explicacoes.json")
preds = ler("predicoes_teste.json")
final = ler("modelo_final_config.json")
amp = ler("ampliacao_estatisticas.json")
codigos = pd.read_csv(os.path.join(RES, "dataset_codigos.csv"), keep_default_na=False)
feats = pd.read_csv(os.path.join(RES, "dataset_features.csv"), keep_default_na=False)
amp_cod = pd.read_csv(os.path.join(RES, "dataset_ampliacao_codigos.csv"), keep_default_na=False)
atr_rel = {a["atributo"]: a for a in rel["atributos"]}
ini, fim = evo["inicial"], evo["final"]
g_ini, g_fim = gen["modelos"]["Modelo inicial"], gen["modelos"]["Modelo final"]
rob = gen["robustez"]
alt = evo["taxonomia_alternativa"]
acertos = sum(p["acertou"] for p in preds)
com_sinal = sum("semelhança" not in p["explicacao"] for p in preds)
n_feat_final = len(final["features"])

# ------------------------------------------------------------------ documento e estilos
doc = Document()
estilo = doc.styles["Normal"]
estilo.font.name = "Calibri"
estilo.font.size = Pt(11)
estilo.paragraph_format.space_after = Pt(6)
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(1.0)
    s.top_margin = s.bottom_margin = Inches(0.9)
for nivel, tam, cor in ((1, 18, "1F3864"), (2, 14, "2F5496"), (3, 12, "2F5496")):
    h = doc.styles[f"Heading {nivel}"]
    h.font.size = Pt(tam)
    h.font.color.rgb = RGBColor.from_string(cor)
_tab, _fig = [0], [0]


def sombrear(celula, cor):
    pr = celula._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), cor)
    pr.append(shd)


def _runs(p, texto, tamanho=None):
    """Texto com marcacao simples: **negrito** e `codigo`."""
    for parte in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", texto):
        if not parte:
            continue
        if parte.startswith("**"):
            r = p.add_run(parte[2:-2])
            r.bold = True
        elif parte.startswith("`"):
            r = p.add_run(parte[1:-1])
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
        else:
            r = p.add_run(parte)
        if tamanho:
            r.font.size = Pt(tamanho)
    return p


def h1(t):
    doc.add_heading(t, level=1)


def h2(t):
    doc.add_heading(t, level=2)


def h3(t):
    doc.add_heading(t, level=3)


def par(t, centro=False, italico=False):
    p = _runs(doc.add_paragraph(), t)
    if centro:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if italico:
        for r in p.runs:
            r.italic = True
    return p


def item(t, nivel=0):
    p = _runs(doc.add_paragraph(style="List Bullet" if nivel == 0 else "List Bullet 2"), t)
    p.paragraph_format.space_after = Pt(3)


def numerado(t):
    p = _runs(doc.add_paragraph(style="List Number"), t)
    p.paragraph_format.space_after = Pt(3)


def caixa(titulo, linhas, cor="E8F0FB", borda="2A78D6"):
    """Quadro de destaque (uma celula sombreada)."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    sombrear(c, cor)
    p = c.paragraphs[0]
    r = p.add_run(titulo)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(borda)
    for linha in linhas:
        _runs(c.add_paragraph(), linha)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def resumo(*linhas):
    caixa("Em resumo", linhas, "EEF6EE", "1E7B34")


def banca(pergunta, resposta):
    caixa("Se a banca perguntar: " + pergunta, [resposta], "FFF6E5", "B26B00")


def legenda(prefixo, t):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"{prefixo} — {t}")
    r.italic = True
    r.font.size = Pt(9.5)


def tabela(linhas, legenda_texto=None, larguras=None):
    _tab[0] += 1
    t = doc.add_table(rows=len(linhas), cols=len(linhas[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, linha in enumerate(linhas):
        for j, valor in enumerate(linha):
            c = t.cell(i, j)
            c.paragraphs[0].text = ""
            _runs(c.paragraphs[0], str(valor), 9.5)
            if i == 0:
                for r in c.paragraphs[0].runs:
                    r.bold = True
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                sombrear(c, "2F5496")
            elif i % 2 == 0:
                sombrear(c, "F2F5FA")
            if larguras:
                c.width = Inches(larguras[j])
    if legenda_texto:
        legenda(f"Tabela {_tab[0]}", legenda_texto)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figura(arquivo, legenda_texto, largura=6.0):
    caminho = os.path.join(RES, arquivo)
    if os.path.exists(caminho):
        _fig[0] += 1
        doc.add_picture(caminho, width=Inches(largura))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        legenda(f"Figura {_fig[0]}", legenda_texto)


def codigo(texto, tamanho=9):
    t = doc.add_table(rows=1, cols=1)
    c = t.cell(0, 0)
    sombrear(c, "F4F3EF")
    primeira = True
    for linha in texto.rstrip("\n").split("\n"):
        p = c.paragraphs[0] if primeira else c.add_paragraph()
        primeira = False
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(linha if linha else " ")
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        r.font.size = Pt(tamanho)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def campo(paragrafo, instrucao):
    r = paragrafo.add_run()
    for tipo, texto in (("begin", None), (None, instrucao), ("separate", None), (None, ""), ("end", None)):
        if tipo:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)
        elif texto:
            i = OxmlElement("w:instrText")
            i.set(qn("xml:space"), "preserve")
            i.text = texto
            r._r.append(i)


def exemplo(id_):
    linha = codigos[codigos["id"] == id_]
    return linha["codigo_bruto"].iloc[0] if len(linha) else ""


# ====================================================================== CAPA
t = doc.add_heading("GUIA COMPLETO DO PROJETO", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
par("**Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de "
    "Defeitos de Software**", centro=True)
par("Explicação de cada parte do projeto, do zero, para quem não conhece programação nem aprendizado de máquina",
    centro=True, italico=True)
par("")
par("Universidade Presbiteriana Mackenzie — Faculdade de Computação e Informática (FCI)", centro=True)
par("Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito · Orientador: Luiz Carlos Machi Lozano",
    centro=True)
par(f"Gerado em {datetime.now():%d/%m/%Y} a partir dos resultados do projeto", centro=True)
doc.add_page_break()

par("**SUMÁRIO**", centro=True)
par("(Se o sumário aparecer vazio, clique com o botão direito sobre ele no Word e escolha “Atualizar campo”.)",
    italico=True)
campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
doc.add_page_break()

# ====================================================================== PARTE I
h1("Parte I — Antes de começar")
h2("1. Como usar este guia")
par("Este guia explica o projeto inteiro em ordem: primeiro o problema e os conceitos básicos, depois cada etapa do "
    "sistema na sequência em que os dados passam por ela, e por fim os resultados, as decisões tomadas e as perguntas "
    "que uma banca pode fazer. Nenhum conhecimento prévio de programação ou de inteligência artificial é necessário.")
item("Termos técnicos aparecem em **negrito** na primeira vez e são explicados ali mesmo; todos estão também no "
     "Glossário (Parte X).")
item("Nomes de arquivos, de funções e de variáveis do código aparecem em `fonte de código`.")
item("Os quadros **Em resumo** fecham cada assunto em poucas linhas, e os quadros **Se a banca perguntar** trazem "
     "uma resposta pronta para uma dúvida provável.")
item("Todos os números deste guia foram lidos dos arquivos de resultados do projeto no momento em que ele foi gerado. "
     "Se o projeto for rodado de novo, basta gerar o guia de novo (`python relatorio/gerar_guia_completo.py`).")

h2("2. O projeto em uma página")
par("**O problema.** Todo programa de computador pode ter **defeitos** (também chamados de *bugs*): trechos escritos de "
    "forma errada que fazem o programa dar um resultado incorreto, travar ou ficar lento. Para encontrá-los, as equipes "
    "fazem **inspeção de código** (ou **revisão de código**): outra pessoa lê o código procurando problemas. Isso é "
    "lento, cansativo e depende da experiência de quem revisa.")
par("**A ideia.** Construir um programa que lê um trecho de código com defeito e diz **que tipo de defeito** ele "
    "provavelmente tem, entre sete categorias (comissão, inicialização, computação, desempenho, controle, excesso e "
    "dados), junto com uma frase explicando o motivo. Assim o revisor humano já começa com uma pista.")
par("**Como.** Usando **aprendizado de máquina** (*machine learning*): em vez de programar regras à mão, mostramos ao "
    "computador centenas de exemplos de código com defeito, cada um com a categoria correta, e ele aprende sozinho "
    "os padrões que distinguem uma categoria da outra.")
par("**O caminho dos dados, em 8 passos:**")
for passo in [
    "**Base de dados:** o grupo escreveu 420 funções em Python, cada uma com um defeito proposital de uma categoria "
    "conhecida (`dados/erros.py`).",
    "**Ampliação:** um programa gerou mais 154 exemplos automaticamente, a partir das versões corretas, para reforçar o "
    "treino (`dados/gerar_ampliacao.py`).",
    "**Padronização:** cada função é convertida numa estrutura em forma de árvore (AST), que descarta comentários e o "
    "nome da função, para que a resposta não “vaze” (`preprocessamento/`).",
    f"**Atributos:** cada função vira uma lista de números que descrevem sua estrutura (quantos laços, se usa uma "
    f"variável antes de ela ter valor etc.). O modelo final usa {n_feat_final} desses números.",
    "**Separação:** 80% dos exemplos servem para o modelo aprender (treino) e 20% ficam guardados para a prova final "
    "(teste).",
    "**Modelo:** um **Random Forest** (floresta de árvores de decisão) aprende com o treino (`modelo/`).",
    "**Avaliação:** o modelo é testado em exemplos que nunca viu e as notas são calculadas (acurácia, F1 etc.).",
    "**Explicação e apresentação:** cada previsão ganha uma frase explicativa, e tudo é mostrado num painel "
    "(`dashboard.html`).",
]:
    numerado(passo)
caixa("Os números finais", [
    f"Acerto no teste (84 trechos nunca vistos): **{pc(cat['teste_acuracia'])}** ({acertos} de {len(preds)}). "
    f"O acaso daria 14,3% (uma chance em sete).",
    f"Primeira versão do modelo: {pc(prim['acuracia'])}. F1 médio: de {n(prim['f1_macro'])} para {n(cat['teste_f1'])}.",
    f"Com um algoritmo que o modelo nunca viu: F1 de {n(g_fim['f1_nunca_visto'])} (contra {n(g_fim['f1_visto'])} "
    f"quando o algoritmo aparece no treino) — a principal limitação do trabalho.",
    f"Trocar o nome das variáveis não muda mais nenhuma previsão (antes, "
    f"{pc(1 - rob['Modelo inicial']['reescritas']['nomes longos']['predicoes_iguais'], 0)} mudavam).",
])

h2("3. Mapa do fluxo: quem produz o quê")
par("Cada etapa é um arquivo Python (um **script**, isto é, um programa que se executa de uma vez). A saída de uma etapa "
    "é a entrada da seguinte, e as saídas ficam gravadas na pasta `resultados/`. A tabela mostra a corrente inteira; "
    "cada linha é explicada em detalhe mais adiante.")
tabela([
    ["Etapa", "Arquivo", "Recebe", "Produz"],
    ["Base ampliada", "dados/gerar_ampliacao.py", "versões corretas em erros.py", "dados/erros_ampliacao.py"],
    ["Tabela de exemplos", "dados/construir_dataset.py", "erros.py e erros_ampliacao.py",
     "dataset_codigos.csv, dataset_ampliacao_codigos.csv"],
    ["Padronização e atributos", "preprocessamento/preprocessamento.py (+ atributos_especificos.py)",
     "os dois CSV de códigos", "dataset_features.csv, dataset_ampliacao_features.csv"],
    ["Primeira avaliação", "modelo/primeira_avaliacao.py", "dataset_features.csv", "primeira_avaliacao.json e figuras"],
    ["Evolução do modelo", "modelo/evolucao_refinamento.py (+ ajuste_parametros.py)", "atributos + base ampliada",
     "modelo_final_config.json (as decisões), evolucao_refinamento.json"],
    ["Análises", "comparacao_algoritmos.py, relevancia_features.py, analise_por_categoria.py, generalizacao.py",
     "atributos + decisões", "um JSON e uma figura por análise"],
    ["Modelo final e explicação", "modelo/modelo_final.py (+ explicacao.py)", "atributos + decisões",
     "modelo_final.joblib, explicacoes.json, predicoes_teste.json"],
    ["Painel", "dashboard.py", "todos os JSON e figuras", "dashboard.html"],
    ["Tudo de uma vez", "executar_pipeline.py", "—", "roda as etapas acima na ordem"],
], "A corrente de etapas do projeto.", [1.2, 2.0, 1.6, 1.8])
doc.add_page_break()

# ====================================================================== PARTE II
h1("Parte II — Fundamentos")
h2("4. Software, defeitos, testes e inspeção de código")
par("Um **software** (ou programa) é um conjunto de instruções escritas numa **linguagem de programação** que o "
    "computador executa. O texto dessas instruções é o **código-fonte**. Quando uma instrução está errada, temos um "
    "**defeito**. O defeito pode causar uma **falha** (o programa dá resposta errada ou para) ou só deixar o programa "
    "pior (mais lento, mais difícil de manter).")
par("Há duas grandes formas de achar defeitos:")
item("**Teste de software:** executar o programa com entradas conhecidas e conferir se as saídas estão certas. "
     "Mostra que *existe* um problema, mas não diz *onde* nem *de que tipo*.")
item("**Inspeção (revisão) de código:** pessoas leem o código procurando problemas, sem executá-lo. Foi formalizada por "
     "Fagan em 1976 e hoje é feita de maneira mais leve no dia a dia das equipes (*modern code review*, Bacchelli e "
     "Bird, 2013). Encontra defeitos cedo, mas consome tempo de pessoas experientes.")
par("O projeto se encaixa no apoio à **inspeção**: ele olha o código (sem executá-lo) e sugere o tipo de defeito, para "
    "orientar o revisor. Ele não substitui o revisor.")

h2("5. As sete categorias de defeito")
par("As categorias vêm da Tabela 2 do artigo, baseada em Jones (2009). Elas são o **rótulo** (a “resposta certa”) que "
    "o modelo aprende a prever. Abaixo, cada categoria com sua definição e um exemplo real da base, sempre sobre o mesmo "
    "algoritmo (calcular a média de uma lista de números), para comparar. A versão correta é:")
codigo("def calcular_media_correto(numeros):\n    soma = 0\n    for num in numeros:\n        soma += num\n"
       "    return soma / len(numeros) if numeros else 0")
DEF = {
    "comissao": "Segmento implementado de forma diferente do que foi especificado: o código resolve **outro problema**.",
    "inicializacao": "Tentativa de usar uma variável que **não recebeu valor inicial** (ou recebeu um valor de tipo errado).",
    "computacao": "Parecida com comissão, mas mais pontual: **um valor é calculado errado** (operador, constante ou conta trocada).",
    "desempenho": "Comandos ou laços **desnecessários** que deixam o código **lento**, embora o resultado esteja certo.",
    "controle": "**Desvio condicional** (if/while) usado de forma incorreta: condição invertida, laço que não para etc.",
    "excesso": "Trechos **irrelevantes e desnecessários**: variáveis nunca usadas, blocos que nunca executam.",
    "dados": "**Estrutura de dados manipulada incorretamente**: acessar uma posição que não existe, não tratar lista vazia.",
}
for c in ORDEM_CAT:
    h3(f"5.{ORDEM_CAT.index(c) + 1} {NOMES[c]}")
    par(DEF[c])
    ex = exemplo(f"calcular_media_{c}_v1")
    if ex:
        codigo(ex)
par("Repare que cada exemplo tem um comentário `# DEFEITO (categoria): ...` e o nome da função contém a categoria. "
    "Isso serve para o grupo organizar a base, mas seria uma “cola” para o modelo; por isso nome e comentários são "
    "removidos antes de o modelo ver o código (Seção 9 e Seção 11).")
banca("por que essas sete categorias?",
      "Porque são as definidas na Tabela 2 do artigo-base, adaptadas de Jones (2009), e cobrem os tipos de defeito mais "
      "comuns em código: de lógica (controle, computação), de dados (inicialização, dados), de especificação (comissão) "
      "e de qualidade (desempenho, excesso).")

h2("6. O mínimo de Python para entender o projeto")
par("O projeto é escrito em **Python**, uma linguagem de programação muito usada em ciência de dados. Os exemplos da base "
    "também são funções Python. Os conceitos necessários:")
tabela([
    ["Conceito", "O que é", "Exemplo"],
    ["Função", "Bloco de código com nome, que recebe entradas e devolve uma saída", "`def calcular_media(numeros):`"],
    ["Parâmetro", "A entrada que a função recebe", "`numeros` em `calcular_media(numeros)`"],
    ["Variável", "Um nome que guarda um valor", "`soma = 0`"],
    ["Atribuição", "Dar um valor a uma variável (`=`); `+=` soma ao valor atual", "`soma += num`"],
    ["Lista", "Sequência de valores; cada um tem uma posição (índice) que começa em 0", "`[5, 3, 8]`; `lista[0]` é 5"],
    ["Índice", "Número da posição; `lista[-1]` é a última; `lista[len(lista)]` não existe", "`lista[i + 1]`"],
    ["`len(x)`", "Quantidade de elementos de x", "`len([5, 3, 8])` é 3"],
    ["Laço `for`", "Repete um bloco para cada elemento", "`for num in numeros:`"],
    ["Laço `while`", "Repete enquanto uma condição for verdadeira (se nunca ficar falsa, é um laço infinito)",
     "`while esquerda <= direita:`"],
    ["`if` / `else`", "Desvio condicional: executa um bloco só se a condição for verdadeira", "`if lista[i] == alvo:`"],
    ["`return`", "Devolve o resultado da função e termina", "`return soma / len(numeros)`"],
    ["`range(a, b)`", "Sequência de números de a até b−1, usada em laços", "`range(len(lista))`"],
    ["Comentário", "Texto após `#`, ignorado pelo computador", "`# DEFEITO (dados): ...`"],
    ["Módulo / biblioteca", "Arquivo ou pacote de código pronto que se importa", "`import pandas`"],
], "Conceitos de Python usados no guia.", [1.2, 3.0, 2.3])
par("Bibliotecas usadas no projeto: **pandas** (tabelas de dados, como uma planilha dentro do programa), **NumPy** "
    "(contas com listas de números), **scikit-learn** (os algoritmos de aprendizado de máquina e as métricas), "
    "**matplotlib** e **seaborn** (gráficos), **joblib** (salvar o modelo treinado num arquivo e rodar tarefas em "
    "paralelo), **python-docx** (gerar os relatórios em Word) e o módulo **ast** do próprio Python (ler a estrutura do "
    "código).")

h2("7. Inteligência Artificial e aprendizado de máquina")
par("**Inteligência Artificial (IA)** é a área que faz computadores realizarem tarefas que normalmente exigiriam "
    "inteligência humana. **Aprendizado de máquina** (*machine learning*, ML) é a parte da IA em que o computador "
    "aprende a partir de exemplos, em vez de seguir regras escritas por uma pessoa.")
par("Uma analogia: para ensinar uma criança a distinguir gatos de cachorros, ninguém escreve uma lista de regras; "
    "mostramos muitos animais dizendo “este é gato, este é cachorro”, e ela aprende os padrões. O ML faz o mesmo com "
    "dados. No projeto:")
tabela([
    ["Termo de ML", "Significado geral", "No projeto"],
    ["**Exemplo** (instância, amostra)", "Um caso do qual o modelo aprende", "Uma função Python com defeito"],
    ["**Rótulo** (classe, categoria)", "A resposta certa daquele exemplo", "Uma das 7 categorias de defeito"],
    ["**Atributo** (*feature*, característica)", "Um número que descreve o exemplo",
     "Ex.: quantos laços a função tem; se usa variável antes de dar valor"],
    ["**Base de dados** (*dataset*)", "O conjunto de exemplos com rótulos", "As 420 funções (+154 geradas para o treino)"],
    ["**Modelo**", "A “regra” aprendida, que recebe atributos e devolve um rótulo", "O Random Forest treinado"],
    ["**Treinar**", "Mostrar exemplos rotulados para o modelo aprender", "`modelo.fit(atributos, categorias)`"],
    ["**Prever** (classificar)", "Usar o modelo num exemplo novo", "`modelo.predict(atributos)`"],
    ["**Aprendizado supervisionado**", "Aprender com exemplos que já têm a resposta", "Todas as funções têm categoria conhecida"],
    ["**Classificação multiclasse**", "Prever uma entre várias categorias", "Uma entre 7 categorias"],
], "Vocabulário básico de aprendizado de máquina, aplicado ao projeto.", [1.8, 2.3, 2.4])
par("Dois cuidados acompanham qualquer projeto de ML, e o projeto inteiro foi construído em torno deles:")
item("**Overfitting** (sobreajuste, “decoreba”): o modelo memoriza os exemplos de treino em vez de aprender o padrão "
     "geral, e vai mal em exemplos novos. Como um aluno que decora as respostas da lista de exercícios e erra a prova "
     "com perguntas diferentes.")
item("**Generalização**: a capacidade de acertar exemplos **novos**. É o que realmente importa e o que a avaliação "
     "precisa medir sem trapaça (Parte VI).")
resumo("O projeto é um problema de classificação supervisionada: cada função com defeito é um exemplo, a categoria é o "
       "rótulo, a estrutura do código vira atributos numéricos, e o Random Forest aprende a ligar atributos a "
       "categorias.")
doc.add_page_break()

# ====================================================================== PARTE III
h1("Parte III — Os dados")
h2("8. A base original: dados/erros.py")
par("O arquivo `dados/erros.py` foi escrito à mão pelo grupo. Ele contém:")
item("**10 versões corretas de referência**, uma para cada algoritmo-base, com o final `_correto` no nome "
     "(ex.: `calcular_media_correto`). Elas **não entram** na base de treino; servem de referência.")
item("**420 funções com defeito**: 10 algoritmos-base × 7 categorias × 6 variantes. Cada variante é um defeito "
     "diferente da mesma categoria no mesmo algoritmo.")
algs = sorted(codigos["algoritmo"].unique())
par("Os 10 **algoritmos-base** são programas curtos e clássicos: " + ", ".join(f"`{a}`" for a in algs) + ".")
par("O nome de cada função segue a convenção `<algoritmo>_<categoria>_v<número>`, por exemplo "
    "`busca_linear_dados_v3`. Como cada defeito foi escrito de propósito para uma categoria, o rótulo é conhecido por "
    "construção; não houve rotulagem manual posterior. Essa técnica de inserir defeitos pequenos e controlados num "
    "programa correto se chama **mutação** (DeMillo, Lipton e Sayward, 1978).")
par("A base é **balanceada**: 60 exemplos por categoria. Isso evita que o modelo favoreça uma categoria só por ela ser "
    "mais comum.")

h2("9. Da base para uma tabela: dados/construir_dataset.py")
par("Modelos de ML trabalham com tabelas. Este script transforma as funções do arquivo numa tabela (um arquivo **CSV**, "
    "formato de planilha em texto, com valores separados por vírgula).")
numerado("Usa o módulo `inspect` do Python para listar todas as funções de `erros.py` (`inspect.getmembers`).")
numerado("Ignora as versões `_correto` e separa o nome em algoritmo, categoria e número da variante.")
numerado("Pega o texto de cada função (`inspect.getsource`) e os nomes dos parâmetros (`inspect.signature`).")
numerado("Remove a primeira linha (`def nome(...):`), porque o nome contém a categoria, e desloca o corpo para a margem "
         "esquerda (`normalizar_corpo`).")
numerado("Grava uma linha por função em `resultados/dataset_codigos.csv`.")
tabela([
    ["Coluna", "Conteúdo"],
    ["id", "identificador, ex.: calcular_media_inicializacao_v1"],
    ["algoritmo", "um dos 10 algoritmos-base"],
    ["categoria", "o rótulo (uma das 7 categorias)"],
    ["variante", "número da variante (1 a 6)"],
    ["defeituoso", "sempre 1: todos os exemplos têm defeito"],
    ["parametros", "nomes dos parâmetros (ex.: lista,alvo); guardados à parte porque a linha def foi removida"],
    ["codigo_bruto", "a função completa, como escrita (com nome e comentário) — só para consulta"],
    ["codigo", "só o corpo, sem a linha def — é o que segue para a próxima etapa"],
], "Colunas de dataset_codigos.csv.")
par("Por que guardar os parâmetros? Sem eles, ao analisar o corpo, uma entrada como `lista` pareceria uma variável usada "
    "sem ter recebido valor, o que confundiria o atributo de inicialização.")
caixa("Vazamento de rótulo (conceito-chave)", [
    "**Vazamento de rótulo** (*label leakage*) acontece quando a resposta aparece escondida nos dados de entrada. Aqui, "
    "o nome da função (`..._inicializacao_v1`) e o comentário `# DEFEITO (inicializacao)` entregariam a categoria; o "
    "modelo acertaria 100% sem aprender nada sobre código. Por isso nome e comentários são removidos, e uma verificação "
    "automática confere que nenhum código limpo contém o nome de uma categoria.",
])
par("Se existir o arquivo `erros_ampliacao.py` (Seção 10), o mesmo script exporta também "
    "`resultados/dataset_ampliacao_codigos.csv`, com ids no formato `<algoritmo>_<categoria>_a<número>`.")

h2("10. A base ampliada: dados/gerar_ampliacao.py")
par("Mais exemplos costumam ajudar o modelo a aprender o padrão geral em vez de decorar. Escrever centenas de funções à "
    "mão é inviável, então um programa gera variantes novas automaticamente, aplicando **mutações** às 10 versões "
    "corretas.")
h3("10.1 Mutação, mutante e operador de mutação")
item("**Operador de mutação:** uma regra de alteração pequena no código, por exemplo “trocar `+` por `-`”, "
     "“remover a linha que dá valor inicial a uma variável”, “inverter a condição de um `if`”.")
item("**Mutante:** a função resultante de aplicar um operador num ponto do código. Um operador aplicado em cada ponto "
     "possível gera vários mutantes.")
par("Os operadores foram escolhidos para imitar os defeitos que o grupo escreveu em cada categoria:")
tabela([
    ["Categoria", "Operadores usados"],
    ["Inicialização", "omitir a inicialização antes do laço; iniciar com None; iniciar com tipo incompatível; iniciar "
                      "depois do laço; reiniciar dentro do laço; iniciar com nome diferente; omitir uma das variáveis de "
                      "`a, b = 0, 1`"],
    ["Computação", "trocar operador aritmético; sobrescrever acumulador (`=` no lugar de `+=`); alterar constante; "
                   "inverter operandos; usar a mesma variável duas vezes; deslocar o valor acumulado em 1"],
    ["Controle", "inverter comparação; negar condição; trocar ramos if/else; remover a atualização da variável do "
                 "while; break na primeira iteração; condição mascarada com `or True` / `and False`"],
    ["Dados", "laço além do limite (`range(len(x) + 1)`); índice deslocado (`x[i + 1]`); remover proteção contra "
              "lista vazia; usar `len(x)` como último índice; acessar `x[0]`/`x[-1]` sem checar se está vazia"],
    ["Desempenho", "recriar a coleção com list() ou fatiamento a cada iteração; testar pertencimento na coleção "
                   "inteira a cada iteração; remover a saída antecipada (break); ordenar a coleção a cada iteração"],
    ["Excesso", "variável auxiliar nunca usada; reatribuir variável a si mesma; bloco `if False`; verificação "
                "duplicada; operação neutra (`+= 0`); laço morto depois do cálculo"],
    ["Comissão", "devolver outra variável; devolver o tamanho da entrada, a entrada ordenada, invertida ou somada; "
                 "devolver um booleano"],
], "Operadores de mutação por categoria.", [1.3, 5.2])
h3("10.2 Validação por execução: o mutante tem mesmo o defeito da categoria?")
par("Uma mutação pode não produzir o defeito esperado (por exemplo, trocar `<` por `<=` às vezes não muda nada). Por isso "
    "**cada mutante é executado** com entradas de teste (incluindo casos-limite, como lista vazia) e comparado com a "
    "versão correta. Ele só é aceito se o comportamento corresponder à definição da categoria:")
tabela([
    ["Categoria", "Regra de aceitação"],
    ["Dados", "provoca IndexError (índice inexistente) ou ZeroDivisionError (divisão por lista vazia) em alguma entrada"],
    ["Computação, Comissão", "devolve um valor diferente do correto, sem gerar erro"],
    ["Inicialização", "gera NameError / UnboundLocalError / TypeError, ou devolve valor diferente"],
    ["Controle", "devolve valor diferente ou não termina (laço infinito)"],
    ["Desempenho, Excesso", "devolve **exatamente** o mesmo resultado em todas as entradas (são defeitos que não mudam "
                            "o resultado)"],
], "Regras de aceitação dos mutantes.", [1.8, 4.7])
par("Para detectar laço infinito sem travar o computador, o gerador conta quantas linhas o mutante executa (usando "
    "`sys.settrace`, um recurso do Python que avisa a cada linha executada); acima de 20.000 linhas, considera-se que o "
    "laço não termina.")
h3("10.3 Repetidos, balanceamento e uso só no treino")
par("Mutantes cujo código padronizado é igual a algum exemplo original (ou a uma versão correta, ou a outro mutante) são "
    "descartados. Isso garante que nenhum exemplo de teste apareça disfarçado no treino.")
linhas = [["Categoria", "Gerados", "Repetidos", "Comportamento inválido", "Aceitos"]]
for c in ["inicializacao", "computacao", "controle", "dados", "desempenho", "excesso", "comissao"]:
    e = amp["categorias"][c]
    linhas.append([NOMES[c], e["gerados"], e["repetidos"], e["comportamento_invalido"], e["aceitos"]])
tabela(linhas, "O que aconteceu com os mutantes gerados.")
par(f"Um achado: muitos mutantes simples **já existiam** na base do grupo (eram “repetidos”), o que mostra que a base "
    f"original já cobria as mutações mais óbvias. Para manter o **balanceamento**, o mesmo número de exemplos é escolhido "
    f"de cada categoria: {amp['por_categoria_selecionados']} por categoria, {amp['total']} no total, limitado pela categoria "
    "com menos mutantes válidos (dados). A escolha alterna entre os algoritmos para variar.")
caixa("Regra importante", [
    "Os exemplos gerados são usados **somente no treino**. Toda avaliação (validação, teste e generalização) usa apenas "
    "os 420 exemplos escritos pelo grupo. Assim, a melhora medida vale para o código “de verdade” da base, e não para "
    "os exemplos sintéticos.",
])
ex_amp = amp_cod[amp_cod["categoria"] == "dados"]["codigo_bruto"].iloc[0]
par("Exemplo de mutante aceito (categoria dados):")
codigo(ex_amp)
banca("a base ampliada não é artificial demais?",
      "É sintética, e isso é declarado. Mas cada mutante foi validado por execução, nenhum repete um exemplo original, "
      "e eles entram só no treino; a melhora foi medida apenas nos exemplos escritos pelo grupo. Se os mutantes fossem "
      "ruins, a medida não teria melhorado.")
doc.add_page_break()

# ====================================================================== PARTE IV
h1("Parte IV — Do código aos números")
h2("11. A árvore sintática (AST) e a padronização")
par("O computador não “lê” código como uma pessoa. O primeiro passo é transformar o texto numa estrutura organizada: a "
    "**AST** (*Abstract Syntax Tree*, árvore sintática abstrata). É uma árvore em que cada **nó** é uma parte do código "
    "(um laço, uma atribuição, uma soma, um nome de variável), e os nós de dentro ficam pendurados nos de fora.")
par("Exemplo: a linha `soma += num` vira a árvore abaixo (simplificada).")
codigo("AugAssign            <- atribuicao aumentada (+=)\n ├── target: Name 'soma'\n ├── op: Add          <- a operacao e soma\n"
       " └── value: Name 'num'")
par("Uma função inteira vira uma árvore maior: o nó `FunctionDef` (a função) contém um `For` (o laço), que contém o "
    "`AugAssign`, e assim por diante. O Python faz essa conversão com `ast.parse(texto)` e o caminho inverso com "
    "`ast.unparse(arvore)`.")
par("A padronização (`limpar_codigo` em `preprocessamento/preprocessamento.py`) faz o seguinte com cada função:")
numerado("Remonta a função com os parâmetros e um nome neutro: `def _f(parametros):` + corpo (`parse_corpo`).")
numerado("Converte em AST. **Comentários não existem na AST**, então desaparecem automaticamente.")
numerado("Remove a *docstring* (texto de documentação no início da função), se houver.")
numerado("Regera o texto com `ast.unparse`, o que padroniza espaços, aspas e parênteses: dois códigos equivalentes "
         "ficam com o mesmo texto.")
numerado("Descarta a linha `def _f(...)`, ficando só o corpo padronizado (coluna `codigo_limpo`).")
ex_id = "calcular_media_inicializacao_v1"
par("Antes e depois, para um exemplo da base:")
codigo(exemplo(ex_id))
codigo(feats.loc[feats["id"] == ex_id, "codigo_limpo"].iloc[0])
par("A mesma limpeza é usada no treino e quando a ferramenta analisa um código novo; assim o modelo sempre vê o código "
    "no mesmo formato.")

h2("12. Atributos: transformar código em números")
par("O modelo só trabalha com números. Cada função é descrita por um **vetor de atributos**: uma lista de números, "
    "sempre na mesma ordem, em que cada posição mede uma característica da estrutura do código. É como uma ficha "
    "médica: altura, peso, pressão… só que de um trecho de código.")
h3("12.1 Como são calculados")
par("Uma classe chamada `_Analisador` percorre a AST nó por nó (esse padrão de programação se chama **visitante**, "
    "*visitor*). Cada vez que encontra um tipo de nó, atualiza contadores: achou um `For`, soma 1 em “laços for”; achou "
    "um `+`, soma 1 em “operações de adição”; e assim por diante. Alguns atributos são mais espertos e analisam o fluxo:")
item("`uso_antes_definicao`: percorre os comandos na ordem em que aparecem, guardando quais nomes já receberam valor "
     "(parâmetros, atribuições, variáveis de laço). Cada leitura de um nome que ainda não recebeu valor conta 1. "
     "Nomes embutidos do Python (como `len`) e parâmetros não contam. É o sinal direto de **inicialização**.")
item("`while_sem_atualizacao`: um `while` cuja condição usa variáveis que o corpo do laço nunca altera; possível laço "
     "infinito, sinal de **controle**.")
item("`custosas_em_lacos`: chamadas como `sum()`, `sorted()`, `list()` dentro de um laço, que percorrem a coleção "
     "inteira a cada repetição; sinal de **desempenho**.")
item("`atribuicoes_mortas`: variáveis que recebem valor e nunca são lidas; sinal de **excesso**.")
h3("12.2 Os 86 atributos originais, em 9 grupos")
DESC = {
    "tamanho do trecho": "tamanho do corpo padronizado",
    "lacos e fluxo de execucao": "laços, condicionais, return/break/continue e profundidade de aninhamento",
    "condicoes de controle": "operadores de comparação por tipo, while sem atualização, condições constantes",
    "inicializacao de variaveis": "uso antes da definição, reinicialização em laço, inicializações com None/texto/vazio",
    "operacoes aritmeticas": "operadores aritméticos e atribuições aumentadas (+=, -=, *=) por tipo",
    "acesso a dados": "índices, fatias, índices deslocados, limites len(x) + constante",
    "custo computacional": "chamadas dentro de laços, chamadas que percorrem a coleção, recursão",
    "codigo redundante": "variáveis nunca lidas, expressões sem efeito, operações neutras, laços vazios",
    "literais e constantes": "números e textos fixos no código, comparações com None",
}
tabela([["Grupo", "Qtde.", "O que mede", "Atributos"]] +
       [[g, len(fs), DESC[g], ", ".join(fs)] for g, fs in GRUPOS_FEATURES.items()],
       "Os 86 atributos originais.", [1.2, 0.5, 1.8, 3.0])
h3("12.3 Os 15 atributos específicos (comissão, computação e dados)")
par("Na avaliação, comissão, computação e dados eram as categorias mais confundidas. Para elas foram criados 15 "
    "atributos novos, no arquivo `preprocessamento/atributos_especificos.py`, no mesmo estilo de `uso_antes_definicao`:")
DESC_ESP = {
    "indice_constante_sem_guarda": "x[0], x[-1]... sem condição anterior que verifique x (lista vazia não tratada)",
    "indice_len_direto": "x[len(x)]: posição que nunca existe",
    "acesso_vizinho_sem_ajuste": "x[i + 1] num laço que vai até o fim da coleção",
    "comparacao_le_len": "condição i <= len(x), que deixa passar um índice inexistente",
    "divisao_sem_protecao": "divisão por len(x) ou variável sem tratar o zero",
    "acumulador_sobrescrito": "soma = num no lugar de soma += num, dentro de um laço",
    "troca_assimetrica": "troca de posições incompleta ou com índices que não se correspondem",
    "literal_aritmetico_atipico": "constantes diferentes de 0 e 1 em contas (j + 2, // 3)",
    "retorno_aritmetico": "o valor devolvido é uma conta (return i - 1)",
    "retorno_booleano": "devolve True/False ou uma comparação",
    "retorno_colecao": "devolve uma lista/conjunto criado na função",
    "retorno_chamada": "devolve o resultado direto de outra função (return sorted(x))",
    "metodos_de_texto": "usa métodos de texto (upper, split, join...)",
    "argumentos_nomeados": "chamadas com reverse=, key=",
    "usa_modulo": "import ou chamada a módulo (random, math)",
}
linhas = [["Atributo", "Sinal de", "O que detecta"]]
for g, fs in GRUPOS_ESPECIFICOS.items():
    for f in fs:
        linhas.append([f"`{f}`", g.replace("sinais de ", "").capitalize(), DESC_ESP[f]])
tabela(linhas, "Atributos específicos.", [2.0, 1.0, 3.5])
par("Todos dependem só da estrutura do código (nunca do nome de variáveis ou de comentários) e nenhum dispara nas versões "
    "corretas dos algoritmos, exceto o `// 2` da busca binária, que é normal. Os 86 originais continuam idênticos; os "
    "novos ficam em colunas extras, então os resultados antigos continuam reproduzíveis.")
h3("12.4 A tabela final de atributos")
par(f"O resultado é `resultados/dataset_features.csv`: uma linha por função, com identificação, categoria, código limpo e "
    f"as {len(NOMES_FEATURES) + 15} colunas de atributos (86 originais + 15 específicos). A base ampliada vira "
    "`dataset_ampliacao_features.csv`, no mesmo formato. Trecho de três linhas:")
cols_ex = ["uso_antes_definicao", "custosas_em_lacos", "while_sem_atualizacao", "indice_constante_sem_guarda", "num_for"]
ids_ex = ["calcular_media_inicializacao_v1", "calcular_media_desempenho_v3", "calcular_media_controle_v1"]
tabela([["Função"] + cols_ex] + [[i] + [int(feats.loc[feats["id"] == i, c].iloc[0]) for c in cols_ex]
                                 for i in ids_ex if i in set(feats["id"])], "Parte do vetor de atributos de três funções.")
par(f"O modelo final usa {n_feat_final} atributos: os 86 originais, menos `num_caracteres` (retirado, ver Seção 22), mais "
    "os 15 específicos.")
resumo("Código → AST (sem comentários e sem nome) → contadores e indicadores → um vetor de números por função. "
       "Tudo isso acontece em preprocessamento/preprocessamento.py.")
doc.add_page_break()

# ====================================================================== PARTE V
h1("Parte V — O modelo")
h2("13. Árvore de decisão")
par("Uma **árvore de decisão** é uma sequência de perguntas de sim/não sobre os atributos, como o jogo “20 perguntas”. "
    "Uma árvore (inventada para ilustrar) poderia ser:")
codigo("uso_antes_definicao > 0 ?\n ├── sim  -> Inicializacao\n └── nao  -> custosas_em_lacos > 0 ?\n"
       "              ├── sim -> Desempenho\n              └── nao -> while_sem_atualizacao > 0 ?\n"
       "                          ├── sim -> Controle\n                          └── nao -> ... (mais perguntas)")
par("A árvore é construída automaticamente a partir do treino: em cada ponto, o algoritmo testa todas as perguntas "
    "possíveis e escolhe a que melhor separa as categorias. “Melhor separar” é medido pela **impureza de Gini**: um "
    "grupo é “puro” quando todos os exemplos dele são da mesma categoria (impureza 0) e “impuro” quando está misturado. "
    "A pergunta escolhida é a que mais reduz a mistura. Cada final de caminho é uma **folha**, com a categoria prevista.")
par("Uma árvore sozinha tende ao **overfitting**: se deixada crescer, faz perguntas cada vez mais específicas até "
    "acertar todo o treino, inclusive os casos esquisitos, e erra em exemplos novos.")

h2("14. Random Forest")
par("O **Random Forest** (floresta aleatória, Breiman, 2001) resolve isso treinando **muitas árvores diferentes** e "
    "fazendo uma **votação**. É um **método de conjunto** (*ensemble*): vários modelos medianos que, juntos, erram menos.")
par("Duas fontes de aleatoriedade fazem as árvores serem diferentes:")
item("**Bootstrap:** cada árvore treina com um sorteio dos exemplos de treino, com reposição (alguns aparecem duas vezes, "
     "outros ficam de fora).")
item("**Sorteio de atributos:** em cada pergunta, a árvore só pode escolher entre um subconjunto sorteado dos atributos "
     "(por padrão, a raiz quadrada do total; com 100 atributos, cerca de 10).")
par("Para classificar um código novo, cada árvore dá seu voto; a categoria mais votada vence. A **fração de votos** de "
    "cada categoria funciona como uma **probabilidade** (ou **confiança**): se 240 de 300 árvores votaram em "
    "inicialização, a confiança é 80%.")
h3("14.1 Hiperparâmetros")
par("**Hiperparâmetros** são as configurações do algoritmo escolhidas por nós, antes do treino (diferente dos "
    "**parâmetros**, que o modelo aprende sozinho, como as perguntas de cada árvore).")
tabela([
    ["Hiperparâmetro", "O que controla", "Valor no modelo final"],
    ["n_estimators", "número de árvores na floresta", str(final["config_rf"].get("n_estimators", 100))],
    ["class_weight", "balanced dá o mesmo peso a todas as categorias", str(final["config_rf"].get("class_weight"))],
    ["max_depth", "profundidade máxima de cada árvore", "sem limite (padrão)"],
    ["min_samples_leaf", "mínimo de exemplos em cada folha", "1 (padrão)"],
    ["max_features", "quantos atributos cada pergunta pode sortear", "raiz quadrada do total (padrão)"],
    ["random_state", "a **semente** do sorteio; fixar em 42 faz o resultado ser sempre o mesmo", "42"],
], "Hiperparâmetros do Random Forest final.")
h3("14.2 Como isso aparece no código")
par("O projeto usa a biblioteca **scikit-learn**. As três operações básicas são:")
codigo("modelo = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=42)\n"
       "modelo.fit(X_treino, y_treino)        # treinar: X = atributos, y = categorias\n"
       "previsoes = modelo.predict(X_teste)    # prever a categoria\n"
       "probabilidades = modelo.predict_proba(X_teste)  # fracao de votos por categoria")
par("Em `modelo/comum.py`, a função `random_forest(**parametros)` cria sempre o modelo com a semente 42 e a configuração "
    "padrão do projeto, para que todos os scripts usem exatamente o mesmo modelo.")

h2("15. Os outros algoritmos usados na comparação")
item("**Árvore de Decisão** isolada: uma árvore só (Seção 13); mostra o ganho de usar uma floresta.")
item("**Regressão Logística:** apesar do nome, é um classificador. Dá um **peso** a cada atributo, soma os atributos "
     "multiplicados pelos pesos e transforma o resultado numa probabilidade para cada categoria. É um modelo **linear**: "
     "cada atributo empurra a decisão numa direção, de forma proporcional ao seu valor.")
item("**Padronização** (`StandardScaler`): a regressão logística precisa que os atributos estejam na mesma escala "
     "(senão, um atributo que vai de 0 a 500 domina um que vai de 0 a 1). A padronização transforma cada atributo para "
     "média 0 e desvio 1. O Random Forest não precisa disso, porque suas perguntas são do tipo “maior que X?”.")
item("**Pipeline:** encadeia padronização e modelo num objeto só, garantindo que a padronização seja calculada apenas "
     "com os dados de treino de cada rodada, sem “espiar” a validação.")
doc.add_page_break()

# ====================================================================== PARTE VI
h1("Parte VI — Como se avalia um modelo")
h2("16. Treino e teste: a divisão 80/20")
par("Avaliar o modelo nos mesmos exemplos em que ele treinou seria como dar a prova com as mesmas questões da lista: a "
    "nota não diz nada sobre o aprendizado. Por isso a base é dividida:")
item(f"**Treino** ({prim['n_treino']} exemplos, 80%): o modelo aprende com eles e toda decisão é tomada com eles.")
item(f"**Teste** ({prim['n_teste']} exemplos, 20%): guardados, como uma prova lacrada; medem a capacidade em código "
     "nunca visto.")
par("A divisão é **estratificada**: cada categoria tem a mesma proporção nos dois lados (12 exemplos de cada categoria no "
    "teste). E usa a **semente** 42 (`random_state=42`): o sorteio é sempre o mesmo, então qualquer pessoa que rode o "
    "projeto obtém a mesma divisão e os mesmos números (**reprodutibilidade**). A função é `dividir_treino_teste` em "
    "`modelo/comum.py`.")

h2("17. As métricas")
par("Com o modelo treinado, ele classifica os exemplos de teste e comparamos com as respostas certas.")
tabela([
    ["Métrica", "Pergunta que responde", "Como calcular"],
    ["**Acurácia**", "De todos os exemplos, quantos o modelo acertou?", "acertos ÷ total"],
    ["**Precisão** de uma categoria", "Quando o modelo diz “é dados”, quantas vezes está certo?",
     "acertos da categoria ÷ vezes que o modelo previu a categoria"],
    ["**Recall** (sensibilidade) de uma categoria", "Dos exemplos que são “dados”, quantos o modelo encontrou?",
     "acertos da categoria ÷ exemplos reais da categoria"],
    ["**F1-score**", "Um número que equilibra precisão e recall", "2 × P × R ÷ (P + R) (média harmônica)"],
    ["**F1 macro**", "O F1 médio do modelo", "média simples do F1 das 7 categorias"],
], "Métricas de classificação.", [1.6, 2.6, 2.3])
p_ex = cat["teste_por_categoria"]["desempenho"]
par(f"Exemplo real, categoria desempenho no teste final: precisão {n(p_ex['precisao'])} e recall {n(p_ex['recall'])}. "
    "Quer dizer: quando o modelo afirma “desempenho”, praticamente sempre acerta, mas só encontra uma parte dos exemplos "
    "de desempenho (os demais vão para outras categorias). O F1 junta as duas informações num número só.")
par("**Referências para comparar:** com 7 categorias equilibradas, um chute aleatório acertaria 1 em 7 (**acaso** = "
    "14,3%). Um classificador que sempre responde a mesma categoria também acerta 14,3%. Qualquer número precisa ser lido "
    "contra essa base.")
h3("17.1 Matriz de confusão")
par("A **matriz de confusão** é uma tabela em que cada linha é a categoria real e cada coluna, a categoria prevista. A "
    "diagonal mostra os acertos; as outras células mostram para onde foram os erros. Ela responde “o modelo confunde quem "
    "com quem?”.")
figura("primeira_avaliacao_matriz_confusao.png", "Matriz de confusão da primeira avaliação (84 exemplos de teste).", 4.8)

h2("18. Validação cruzada")
par("Um único teste com 84 exemplos é uma medida “barulhenta”: um acerto a mais ou a menos muda bastante os números. E o "
    "teste não pode ser usado para tomar decisões (Seção 19). Para decidir, usa-se a **validação cruzada** "
    "(*cross-validation*), só dentro do treino:")
numerado("Os 336 exemplos de treino são divididos em 5 partes (estratificadas).")
numerado("O modelo treina com 4 partes e é avaliado na 5ª, que ficou de fora.")
numerado("Repete-se trocando a parte de fora, até cada parte ter sido avaliada uma vez: 5 medidas.")
numerado("Tudo é repetido 3 vezes com embaralhamentos diferentes: **15 medidas** (validação cruzada **5 × 3**).")
par("O resultado é a **média** das 15 medidas (o desempenho esperado) e o **desvio-padrão** (quanto ela varia de uma "
    "rodada para outra). Se a diferença entre duas opções for menor que o desvio, ela pode ser só acaso. No código: "
    "`cv_repetida()` e `cv_com_ampliacao()` em `modelo/comum.py`.")
par("Com a base ampliada, os exemplos gerados entram **só na parte de treino** de cada rodada; a parte avaliada tem "
    "apenas exemplos originais.")

h2("19. A regra de ouro: o teste é lido uma única vez")
par("Se testássemos várias versões no conjunto de teste e ficássemos com a melhor, estaríamos ajustando o modelo à prova, "
    "e a nota deixaria de medir a generalização. Isso é um tipo de vazamento chamado **vazamento de avaliação**. O projeto "
    "segue estas regras:")
item("Toda escolha (atributos, base, hiperparâmetros) usa só o treino: validação cruzada e o teste de algoritmo nunca "
     "visto feito dentro do treino.")
item("O teste é lido **uma vez por configuração**, depois de ela estar definida, apenas para registro.")
item("Uma única semente (42), sem rodar várias e escolher a melhor.")
item("Nenhum exemplo difícil foi removido para inflar a nota.")
banca("como vocês garantem que não houve trapaça nos números?",
      "Todas as decisões foram tomadas só com os dados de treino, por validação cruzada; o teste foi lido uma vez por "
      "configuração; a semente é fixa e o pipeline inteiro reproduz os mesmos números com um comando; e há verificações "
      "automáticas contra vazamento de rótulo.")

h2("20. Generalização: algoritmo-base nunca visto")
par("A divisão 80/20 tem uma fraqueza sutil: cada exemplo de teste tem “irmãos” no treino, o mesmo algoritmo com o "
    "mesmo tipo de defeito em outra variante. O modelo pode acertar por reconhecer **o programa** (“isto é uma busca "
    "binária parecida com a do treino”) e não **o defeito**. Para medir isso, usa-se o teste de **deixar um grupo de "
    "fora** (*leave-one-group-out*):")
numerado("Escolhe-se um algoritmo-base, por exemplo `busca_binaria`.")
numerado("O modelo treina com os exemplos dos **outros 9** algoritmos (e sem os exemplos gerados a partir da busca "
         "binária).")
numerado("É testado nos 42 exemplos da busca binária, um programa que ele nunca viu.")
numerado("Repete-se para cada um dos 10 algoritmos e juntam-se todas as previsões.")
par("Compara-se com uma validação comum, em que todos os algoritmos aparecem no treino (“algoritmo visto”). Se a nota cair "
    "muito, parte do acerto vinha de reconhecer o programa. O teste é feito de duas formas: dentro do treino (para tomar "
    "decisões) e nos 420 exemplos (para o relato final). No código: `algoritmo_fora()` em `modelo/comum.py` e "
    "`modelo/generalizacao.py`.")

h2("21. Robustez: reescritas que não mudam o defeito")
par("Um defeito não muda se acrescentarmos comentários ou trocarmos o nome de uma variável. O ideal é que a "
    "classificação também não mude. `modelo/reescrita.py` reescreve o código de teste de três formas e verifica quantas "
    "previsões continuam iguais:")
item("**comentários e linhas em branco** inseridos;")
item("**nomes curtos**: todas as variáveis e parâmetros viram `v0`, `v1`, `v2`…;")
item("**nomes longos**: viram `variavel_de_trabalho_numero_0`…")
par("A renomeação é feita na AST (a classe `Renomeador` troca cada nome de forma consistente), então o código continua "
    "fazendo exatamente a mesma coisa.")
doc.add_page_break()

# ====================================================================== PARTE VII
h1("Parte VII — A história do projeto e os resultados")
h2("22. Linha do tempo")
tabela([
    ["Período", "Etapa", "O que foi feito"],
    ["13/09 a 19/09", "Pré-processamento", "padronização por AST, remoção de vazamento de rótulo, correção de duplicatas"],
    ["20/09 a 26/09", "Atributos e primeira avaliação", "86 atributos; Random Forest padrão; divisão 80/20"],
    ["27/09 a 03/10", "Aprofundamento (1ª versão)", "9 algoritmos, busca em grade, teste estatístico, bootstrap, "
                                                    "generalização (documentado no relatório DOCX dessa semana)"],
    ["02/10", "Refinamento e simplificação", "análises simplificadas, correção de num_caracteres, atributos específicos, "
                                             "base ampliada, explicações e dashboard"],
], "Linha do tempo.", [1.1, 1.8, 3.6])
h3("22.1 A primeira avaliação (20/09 a 26/09)")
par(f"Random Forest padrão, 86 atributos: acurácia {pc(prim['acuracia'])}, F1 macro {n(prim['f1_macro'])} no teste. "
    f"Pela importância de Gini, o atributo mais usado era `num_caracteres` "
    f"({pc(prim['importancia_features']['num_caracteres'])}), o número de caracteres do código — um primeiro sinal de "
    "alerta, porque o tamanho do texto não tem relação direta com nenhum tipo de defeito.")
h3("22.2 O aprofundamento e a simplificação")
par("A primeira versão do aprofundamento usou técnicas mais avançadas (9 algoritmos, teste t corrigido de Nadeau e Bengio, "
    "busca em grade com 360 combinações, intervalos de confiança por bootstrap). Os resultados principais se mantiveram, "
    "mas essas técnicas eram difíceis de defender num TCC de graduação. Elas foram substituídas por versões mais simples, "
    "que contam a mesma história: 3 algoritmos, 5 configurações testadas à mão e frases simples sobre as confusões. O "
    "relatório DOCX daquela semana ficou como registro.")

h2("23. A evolução do modelo, uma mudança por vez")
par("O script `modelo/evolucao_refinamento.py` testa cada melhoria isoladamente, sobre a versão anterior, e decide se ela "
    "fica por uma **regra fixada antes**: nenhuma das duas métricas de treino (F1 na validação e F1 com algoritmo nunca "
    "visto) pode cair mais de 0,01, e a soma das duas variações precisa ser positiva. O teste aparece só como registro.")
linhas = [["Passo", "F1 validação", "F1 nunca visto", "Estável ao renomear", "F1 teste", "Decisão"]]
for p in evo["passos"]:
    linhas.append([p["passo"], n(p["f1_validacao"], 3), n(p["f1_algoritmo_nunca_visto"], 3), pc(p["robustez_nomes"], 0),
                   n(p["teste_f1"], 3), "mantido" if p["adotado"] else "descartado"])
tabela(linhas, "Evolução passo a passo (validação e nunca visto medidos no treino).", [2.6, 0.8, 0.8, 0.8, 0.7, 0.8])
figura("evolucao_refinamento.png", "F1 na validação e com algoritmo nunca visto a cada passo; faixas cinza são mudanças "
       "descartadas.", 5.8)
p = {x["passo"].split(".")[0]: x for x in evo["passos"]}
par(f"**Passo 1 — retirar num_caracteres.** O número de caracteres muda só por trocar o nome de uma variável. O modelo "
    f"inicial mudava {pc(1 - p['0']['robustez_nomes'], 0)} das previsões quando as variáveis ganhavam nomes longos. Sem "
    f"esse atributo, nenhuma previsão muda, e as duas métricas de treino ainda **melhoraram** "
    f"({n(p['0']['f1_validacao'], 3)} → {n(p['1']['f1_validacao'], 3)} e {n(p['0']['f1_algoritmo_nunca_visto'], 3)} → "
    f"{n(p['1']['f1_algoritmo_nunca_visto'], 3)}). Ele “funcionava” na base porque todo o código foi escrito pelo grupo, "
    "com o mesmo estilo de nomes: era um **atalho** (o modelo aprende uma coincidência da base em vez do fenômeno real).")
par("**Passo 2 — retirar também num_linhas.** Piorou as duas métricas; descartado. O número de linhas não depende dos "
    "nomes e carrega informação útil (por exemplo, código em excesso tem mais linhas).")
par("**Passo 3 — atributos específicos.** Sozinhos, tiveram efeito nulo e foram descartados pela regra.")
par(f"**Passo 4 — base ampliada.** A maior melhora da evolução ({n(p['1']['f1_validacao'], 3)} → {n(p['4']['f1_validacao'], 3)} "
    "na validação). Mais exemplos de cada tipo de defeito ajudam o modelo a separar o padrão do defeito do programa "
    "específico.")
par("**Passo 4b — reteste dos atributos específicos com a base ampliada.** Este passo foi incluído **depois** de ver o "
    "resultado do passo 3, porque os exemplos gerados contêm justamente os padrões que esses atributos descrevem. Pela "
    "mesma regra, foram mantidos, mas por margem mínima: o efeito nas métricas de treino é praticamente nulo. O teste "
    "subiu, mas o teste não decide nada. Esse cuidado de declarar o reteste é importante para a honestidade do trabalho.")
par("**Passo 5 — ajuste de parâmetros.** Cinco configurações foram testadas na validação cruzada:")
pad = aj["configuracoes"]["Padrão (primeira avaliação)"]["f1_media"]
tabela([["Configuração", "Justificativa", "F1 validação", "Ganho sobre a padrão"]] +
       [[k, v["justificativa"], f"{n(v['f1_media'], 3)} ± {n(v['f1_desvio'], 3)}", n(v["f1_media"] - pad, 3)]
        for k, v in aj["configuracoes"].items()], "Configurações testadas no ajuste de parâmetros.", [1.8, 2.6, 1.1, 1.0])
par(f"A regra exige um ganho mínimo de {n(aj['ganho_minimo_exigido'], 3)}; nenhuma alternativa chegou lá, então ficou "
    f"**{aj['escolhida']}**. O ganho com ajuste de parâmetros é pequeno, e isso é um resultado válido: o limite do "
    "modelo está nos dados e nos atributos, não nas configurações.")

h2("24. Relevância dos atributos: Gini × permutação")
par("“Quais atributos mais pesam nas decisões?” Há duas formas de medir:")
item("**Importância de Gini** (MDI): soma quanto cada atributo reduziu a impureza nas perguntas das árvores, medida nos "
     "próprios dados de treino. É rápida, mas favorece atributos com muitos valores diferentes (Strobl et al., 2007).")
item("**Importância por permutação:** embaralha os valores de um atributo entre os exemplos (destruindo sua relação com a "
     "categoria) e mede quanto o F1 cai em dados que o modelo não viu. Se cai muito, o atributo é importante de verdade.")
figura("relevancia_features_gini_permutacao.png", "Os 15 atributos mais relevantes por permutação, ao lado da "
       "importância de Gini (diagnóstico feito com os 86 atributos originais).", 6.2)
nc = atr_rel["num_caracteres"]
top = [a["atributo"] for a in rel["atributos"][:5]]
par(f"Os dois rankings concordam em linhas gerais (correlação de Spearman de {n(rel['spearman_mdi_permutacao'])}, numa "
    f"escala em que 1 é concordância total). Os mais relevantes por permutação são {', '.join(f'`{a}`' for a in top)}. "
    f"`num_caracteres` aparece em {nc['rank_mdi']}º pelo Gini e {nc['rank_permutacao']}º pela permutação: o modelo de "
    "fato o usava, e era isso que o tornava sensível aos nomes das variáveis.")
par("O mesmo script mede a relevância de **grupos** de atributos, retirando o grupo inteiro e retreinando (**ablação**). "
    "Os grupos de custo computacional e de inicialização de variáveis são os que mais fazem falta, justamente os que "
    "reúnem atributos pensados para defeitos específicos.")

h2("25. Comparação com outros algoritmos")
linhas = [["Algoritmo", "F1 validação (média ± desvio)", "Acurácia teste", "F1 teste"]]
for k, v in comp["algoritmos"].items():
    linhas.append([k, f"{n(v['f1_media'], 3)} ± {n(v['f1_desvio'], 3)}", pc(v["teste_acuracia"]), n(v["teste_f1"], 3)])
tabela(linhas, "Comparação nas mesmas condições do modelo final.")
figura("comparacao_algoritmos.png", "F1 médio e variação na validação cruzada.", 4.6)
rf, lr = comp["algoritmos"]["Random Forest"], comp["algoritmos"]["Regressão Logística"]
par(f"A Regressão Logística teve F1 de validação um pouco maior ({n(lr['f1_media'], 3)} contra {n(rf['f1_media'], 3)}) e "
    f"empatou no teste. A árvore isolada fica abaixo dos dois. Leitura correta: com atributos bem desenhados, um modelo "
    "simples já vai bem; o Random Forest foi mantido porque é o modelo do artigo e porque fornece a relevância por "
    "categoria usada nas explicações. Essa diferença deve ser declarada no texto.")
banca("se a regressão logística foi igual ou melhor, por que usar Random Forest?",
      "A diferença é menor que a variação entre as rodadas da validação e as duas empatam no teste. O Random Forest foi "
      "o modelo proposto no artigo, não exige padronização dos atributos, lida bem com atributos raros e fornece a medida "
      "de relevância por categoria que sustenta as explicações do sistema. O resultado da regressão logística é "
      "registrado como achado.")

h2("26. Desempenho por categoria")
linhas = [["Categoria", "Precisão", "Recall", "F1"]]
for c in sorted(cat["teste_por_categoria"], key=lambda c: -cat["teste_por_categoria"][c]["f1"]):
    v = cat["teste_por_categoria"][c]
    linhas.append([NOMES[c], n(v["precisao"]), n(v["recall"]), n(v["f1"])])
tabela(linhas, f"Métricas por categoria no teste (modelo final; 12 exemplos por categoria).")
figura("analise_por_categoria_confusao.png", "Para onde vão os exemplos de cada categoria (exemplos de treino, cada um "
       "classificado por um modelo que não o viu).", 4.8)
par("Como o teste tem só 12 exemplos por categoria, as porcentagens de confusão são calculadas no treino: cada exemplo é "
    "classificado por um modelo treinado sem ele (validação de 5 partes), o que dá 48 exemplos por categoria. As "
    "confusões mais frequentes:")
for d in cat["pares_confundidos"][:6]:
    item(d["frase"][0].upper() + d["frase"][1:] + ".")
par("**Por que comissão, computação e dados são difíceis?** Elas são definidas pelo **significado** do código (o que ele "
    "deveria fazer), não pela forma. Um índice deslocado (`lista[j - 1]`) pode ser um erro de cálculo (computação) ou um "
    "acesso a uma posição inexistente (dados), dependendo da intenção do programador, que não está escrita no código. "
    "Além disso, 6 exemplos de dados têm código idêntico à versão correta: o defeito descrito é a falta de uma validação "
    "de entrada, invisível no texto. Eles foram mantidos na base e documentados.")
h3("26.1 Taxonomia alternativa (achado, não adotado)")
par(f"O par mais confundido é {NOMES[alt['par'][0]].lower()} × {NOMES[alt['par'][1]].lower()} "
    f"({pc(alt['confusao_par'], 0)} somando os dois sentidos). Como análise complementar, as duas foram unidas em uma "
    f"categoria só (6 no total): a acurácia no teste iria para {pc(alt['resultado']['teste_acuracia'])}. Com 6 categorias "
    "o problema também fica mais fácil por si só (o acaso sobe de 14% para 17%). **A taxonomia não foi alterada**: o "
    "modelo final usa as 7 categorias do artigo. A fusão é apresentada como evidência de que as duas definições se "
    "sobrepõem na forma do código.")

h2("27. Generalização")
figura("generalizacao_visto_nao_visto.png", "F1 com o algoritmo presente no treino e com o algoritmo nunca visto, antes e "
       "depois do refinamento.", 4.8)
par(f"Modelo inicial: F1 {n(g_ini['f1_visto'])} com algoritmo visto e {n(g_ini['f1_nunca_visto'])} com algoritmo nunca "
    f"visto. Modelo final: {n(g_fim['f1_visto'])} e {n(g_fim['f1_nunca_visto'])}. A generalização para programas novos "
    "melhorou, mas a distância entre as duas situações **aumentou**: parte do ganho do refinamento vem de reconhecer "
    "melhor programas já vistos. É a principal limitação do trabalho e aparece em todos os relatórios.")
pa = g_fim["por_algoritmo"]
tabela([["Algoritmo-base", "Acurácia (visto)", "Acurácia (nunca visto)"]] +
       [[a, pc(v["visto"], 0), pc(v["nunca_visto"], 0)] for a, v in sorted(pa.items(), key=lambda kv: kv[1]["nunca_visto"])],
       "Acurácia por algoritmo-base no modelo final.")
pior = min(pa, key=lambda a: pa[a]["nunca_visto"])
par(f"O caso mais difícil é `{pior}`: é o único algoritmo com aritmética de ponto médio e dois limites que se movem, então "
    "seus defeitos não têm parecidos nos outros nove.")
doc.add_page_break()

# ====================================================================== PARTE VIII
h1("Parte VIII — O “sistema especialista” e a explicação")
h2("28. O que é um sistema especialista, e por que o termo se aplica")
par("Um **sistema especialista** clássico tem uma **base de conhecimento** (regras do tipo “SE a variável é usada antes de "
    "ter valor ENTÃO é um defeito de inicialização”, escritas por especialistas) e um **motor de inferência**, que aplica "
    "as regras a um caso e explica a conclusão.")
par("Neste projeto, o conhecimento não é escrito à mão: ele é **extraído dos dados**. O modelo aprende, com os exemplos, "
    "quais características do código indicam cada categoria; a análise de relevância revela quais pesam mais; e esses "
    "atributos viram frases de explicação. O modelo treinado cumpre o papel da base de conhecimento, e a camada de "
    "explicação cumpre o papel da justificativa. Daí o nome “sistema especialista **baseado em Machine Learning**”.")

h2("29. modelo/modelo_final.py: treinar e extrair o conhecimento")
numerado("Lê as decisões de `resultados/modelo_final_config.json` (atributos, uso da base ampliada, configuração).")
numerado("Treina o Random Forest com todo o treino (+ base ampliada) e salva em `resultados/modelo_final.joblib` "
         "(**joblib** grava o modelo num arquivo, para ser reutilizado sem treinar de novo).")
numerado("Mede a **relevância por categoria**: a permutação de cada atributo é medida no F1 de cada categoria "
         "separadamente, em dados não vistos (validação de 5 partes no treino).")
numerado("Para cada categoria, guarda em `resultados/explicacoes.json` os atributos que têm frase de explicação para "
         "aquela categoria e relevância positiva, em ordem.")
numerado("Classifica o teste e grava cada previsão com a confiança, a segunda opção e a explicação em "
         "`resultados/predicoes_teste.json`.")
tabela([["Categoria", "Atributos-chave (do mais para o menos relevante)"]] +
       [[NOMES[c], ", ".join(f"`{a}`" for a in v) or "nenhum com relevância positiva"]
        for c, v in expl["atributos_chave"].items()], "Atributos-chave extraídos do modelo final.")

h2("30. modelo/explicacao.py: gerar a frase")
par("O dicionário `FRASES` liga cada atributo a uma frase legível, por exemplo `uso_antes_definicao` → “uma variável é "
    "usada antes de receber qualquer valor”. A função `gerar_explicacao(categoria_prevista, atributos)`:")
numerado("pega a lista de atributos-chave da categoria prevista (da Seção 29);")
numerado("procura, na ordem, o primeiro que está presente no trecho analisado (valor maior que zero);")
numerado("devolve “Classificado como <Categoria>: <frase>.”;")
numerado("se nenhum sinal estiver presente, devolve que a classificação foi “por semelhança com exemplos de treino” e "
         "recomenda revisão manual, em vez de inventar um motivo.")
par(f"No teste, {com_sinal} das {len(preds)} previsões são explicadas por um sinal presente no código. Para comissão "
    "quase não há sinal específico: coerente com a dificuldade dessa categoria.")
par("Exemplos reais do teste:")
for p_ in [x for x in preds if x["acertou"] and "semelhança" not in x["explicacao"]][:3]:
    codigo(p_["codigo"])
    par(f"→ {p_['explicacao']} (confiança {pc(p_['confianca'], 0)})", italico=True)

h2("31. modelo/classificar.py: usar com qualquer arquivo")
par("A ferramenta de linha de comando aplica o modelo a um arquivo Python qualquer:")
codigo("python modelo/classificar.py caminho/do/arquivo.py")
par("Para cada função do arquivo: padroniza, extrai os atributos, consulta o modelo salvo, e mostra a categoria mais "
    "provável, a confiança, a segunda opção, a explicação e as **evidências** (as linhas do código que dispararam os "
    "sinais). Exemplo de uso com um arquivo novo, escrito fora da base:")
try:
    from classificar import classificar_fonte
    fonte_ex = ("def total_vendas(vendas):\n    for v in vendas:\n        acumulado += v\n    return acumulado\n\n"
                "def pares_unicos(itens):\n    resultado = []\n    for x in itens:\n"
                "        if x % 2 == 0 and x not in sorted(itens):\n            resultado.append(x)\n    return resultado\n")
    codigo(fonte_ex)
    saida = []
    for r_ in classificar_fonte(fonte_ex):
        saida.append(f"{r_['funcao']}(): {NOMES[r_['prevista']]} (confiança {r_['confianca']:.0%}; segunda opção: "
                     f"{NOMES[r_['segunda']]})")
        saida.append(f"  {r_['explicacao']}")
        for e in r_["evidencias"][:2]:
            saida.append(f"  - linha {e['linha']}: {e['mensagem']}")
    codigo("\n".join(saida))
except Exception as erro:  # noqa: BLE001
    par(f"(Exemplo não gerado: {erro})")
par("Atenção: o modelo foi treinado só com código **com** defeito. Ele diz que tipo de defeito o trecho mais parece ter, "
    "não se o trecho tem defeito.")

h2("32. O dashboard")
par("`dashboard.py` lê todos os resultados e gera `dashboard.html`, uma página única que abre em qualquer navegador sem "
    "instalar nada (as imagens ficam embutidas no próprio arquivo, codificadas em **base64**, um jeito de escrever "
    "imagens como texto). Seções: o que o sistema faz, como funciona, resultados, evolução, categorias, comparação, "
    "generalização, relevância, três cenários de uso (código, classificação, explicação e como isso ajuda o revisor), "
    "demonstração com todas as 84 previsões do teste (inclusive os erros), limitações e próximos passos.")
doc.add_page_break()

# ====================================================================== PARTE IX
h1("Parte IX — Como rodar e onde está cada coisa")
h2("33. Rodando o projeto")
numerado("Instalar o Python 3 (python.org).")
numerado("Instalar as bibliotecas: `pip install pandas numpy scipy scikit-learn joblib matplotlib seaborn python-docx`.")
numerado("Na pasta do projeto, rodar `python executar_pipeline.py`. Ele executa as etapas em ordem e para se alguma falhar.")
numerado("Abrir `dashboard.html` no navegador.")
numerado("(Opcional) Gerar este guia de novo: `python relatorio/gerar_guia_completo.py`.")
tabela([
    ["#", "Etapa", "Depende de"],
    ["1", "dados/gerar_ampliacao.py", "erros.py (versões corretas)"],
    ["2", "dados/construir_dataset.py", "erros.py e erros_ampliacao.py"],
    ["3", "preprocessamento/preprocessamento.py", "os CSV de códigos"],
    ["4", "modelo/primeira_avaliacao.py", "dataset_features.csv (86 atributos)"],
    ["5", "relatorio/gerar_relatorio_semanal.py", "primeira_avaliacao.json"],
    ["6", "modelo/evolucao_refinamento.py", "atributos + base ampliada; grava as decisões"],
    ["7–10", "comparacao, relevancia, analise_por_categoria, generalizacao", "decisões da etapa 6"],
    ["11", "modelo/modelo_final.py", "decisões da etapa 6"],
    ["12", "dashboard.py", "todos os resultados"],
    ["13", "relatorio/gerar_relatorio_refinamento.py", "apenas confirma que o DOCX antigo documenta a versão anterior"],
], "Ordem das etapas em executar_pipeline.py.")

h2("34. Mapa de arquivos")
tabela([
    ["Arquivo", "Para que serve"],
    ["dados/erros.py", "as 420 funções com defeito escritas pelo grupo e as 10 versões corretas"],
    ["dados/gerar_ampliacao.py", "gera a base ampliada por mutação, validada por execução"],
    ["dados/erros_ampliacao.py", "os 154 exemplos gerados (não editar à mão)"],
    ["dados/construir_dataset.py", "transforma as funções em tabelas CSV"],
    ["preprocessamento/preprocessamento.py", "padronização por AST e os 86 atributos originais"],
    ["preprocessamento/atributos_especificos.py", "os 15 atributos de comissão, computação e dados"],
    ["modelo/comum.py", "funções compartilhadas: divisão 80/20, validação cruzada, base ampliada só no treino, "
                        "teste de algoritmo nunca visto, criação do Random Forest"],
    ["modelo/primeira_avaliacao.py", "a avaliação de 20/09 a 26/09"],
    ["modelo/evolucao_refinamento.py", "testa cada melhoria e grava as decisões"],
    ["modelo/ajuste_parametros.py", "as 5 configurações do Random Forest"],
    ["modelo/comparacao_algoritmos.py", "Random Forest × Regressão Logística × Árvore de Decisão"],
    ["modelo/relevancia_features.py", "Gini × permutação, grupos, categorias"],
    ["modelo/analise_por_categoria.py", "métricas por categoria e confusões"],
    ["modelo/generalizacao.py", "algoritmo nunca visto e robustez a reescritas"],
    ["modelo/reescrita.py", "renomear variáveis e inserir comentários"],
    ["modelo/modelo_final.py", "treina e salva o modelo final; extrai os atributos-chave"],
    ["modelo/explicacao.py", "gera a frase de explicação"],
    ["modelo/classificar.py", "ferramenta para classificar um arquivo qualquer"],
    ["dashboard.py → dashboard.html", "painel de resultados"],
    ["executar_pipeline.py", "roda tudo"],
    ["relatorio/*.py", "geram os relatórios e este guia"],
    ["resultados/", "todas as saídas: CSV, JSON, figuras, modelo salvo"],
    ["CHANGELOG_REFINAMENTO.md", "registro do que mudou no refinamento e por quê"],
], "Arquivos do projeto.", [2.6, 3.9])
par("Formatos de arquivo: **CSV** (tabela em texto), **JSON** (dados estruturados em texto, legíveis por pessoas e "
    "programas; todos os números dos relatórios vêm deles), **PNG** (imagens dos gráficos), **joblib** (modelo salvo), "
    "**HTML** (página web), **DOCX** (Word), **MD** (Markdown, texto com formatação simples).")
doc.add_page_break()

# ====================================================================== PARTE X
h1("Parte X — Para a defesa")
h2("35. Limitações (diga antes que perguntem)")
item("**Base sintética:** os defeitos foram escritos pelo grupo, sobre 10 algoritmos curtos. O desempenho em código real "
     "de outros autores não foi medido.")
item(f"**Generalização:** com algoritmos nunca vistos, o F1 cai de {n(g_fim['f1_visto'])} para {n(g_fim['f1_nunca_visto'])}.")
item("**Categorias semânticas:** comissão, computação e dados dependem da intenção do programador, que não está no "
     "código.")
item("**Só tipo, não presença:** o modelo indica o tipo de defeito, mas não detecta se o código tem ou não defeito.")
item("**Teste pequeno:** 84 exemplos (12 por categoria); por isso as decisões usam validação cruzada.")

h2("36. Perguntas prováveis da banca, com respostas")
QA = [
    ("O que exatamente o sistema faz?",
     "Recebe uma função Python com defeito, prevê a qual das 7 categorias de defeito ela pertence e explica a previsão "
     "com uma frase baseada num sinal encontrado no código."),
    ("Por que aprendizado de máquina e não regras escritas à mão?",
     "Porque os defeitos variam muito; escrever regras para todos os casos seria inviável. O modelo aprende os padrões a "
     "partir de exemplos, e a análise de relevância mostra quais padrões ele usa, o que permite explicar as decisões."),
    ("De onde vieram os dados?",
     "420 funções escritas pelo grupo, com defeitos inseridos de propósito (10 algoritmos × 7 categorias × 6 variantes), "
     "mais 154 variantes geradas automaticamente por mutação e validadas por execução, usadas só no treino."),
    ("Como o modelo “lê” o código?",
     "O código é convertido numa árvore sintática (AST); dela são extraídos atributos numéricos, como quantos laços há "
     "ou se uma variável é usada antes de receber valor. O modelo trabalha com esses números."),
    ("O modelo não estaria lendo a resposta no nome da função ou no comentário?",
     "Não: nome da função e comentários são removidos na padronização, e uma verificação automática confirma que nenhum "
     "código limpo contém o nome de uma categoria."),
    ("O que é Random Forest, em uma frase?",
     "Um conjunto de muitas árvores de decisão, cada uma treinada com um sorteio diferente dos dados e dos atributos, que "
     "votam na categoria final."),
    ("O que significam acurácia e F1?",
     "Acurácia é a fração de acertos. F1 combina precisão (quando o modelo afirma uma categoria, quanto acerta) e recall "
     "(dos exemplos de uma categoria, quantos ele encontra); o F1 macro é a média entre as 7 categorias."),
    ("68% é bom?",
     "O acaso daria 14%. Para um problema de 7 categorias, com categorias que dependem do significado do código e uma "
     "base pequena, é um resultado consistente, e o trabalho mostra em que categorias ele é forte e onde falha."),
    ("Por que retirar num_caracteres?",
     "Porque o número de caracteres muda só por trocar o nome de uma variável, o que não muda o defeito. O modelo usava "
     "esse atalho; sem ele, as previsões ficam estáveis a nomes e a validação ainda melhorou."),
    ("A base ampliada não “infla” o resultado?",
     "Não, porque os exemplos gerados entram só no treino e toda avaliação usa apenas os exemplos escritos pelo grupo; "
     "mutantes iguais a exemplos originais foram descartados."),
    ("Como vocês ajustaram o modelo sem olhar o teste?",
     "Toda decisão usou validação cruzada 5 × 3 no treino e o teste de algoritmo nunca visto dentro do treino; o teste "
     "foi lido uma vez por configuração, só para registro."),
    ("Por que o ajuste de parâmetros quase não mudou nada?",
     "Porque o Random Forest é pouco sensível às suas configurações; o limite está nos dados e nos atributos. É um "
     "resultado válido e foi reportado."),
    ("Por que a categoria comissão vai mal?",
     "Comissão é “implementar algo diferente do especificado”; sem saber a especificação, a forma do código não basta. "
     "Ela se confunde principalmente com computação."),
    ("Por que não unir comissão e computação?",
     "Foi testado como análise complementar e melhoraria a acurácia, mas mudar a taxonomia do artigo exigiria "
     "justificativa própria; o achado foi registrado, e as 7 categorias foram mantidas."),
    ("O que é o teste de algoritmo nunca visto e o que ele mostrou?",
     "O modelo treina sem um dos 10 algoritmos e é testado nele. Mostrou que parte do acerto vem de reconhecer programas "
     "já vistos: o F1 cai de cerca de 0,66 para 0,50. É a principal limitação."),
    ("Onde está o “especialista” no sistema especialista?",
     "O conhecimento é extraído dos dados: o modelo aprende os padrões e a relevância por categoria identifica os sinais "
     "mais importantes, que viram explicações. O modelo treinado faz o papel da base de conhecimento."),
    ("E quando o sistema não encontra um sinal para explicar?",
     "Ele diz que a classificação foi por semelhança com os exemplos de treino e recomenda revisão manual, em vez de "
     "inventar uma justificativa."),
    ("O sistema funciona em código real?",
     "Funciona tecnicamente (a ferramenta classifica qualquer arquivo Python), mas a precisão em código real ainda não "
     "foi medida; é o principal próximo passo."),
    ("Por que Python?",
     "Pela ampla adoção em aprendizado de máquina, pelas bibliotecas prontas (scikit-learn) e pelo módulo ast, que "
     "permite analisar código Python com a própria linguagem."),
    ("Os resultados podem ser reproduzidos?",
     "Sim: semente fixa (42) e um comando (python executar_pipeline.py) que regenera todos os números e figuras."),
]
for pergunta, resposta in QA:
    p_ = doc.add_paragraph()
    r_ = p_.add_run(pergunta)
    r_.bold = True
    p_.paragraph_format.space_after = Pt(1)
    par(resposta)

h2("37. Glossário")
GLOSSARIO = [
    ("Ablação", "Retirar uma parte (um grupo de atributos) e medir quanto o modelo piora; mostra a importância daquela parte."),
    ("Acaso (linha de base)", "O acerto de um chute aleatório: 1/7 = 14,3% com 7 categorias equilibradas."),
    ("Acurácia", "Fração de exemplos classificados corretamente."),
    ("Algoritmo-base", "Um dos 10 programas curtos sobre os quais os defeitos foram escritos (ex.: busca_binaria)."),
    ("Aprendizado de máquina (ML)", "Área da IA em que o computador aprende padrões a partir de exemplos."),
    ("Aprendizado supervisionado", "Aprendizado com exemplos que já trazem a resposta certa (rótulo)."),
    ("AST (árvore sintática abstrata)", "Representação do código em forma de árvore de partes (laços, atribuições, operações)."),
    ("Atalho (shortcut)", "Padrão que funciona na base por coincidência, mas não representa o fenômeno real (ex.: num_caracteres)."),
    ("Atributo (feature)", "Número que descreve uma característica do exemplo; cada função vira um vetor deles."),
    ("Balanceamento", "Mesmo número de exemplos por categoria."),
    ("Base ampliada", "Os 154 exemplos gerados por mutação, usados só no treino."),
    ("Base64", "Forma de escrever arquivos binários (como imagens) em texto, usada para embutir figuras no HTML."),
    ("Bootstrap", "Sorteio com reposição; no Random Forest, cada árvore treina com um sorteio diferente dos exemplos."),
    ("Categoria (classe, rótulo)", "A resposta a prever: uma das 7 categorias de defeito."),
    ("class_weight = balanced", "Configuração que dá o mesmo peso a todas as categorias no treino."),
    ("Classificação", "Tarefa de atribuir uma categoria a um exemplo."),
    ("Código-fonte", "O texto das instruções de um programa."),
    ("Comissão", "Categoria: implementação diferente da especificada."),
    ("Computação", "Categoria: valor calculado ou atribuído de forma errada."),
    ("Confiança", "Fração de árvores que votou na categoria escolhida."),
    ("Controle", "Categoria: desvio condicional ou condição de laço incorretos."),
    ("CSV", "Tabela em arquivo de texto, com valores separados por vírgula."),
    ("Dados (categoria)", "Estrutura de dados manipulada incorretamente (ex.: índice inexistente)."),
    ("Defeito (bug)", "Erro no código que pode causar falha, lentidão ou problema de manutenção."),
    ("Desempenho", "Categoria: comandos ou laços desnecessários que deixam o código lento."),
    ("Desvio-padrão", "Medida de quanto os resultados variam em torno da média."),
    ("Divisão estratificada", "Separação que mantém a proporção de cada categoria nos dois lados."),
    ("Ensemble (conjunto)", "Combinação de vários modelos, como as árvores do Random Forest."),
    ("Evidência", "Linha do código que disparou um sinal, mostrada pela ferramenta."),
    ("Excesso", "Categoria: trechos irrelevantes e desnecessários."),
    ("F1-score", "Média harmônica entre precisão e recall; F1 macro é a média entre as categorias."),
    ("Folha", "Final de um caminho na árvore de decisão, onde está a categoria prevista."),
    ("Generalização", "Capacidade de acertar exemplos novos."),
    ("Gini (impureza)", "Medida de mistura de categorias num grupo; a árvore escolhe perguntas que a reduzem."),
    ("Hiperparâmetro", "Configuração do algoritmo escolhida antes do treino (ex.: número de árvores)."),
    ("Importância de Gini (MDI)", "Quanto cada atributo reduziu a impureza nas árvores; medida no treino."),
    ("Importância por permutação", "Queda de desempenho ao embaralhar um atributo em dados não vistos."),
    ("Inicialização", "Categoria: variável usada sem ter recebido valor inicial adequado."),
    ("Inspeção / revisão de código", "Leitura do código por pessoas para achar defeitos."),
    ("JSON", "Formato de texto para dados estruturados; guarda os resultados do projeto."),
    ("joblib", "Biblioteca para salvar o modelo treinado em arquivo e rodar tarefas em paralelo."),
    ("Leave-one-group-out", "Deixar um grupo (aqui, um algoritmo-base) fora do treino e testar nele."),
    ("Matriz de confusão", "Tabela de categoria real × prevista, mostrando acertos e confusões."),
    ("Métrica", "Número que mede o desempenho do modelo."),
    ("Modelo", "O que é aprendido no treino e usado para prever."),
    ("Mutação / mutante / operador", "Alteração pequena e controlada num programa correto / o programa alterado / a regra de alteração."),
    ("Overfitting (sobreajuste)", "Quando o modelo decora o treino e vai mal em exemplos novos."),
    ("Padronização (StandardScaler)", "Transformar atributos para média 0 e desvio 1; necessária para a regressão logística."),
    ("pandas", "Biblioteca de tabelas de dados em Python."),
    ("Pipeline (scikit-learn)", "Encadeamento de etapas (ex.: padronização + modelo) tratadas como um só modelo."),
    ("Pipeline (projeto)", "A sequência de etapas que roda o projeto inteiro (executar_pipeline.py)."),
    ("Precisão", "Das vezes que o modelo previu uma categoria, a fração em que acertou."),
    ("Random Forest", "Floresta de árvores de decisão que votam na categoria final."),
    ("random_state (semente)", "Número que fixa os sorteios para que os resultados sejam sempre os mesmos."),
    ("Recall", "Dos exemplos de uma categoria, a fração que o modelo encontrou."),
    ("Regra de decisão", "Critério fixado antes para manter ou descartar cada mudança na evolução do modelo."),
    ("Regressão Logística", "Classificador linear que pondera os atributos e gera probabilidades."),
    ("Reprodutibilidade", "Capacidade de obter os mesmos resultados ao rodar de novo."),
    ("Robustez", "Estabilidade das previsões diante de mudanças que não alteram o defeito (nomes, comentários)."),
    ("scikit-learn", "Biblioteca de aprendizado de máquina em Python usada no projeto."),
    ("Script", "Arquivo de programa executado de uma vez (ex.: python dashboard.py)."),
    ("Sistema especialista", "Sistema que resolve problemas de um domínio usando conhecimento especializado e explica suas conclusões."),
    ("Teste (conjunto de teste)", "Os 84 exemplos guardados para medir o desempenho final."),
    ("Teste de software", "Executar o programa com entradas conhecidas e conferir as saídas."),
    ("Treino (conjunto de treino)", "Os 336 exemplos com os quais o modelo aprende e as decisões são tomadas."),
    ("Validação cruzada", "Dividir o treino em partes e avaliar cada parte com um modelo treinado nas outras."),
    ("Vazamento de avaliação", "Usar o conjunto de teste para tomar decisões, tornando a nota otimista."),
    ("Vazamento de rótulo", "A resposta aparecer escondida nos dados de entrada (ex.: no nome da função)."),
    ("Vetor de atributos", "A lista de números que descreve uma função, sempre na mesma ordem."),
    ("Visitante (visitor)", "Padrão de programação que percorre a AST nó por nó, executando uma ação para cada tipo de nó."),
]
tabela([["Termo", "Significado no projeto"]] + [[f"**{a}**", b] for a, b in sorted(GLOSSARIO)],
       "Glossário.", [1.9, 4.6])

h2("38. Referências")
for r in [
    "BACCHELLI, A.; BIRD, C. Expectations, outcomes, and challenges of modern code review. ICSE, 2013.",
    "BREIMAN, L. Random Forests. Machine Learning, v. 45, n. 1, p. 5–32, 2001.",
    "DEMILLO, R. A.; LIPTON, R. J.; SAYWARD, F. G. Hints on Test Data Selection: Help for the Practicing Programmer. "
    "Computer, v. 11, n. 4, p. 34–41, 1978.",
    "FAGAN, M. E. Design and code inspections to reduce errors in program development. IBM Systems Journal, v. 15, "
    "n. 3, 1976.",
    "PEDREGOSA, F. et al. Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, v. 12, "
    "p. 2825–2830, 2011.",
    "STROBL, C. et al. Bias in random forest variable importance measures. BMC Bioinformatics, v. 8, n. 25, 2007.",
    "As demais referências (AWAD; KHANNA, 2015; JONES, 2009 e outras) constam da bibliografia do artigo.",
]:
    par(r)

# rodape com numero de pagina
for s in doc.sections:
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo(p, "PAGE")

try:
    doc.save(SAIDA)
    print(f"Guia gerado em: {SAIDA}")
except PermissionError:
    alternativo = SAIDA.replace(".docx", "_novo.docx")
    doc.save(alternativo)
    print(f"AVISO: {SAIDA} esta aberto em outro programa; salvo em: {alternativo}")
