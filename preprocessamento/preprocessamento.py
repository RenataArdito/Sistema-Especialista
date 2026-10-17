"""
Etapa 2 do pipeline: padroniza o código de cada função e calcula os atributos usados pelo modelo.
A padronização passa o código pela AST (some comentário, docstring e nome da função) e o reescreve
com ast.unparse. Depois contamos laços, condições, variáveis usadas antes de ter valor etc.
Para rodar: python preprocessamento.py
"""

import ast
import builtins
import copy
import os
import textwrap
from collections import Counter

import pandas as pd

from atributos_especificos import FEATURES_ESPECIFICOS, GRUPOS_ESPECIFICOS, atributos_especificos

ENTRADA_CSV = os.path.join(os.path.dirname(__file__), "..", "resultados", "dataset_codigos.csv")
SAIDA_CSV = os.path.join(os.path.dirname(__file__), "..", "resultados", "dataset_features.csv")
# base ampliada por mutação automática (dados/gerar_ampliacao.py), usada só no treino
ENTRADA_AMPLIACAO_CSV = os.path.join(os.path.dirname(__file__), "..", "resultados", "dataset_ampliacao_codigos.csv")
SAIDA_AMPLIACAO_CSV = os.path.join(os.path.dirname(__file__), "..", "resultados", "dataset_ampliacao_features.csv")

NOMES_EMBUTIDOS = frozenset(dir(builtins))

# chamadas cujo resultado, se descartado, indica expressao sem efeito
FUNCOES_PURAS = frozenset({
    "sorted", "list", "sum", "len", "str", "int", "float", "min", "max", "abs",
    "reversed", "set", "dict", "tuple", "bool", "zip", "enumerate", "range",
})
# chamadas que percorrem ou copiam a coleção inteira (custo O(n))
FUNCOES_CUSTOSAS = frozenset({"sum", "sorted", "list", "min", "max", "set", "reversed", "tuple", "dict"})
METODOS_CUSTOSOS = frozenset({"index", "count", "copy", "sort", "reverse"})
FUNCOES_CONTADAS = ("len", "range", "sum", "sorted", "list", "str", "min", "max", "zip",
                    "reversed", "enumerate", "set")

OPERADORES_ARIT = {ast.Add: "add", ast.Sub: "sub", ast.Mult: "mult", ast.Div: "div",
                   ast.FloorDiv: "floordiv", ast.Mod: "mod", ast.Pow: "pow"}
OPERADORES_CMP = {ast.Lt: "lt", ast.Gt: "gt", ast.LtE: "le", ast.GtE: "ge", ast.Eq: "eq",
                  ast.NotEq: "ne", ast.In: "in", ast.NotIn: "notin"}

# Catálogo de atributos candidatos, na ordem em que aparecem no dataset.
# Os 25 primeiros foram os da primeira versão do extrator.
FEATURES_BASE = [
    "num_linhas", "num_caracteres", "num_for", "num_while", "num_lacos_total", "num_if",
    "num_elif_else", "num_return", "num_break", "num_continue", "num_atribuicoes",
    "num_atribuicoes_aumentadas", "num_subscript", "num_chamadas_funcao",
    "num_chamadas_recursivas", "num_op_aritmeticos", "num_op_relacionais", "num_op_logicos",
    "num_literais_numericos", "num_literais_string", "num_comparacoes_none",
    "profundidade_maxima", "uso_antes_definicao", "razao_atribuicoes_por_linha",
    "razao_subscript_por_linha",
]

GRUPOS_FEATURES = {
    "tamanho do trecho": ["num_linhas", "num_caracteres"],
    "lacos e fluxo de execucao": [
        "num_for", "num_while", "num_lacos_total", "num_if", "num_elif_else", "num_ifexp",
        "num_return", "num_break", "num_continue", "num_pass", "profundidade_maxima",
        "profundidade_lacos", "guardas_retorno_antecipado"],
    "condicoes de controle": [
        "while_sem_atualizacao", "if_constante", "num_op_relacionais", "cmp_lt", "cmp_gt",
        "cmp_le", "cmp_ge", "cmp_eq", "cmp_ne", "cmp_in", "cmp_notin", "num_op_logicos",
        "num_op_not"],
    "inicializacao de variaveis": [
        "uso_antes_definicao", "reinit_em_laco", "atrib_none", "atrib_str",
        "atrib_colecao_vazia", "atrib_numero_const", "num_atribuicoes", "num_variaveis",
        "razao_atribuicoes_por_linha"],
    "operacoes aritmeticas": [
        "num_op_aritmeticos", "op_add", "op_sub", "op_mult", "op_div", "op_floordiv", "op_mod",
        "op_pow", "num_atribuicoes_aumentadas", "aug_add", "aug_sub", "aug_mult", "aug_outros"],
    "acesso a dados": [
        "num_subscript", "num_fatias", "indice_constante", "indice_offset", "len_com_offset",
        "len_mais_constante", "razao_subscript_por_linha", "chama_len", "chama_range",
        "chama_enumerate", "chama_zip"],
    "custo computacional": [
        "chamadas_em_lacos", "custosas_em_lacos", "fatias_em_lacos", "pertence_mesma_colecao",
        "num_chamadas_recursivas", "num_defs_aninhadas", "num_compreensoes", "num_chamadas_funcao",
        "chama_sum", "chama_sorted", "chama_list", "chama_min", "chama_max", "chama_set",
        "chama_reversed", "chama_str"],
    "codigo redundante": [
        "atribuicoes_mortas", "expr_sem_efeito", "operandos_identicos", "op_neutra",
        "lacos_vazios", "lacos_var_nao_usada"],
    "literais e constantes": [
        "num_literais_numericos", "num_literais_string", "num_comparacoes_none"],
}

