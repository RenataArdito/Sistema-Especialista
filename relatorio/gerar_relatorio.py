# -*- coding: utf-8 -*-
"""
Etapa 7 do pipeline (parte 2): gera o Relatorio_do_Projeto.docx, a descrição técnica do projeto e
material de estudo do grupo. Todos os números, exemplos e figuras são lidos de resultados/.
Para rodar: python gerar_relatorio.py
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
SAIDA = os.path.join(BASE, "Relatorio_do_Projeto.docx")
sys.path.insert(0, os.path.join(BASE, "preprocessamento"))
sys.path.insert(0, os.path.join(BASE, "modelo"))
from preprocessamento import DESCRICAO_ATRIBUTOS, GRUPOS_ATRIBUTOS_FINAIS, TODAS_FEATURES
sys.path.insert(0, BASE)
from dashboard import AJUDA_REVISOR, escolher_cenarios

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

NOMES = {"comissao": "Comissão", "computacao": "Computação", "controle": "Controle", "dados": "Dados",
         "desempenho": "Desempenho", "excesso": "Excesso", "inicializacao": "Inicialização"}
NOMES_GRUPOS = {"tamanho do trecho": "Tamanho do trecho", "lacos e fluxo de execucao": "Laços e fluxo de execução",
                "condicoes de controle": "Condições de controle", "inicializacao de variaveis": "Inicialização de variáveis",
                "operacoes aritmeticas": "Operações aritméticas", "acesso a dados": "Acesso a dados",
                "custo computacional": "Custo computacional", "codigo redundante": "Código redundante"}
ORDEM_CAT = ["comissao", "inicializacao", "computacao", "desempenho", "controle", "excesso", "dados"]
SEM_SINAL = ("não tem um único indício", "Nenhum dos indícios típicos")


def ler(nome):
    with open(os.path.join(RES, nome), encoding="utf-8") as f:
        return json.load(f)


def n(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def pc(x, casas=1):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


# dados
av = ler("avaliacao_final.json")
est = ler("estudo_decisoes.json")
comp = ler("comparacao_algoritmos.json")
gen = ler("generalizacao.json")
rel = ler("relevancia.json")
expl = ler("explicacoes.json")
preds = ler("predicoes_teste.json")
amp = ler("ampliacao_estatisticas.json")
codigos = pd.read_csv(os.path.join(RES, "dataset_codigos.csv"), keep_default_na=False)
feats = pd.read_csv(os.path.join(RES, "dataset_features.csv"), keep_default_na=False)
amp_cod = pd.read_csv(os.path.join(RES, "dataset_ampliacao_codigos.csv"), keep_default_na=False)
passos = est["passos"]
P = {p["passo"].split(".")[0]: p for p in passos}
ini, fim = P["0"], P["6"]
g_ini, g_fim = gen["inicial"], gen["final"]
alt = est["taxonomia_alternativa"]
acertos = sum(p["acertou"] for p in preds)
com_sinal = sum(not any(s in p["explicacao"] for s in SEM_SINAL) for p in preds)
ATR = list(DESCRICAO_ATRIBUTOS)
n_atr = len(av["atributos"])
gini_semana1 = None
_h = os.path.join(BASE, "historico", "semana_20-26_09", "resultados", "primeira_avaliacao.json")
if os.path.exists(_h):
    with open(_h, encoding="utf-8") as f:
        gini_semana1 = json.load(f)["importancia_features"].get("num_caracteres")

# documento e estilos
doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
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
    # texto com marcação simples: **negrito** e `código`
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


def item(t):
    p = _runs(doc.add_paragraph(style="List Bullet"), t)
    p.paragraph_format.space_after = Pt(3)


def numerado(rotulo, t):
    # item com rótulo escrito à mão (1., RF1...); o estilo de lista do Word continuaria a contagem entre listas
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.space_after = Pt(3)
    p.add_run(rotulo + " ").bold = True
    _runs(p, t)


def caixa(titulo, linhas, cor="E8F0FB", borda="2A78D6"):
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    sombrear(c, cor)
    r = c.paragraphs[0].add_run(titulo)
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
    r = p.add_run(f"{prefixo}. {t}")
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
    for tipo, texto in (("begin", None), (None, instrucao), ("separate", None), ("end", None)):
        if tipo:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), tipo)
            r._r.append(f)
        else:
            i = OxmlElement("w:instrText")
            i.set(qn("xml:space"), "preserve")
            i.text = texto
            r._r.append(i)


def figura_fluxo():
    # fluxo de uso na inspeção: quem faz o quê, do envio do código à decisão do revisor
    caixas = [("Desenvolvedor\nenvia o código", "#e6e5e0"), ("Sistema classifica\no tipo provável\nde defeito", "#dce8f7"),
              ("Sistema mostra\na explicação\n(indício no código)", "#dce8f7"), ("Revisor usa a pista\npara direcionar\na leitura", "#e6e5e0"),
              ("Revisor decide:\ncorrige, aceita\nou descarta", "#e6e5e0")]
    fig, ax = plt.subplots(figsize=(10, 2.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 2.4)
    ax.axis("off")
    for i, (texto, cor) in enumerate(caixas):
        x = 0.1 + i * 2
        ax.add_patch(FancyBboxPatch((x, 0.5), 1.6, 1.4, boxstyle="round,pad=0.05", facecolor=cor, edgecolor="#52514e"))
        ax.text(x + 0.8, 1.2, texto, ha="center", va="center", fontsize=11)
        if i < len(caixas) - 1:
            ax.annotate("", xy=(x + 2.0, 1.2), xytext=(x + 1.65, 1.2), arrowprops=dict(arrowstyle="->", color="#52514e"))
    ax.text(5, 0.15, "Caixas cinza: pessoas. Caixas azuis: o sistema. A decisão final é sempre do revisor.",
            ha="center", fontsize=10, color="#52514e")
    caminho = os.path.join(RES, "fluxo_inspecao.png")
    fig.tight_layout()
    fig.savefig(caminho, dpi=150)
    plt.close(fig)


def exemplo(id_):
    linha = codigos[codigos["id"] == id_]
    return linha["codigo_bruto"].iloc[0] if len(linha) else ""


# Capa
t = doc.add_heading("RELATÓRIO DO PROJETO", level=0)
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
par("**Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de "
    "Defeitos de Software**", centro=True)
par("Descrição técnica do projeto e material de estudo do grupo", centro=True, italico=True)
par("")
par("Universidade Presbiteriana Mackenzie, Faculdade de Computação e Informática (FCI)", centro=True)
par("Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito · Orientador: Luiz Carlos Machi Lozano",
    centro=True)
par(f"Gerado em {datetime.now():%d/%m/%Y} a partir dos resultados atuais do projeto", centro=True)
doc.add_page_break()

par("**SUMÁRIO**", centro=True)
par("(Se o sumário aparecer vazio, clique com o botão direito sobre ele no Word e escolha “Atualizar campo”.)",
    italico=True)
campo(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
doc.add_page_break()

# Parte I
h1("Parte I. Antes de começar")
h2("1. Como usar este relatório")
par("Este é o relatório único e atual do projeto. Ele explica tudo em ordem: primeiro o problema e os conceitos básicos, "
    "depois cada etapa do sistema na sequência em que os dados passam por ela, e por fim os resultados, as decisões "
    "tomadas e as perguntas que uma banca pode fazer. Nenhum conhecimento prévio é necessário.")
par("Este documento não é o texto da monografia. Ele descreve o projeto e serve de material de estudo; o texto do TCC "
    "será escrito pelo grupo a partir dele.")
item("Termos técnicos aparecem em **negrito** na primeira vez e são explicados ali mesmo; todos estão no Glossário.")
item("Nomes de arquivos, funções e atributos do código aparecem em `fonte de código`.")
item("Os quadros **Em resumo** fecham cada assunto, e os quadros **Se a banca perguntar** trazem respostas prontas.")
item("Todos os números foram lidos dos resultados do projeto no momento em que o relatório foi gerado "
     "(`python executar_pipeline.py` regenera tudo, inclusive este documento).")
item("Os relatórios das entregas semanais anteriores estão na pasta `historico/`, como material de acompanhamento.")

h2("2. O projeto em uma página")
par("**O problema.** Todo programa pode ter **defeitos** (*bugs*): trechos escritos de forma errada que fazem o programa "
    "dar resultado incorreto, travar ou ficar lento. Para encontrá-los, as equipes fazem **inspeção de código**: outra "
    "pessoa lê o código procurando problemas. Isso é lento e depende da experiência de quem revisa.")
par("**A ideia.** Um programa que lê um trecho de código com defeito e diz **que tipo de defeito** ele provavelmente tem, "
    "entre sete categorias (comissão, inicialização, computação, desempenho, controle, excesso e dados), com uma frase "
    "explicando o motivo quando há um indício claro no código.")
par("**Como.** Com **aprendizado de máquina**: em vez de programar regras à mão, mostramos ao computador centenas de "
    "exemplos de código com defeito, cada um com a categoria correta, e ele aprende os padrões que distinguem as categorias.")
par("**O caminho dos dados, em 7 etapas (o pipeline):**")
for i, passo in enumerate([
    f"**Base de dados:** 420 funções em Python escritas pelo grupo, cada uma com um defeito proposital de uma categoria "
    f"conhecida, mais {amp['total']} exemplos extras gerados automaticamente para o treino.",
    f"**Pré-processamento:** o código é padronizado (sem comentários e sem o nome da função) e transformado em "
    f"{n_atr} números que descrevem sua estrutura (os **atributos**).",
    "**Treino e avaliação:** um **Random Forest** aprende com 80% dos exemplos e é avaliado nos 20% restantes, que ele "
    "nunca viu.",
    "**Comparação:** o Random Forest é comparado com outros dois algoritmos nas mesmas condições.",
    "**Relevância e explicação:** mede-se quais atributos mais pesam em cada categoria, e eles viram frases explicativas.",
    "**Generalização:** testa-se o modelo em programas que ele nunca viu no treino.",
    "**Dashboard e relatório:** os resultados viram uma página web (`dashboard.html`) e este documento.",
], 1):
    numerado(f"{i}.", passo)
caixa("Os números finais", [
    f"Acerto no teste (84 trechos nunca vistos): **{pc(av['teste_acuracia'])}** "
    f"({acertos} de {len(preds)}); o acaso daria 14,3%. No ponto de partida do projeto: {pc(ini['teste_acuracia'])}.",
    f"F1 médio das 7 categorias no teste: **{n(av['teste_f1'])}** (ponto de partida: {n(ini['teste_f1'])}).",
    f"Com um algoritmo que o modelo nunca viu: F1 de **{n(g_fim['f1_nunca_visto'])}** (contra {n(g_fim['f1_visto'])} "
    f"com o algoritmo visto; ponto de partida: {n(g_ini['f1_nunca_visto'])}), a principal limitação.",
    f"Trocar o nome das variáveis não muda nenhuma previsão (no ponto de partida, "
    f"{pc(1 - est['robustez_inicial'], 0)} mudavam).",
    f"O modelo usa {n_atr} atributos, escolhidos para que cada um possa ser explicado.",
    "O teste tem 84 exemplos, 12 por categoria: cada acerto vale cerca de 1,2 ponto percentual. A melhora é modesta, e a "
    f"evidência principal dela está na validação cruzada ({n(ini['f1_validacao'], 3)} para {n(fim['f1_validacao'], 3)}).",
])

h2("3. Mapa do pipeline: quem produz o quê")
par("Cada etapa é um ou dois arquivos Python (**scripts**, programas executados de uma vez). A saída de uma etapa é a "
    "entrada da seguinte, e tudo fica gravado na pasta `resultados/`. O arquivo `executar_pipeline.py` roda as 7 etapas "
    "em ordem.")
tabela([
    ["Etapa", "Arquivo(s)", "Produz"],
    ["1. Base de dados", "dados/gerar_ampliacao.py, dados/construir_dataset.py",
     "erros_ampliacao.py, dataset_codigos.csv, dataset_ampliacao_codigos.csv"],
    ["2. Pré-processamento", "preprocessamento/preprocessamento.py", "dataset_features.csv (os 30 atributos)"],
    ["3. Treino e avaliação", "modelo/treinar_avaliar.py", "modelo_final.joblib, avaliacao_final.json, matriz de confusão"],
    ["4. Comparação", "modelo/comparacao_algoritmos.py", "comparacao_algoritmos.json e gráfico"],
    ["5. Relevância e explicação", "modelo/relevancia_explicacao.py", "relevancia.json, explicacoes.json, predicoes_teste.json"],
    ["6. Generalização", "modelo/generalizacao.py", "generalizacao.json e gráfico"],
    ["7. Dashboard e relatório", "dashboard.py, relatorio/gerar_relatorio.py", "dashboard.html, Relatorio_do_Projeto.docx"],
], "As 7 etapas do pipeline.", [1.5, 2.6, 2.4])
par("Fora do pipeline há o `modelo/estudo_decisoes.py`, rodado para **tomar as decisões** do modelo final (quais "
    "atributos, se a base extra compensa, qual configuração). As decisões ficaram fixas no código; o estudo pode ser "
    "rodado de novo para conferir, com resultado idêntico. Há também a ferramenta `modelo/classificar.py`, que aplica o "
    "modelo a qualquer arquivo Python.")
doc.add_page_break()

# Parte II
h1("Parte II. Fundamentos")
h2("4. Software, defeitos, testes e inspeção de código")
par("Um **software** é um conjunto de instruções escritas numa **linguagem de programação**. O texto dessas instruções é o "
    "**código-fonte**. Quando uma instrução está errada, temos um **defeito**, que pode causar uma **falha** (resposta "
    "errada, travamento) ou só deixar o programa pior (mais lento, mais difícil de manter).")
item("**Teste de software:** executar o programa com entradas conhecidas e conferir as saídas. Mostra que existe um "
     "problema, mas não diz onde nem de que tipo.")
item("**Inspeção (revisão) de código:** pessoas leem o código procurando problemas, sem executá-lo (Fagan, 1976; hoje de "
     "forma mais leve, o *modern code review*, segundo Bacchelli e Bird, 2013). Encontra defeitos cedo, mas consome tempo.")
par("O projeto apoia a **inspeção**: olha o código, sem executá-lo, e sugere o tipo de defeito para orientar o revisor. "
    "Ele não substitui o revisor.")

h2("5. As sete categorias de defeito")
par("As categorias vêm da Tabela 2 do artigo, baseada em Jones (2009), e são o **rótulo** que o modelo aprende a prever. "
    "Abaixo, cada uma com um exemplo real da base, sempre sobre o mesmo algoritmo (calcular a média), para comparar. "
    "A versão correta é:")
codigo("def calcular_media_correto(numeros):\n    soma = 0\n    for num in numeros:\n        soma += num\n"
       "    return soma / len(numeros) if numeros else 0")
DEF = {
    "comissao": "Implementação diferente do que foi especificado: o código resolve **outro problema**.",
    "inicializacao": "Uso de uma variável que **não recebeu valor inicial** (ou recebeu um valor de tipo errado).",
    "computacao": "Parecida com comissão, mas pontual: **um valor é calculado errado** (operador, constante ou conta trocada).",
    "desempenho": "Comandos ou laços **desnecessários** que deixam o código **lento**, embora o resultado esteja certo.",
    "controle": "**Desvio condicional** (if/while) usado de forma incorreta: condição invertida, laço que não para etc.",
    "excesso": "Trechos **irrelevantes e desnecessários**: variáveis nunca usadas, blocos que nunca executam.",
    "dados": "**Estrutura de dados manipulada incorretamente**: acessar posição inexistente, não tratar lista vazia.",
}
for i, c in enumerate(ORDEM_CAT, 1):
    h3(f"5.{i} {NOMES[c]}")
    par(DEF[c])
    ex = exemplo(f"calcular_media_{c}_v1")
    if ex:
        codigo(ex)
par("Cada exemplo tem um comentário curto que descreve o defeito, e a categoria aparece no nome da função. Isso serve para o grupo "
    "organizar a base, mas seria uma “cola” para o modelo; por isso nome e comentários são removidos antes de o modelo ver "
    "o código.")

h2("6. O mínimo de Python para entender o projeto")
tabela([
    ["Conceito", "O que é", "Exemplo"],
    ["Função", "Bloco de código com nome, que recebe entradas e devolve uma saída", "`def calcular_media(numeros):`"],
    ["Parâmetro", "A entrada que a função recebe", "`numeros`"],
    ["Variável / atribuição", "Um nome que guarda um valor; `=` dá o valor, `+=` soma ao valor atual", "`soma += num`"],
    ["Lista e índice", "Sequência de valores; a posição começa em 0; `lista[-1]` é a última", "`lista[i + 1]`"],
    ["`len(x)`", "Quantidade de elementos de x", "`len([5, 3, 8])` é 3"],
    ["Laço `for` / `while`", "Repete um bloco para cada elemento / enquanto a condição for verdadeira", "`while i < n:`"],
    ["`if` / `else`", "Executa um bloco só se a condição for verdadeira", "`if lista[i] == alvo:`"],
    ["`return`", "Devolve o resultado e termina a função", "`return soma`"],
    ["`break` / `continue`", "Sai do laço / pula para a próxima volta", "`if not trocado: break`"],
    ["Comentário", "Texto após `#`, ignorado pelo computador", "`# omite a inicialização`"],
], "Conceitos de Python usados no relatório.", [1.4, 3.0, 2.1])
par("Bibliotecas usadas: **pandas** (tabelas de dados), **scikit-learn** (algoritmos de aprendizado e métricas), "
    "**matplotlib/seaborn** (gráficos), **joblib** (salvar o modelo e rodar tarefas em paralelo), **python-docx** "
    "(este relatório) e o módulo **ast** do Python (ler a estrutura do código).")

h2("7. Inteligência Artificial e aprendizado de máquina")
par("**Aprendizado de máquina** (*machine learning*, ML) é a parte da **Inteligência Artificial** em que o computador "
    "aprende a partir de exemplos, em vez de seguir regras escritas por uma pessoa, como uma criança aprende a distinguir "
    "gatos de cachorros vendo muitos exemplos.")
tabela([
    ["Termo de ML", "Significado geral", "No projeto"],
    ["**Exemplo** (amostra)", "Um caso do qual o modelo aprende", "Uma função Python com defeito"],
    ["**Rótulo** (classe)", "A resposta certa daquele exemplo", "Uma das 7 categorias"],
    ["**Atributo** (*feature*)", "Um número que descreve o exemplo", "Ex.: quantos laços while; se usa variável sem valor"],
    ["**Modelo**", "A “regra” aprendida, que recebe atributos e devolve um rótulo", "O Random Forest treinado"],
    ["**Treinar** / **prever**", "Aprender com exemplos rotulados / usar em exemplo novo", "`fit` / `predict`"],
    ["**Aprendizado supervisionado**", "Aprender com exemplos que já têm a resposta", "Toda função tem categoria conhecida"],
], "Vocabulário básico de aprendizado de máquina.", [1.8, 2.3, 2.4])
item("**Overfitting** (sobreajuste, “decoreba”): o modelo memoriza o treino e vai mal em exemplos novos.")
item("**Generalização**: a capacidade de acertar exemplos **novos**, que é o que realmente importa.")
resumo("O projeto é um problema de classificação supervisionada: cada função é um exemplo, a categoria é o rótulo, a "
       "estrutura do código vira atributos numéricos, e o Random Forest aprende a ligar atributos a categorias.")
doc.add_page_break()

# Parte III
h1("Parte III. Etapa 1: os dados")
h2("8. A base escrita pelo grupo (dados/erros.py)")
algs = sorted(codigos["algoritmo"].unique())
par("O arquivo `dados/erros.py` foi escrito à mão pelo grupo. Ele tem **10 versões corretas** de referência (final "
    "`_correto`, que não entram no treino) e **420 funções com defeito**: 10 algoritmos-base × 7 categorias × 6 variantes. "
    "Os algoritmos-base são: " + ", ".join(f"`{a}`" for a in algs) + ".")
par("Cada nome segue a convenção `<algoritmo>_<categoria>_v<número>` (ex.: `busca_linear_dados_v3`). Como cada defeito "
    "foi escrito de propósito para uma categoria, o rótulo é conhecido por construção. A base é **balanceada**: 60 "
    "exemplos por categoria.")
par("`dados/construir_dataset.py` transforma as funções numa tabela **CSV** (planilha em texto): lista as funções com o "
    "módulo `inspect`, separa algoritmo, categoria e variante, guarda os parâmetros à parte e **remove a linha `def`**, "
    "porque o nome contém a categoria. O resultado é `resultados/dataset_codigos.csv`.")
caixa("Vazamento de rótulo (conceito-chave)", [
    "**Vazamento de rótulo** acontece quando a resposta aparece escondida na entrada. O nome da função "
    "(`..._inicializacao_v1`) e o comentário que descreve o defeito entregariam a categoria. Por isso ambos são "
    "removidos, e uma verificação automática confere que nenhum código limpo contém o nome de uma categoria.",
])

h2("9. Os exemplos extras de treino (dados/gerar_ampliacao.py)")
caixa("Como explicar em poucas frases", [
    "Para ter mais exemplos de treino, um programa pega a versão correta de cada algoritmo e faz pequenas alterações, "
    "uma de cada vez, do mesmo tipo das que o grupo fez à mão (por exemplo, trocar um `+` por um `-`, ou apagar a linha "
    "que dá valor inicial a uma variável).",
    "Cada versão alterada é **executada** para confirmar que o defeito é mesmo daquela categoria (por exemplo, um defeito "
    "de dados precisa causar um erro de posição inexistente; um de desempenho precisa dar o mesmo resultado, só que mais "
    "devagar). Versões repetidas, ou iguais a um exemplo do grupo, são descartadas.",
    f"Os {amp['total']} exemplos obtidos ({amp['por_categoria_selecionados']} por categoria) entram **só no treino**; toda "
    "avaliação usa apenas os 420 exemplos escritos pelo grupo.",
], "FFF6E5", "B26B00")
par("**Por que o gerador de exemplos extras foi mantido.** O estudo das decisões mediu o efeito com os "
    f"{n_atr} atributos finais: o maior ganho na validação ({n(P['7']['f1_validacao'], 3)} para "
    f"{n(P['6']['f1_validacao'], 3)}) vem dos exemplos extras. Eles são criados por alterações parecidas com as dos "
    "exemplos escritos à mão, e por isso o ganho com algoritmo nunca visto é pequeno "
    f"({n(P['7']['f1_algoritmo_nunca_visto'], 3)} para {n(P['6']['f1_algoritmo_nunca_visto'], 3)}): eles ajudam bastante "
    "em código parecido com o da base e pouco em programas novos.")
h3("9.1 Detalhes, para quem quiser se aprofundar")
par("A técnica de inserir pequenos defeitos controlados num programa correto se chama **mutação** (DeMillo, Lipton e "
    "Sayward, 1978); cada versão alterada é um **mutante**, e cada regra de alteração, um **operador**. Os operadores "
    "imitam os defeitos que o grupo escreveu: omitir uma inicialização, trocar um operador, inverter uma condição, laço "
    "além do limite, cópia da coleção dentro do laço, variável nunca usada, devolver outra coisa. Para detectar laço "
    "infinito sem travar o computador, o programa conta quantas linhas o mutante executa (acima de 20.000, considera-se "
    "que o laço não termina).")
linhas = [["Categoria", "Gerados", "Repetidos", "Comportamento não confere", "Aceitos"]]
for c in ["inicializacao", "computacao", "controle", "dados", "desempenho", "excesso", "comissao"]:
    e = amp["categorias"][c]
    linhas.append([NOMES[c], e["gerados"], e["repetidos"], e["comportamento_invalido"], e["aceitos"]])
tabela(linhas, "O que aconteceu com as versões alteradas geradas pelo programa.")
par(f"Muitas alterações simples **já existiam** na base do grupo (“repetidos”). Para manter o balanceamento, o mesmo número "
    f"é escolhido por categoria: {amp['por_categoria_selecionados']}, limitado pela categoria dados, a que teve menos versões "
    "aceitas. Exemplo de exemplo extra (categoria dados):")
codigo(amp_cod[amp_cod["categoria"] == "dados"]["codigo_bruto"].iloc[0])
banca("como vocês geraram os exemplos extras?",
      "Um programa faz pequenas alterações nas versões corretas, do mesmo tipo das que fizemos à mão, executa cada versão "
      "para confirmar que o defeito é da categoria certa e descarta repetições. Esses exemplos entram só no treino; toda "
      "avaliação usa apenas os exemplos que escrevemos.")
doc.add_page_break()

# Parte IV
h1("Parte IV. Etapa 2: do código aos números")
h2("10. A árvore sintática (AST) e a padronização")
par("O primeiro passo é transformar o texto do código numa **AST** (*Abstract Syntax Tree*, árvore sintática abstrata): "
    "uma árvore em que cada **nó** é uma parte do código (um laço, uma atribuição, uma soma, um nome). Exemplo, a linha "
    "`soma += num`:")
codigo("AugAssign            <- atribuicao aumentada (+=)\n ├── target: Name 'soma'\n ├── op: Add          <- a operacao e soma\n"
       " └── value: Name 'num'")
par("A padronização em `preprocessamento/preprocessamento.py`: remonta a função com um nome neutro (`_f`), converte em AST "
    "(**comentários não existem na AST** e somem), remove a *docstring* e regera o texto com `ast.unparse`, o que padroniza "
    "espaços e aspas. Antes e depois:")
ex_id = "calcular_media_inicializacao_v1"
codigo(exemplo(ex_id))
codigo(feats.loc[feats["id"] == ex_id, "codigo_limpo"].iloc[0])

h2(f"11. Os {n_atr} atributos")
par("O modelo só trabalha com números. Cada função vira um **vetor de atributos**: uma lista de números, sempre na mesma "
    "ordem, em que cada posição mede uma característica da estrutura do código. Uma classe chamada `_Analisador` percorre a "
    "AST nó por nó (padrão **visitante**) e vai contando: achou um `while`, soma 1; achou uma comparação, soma 1. Alguns "
    "atributos analisam o fluxo, como `uso_antes_definicao`, que percorre os comandos em ordem guardando quais variáveis "
    "já receberam valor e conta cada leitura de uma variável que ainda não recebeu.")
par(f"O extrator calcula {len(TODAS_FEATURES)} atributos candidatos, mas o modelo final usa só **{n_atr}**, escolhidos "
    "pela curva de seleção (Seção 21) para que cada um possa ser explicado sem olhar o código:")
linhas = [["Grupo", "Atributo", "O que mede"]]
for g, atrs in GRUPOS_ATRIBUTOS_FINAIS.items():
    for i, a in enumerate(atrs):
        linhas.append([f"**{NOMES_GRUPOS[g]}**" if i == 0 else "", f"`{a}`", DESCRICAO_ATRIBUTOS[a]])
tabela(linhas, f"Os {n_atr} atributos do modelo final, agrupados.", [1.6, 2.2, 2.7])
par("Todos dependem só da **estrutura** do código, nunca do nome das variáveis ou de comentários; por isso renomear "
    "variáveis não muda nenhuma previsão. O resultado é `resultados/dataset_features.csv`: uma linha por função, com "
    f"identificação, categoria, código limpo e as {n_atr} colunas de atributos. Trecho de três linhas:")
cols_ex = ["uso_antes_definicao", "custosas_em_lacos", "num_while", "num_break", "indice_constante"]
ids_ex = ["calcular_media_inicializacao_v1", "calcular_media_desempenho_v3", "calcular_media_controle_v1"]
tabela([["Função"] + cols_ex] + [[i] + [int(feats.loc[feats["id"] == i, c].iloc[0]) for c in cols_ex]
                                 for i in ids_ex if i in set(feats["id"])], "Parte do vetor de atributos de três funções.")
resumo("O código vira uma AST (sem comentários e sem nome), a AST é percorrida contando estruturas, e o resultado é "
       "um vetor de 30 números por função.")
doc.add_page_break()

# Parte V
h1("Parte V. O modelo")
h2("12. Árvore de decisão")
par("Uma **árvore de decisão** é uma sequência de perguntas de sim/não sobre os atributos, como o jogo “20 perguntas”:")
codigo("uso_antes_definicao > 0 ?\n ├── sim  -> Inicializacao\n └── nao  -> custosas_em_lacos > 0 ?\n"
       "              ├── sim -> Desempenho\n              └── nao -> num_while > 0 ? ...")
par("A árvore é construída a partir do treino: em cada ponto, escolhe a pergunta que melhor separa as categorias, medido "
    "pela **impureza de Gini** (um grupo é “puro” quando todos os exemplos dele são da mesma categoria). Cada final de "
    "caminho é uma **folha**. Uma árvore sozinha tende ao **overfitting**.")
h2("13. Random Forest")
par("O **Random Forest** (Breiman, 2001) treina **muitas árvores diferentes** e faz uma **votação**: é um **método de "
    "conjunto** (*ensemble*). As árvores ficam diferentes por dois sorteios: cada uma treina com um sorteio dos exemplos "
    "(**bootstrap**) e, em cada pergunta, só pode escolher entre alguns atributos sorteados. A fração de votos de cada "
    "categoria funciona como **confiança** da previsão.")
tabela([
    ["Hiperparâmetro", "O que controla", "Valor"],
    ["n_estimators", "número de árvores", str(av["config_rf"].get("n_estimators"))],
    ["class_weight", "balanced: mesmo peso para todas as categorias", str(av["config_rf"].get("class_weight"))],
    ["max_features", "atributos sorteados por pergunta", f"raiz quadrada do total (≈{round(n_atr ** 0.5)})"],
    ["random_state", "**semente**: fixa os sorteios para os resultados serem sempre os mesmos", "42"],
], "Configuração do Random Forest final (os demais hiperparâmetros ficam no padrão).")
codigo("modelo = RandomForestClassifier(n_estimators=300, class_weight='balanced', random_state=42)\n"
       "modelo.fit(X_treino, y_treino)            # treinar\nmodelo.predict(X_teste)                   # prever\n"
       "modelo.predict_proba(X_teste)             # confianca (fracao de votos)")
h2("14. Os dois algoritmos da comparação")
item("**Árvore de Decisão** isolada: uma árvore só; mostra o ganho de usar uma floresta.")
item("**Regressão Logística:** classificador **linear** que dá um peso a cada atributo e transforma a soma ponderada numa "
     "probabilidade por categoria. Precisa de **padronização** (`StandardScaler`, atributos com média 0 e desvio 1), feita "
     "dentro de um **Pipeline** para usar só os dados de treino de cada rodada.")
doc.add_page_break()

# Parte VI
h1("Parte VI. Como se avalia um modelo")
h2("15. Treino e teste: a divisão 80/20")
par(f"A base é dividida em **treino** ({av['n_treino']} exemplos, 80%), com o qual o modelo aprende e todas as decisões "
    f"são tomadas, e **teste** ({av['n_teste']} exemplos, 20%), guardado como uma prova lacrada. A divisão é "
    "**estratificada** (12 exemplos de cada categoria no teste) e usa a semente 42 (**reprodutibilidade**).")
h2("16. As métricas")
tabela([
    ["Métrica", "Pergunta que responde", "Como calcular"],
    ["**Acurácia**", "De todos os exemplos, quantos o modelo acertou?", "acertos ÷ total"],
    ["**Precisão**", "Quando o modelo diz “é dados”, quantas vezes acerta?", "acertos da categoria ÷ previsões da categoria"],
    ["**Recall**", "Dos exemplos que são “dados”, quantos o modelo encontrou?", "acertos da categoria ÷ exemplos da categoria"],
    ["**F1-score**", "Um número que equilibra precisão e recall", "2 × P × R ÷ (P + R)"],
    ["**F1 macro**", "O F1 médio do modelo", "média do F1 das 7 categorias"],
], "Métricas de classificação.", [1.3, 2.8, 2.4])
par("**Referência:** com 7 categorias equilibradas, um chute acertaria 1 em 7 (**acaso** = 14,3%). A **matriz de "
    "confusão** é uma tabela de categoria real × prevista: a diagonal mostra os acertos; o resto, quem é confundido com quem.")
h2("17. Validação cruzada")
par("Para decidir sem usar o teste, usa-se a **validação cruzada** dentro do treino: os 336 exemplos são divididos em 5 "
    "partes; o modelo treina com 4 e é avaliado na 5ª; repete-se até cada parte ser avaliada uma vez; e tudo é repetido 3 "
    "vezes com embaralhamentos diferentes (**5 × 3 = 15 medidas**). Reporta-se a **média** e o **desvio-padrão**. Os "
    "exemplos extras entram só na parte de treino de cada rodada.")
h2("18. A regra de ouro: o teste é lido uma única vez")
item("Toda escolha (atributos, exemplos extras, configuração) usa só o treino.")
item("O teste é lido **uma vez por configuração**, depois de ela estar definida, apenas para registro.")
item("Uma única semente (42), sem rodar várias e escolher a melhor; nenhum exemplo difícil removido.")
banca("como vocês garantem que não houve trapaça nos números?",
      "Todas as decisões foram tomadas com os dados de treino, por validação cruzada; o teste foi lido uma vez por "
      "configuração; a semente é fixa e um comando regenera todos os números; e há verificação automática contra "
      "vazamento de rótulo.")
h2("19. Generalização: algoritmo-base nunca visto")
par("Cada exemplo do teste tem “irmãos” no treino (o mesmo algoritmo com o mesmo tipo de defeito). Para saber se o modelo "
    "aprendeu **o defeito** e não **o programa**, usa-se o teste de **deixar um grupo de fora** (*leave-one-group-out*): o "
    "modelo treina com 9 dos 10 algoritmos (e sem os exemplos extras gerados a partir do 10º), é testado no algoritmo que "
    "ficou de fora, e isso se repete para os 10. Compara-se com uma validação comum, em que todos os algoritmos aparecem "
    "no treino.")
h2("20. Robustez a nomes de variáveis")
par("Um defeito não muda se trocarmos o nome de uma variável. `modelo/reescrita.py` reescreve o código de teste com "
    "comentários extras, com nomes curtos (`v0`, `v1`…) e com nomes longos, e confere quantas previsões continuam iguais.")
doc.add_page_break()

# Parte VII
h1("Parte VII. Como o modelo final foi escolhido")
h2("21. A evolução, uma mudança por vez")
par("O `modelo/estudo_decisoes.py` testou cada mudança isoladamente e decidiu por uma **regra fixada antes**: nenhuma das "
    "duas métricas de treino (F1 na validação e F1 com algoritmo nunca visto) pode cair mais de 0,01, e a soma das duas "
    "variações precisa ser positiva. O teste aparece só como registro.")
linhas = [["Passo", "Atributos", "F1 validação", "F1 nunca visto", "Estável a nomes", "F1 teste", "Decisão"]]
for p in passos:
    linhas.append([p["passo"], p["n_atributos"], n(p["f1_validacao"], 3), n(p["f1_algoritmo_nunca_visto"], 3),
                   pc(p["robustez_nomes"], 0), n(p["teste_f1"], 3), "mantido" if p["adotado"] else "não adotado"])
tabela(linhas, "Evolução passo a passo (validação e nunca visto medidos no treino).", [2.2, 0.6, 0.7, 0.7, 0.7, 0.6, 0.8])
figura("estudo_evolucao.png", "F1 na validação e com algoritmo nunca visto a cada passo; faixas cinza são mudanças não "
       "adotadas.", 5.8)
par(f"Nota sobre os dois números de “nunca visto”: nesta tabela ele é medido só no treino (336 exemplos), durante as "
    f"decisões ({n(P['0']['f1_algoritmo_nunca_visto'], 3)} para {n(P['6']['f1_algoritmo_nunca_visto'], 3)}); na Seção 24 é "
    f"medido nos 420 exemplos ({n(g_ini['f1_nunca_visto'], 3)} para {n(g_fim['f1_nunca_visto'], 3)}). São duas medidas do "
    "mesmo conceito, feitas sobre conjuntos diferentes, por isso os valores não coincidem.", italico=True)
par(f"**Passo 1: retirar `num_caracteres`.** O número de caracteres do código muda só por trocar o nome de uma variável. "
    + (f"Ele era o atributo mais usado na primeira avaliação ({pc(gini_semana1)} da importância de Gini). " if gini_semana1 else "")
    + f"Com nomes longos, {pc(1 - P['0']['robustez_nomes'], 0)} das previsões do modelo inicial mudavam. Sem ele, nenhuma "
    f"muda, e as duas métricas de treino ainda melhoraram ({n(P['0']['f1_validacao'], 3)} para {n(P['1']['f1_validacao'], 3)}). "
    "Ele era um **atalho**: funcionava na base porque todo o código foi escrito pelo grupo com o mesmo estilo de nomes.")
par("**Passos 2 e 3.** Retirar também `num_linhas` piorou as métricas. Os 15 atributos específicos criados para comissão, "
    "computação e dados tiveram efeito nulo sozinhos. Ambos não foram adotados.")
par(f"**Passo 4: exemplos extras no treino.** A maior melhora ({n(P['1']['f1_validacao'], 3)} para "
    f"{n(P['4']['f1_validacao'], 3)} na validação).")
par("**Passo 4b: reteste dos atributos específicos com os exemplos extras.** Incluído depois de ver o passo 3 (e por isso "
    "declarado como reteste); mantido por margem mínima.")
cfg = est["ajuste"]
pad = cfg["Padrão (300 árvores)"]["f1_media"]
par("**Ajuste de parâmetros.** Cinco configurações testadas na validação cruzada:")
tabela([["Configuração", "Por quê", "F1 validação", "Ganho"]] +
       [[k, v["justificativa"], f"{n(v['f1_media'], 3)} ± {n(v['f1_desvio'], 3)}", n(v["f1_media"] - pad, 3)]
        for k, v in cfg.items()], "Configurações do Random Forest testadas.", [2.0, 2.4, 1.1, 0.7])
par(f"Nenhuma alternativa ganhou o mínimo de 0,005; ficou **{est['config_escolhida']}**. O ganho com ajuste é pequeno, e "
    "isso é um resultado válido: o limite está nos dados e nos atributos.")
h3("21.1 Passo 6: simplificar para 30 atributos")
par(f"Até o passo 4b, o modelo usava {P['4b']['n_atributos']} atributos, demais para o grupo explicar um a um. Os atributos "
    "foram ordenados pela relevância por permutação (medida no treino) e o modelo foi avaliado com os k mais relevantes:")
tabela([["k (atributos)"] + [c["k"] for c in est["curva_selecao"]],
        ["F1 validação"] + [n(c["f1_validacao"], 3) for c in est["curva_selecao"]],
        ["F1 nunca visto"] + [n(c["f1_algoritmo_nunca_visto"], 3) for c in est["curva_selecao"]]],
       "Curva de seleção de atributos (treino).")
figura("estudo_curva_selecao.png", "Desempenho com os k atributos mais relevantes; faixa cinza: 20 a 30 atributos.", 5.0)
par(f"Na faixa de 20 a 30 atributos (tamanho em que cada um pode ser explicado de cor), nenhum k ficou dentro da tolerância "
    f"de 0,01 do conjunto completo; foi escolhido o melhor equilíbrio da faixa, **k = {est['k_escolhido']}**. A "
    f"simplificação custou {n(P['4b']['f1_validacao'] - P['6']['f1_validacao'], 3)} de F1 na validação e "
    f"{n(P['4b']['f1_algoritmo_nunca_visto'] - P['6']['f1_algoritmo_nunca_visto'], 3)} com algoritmo nunca visto: uma troca "
    "consciente de um pouco de desempenho por um modelo que o grupo consegue explicar. A ordem dos atributos foi medida no "
    "mesmo treino em que a curva é calculada, o que torna a curva levemente otimista. O teste tem 84 exemplos, 12 por "
    "categoria, e cada acerto vale cerca de 1,2 ponto percentual: a diferença no teste "
    f"({n(P['0']['teste_f1'], 3)} para {n(P['6']['teste_f1'], 3)}) equivale a poucos exemplos e deve ser lida como indício, "
    "não como prova. A evidência principal da melhora, que é modesta, está na validação cruzada "
    f"({n(P['0']['f1_validacao'], 3)} para {n(P['6']['f1_validacao'], 3)}).")
h3("21.2 Passo 7: os exemplos extras continuam compensando")
par(f"Com os {n_atr} atributos, retirar os exemplos extras derrubaria a validação de {n(P['6']['f1_validacao'], 3)} para "
    f"{n(P['7']['f1_validacao'], 3)}. Por isso eles foram mantidos.")
banca("por que 30 atributos e não todos?",
      "Para que cada atributo possa ser explicado. A curva de seleção mostrou que, com 30, o modelo perde pouco (cerca de "
      "0,02 de F1 na validação) e continua acima do ponto de partida; preferimos um modelo explicável a ganhar esses "
      "centésimos.")

# Parte VIII
h1("Parte VIII. Os resultados do modelo final (etapas 3 a 6)")
h2("22. Desempenho no teste e por categoria")
par(f"No teste (84 exemplos, lido uma vez): acurácia de **{pc(av['teste_acuracia'])}** e F1 macro de "
    f"**{n(av['teste_f1'])}**. Com 12 exemplos por categoria, cada acerto vale cerca de 1,2 ponto percentual, então as "
    "diferenças entre categorias e entre versões do modelo no teste devem ser lidas com cautela.")
linhas = [["Categoria", "Precisão", "Recall", "F1"]]
for c in sorted(av["teste_por_categoria"], key=lambda c: -av["teste_por_categoria"][c]["f1"]):
    v = av["teste_por_categoria"][c]
    linhas.append([NOMES[c], n(v["precisao"]), n(v["recall"]), n(v["f1"])])
tabela(linhas, "Métricas por categoria no teste (12 exemplos por categoria).")
figura("avaliacao_confusao.png", "Para onde vão os exemplos de cada categoria (treino; cada exemplo classificado por um "
       "modelo que não o viu).", 4.8)
par("Como o teste tem só 12 exemplos por categoria, as porcentagens de confusão são medidas no treino (cada exemplo "
    "classificado por um modelo treinado sem ele). As confusões mais frequentes:")
for d in av["pares_confundidos"][:5]:
    item(d["frase"][0].upper() + d["frase"][1:] + ".")
par("**Por que comissão, computação e dados são difíceis?** Elas são definidas pelo **significado** do código (o que ele "
    "deveria fazer), não pela forma. Um índice deslocado pode ser erro de cálculo (computação) ou acesso a uma posição "
    "inexistente (dados), dependendo da intenção do programador, que não está escrita no código. Além disso, 6 exemplos de "
    "dados têm código idêntico à versão correta (o defeito descrito é a falta de validação da entrada); eles foram "
    "mantidos na base.")
h3("22.1 Decisão: manter as 7 categorias")
par(f"Comissão e computação são as categorias que mais se confundem. Unir as duas foi testado: o F1 de validação subiria de "
    f"{n(P['6']['f1_validacao'], 3)} para {n(alt['f1_validacao'], 3)} (no teste, de {n(P['6']['teste_f1'], 3)} para "
    f"{n(alt['teste_f1'], 3)}). **O projeto mantém as 7 categorias** da Tabela 2 do artigo-base, por dois motivos: parte "
    "do ganho vem apenas de o problema ter uma categoria a menos (o acaso sobe de 14% para 17%), e mudar a taxonomia do "
    "artigo de referência está fora do escopo deste trabalho. O teste fica registrado como limitação discutida: as "
    "definições das duas categorias se sobrepõem na forma do código (a própria Tabela 2 descreve computação como "
    "“similar ao defeito de comissão”). Essa decisão vale para todo o projeto: modelo, dashboard e relatório usam 7 "
    "categorias.")

h2("23. Comparação com outros algoritmos")
linhas = [["Algoritmo", "F1 validação (média ± desvio)", "Acurácia teste", "F1 teste"]]
for k, v in comp["algoritmos"].items():
    linhas.append([k, f"{n(v['f1_media'], 3)} ± {n(v['f1_desvio'], 3)}", pc(v["teste_acuracia"]), n(v["teste_f1"], 3)])
for k, v in comp["baselines"].items():
    linhas.append([f"Baseline: {k}", f"{n(v['f1_media'], 3)} ± {n(v['f1_desvio'], 3)}", pc(v["teste_acuracia"]),
                   n(v["teste_f1"], 3)])
tabela(linhas, "Comparação nas mesmas condições do modelo final, com dois baselines nas mesmas partições.")
figura("comparacao_algoritmos.png", "F1 médio e variação na validação cruzada.", 4.6)
par("Os baselines dão a escala do resultado. O Dummy prevê a categoria mais frequente ou sorteia categorias na "
    "proporção do treino. As regras sobre a AST não aprendem com os dados: aplicam, em ordem, uma regra fixa por "
    "categoria, escrita a partir das definições (variável lida antes de receber valor ou iniciada com None indica "
    "inicialização; chamada que percorre a coleção ou fatiamento dentro de laço indica desempenho; if com condição "
    "constante, operação entre operandos idênticos ou função aninhada indica excesso; posição fixa acessada sem verificar "
    "se a coleção está vazia indica dados; o resto fica como comissão).")
par("Teste pareado nas 15 partições. " + " ".join(
    f"Contra a {k}, o Random Forest foi melhor em {v['vitorias_rf']} das {v['particoes']} partições, com diferença média "
    f"de {n(v['diferenca_media'], 3)} (t corrigido: p = {n(v['p_t_corrigido'], 3)}; Wilcoxon: p = {n(v['p_wilcoxon'], 4)})."
    for k, v in comp["teste_pareado"].items()) +
    " O t corrigido de Nadeau e Bengio (2003) leva em conta que as partições compartilham exemplos; o Wilcoxon trata as "
    "15 medidas como independentes e é usado como complemento. Como os resultados vêm de uma única base, sintética, não "
    "se afirma superioridade geral de um modelo.")
rf = comp["algoritmos"]["Random Forest"]
melhor = max(comp["algoritmos"], key=lambda k: comp["algoritmos"][k]["f1_media"])
if melhor == "Random Forest":
    par("Com os 30 atributos finais, o Random Forest tem o melhor F1 de validação dos três. A árvore isolada fica abaixo, o "
        "que mostra o ganho de combinar muitas árvores. Observação: na versão anterior, com 100 atributos, a Regressão "
        "Logística ficava ligeiramente à frente; com menos atributos, a vantagem do modelo linear desapareceu.")
else:
    par(f"A {melhor} teve F1 de validação um pouco maior que o Random Forest; o Random Forest foi mantido por ser o modelo "
        "do artigo e por fornecer a relevância usada nas explicações.")

h2("24. Generalização")
figura("generalizacao_visto_nao_visto.png", "F1 com o algoritmo presente no treino e com o algoritmo nunca visto, antes e "
       "depois do refinamento.", 4.8)
par(f"Ponto de partida: F1 {n(g_ini['f1_visto'])} com algoritmo visto e {n(g_ini['f1_nunca_visto'])} com algoritmo nunca "
    f"visto. Modelo final: {n(g_fim['f1_visto'])} e {n(g_fim['f1_nunca_visto'])}. A generalização para programas novos "
    "melhorou, mas a distância entre as duas situações continua: parte do acerto vem de reconhecer programas parecidos com "
    "os do treino. É a principal limitação do trabalho. Este “nunca visto” é medido nos 420 exemplos; o da Seção 21 é "
    "medido só no treino, por isso os valores são um pouco diferentes.")
reg = gen["regras_ast"]
par(f"O baseline por regras sobre a AST não aprende com os dados, então aplicá-lo às 420 funções equivale a testar com "
    f"todo algoritmo fora: F1 de {n(reg['f1_macro'], 3)}. Em inicialização, só as duas regras da categoria já chegam a F1 "
    f"de {n(reg['f1_por_categoria']['inicializacao'])}, sinal de que parte do acerto nessa categoria vem da forma como o "
    "defeito foi inserido.")
pa = g_fim["por_algoritmo"]
tabela([["Algoritmo-base", "Acurácia (visto)", "Acurácia (nunca visto)"]] +
       [[a, pc(v["visto"], 0), pc(v["nunca_visto"], 0)] for a, v in sorted(pa.items(), key=lambda kv: kv[1]["nunca_visto"])],
       "Acurácia por algoritmo-base no modelo final.")
par(f"Robustez: com comentários extras, nomes curtos ou nomes longos, {pc(gen['robustez']['nomes longos'], 0)} das "
    "previsões do teste continuam iguais.")
doc.add_page_break()

# Parte IX
h1("Parte IX. O “sistema especialista” e a explicação (etapa 5)")
h2("25. Por que o termo “sistema especialista” se aplica")
par("Um **sistema especialista** clássico tem uma **base de conhecimento** (regras do tipo “SE a variável é usada antes "
    "de ter valor ENTÃO é inicialização”, escritas por especialistas) e explica suas conclusões. Aqui, o conhecimento é "
    "**extraído dos dados**: o modelo aprende quais características indicam cada categoria, a análise de relevância "
    "revela quais pesam mais, e esses atributos viram frases de explicação. O modelo treinado faz o papel da base de "
    "conhecimento, e daí vem o nome “sistema especialista **baseado em Machine Learning**”.")
h2("26. Relevância dos atributos")
item("**Gini:** quanto cada atributo foi usado pelas árvores, medido no treino.")
item("**Permutação:** quanto o F1 cai quando os valores de um atributo são embaralhados, em dados que o modelo não viu.")
figura("relevancia_gini_permutacao.png", "Relevância dos 30 atributos: Gini (esquerda) e permutação (direita).", 6.2)
top = sorted(rel["permutacao_geral"], key=lambda a: -rel["permutacao_geral"][a])[:5]
par("Os mais relevantes por permutação: " + ", ".join(f"`{a}`" for a in top) + ".")
par("Um ponto de atenção: `num_linhas` é o atributo mais relevante por permutação, mas mede tamanho, e o tamanho pode "
    "refletir qual algoritmo é, e não o tipo de defeito. Tirá-lo piorou as duas métricas de treino (passo 2 da Seção 21), "
    "por isso ele foi mantido, mas o caso é parecido com o de `num_caracteres` e merece cuidado.")
h2("27. Como a explicação é gerada")
par("A mesma permutação é medida **para cada categoria separadamente**. Para cada categoria, entram na explicação apenas os "
    f"atributos cujo efeito passa do **limiar de {n(expl['limiar'], 3)}** no F1 daquela categoria. O limiar é o maior entre "
    f"0,02 e o **ruído típico** ({n(rel['ruido_tipico'], 3)}), a variação normal da relevância entre as partes da validação: "
    "abaixo disso o efeito não se distingue do acaso e não pode ser apresentado como “o motivo”.")
tabela([["Categoria", "Indícios usados na explicação"]] +
       [[NOMES[c], ", ".join(f"`{a}`" for a in v) or "nenhum acima do limiar, usa a frase genérica"]
        for c, v in expl["atributos_chave"].items()], "Indícios por categoria, extraídos do modelo final.")
par("A função `gerar_explicacao` (em `modelo/explicacao.py`) pega os indícios da categoria prevista, procura o primeiro "
    "presente no trecho e devolve “Classificado como <Categoria>: <frase>.”. Quando a categoria não tem indício acima do "
    "limiar, devolve: “Esta categoria não tem um único indício estrutural dominante nos dados atuais; a classificação se "
    "baseia no padrão geral do código.” Quando tem, mas nenhum aparece no trecho, diz isso e recomenda revisão manual.")
par(f"No teste, {com_sinal} das {len(preds)} previsões são explicadas por um indício presente no código. Comissão, "
    "computação e dados não têm indício acima do limiar, o que é coerente com serem as categorias que dependem do "
    "significado.")
for p_ in [x for x in preds if x["acertou"] and not any(s in x["explicacao"] for s in SEM_SINAL)][:2]:
    codigo(p_["codigo"])
    par(f"Explicação gerada: {p_['explicacao']} (confiança {pc(p_['confianca'], 0)})", italico=True)
h2("28. A ferramenta e o dashboard")
par("`python modelo/classificar.py arquivo.py` classifica cada função de um arquivo Python qualquer e mostra a categoria, a "
    "confiança, a segunda opção, a explicação e as linhas do código que dispararam os indícios. Exemplo com um arquivo novo:")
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
codigo("\n".join(saida))
par("O modelo foi treinado só com código **com** defeito: ele diz que tipo de defeito o trecho mais parece ter, não se o "
    "trecho tem defeito. O `dashboard.html` reúne os resultados, três cenários de uso e as 84 previsões do teste com a "
    "explicação de cada uma (inclusive os erros).")
doc.add_page_break()

# Parte X
h1("Parte X. Aplicação no processo de inspeção")
h2("29. O sistema dentro de uma equipe de desenvolvimento")
par("Esta parte olha o projeto do ponto de vista de Sistemas de Informação: quem usaria a ferramenta, em que momento do "
    "trabalho e com quais limites.")
h3("29.1 Quem usa")
item("**Desenvolvedor:** antes de pedir a revisão, roda a ferramenta nas funções que alterou e vê o tipo provável de defeito.")
item("**Revisor de código:** usa a categoria e o indício apontado para decidir por onde começar a leitura.")
item("**Líder técnico:** pode acompanhar quais tipos de defeito aparecem com mais frequência e orientar a equipe.")
h3("29.2 Fluxo de uso")
figura_fluxo()
figura("fluxo_inspecao.png", "Fluxo de uso do sistema na inspeção de código.", 6.3)
par("O sistema **apoia** o revisor e não o substitui: ele dá uma pista sobre o tipo de defeito, e quem decide o que fazer "
    "com o código é sempre a pessoa que revisa.")
h3("29.3 Requisitos")
par("**Funcionais**")
numerado("RF1.", "Classificar cada função de um arquivo Python em uma das 7 categorias de defeito.")
numerado("RF2.", "Mostrar a confiança da classificação e a segunda categoria mais provável.")
numerado("RF3.", "Mostrar a explicação da classificação, ou avisar quando não há indício claro no código.")
numerado("RF4.", "Indicar as linhas do código que dispararam os indícios.")
numerado("RF5.", "Gerar o painel (dashboard) e este relatório com os resultados da avaliação.")
par("**Não funcionais**")
numerado("RNF1.", "Funcionar localmente, sem enviar código a terceiros (nenhum script do projeto acessa a rede).")
numerado("RNF2.", "Responder em segundos: classificar um arquivo leva cerca de 2 segundos, quase todos para carregar as bibliotecas.")
numerado("RNF3.", "Ter resultados reproduzíveis: com a semente fixa, rodar de novo dá os mesmos números.")
numerado("RNF4.", "Mostrar mensagens e explicações em português, em linguagem simples.")
h3("29.4 O que o sistema não faz")
item("Não diz se há defeito; só indica o tipo mais provável, supondo que o trecho tem defeito.")
item("Só analisa código Python.")
item("Só foi avaliado em código sintético, escrito pelo grupo. A checagem com código real (por exemplo, a base pública "
     "QuixBugs) fica como trabalho futuro.")
h3("29.5 Exemplos de uso")
par("Os três cenários de uso do dashboard, em resumo:")
tabela([["Função", "Classificação", "Explicação", "Como ajuda o revisor"]] +
       [[f"`{c['algoritmo']}`", f"{NOMES[c['prevista']]} ({pc(c['confianca'], 0)})", c["explicacao"],
         AJUDA_REVISOR[c["prevista"]]] for c in escolher_cenarios(preds)],
       "Cenários de uso (trechos do conjunto de teste).", [1.1, 1.1, 2.3, 2.0])
doc.add_page_break()

# Parte XI
h1("Parte XI. Como rodar e onde está cada coisa")
h2("30. Rodando o projeto")
numerado("1.", "Instalar o Python 3 e as bibliotecas: `pip install pandas numpy scikit-learn joblib matplotlib seaborn python-docx`.")
numerado("2.", "Na pasta do projeto: `python executar_pipeline.py` (roda as 7 etapas; para se alguma falhar).")
numerado("3.", "Abrir `dashboard.html` no navegador e este `Relatorio_do_Projeto.docx` no Word.")
h2("31. Mapa de arquivos")
tabela([
    ["Arquivo / pasta", "Para que serve"],
    ["dados/erros.py", "as 420 funções com defeito escritas pelo grupo e as 10 versões corretas"],
    ["dados/gerar_ampliacao.py e erros_ampliacao.py", "os exemplos extras de treino (o segundo é gerado pelo primeiro)"],
    ["dados/construir_dataset.py", "transforma as funções em tabelas CSV"],
    ["preprocessamento/preprocessamento.py", "padronização por AST, cálculo dos atributos e a lista dos 30 finais"],
    ["preprocessamento/atributos_especificos.py", "atributos candidatos de comissão, computação e dados"],
    ["modelo/comum.py", "decisões do modelo final e funções compartilhadas"],
    ["modelo/treinar_avaliar.py", "etapa 3: treino e avaliação"],
    ["modelo/comparacao_algoritmos.py", "etapa 4: comparação"],
    ["modelo/relevancia_explicacao.py, explicacao.py", "etapa 5: relevância e explicação"],
    ["modelo/generalizacao.py, reescrita.py", "etapa 6: algoritmo nunca visto e robustez a nomes"],
    ["modelo/estudo_decisoes.py", "estudo que embasou as decisões (fora do pipeline)"],
    ["modelo/classificar.py", "ferramenta para classificar um arquivo qualquer"],
    ["dashboard.py e relatorio/gerar_relatorio.py", "etapa 7: dashboard.html e este relatório"],
    ["executar_pipeline.py", "roda as 7 etapas"],
    ["resultados/", "todas as saídas: CSV, JSON, figuras, modelo salvo"],
    ["historico/", "material das entregas semanais anteriores (não faz parte da versão final)"],
    ["diario_de_decisoes.md", "o que o grupo testou, decidiu e por quê"],
    ["docs/uso_de_ia.md", "declaração do uso de ferramentas de IA no projeto"],
], "Arquivos do projeto.", [2.7, 3.8])
doc.add_page_break()

# Parte XII
h1("Parte XII. Para a defesa")
h2("32. Limitações")
item("**Base sintética:** defeitos escritos pelo grupo sobre 10 algoritmos curtos; o desempenho em código real não foi medido.")
item(f"**Generalização:** com algoritmos nunca vistos, o F1 cai de {n(g_fim['f1_visto'])} para {n(g_fim['f1_nunca_visto'])}.")
item("**Categorias semânticas:** comissão, computação e dados dependem da intenção do programador e não têm indício "
     "estrutural próprio na explicação.")
item("**Taxonomia:** comissão e computação se sobrepõem; a fusão foi testada e não adotada (Seção 22.1).")
item("**Só tipo, não presença:** o modelo não detecta se o código tem defeito.")
item(f"**Simplicidade × desempenho:** usar {n_atr} atributos custou cerca de 0,02 de F1 na validação.")
item(f"**De onde vem o ganho:** o maior ganho na validação ({n(P['7']['f1_validacao'], 3)} para "
     f"{n(P['6']['f1_validacao'], 3)}) vem dos exemplos extras, criados por alterações parecidas com as dos exemplos "
     f"escritos à mão; com algoritmo nunca visto o ganho é pequeno ({n(P['7']['f1_algoritmo_nunca_visto'], 3)} para "
     f"{n(P['6']['f1_algoritmo_nunca_visto'], 3)}). Eles ajudam bastante em código parecido com o da base e pouco em "
     "programas novos.")
item("**Teste pequeno:** 84 exemplos, 12 por categoria; cada acerto vale cerca de 1,2 ponto percentual, então a diferença "
     "no teste é indício, não prova. A melhora do projeto é modesta.")
item("**Estabilidade a nomes:** 100% das previsões iguais ao renomear variáveis é consequência do desenho, já que os "
     "atributos não leem nomes; não é um resultado surpreendente.")
item("**Atributo de tamanho:** `num_linhas` é o mais relevante e pode refletir o algoritmo, não o defeito (Seção 26).")
item("**Código real:** a checagem com código real (QuixBugs) não foi feita e fica como trabalho futuro.")
h2("33. Perguntas prováveis da banca")
QA = [
    ("O que exatamente o sistema faz?",
     "Recebe uma função Python com defeito, prevê a qual das 7 categorias ela pertence e, quando há um indício claro no "
     "código, explica a previsão com uma frase."),
    ("Por que aprendizado de máquina e não regras escritas à mão?",
     "Os defeitos variam demais para escrever regras para todos os casos; o modelo aprende os padrões com exemplos, e a "
     "análise de relevância mostra quais padrões ele usa."),
    ("De onde vieram os dados?",
     f"420 funções escritas pelo grupo, mais {amp['total']} exemplos extras gerados por pequenas alterações nas versões "
     "corretas, validados por execução e usados só no treino."),
    ("O modelo não lê a resposta no nome da função ou no comentário?",
     "Não: ambos são removidos na padronização, e uma verificação automática confirma que nenhum código limpo contém o nome "
     "de uma categoria."),
    ("O que é Random Forest, em uma frase?",
     "Muitas árvores de decisão, cada uma treinada com um sorteio diferente dos dados e dos atributos, que votam na "
     "categoria final."),
    (f"{pc(av['teste_acuracia'], 0)} de acerto é bom?",
     "O acaso daria 14%. Para 7 categorias, algumas dependentes do significado do código, com uma base pequena e um modelo "
     "simplificado para ser explicável, é um resultado modesto, mas bem acima do acaso; e o trabalho mostra onde o modelo "
     "é forte e onde falha."),
    ("Por que retirar num_caracteres?",
     "Porque ele muda só por trocar o nome de uma variável, o que não muda o defeito. Sem ele, as previsões ficaram "
     "estáveis a nomes e a validação ainda melhorou."),
    ("Por que só 30 atributos?",
     "Para que cada um possa ser explicado; a curva de seleção mostrou que a perda é pequena (cerca de 0,02 de F1)."),
    ("Por que não unir comissão e computação, se melhora o resultado?",
     "Parte da melhora é só por ter uma categoria a menos, e mudar a taxonomia do artigo de referência está fora do escopo; "
     "registramos o teste como limitação."),
    ("Como vocês ajustaram o modelo sem olhar o teste?",
     "Toda decisão usou validação cruzada 5 × 3 e o teste de algoritmo nunca visto dentro do treino; o teste foi lido uma "
     "vez por configuração."),
    ("O que o teste de algoritmo nunca visto mostrou?",
     f"Que parte do acerto vem de reconhecer programas já vistos: o F1 cai de {n(g_fim['f1_visto'])} para "
     f"{n(g_fim['f1_nunca_visto'])}. É a principal limitação."),
    ("Onde está o “especialista” no sistema especialista?",
     "O conhecimento é extraído dos dados e traduzido em explicações; o modelo treinado faz o papel da base de conhecimento."),
    ("E quando não há indício para explicar?",
     "O sistema diz que a classificação se baseia no padrão geral do código, em vez de inventar um motivo; só usamos "
     "indícios cujo efeito é maior que a variação normal dos dados."),
    ("Os resultados podem ser reproduzidos?",
     "Sim: semente fixa e um comando (python executar_pipeline.py) que regenera tudo, inclusive este relatório."),
]
for pergunta, resposta in QA:
    p_ = doc.add_paragraph()
    r_ = p_.add_run(pergunta)
    r_.bold = True
    p_.paragraph_format.space_after = Pt(1)
    par(resposta)
h2("34. Glossário")
GLOSSARIO = [
    ("Acaso", "O acerto de um chute aleatório: 1/7 = 14,3% com 7 categorias equilibradas."),
    ("Acurácia", "Fração de exemplos classificados corretamente."),
    ("Algoritmo-base", "Um dos 10 programas curtos sobre os quais os defeitos foram escritos."),
    ("Aprendizado de máquina (ML)", "Área da IA em que o computador aprende padrões a partir de exemplos."),
    ("AST", "Representação do código em forma de árvore de partes (laços, atribuições, operações)."),
    ("Atalho", "Padrão que funciona na base por coincidência, mas não representa o fenômeno real (ex.: num_caracteres)."),
    ("Atributo (feature)", "Número que descreve uma característica do código."),
    ("Balanceamento", "Mesmo número de exemplos por categoria."),
    ("Bootstrap", "Sorteio com reposição; cada árvore do Random Forest treina com um sorteio diferente."),
    ("Categoria (classe, rótulo)", "A resposta a prever: uma das 7 categorias de defeito."),
    ("Confiança", "Fração de árvores que votou na categoria escolhida."),
    ("Curva de seleção", "Desempenho do modelo usando só os k atributos mais relevantes, para vários k."),
    ("Defeito (bug)", "Erro no código que pode causar falha, lentidão ou problema de manutenção."),
    ("Desvio-padrão", "Quanto os resultados variam em torno da média."),
    ("Exemplos extras", "Os exemplos de treino gerados por pequenas alterações nas versões corretas."),
    ("F1-score", "Média harmônica entre precisão e recall; F1 macro é a média entre as categorias."),
    ("Generalização", "Capacidade de acertar exemplos novos."),
    ("Gini (importância)", "Quanto cada atributo foi usado nas perguntas das árvores, medido no treino."),
    ("Hiperparâmetro", "Configuração do algoritmo escolhida antes do treino (ex.: número de árvores)."),
    ("Leave-one-group-out", "Deixar um algoritmo-base fora do treino e testar nele."),
    ("Limiar de relevância", "Efeito mínimo para um atributo ser usado como motivo na explicação."),
    ("Matriz de confusão", "Tabela de categoria real × prevista."),
    ("Modelo", "O que é aprendido no treino e usado para prever."),
    ("Mutação / mutante", "Pequena alteração controlada num programa correto / o programa alterado."),
    ("Overfitting", "Quando o modelo decora o treino e vai mal em exemplos novos."),
    ("Permutação (importância)", "Queda de desempenho ao embaralhar um atributo em dados não vistos."),
    ("Pipeline", "A sequência de etapas que roda o projeto (executar_pipeline.py)."),
    ("Precisão", "Das previsões de uma categoria, a fração correta."),
    ("Random Forest", "Floresta de árvores de decisão que votam na categoria final."),
    ("Recall", "Dos exemplos de uma categoria, a fração encontrada pelo modelo."),
    ("Regra de decisão", "Critério fixado antes para manter ou descartar cada mudança."),
    ("Reprodutibilidade", "Obter os mesmos resultados ao rodar de novo."),
    ("Robustez", "Estabilidade das previsões diante de mudanças que não alteram o defeito."),
    ("Ruído típico", "A variação normal de uma medida entre as partes da validação."),
    ("Semente (random_state)", "Número que fixa os sorteios para que os resultados sejam sempre os mesmos."),
    ("Sistema especialista", "Sistema que resolve problemas de um domínio com conhecimento especializado e explica suas conclusões."),
    ("Teste / treino", "Os 84 exemplos guardados para a medida final / os 336 com os quais o modelo aprende."),
    ("Validação cruzada", "Dividir o treino em partes e avaliar cada uma com um modelo treinado nas outras."),
    ("Vazamento de rótulo", "A resposta aparecer escondida nos dados de entrada."),
    ("Vetor de atributos", "A lista de números que descreve uma função."),
]
tabela([["Termo", "Significado no projeto"]] + [[f"**{a}**", b] for a, b in sorted(GLOSSARIO)], "Glossário.", [1.9, 4.6])
h2("35. Referências")
for r in [
    "BACCHELLI, A.; BIRD, C. Expectations, outcomes, and challenges of modern code review. ICSE, 2013.",
    "BREIMAN, L. Random Forests. Machine Learning, v. 45, n. 1, p. 5–32, 2001.",
    "DEMILLO, R. A.; LIPTON, R. J.; SAYWARD, F. G. Hints on Test Data Selection: Help for the Practicing Programmer. "
    "Computer, v. 11, n. 4, p. 34–41, 1978.",
    "FAGAN, M. E. Design and code inspections to reduce errors in program development. IBM Systems Journal, v. 15, n. 3, 1976.",
    "PEDREGOSA, F. et al. Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, v. 12, "
    "p. 2825–2830, 2011.",
    "As demais referências (AWAD; KHANNA, 2015; JONES, 2009 e outras) constam da bibliografia do artigo.",
]:
    par(r)

for s in doc.sections:
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo(p, "PAGE")

try:
    doc.save(SAIDA)
    print(f"Relatório gerado em: {SAIDA}")
except PermissionError:
    alternativo = SAIDA.replace(".docx", "_novo.docx")
    doc.save(alternativo)
    print(f"Aviso: {SAIDA} está aberto em outro programa; salvo em: {alternativo}")