NOMES_FEATURES = list(dict.fromkeys(
    FEATURES_BASE
    + [f for grupo in GRUPOS_FEATURES.values() for f in grupo]
))
# NOMES_FEATURES são os 86 atributos da primeira avaliação. Os específicos de comissão,
# computação e dados ficam em atributos_especificos.py.
TODAS_FEATURES = NOMES_FEATURES + FEATURES_ESPECIFICOS

# Atributos do modelo final: os 30 mais relevantes entre os candidatos, escolhidos pela curva
# de seleção de modelo/estudo_decisoes.py. A ordem é a do estudo, porque a ordem das colunas
# muda o sorteio do Random Forest. Só estes vão para o dataset usado pelo modelo.
ATRIBUTOS_FINAIS = [
    "num_linhas", "num_while", "num_return", "num_break", "num_continue", "num_atribuicoes", "num_subscript",
    "num_chamadas_funcao", "num_chamadas_recursivas", "num_op_relacionais", "num_op_logicos", "profundidade_maxima",
    "uso_antes_definicao", "razao_atribuicoes_por_linha", "razao_subscript_por_linha", "guardas_retorno_antecipado",
    "if_constante", "num_op_not", "reinit_em_laco", "atrib_none", "op_mult", "num_fatias", "indice_constante",
    "chamadas_em_lacos", "custosas_em_lacos", "fatias_em_lacos", "num_defs_aninhadas", "operandos_identicos",
    "indice_constante_sem_guarda", "literal_aritmetico_atipico",
]
# os mesmos 30, agrupados (só para documentação)
GRUPOS_ATRIBUTOS_FINAIS = {
    "tamanho do trecho": ["num_linhas"],
    "lacos e fluxo de execucao": ["num_while", "num_return", "num_break", "num_continue", "profundidade_maxima",
                                  "guardas_retorno_antecipado"],
    "condicoes de controle": ["num_op_relacionais", "num_op_logicos", "num_op_not", "if_constante"],
    "inicializacao de variaveis": ["uso_antes_definicao", "reinit_em_laco", "atrib_none", "num_atribuicoes",
                                   "razao_atribuicoes_por_linha"],
    "operacoes aritmeticas": ["op_mult", "literal_aritmetico_atipico"],
    "acesso a dados": ["num_subscript", "razao_subscript_por_linha", "num_fatias", "indice_constante",
                       "indice_constante_sem_guarda"],
    "custo computacional": ["num_chamadas_funcao", "num_chamadas_recursivas", "chamadas_em_lacos", "custosas_em_lacos",
                            "fatias_em_lacos", "num_defs_aninhadas"],
    "codigo redundante": ["operandos_identicos"],
}
assert sorted(ATRIBUTOS_FINAIS) == sorted(a for g in GRUPOS_ATRIBUTOS_FINAIS.values() for a in g)
# o que cada atributo mede, em palavras simples (usado no dashboard e no relatório)
DESCRICAO_ATRIBUTOS = {
    "num_linhas": "número de linhas do trecho",
    "num_while": "quantos laços while existem",
    "num_return": "quantos return existem",
    "num_break": "quantos break (saída forçada de um laço) existem",
    "num_continue": "quantos continue (pular para a próxima volta do laço) existem",
    "profundidade_maxima": "quantos blocos (laços/ifs) estão um dentro do outro, no ponto mais fundo",
    "guardas_retorno_antecipado": "quantos 'if ...: return' tratam casos especiais logo no início",
    "num_op_relacionais": "quantas comparações (<, >, ==, in...)",
    "num_op_logicos": "quantos and / or",
    "num_op_not": "quantos not (condições negadas)",
    "if_constante": "quantos if têm condição fixa, como if False (bloco que nunca executa)",
    "uso_antes_definicao": "quantas vezes uma variável é lida antes de receber valor",
    "reinit_em_laco": "variáveis zeradas dentro do laço que deveria acumulá-las",
    "atrib_none": "variáveis que começam valendo None",
    "num_atribuicoes": "quantas atribuições (=)",
    "razao_atribuicoes_por_linha": "atribuições por linha (densidade de atribuições)",
    "op_mult": "quantas multiplicações",
    "literal_aritmetico_atipico": "constantes diferentes de 0 e 1 usadas em contas (j + 2, // 3)",
    "num_subscript": "quantos acessos por posição (lista[i])",
    "razao_subscript_por_linha": "acessos por posição por linha",
    "num_fatias": "quantos fatiamentos (lista[a:b])",
    "indice_constante": "acessos a posições fixas (lista[0], lista[-1])",
    "indice_constante_sem_guarda": "posições fixas acessadas sem verificar antes se a coleção está vazia",
    "num_chamadas_funcao": "quantas chamadas de função",
    "num_chamadas_recursivas": "quantas vezes a função chama a si mesma",
    "chamadas_em_lacos": "chamadas de função dentro de laços",
    "custosas_em_lacos": "chamadas que percorrem a coleção inteira (sum, sorted, list) dentro de laços",
    "fatias_em_lacos": "fatiamentos (cópias da coleção) dentro de laços",
    "num_defs_aninhadas": "funções definidas dentro da função",
    "operandos_identicos": "operações ou comparações entre o mesmo valor (x - x, a == a)",
}
assert set(DESCRICAO_ATRIBUTOS) == set(ATRIBUTOS_FINAIS)


# 1. Limpeza e padronização

def parse_corpo(corpo, parametros=""):
    # monta de novo a função a partir do corpo e dos parâmetros (o dataset guarda os dois separados)
    assinatura = ", ".join(p for p in parametros.split(",") if p)
    fonte = f"def _f({assinatura}):\n" + textwrap.indent(corpo, "    ")
    return ast.parse(fonte).body[0]


def _sem_docstring(func):
    copia = copy.deepcopy(func)
    if (copia.body and isinstance(copia.body[0], ast.Expr)
            and isinstance(copia.body[0].value, ast.Constant)
            and isinstance(copia.body[0].value.value, str)):
        copia.body = copia.body[1:] or [ast.Pass()]
    return copia


def texto_corpo(func):
    # corpo padronizado, sem comentários, docstring e nome
    linhas = ast.unparse(_sem_docstring(func)).split("\n")
    # descarta decoradores e a linha 'def nome(...):'
    inicio = next(i for i, linha in enumerate(linhas) if linha.startswith(("def ", "async def ")))
    return textwrap.dedent("\n".join(linhas[inicio + 1:]))


def limpar_codigo(corpo, parametros=""):
    # limpeza e padronização de um corpo de função
    return texto_corpo(parse_corpo(corpo, parametros))


def nomes_globais(arvore):
    """Nomes definidos no nível do módulo (funções, classes, imports,
    constantes). Sem isso, uma chamada a outra função do mesmo arquivo
    seria confundida com variável não inicializada."""
    nomes = set()
    for no in arvore.body:
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nomes.add(no.name)
        elif isinstance(no, (ast.Import, ast.ImportFrom)):
            for alias in no.names:
                nomes.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(no, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.For)):
            alvos = no.targets if isinstance(no, ast.Assign) else [no.target]
            for alvo in alvos:
                for sub in ast.walk(alvo):
                    if isinstance(sub, ast.Name):
                        nomes.add(sub.id)
    return frozenset(nomes)


def extrair_funcoes(fonte):
    # funções (e métodos) de um arquivo inteiro, mais os nomes globais do módulo
    arvore = ast.parse(fonte)
    funcoes = []

    def coletar(no):
        for filho in ast.iter_child_nodes(no):
            if isinstance(filho, (ast.FunctionDef, ast.AsyncFunctionDef)):
                funcoes.append(filho)
            elif isinstance(filho, ast.ClassDef):
                coletar(filho)

    coletar(arvore)
    return funcoes, nomes_globais(arvore)


# 2. Cálculo dos atributos

def _nomes_lidos(no_ou_lista):
    lista = no_ou_lista if isinstance(no_ou_lista, list) else [no_ou_lista]
    return {sub.id for item in lista for sub in ast.walk(item)
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load)}


def _nomes_armazenados(no_ou_lista):
    lista = no_ou_lista if isinstance(no_ou_lista, list) else [no_ou_lista]
    return {sub.id for item in lista for sub in ast.walk(item)
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store)}


def _e_constante(no, valor=None, tipos=None):
    if not isinstance(no, ast.Constant) or isinstance(no.value, bool):
        return False
    if valor is not None:
        return no.value == valor
    return tipos is None or isinstance(no.value, tipos)


def _e_len(no):
    return isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "len"


def _pares_alvo_valor(alvo, valor):
    # a, b = x, y vira os pares (a, x) e (b, y)
    if isinstance(alvo, ast.Tuple) and isinstance(valor, ast.Tuple) and len(alvo.elts) == len(valor.elts):
        return list(zip(alvo.elts, valor.elts))
    return [(alvo, valor)]


class _Analisador(ast.NodeVisitor):
    # percorre a AST de uma função somando contadores e guardando as evidências

    def __init__(self, nome_funcao):
        self.nomes_funcao = [nome_funcao]
        self.c = Counter()
        self.evidencias = []
        self.prof_bloco = 0
        self.prof_bloco_max = 0
        self.prof_laco = 0
        self.prof_laco_max = 0
        self.armazenados = {}          # nome -> linha da primeira atribuição
        self.lidos = set()
        self.pilha_lacos = []          # dicts com constantes/atualizações por laço
        self.iteraveis_ativos = []     # nomes usados no iterável de cada laço for

    # ---- utilidades ----
    def _ev(self, no, tipo, mensagem):
        self.evidencias.append({"linha": getattr(no, "lineno", 0), "tipo": tipo, "mensagem": mensagem})

    def _em_laco(self):
        return self.prof_laco > 0

    def _bloco(self, node, e_laco=False):
        self.prof_bloco += 1
        self.prof_bloco_max = max(self.prof_bloco_max, self.prof_bloco)
        if e_laco:
            self.prof_laco += 1
            self.prof_laco_max = max(self.prof_laco_max, self.prof_laco)
        yield
        self.prof_bloco -= 1
        if e_laco:
            self.prof_laco -= 1

    def _percorrer(self, nos):
        for no in nos:
            self.visit(no)

    # ---- laços ----
    def visit_For(self, node):
        self.c["for"] += 1
        self.visit(node.iter)
        corpo_lidos = _nomes_lidos(node.body)
        if isinstance(node.target, ast.Name) and node.target.id not in corpo_lidos:
            self.c["lacos_var_nao_usada"] += 1
            self._ev(node, "codigo_redundante", f"a variável de controle '{node.target.id}' do laço não é usada")
        if all(isinstance(s, ast.Pass) for s in node.body):
            self.c["lacos_vazios"] += 1
            self._ev(node, "codigo_redundante", "laço com corpo vazio")
        self.visit(node.target)
        self.pilha_lacos.append({"consts": set(), "updates": set()})
        self.iteraveis_ativos.append(_nomes_lidos(node.iter))
        for _ in self._bloco(node, e_laco=True):
            self._percorrer(node.body)
        self.iteraveis_ativos.pop()
        self._fechar_laco(node)
        self._percorrer(node.orelse)

    def visit_While(self, node):
        self.c["while"] += 1
        nomes_teste = _nomes_lidos(node.test)
        if nomes_teste and not (nomes_teste & _nomes_armazenados(node.body)):
            self.c["while_sem_atualizacao"] += 1
            self._ev(node, "controle", "o laço 'while' não altera nenhuma variável usada na condição "
                                       "(possível laço infinito)")
        if all(isinstance(s, ast.Pass) for s in node.body):
            self.c["lacos_vazios"] += 1
        self.pilha_lacos.append({"consts": set(), "updates": set()})
        for _ in self._bloco(node, e_laco=True):
            self.visit(node.test)
            self._percorrer(node.body)
        self._fechar_laco(node)
        self._percorrer(node.orelse)

    def _fechar_laco(self, node):
        laco = self.pilha_lacos.pop()
        for nome in sorted(laco["consts"] & laco["updates"]):
            self.c["reinit_em_laco"] += 1
            self._ev(node, "inicializacao", f"a variável '{nome}' é reinicializada com uma constante dentro "
                                            f"do laço em que também é atualizada")

    # ---- condicionais ----
    def visit_If(self, node):
        self.c["if"] += 1
        if node.orelse:
            self.c["elif_else"] += 1
        if isinstance(node.test, ast.Constant):
            self.c["if_constante"] += 1
            self._ev(node, "codigo_redundante", "condição constante: o bloco nunca (ou sempre) executa")
        for _ in self._bloco(node):
            self.visit(node.test)
            self._percorrer(node.body)
            self._percorrer(node.orelse)

    def visit_IfExp(self, node):
        self.c["ifexp"] += 1
        self.generic_visit(node)

    def visit_Return(self, node):
        self.c["return"] += 1
        self.generic_visit(node)

    def visit_Break(self, node):
        self.c["break"] += 1

    def visit_Continue(self, node):
        self.c["continue"] += 1

    def visit_Pass(self, node):
        self.c["pass"] += 1

    def visit_Expr(self, node):
        valor = node.value
        sem_efeito = False
        if isinstance(valor, ast.Constant) and isinstance(valor.value, str):
            pass  # docstring / string solta
        elif not isinstance(valor, ast.Call):
            sem_efeito = True
        elif isinstance(valor.func, ast.Name) and valor.func.id in FUNCOES_PURAS:
            sem_efeito = True
        if sem_efeito:
            self.c["expr_sem_efeito"] += 1
            self._ev(node, "codigo_redundante", "expressão cujo resultado é descartado")
        self.generic_visit(node)

    # ---- funções aninhadas ----
    def visit_FunctionDef(self, node):
        self.c["defs_aninhadas"] += 1
        self.nomes_funcao.append(node.name)
        self.generic_visit(node)
        self.nomes_funcao.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        self.c["compreensoes"] += 1
        self.generic_visit(node)

    def _compreensao(self, node):
        self.c["compreensoes"] += 1
        self.generic_visit(node)

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _compreensao

    # ---- atribuições ----
    def visit_Assign(self, node):
        self.c["atribuicoes"] += 1
        for alvo in node.targets:
            for a, v in _pares_alvo_valor(alvo, node.value):
                self._classificar_atribuicao(a, v)
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        self.c["atribuicoes"] += 1
        if node.value is not None:
            self._classificar_atribuicao(node.target, node.value)
        self.generic_visit(node)

    def _classificar_atribuicao(self, alvo, valor):
        if _e_constante(valor) and valor.value is None:
            self.c["atrib_none"] += 1
        elif _e_constante(valor, tipos=str):
            self.c["atrib_str"] += 1
        elif _e_constante(valor, tipos=(int, float)):
            self.c["atrib_numero_const"] += 1
        elif isinstance(valor, (ast.List, ast.Set, ast.Dict)) and not (
                getattr(valor, "elts", None) or getattr(valor, "keys", None)):
            self.c["atrib_colecao_vazia"] += 1
        if self.pilha_lacos and isinstance(alvo, ast.Name):
            eh_const = (isinstance(valor, ast.Constant)
                        or (isinstance(valor, (ast.List, ast.Dict, ast.Set))
                            and not (getattr(valor, "elts", None) or getattr(valor, "keys", None))))
            for laco in self.pilha_lacos:
                if eh_const:
                    laco["consts"].add(alvo.id)
                elif alvo.id in _nomes_lidos(valor):
                    laco["updates"].add(alvo.id)

    def visit_AugAssign(self, node):
        self.c["aug"] += 1
        nome_op = OPERADORES_ARIT.get(type(node.op))
        if nome_op in ("add", "sub", "mult"):
            self.c[f"aug_{nome_op}"] += 1
        else:
            self.c["aug_outros"] += 1
        if ((isinstance(node.op, (ast.Add, ast.Sub)) and _e_constante(node.value, 0))
                or (isinstance(node.op, (ast.Mult, ast.Div, ast.FloorDiv)) and _e_constante(node.value, 1))):
            self.c["op_neutra"] += 1
            self._ev(node, "codigo_redundante", "operação neutra (+0, -0, *1) sem efeito")
        if isinstance(node.target, ast.Name):
            for laco in self.pilha_lacos:
                laco["updates"].add(node.target.id)
        self.generic_visit(node)

    # ---- expressões ----
    def visit_BinOp(self, node):
        nome_op = OPERADORES_ARIT.get(type(node.op))
        if nome_op:
            self.c["binop"] += 1
            self.c[f"op_{nome_op}"] += 1
        if ((isinstance(node.op, ast.Add) and (_e_constante(node.left, 0) or _e_constante(node.right, 0)))
                or (isinstance(node.op, ast.Sub) and _e_constante(node.right, 0))
                or (isinstance(node.op, ast.Mult) and (_e_constante(node.left, 1) or _e_constante(node.right, 1)))
                or (isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Pow)) and _e_constante(node.right, 1))):
            self.c["op_neutra"] += 1
            self._ev(node, "codigo_redundante", "operação neutra (+0, *1, /1) sem efeito")
        if (isinstance(node.op, (ast.Sub, ast.Div, ast.FloorDiv, ast.Mod))
                and ast.dump(node.left) == ast.dump(node.right)):
            self.c["operandos_identicos"] += 1
            self._ev(node, "codigo_redundante", "operação entre operandos idênticos")
        if isinstance(node.op, (ast.Add, ast.Sub)) and (
                (_e_len(node.left) and _e_constante(node.right, tipos=int))
                or (_e_len(node.right) and _e_constante(node.left, tipos=int))):
            self.c["len_com_offset"] += 1
            if isinstance(node.op, ast.Add):
                self.c["len_mais_constante"] += 1
                self._ev(node, "dados", "limite 'len(...) + constante' pode ultrapassar o último índice válido")
        self.generic_visit(node)

    def visit_Compare(self, node):
        self.c["cmp"] += len(node.ops)
        for op in node.ops:
            nome = OPERADORES_CMP.get(type(op))
            if nome:
                self.c[f"cmp_{nome}"] += 1
        for comparador in node.comparators:
            if isinstance(comparador, ast.Constant) and comparador.value is None:
                self.c["cmp_none"] += 1
        if len(node.ops) == 1 and ast.dump(node.left) == ast.dump(node.comparators[0]):
            self.c["operandos_identicos"] += 1
            self._ev(node, "codigo_redundante", "comparação entre operandos idênticos")
        for op, comparador in zip(node.ops, node.comparators):
            if isinstance(op, (ast.In, ast.NotIn)) and isinstance(comparador, (ast.Name, ast.Attribute)):
                nomes = _nomes_lidos(comparador)
                if any(nomes & ativos for ativos in self.iteraveis_ativos):
                    self.c["pertence_mesma_colecao"] += 1
                    self._ev(node, "desempenho", "teste de pertencimento na mesma coleção que o laço já percorre")
        self.generic_visit(node)

    def visit_BoolOp(self, node):
        self.c["logicos"] += 1
        self.generic_visit(node)

    def visit_UnaryOp(self, node):
        if isinstance(node.op, ast.Not):
            self.c["not"] += 1
        self.generic_visit(node)

    def visit_Constant(self, node):
        if isinstance(node.value, bool):
            return
        if isinstance(node.value, (int, float)):
            self.c["lit_num"] += 1
        elif isinstance(node.value, str):
            self.c["lit_str"] += 1

    def visit_Subscript(self, node):
        self.c["subscript"] += 1
        fatia = node.slice
        if isinstance(fatia, ast.Slice):
            self.c["fatias"] += 1
            if self._em_laco():
                self.c["fatias_em_lacos"] += 1
                self._ev(node, "desempenho", "fatiamento dentro de laço cria uma cópia a cada iteração")
        elif _e_constante(fatia, tipos=int):
            self.c["indice_constante"] += 1
        elif (isinstance(fatia, ast.BinOp) and isinstance(fatia.op, (ast.Add, ast.Sub))
              and (_e_constante(fatia.left, tipos=int) or _e_constante(fatia.right, tipos=int))):
            self.c["indice_offset"] += 1
        self.generic_visit(node)

    def visit_Call(self, node):
        self.c["chamadas"] += 1
        nome = None
        if isinstance(node.func, ast.Name):
            nome = node.func.id
            if nome in self.nomes_funcao:
                self.c["recursao"] += 1
            if nome in FUNCOES_CONTADAS:
                self.c[f"chama_{nome}"] += 1
        elif isinstance(node.func, ast.Attribute):
            nome = node.func.attr
        if self._em_laco():
            self.c["chamadas_em_lacos"] += 1
            custosa = ((isinstance(node.func, ast.Name) and nome in FUNCOES_CUSTOSAS)
                       or (isinstance(node.func, ast.Attribute) and nome in METODOS_CUSTOSOS))
            if custosa:
                self.c["custosas_em_lacos"] += 1
                self._ev(node, "desempenho", f"a chamada '{nome}(...)' dentro de laço percorre ou copia a "
                                             f"coleção inteira a cada iteração")
        self.generic_visit(node)

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.lidos.add(node.id)
        elif isinstance(node.ctx, ast.Store):
            self.armazenados.setdefault(node.id, node.lineno)


def _uso_antes_definicao(func, globais):
    """Heurística de fluxo (ordem textual das instruções): conta leituras
    de nomes ainda não definidos por parâmetro, atribuição, laço for,
    import ou função aninhada anteriores. Ignora nomes embutidos,
    globais do módulo e variáveis locais de compreensoes/lambdas.
    Retorna a lista de (linha, nome)."""
    argumentos = func.args
    parametros = [a.arg for a in argumentos.posonlyargs + argumentos.args + argumentos.kwonlyargs]
    if argumentos.vararg:
        parametros.append(argumentos.vararg.arg)
    if argumentos.kwarg:
        parametros.append(argumentos.kwarg.arg)
    definidos = set(parametros) | NOMES_EMBUTIDOS | set(globais)
    ocorrencias = []

    def usa(no):
        if no is None:
            return
        locais = set()
        for sub in ast.walk(no):
            if isinstance(sub, ast.comprehension):
                locais |= _nomes_armazenados(sub.target)
            elif isinstance(sub, ast.Lambda):
                locais |= {a.arg for a in sub.args.args}
        for sub in ast.walk(no):
            if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load):
                if sub.id not in definidos and sub.id not in locais:
                    ocorrencias.append((sub.lineno, sub.id))

    def define(alvo):
        definidos.update(_nomes_armazenados(alvo))

    def visitar(stmt):
        if isinstance(stmt, ast.Assign):
            usa(stmt.value)
            for alvo in stmt.targets:
                if not isinstance(alvo, (ast.Name, ast.Tuple, ast.List)):
                    usa(alvo)
                define(alvo)
        elif isinstance(stmt, ast.AnnAssign):
            usa(stmt.value)
            define(stmt.target)
        elif isinstance(stmt, ast.AugAssign):
            if isinstance(stmt.target, ast.Name):
                if stmt.target.id not in definidos:
                    ocorrencias.append((stmt.lineno, stmt.target.id))
            else:
                usa(stmt.target)
            usa(stmt.value)
            define(stmt.target)
        elif isinstance(stmt, ast.For):
            usa(stmt.iter)
            define(stmt.target)
            for s in stmt.body + stmt.orelse:
                visitar(s)
        elif isinstance(stmt, (ast.While, ast.If)):
            usa(stmt.test)
            for s in stmt.body + stmt.orelse:
                visitar(s)
        elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            definidos.add(stmt.name)
        elif isinstance(stmt, (ast.Import, ast.ImportFrom)):
            for alias in stmt.names:
                definidos.add((alias.asname or alias.name).split(".")[0])
        elif isinstance(stmt, ast.Try):
            for s in stmt.body:
                visitar(s)
            for manipulador in stmt.handlers:
                if manipulador.name:
                    definidos.add(manipulador.name)
                for s in manipulador.body:
                    visitar(s)
            for s in stmt.orelse + stmt.finalbody:
                visitar(s)
        elif isinstance(stmt, ast.With):
            for item in stmt.items:
                usa(item.context_expr)
                if item.optional_vars is not None:
                    define(item.optional_vars)
            for s in stmt.body:
                visitar(s)
        elif isinstance(stmt, (ast.Return, ast.Expr)):
            usa(stmt.value)
        elif isinstance(stmt, (ast.Assert, ast.Raise, ast.Delete)):
            for sub in ast.iter_child_nodes(stmt):
                usa(sub)

    for stmt in func.body:
        visitar(stmt)
    return ocorrencias


def analisar_funcao(func, globais=frozenset()):
    """Extrai os atributos e as evidências de uma função.
    Devolve (atributos, evidências, corpo limpo).
    features tem exatamente as chaves de TODAS_FEATURES."""
    func = _sem_docstring(func)
    corpo = texto_corpo(func)
    nao_vazias = [linha for linha in corpo.split("\n") if linha.strip()]
    linhas = len(nao_vazias)

    analisador = _Analisador(func.name)
    for stmt in func.body:
        analisador.visit(stmt)
    c = analisador.c

    # guardas de entrada: 'if <cond>: return ...' no nível superior da função
    guardas = sum(
        1 for stmt in func.body
        if isinstance(stmt, ast.If) and not stmt.orelse and stmt.body
        and isinstance(stmt.body[-1], (ast.Return, ast.Raise))
    )

    ocorrencias = _uso_antes_definicao(func, globais)
    vistos = set()
    for linha, nome in ocorrencias:
        if (linha, nome) not in vistos:
            vistos.add((linha, nome))
            analisador.evidencias.append({
                "linha": linha, "tipo": "inicializacao",
                "mensagem": f"a variável '{nome}' é usada antes de receber um valor"})

    parametros = {a.arg for a in func.args.posonlyargs + func.args.args + func.args.kwonlyargs}
    if func.args.vararg:
        parametros.add(func.args.vararg.arg)
    if func.args.kwarg:
        parametros.add(func.args.kwarg.arg)
    variaveis = {n: l for n, l in analisador.armazenados.items() if n not in parametros}
    mortas = [n for n in variaveis if n != "_" and n not in analisador.lidos]
    for nome in mortas:
        analisador.evidencias.append({
            "linha": variaveis[nome], "tipo": "codigo_redundante",
            "mensagem": f"a variável '{nome}' recebe um valor que nunca é lido"})

    f = {nome: 0 for nome in NOMES_FEATURES}
    f.update({
        "num_linhas": linhas,
        "num_caracteres": len(corpo),
        "num_for": c["for"], "num_while": c["while"], "num_lacos_total": c["for"] + c["while"],
        "num_if": c["if"], "num_elif_else": c["elif_else"], "num_ifexp": c["ifexp"],
        "num_return": c["return"], "num_break": c["break"], "num_continue": c["continue"],
        "num_pass": c["pass"],
        "num_atribuicoes": c["atribuicoes"], "num_atribuicoes_aumentadas": c["aug"],
        "num_variaveis": len(variaveis),
        "num_subscript": c["subscript"],
        "num_chamadas_funcao": c["chamadas"], "num_chamadas_recursivas": c["recursao"],
        "num_op_aritmeticos": c["binop"], "num_op_relacionais": c["cmp"],
        "num_op_logicos": c["logicos"], "num_op_not": c["not"],
        "num_literais_numericos": c["lit_num"], "num_literais_string": c["lit_str"],
        "num_comparacoes_none": c["cmp_none"],
        "profundidade_maxima": analisador.prof_bloco_max,
        "profundidade_lacos": analisador.prof_laco_max,
        "guardas_retorno_antecipado": guardas,
        "uso_antes_definicao": len(ocorrencias),
        "atribuicoes_mortas": len(mortas),
        "razao_atribuicoes_por_linha": round((c["atribuicoes"] + c["aug"]) / linhas, 3) if linhas else 0,
        "razao_subscript_por_linha": round(c["subscript"] / linhas, 3) if linhas else 0,
    })
    for chave in ("num_fatias", ):
        f[chave] = c["fatias"]
    for nome in ("op_add", "op_sub", "op_mult", "op_div", "op_floordiv", "op_mod", "op_pow",
                 "aug_add", "aug_sub", "aug_mult", "aug_outros",
                 "cmp_lt", "cmp_gt", "cmp_le", "cmp_ge", "cmp_eq", "cmp_ne", "cmp_in", "cmp_notin",
                 "atrib_none", "atrib_str", "atrib_colecao_vazia", "atrib_numero_const",
                 "indice_constante", "indice_offset", "len_com_offset", "len_mais_constante",
                 "while_sem_atualizacao", "if_constante", "reinit_em_laco",
                 "chamadas_em_lacos", "custosas_em_lacos", "fatias_em_lacos", "pertence_mesma_colecao",
                 "expr_sem_efeito", "operandos_identicos", "op_neutra", "lacos_vazios",
                 "lacos_var_nao_usada"):
        f[nome] = c[nome]
    f["num_defs_aninhadas"] = c["defs_aninhadas"]
    f["num_compreensoes"] = c["compreensoes"]
    for nome in FUNCOES_CONTADAS:
        f[f"chama_{nome}"] = c[f"chama_{nome}"]
    f.update(atributos_especificos(func))

    evidencias = sorted(analisador.evidencias, key=lambda e: (e["linha"], e["tipo"]))
    return f, evidencias, corpo


def analisar_corpo(corpo, parametros=""):
    # atalho usado no treino: corpo sem indentação + parâmetros
    return analisar_funcao(parse_corpo(corpo, parametros))


def processar(df):
    # limpa e calcula os atributos de cada linha; devolve a tabela e quantas falharam
    linhas_saida = []
    falhas = 0
    for _, row in df.iterrows():
        try:
            features, _, codigo_limpo = analisar_corpo(row["codigo"], row["parametros"])
        except SyntaxError:
            falhas += 1
            continue
        registro = {
            "id": row["id"],
            "algoritmo": row["algoritmo"],
            "categoria": row["categoria"],
            "defeituoso": int(row["defeituoso"]),
            "parametros": row["parametros"],
            "codigo_limpo": codigo_limpo,
        }
        registro.update(features)
        linhas_saida.append(registro)
    return pd.DataFrame(linhas_saida), falhas


def main():
    df = pd.read_csv(ENTRADA_CSV, keep_default_na=False)
    print(f"Exemplos carregados: {len(df)}")
    df_saida, falhas = processar(df)

    if falhas:
        print(f"Aviso: {falhas} exemplos não puderam ser lidos e foram descartados.")

    colunas_saida = ["id", "algoritmo", "categoria", "defeituoso", "parametros", "codigo_limpo"] + ATRIBUTOS_FINAIS
    os.makedirs(os.path.dirname(SAIDA_CSV), exist_ok=True)
    df_saida[colunas_saida].to_csv(SAIDA_CSV, index=False)

    print(f"\nAtributos gravados: os {len(ATRIBUTOS_FINAIS)} do modelo final (ATRIBUTOS_FINAIS), escolhidos entre "
          f"{len(TODAS_FEATURES)} candidatos")
    print(f"Total de exemplos processados: {len(df_saida)}")
    print(f"Tabela de atributos salva em: {os.path.abspath(SAIDA_CSV)}")

    # exemplos extras de treino (gerados na etapa 1)
    if os.path.exists(ENTRADA_AMPLIACAO_CSV):
        df_amp, falhas_amp = processar(pd.read_csv(ENTRADA_AMPLIACAO_CSV, keep_default_na=False))
        df_amp[colunas_saida].to_csv(SAIDA_AMPLIACAO_CSV, index=False)
        print(f"Exemplos extras: {len(df_amp)} processados ({falhas_amp} falhas), salvos em "
              f"{os.path.abspath(SAIDA_AMPLIACAO_CSV)}")

    # conferência contra vazamento: nenhum nome de categoria (nem a palavra 'defeito')
    # pode sobrar no código limpo
    termos = set(df_saida["categoria"].unique()) | {"defeito"}
    vazamentos = sum(
        1 for codigo in df_saida["codigo_limpo"] if any(t in codigo.lower() for t in termos)
    )
    print(f"\nConferência contra vazamento: {vazamentos}/{len(df_saida)} exemplos ainda "
          f"contêm algum nome de categoria no código limpo (o esperado é 0).")


if __name__ == "__main__":
    main()
