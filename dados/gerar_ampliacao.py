"""
Gera exemplos extras de treino (erros_ampliacao.py) a partir das versões corretas de erros.py.
Cada versão alterada é executada para conferir se o defeito é mesmo da categoria; repetidas são descartadas.
Os exemplos gerados entram só no treino. Para rodar: python gerar_ampliacao.py
"""

import ast
import copy
import inspect
import json
import os
import random
import sys
import textwrap
from collections import defaultdict

import erros

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "preprocessamento"))
from preprocessamento import limpar_codigo

SAIDA = os.path.join(AQUI, "erros_ampliacao.py")
SEMENTE = 42
POR_CATEGORIA_MAX = 60
LIMITE_PASSOS = 20000  # acima disso consideramos que o laço não termina
CATEGORIAS = ["inicializacao", "computacao", "controle", "dados", "desempenho", "excesso", "comissao"]

# entradas de teste de cada algoritmo, com casos-limite como lista vazia
ENTRADAS = {
    "calcular_media": [([1, 2, 3],), ([5],), ([],), ([2.5, 3.5],), ([-1, 1, 4],)],
    "ordenar_lista": [([3, 1, 2],), ([],), ([1],), ([5, 4, 3, 2, 1],), ([2, 2, 1],)],
    "busca_linear": [([1, 2, 3], 2), ([1, 2, 3], 4), ([], 1), ([5, 5], 5), ([7], 7)],
    "fatorial": [(0,), (1,), (5,), (7,)],
    "reverter_string": [("abc",), ("",), ("a",), ("hello world",)],
    "media_ponderada": [([1, 2], [1, 1]), ([3], [2]), ([], []), ([1, 2, 3], [0, 1, 2])],
    "bubble_sort": [([3, 1, 2],), ([],), ([1],), ([5, 4, 3, 2, 1],), ([1, 2, 3],)],
    "busca_binaria": [([1, 3, 5, 7], 5), ([1, 3, 5, 7], 1), ([1, 3, 5, 7], 4), ([], 3), ([2], 2), ([1, 3, 5, 7], 7),
                      ([1, 3, 5, 7], 9)],
    "fibonacci": [(0,), (1,), (2,), (7,), (10,)],
    "contar_vogais": [("abcde",), ("AEIOU",), ("xyz",), ("",), ("Programacao",)],
}


# funções auxiliares para mexer na árvore do código

def blocos(func):
    # listas de comandos (corpo da função, dos laços e dos ifs), sempre na mesma ordem
    res = [func.body]
    for no in ast.walk(func):
        if no is func:
            continue
        for attr in ("body", "orelse"):
            lista = getattr(no, attr, None)
            if isinstance(lista, list) and lista and isinstance(lista[0], ast.stmt):
                res.append(lista)
    return res


def nos(func, tipo, filtro=lambda n: True):
    return [n for n in ast.walk(func) if isinstance(n, tipo) and filtro(n)]


def e_len(no):
    return isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "len"


def parametros(func):
    return [a.arg for a in func.args.args]


def nomes_lidos(no):
    return {s.id for s in ast.walk(no) if isinstance(s, ast.Name) and isinstance(s.ctx, ast.Load)}


def expr(texto):
    return ast.parse(texto, mode="eval").body


def comando(texto):
    return ast.parse(texto).body[0]


def e_init_constante(stmt):
    if not (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1):
        return False
    v = stmt.value
    vals = v.elts if isinstance(v, ast.Tuple) else [v]
    return all(isinstance(x, ast.Constant) or (isinstance(x, ast.List) and not x.elts) for x in vals)


def mutantes(func, sitios, aplicar, descricao):
    # para cada lugar possível, aplica a alteração numa cópia da função
    saida = []
    for k in range(len(sitios(func))):
        copia = copy.deepcopy(func)
        alvo = sitios(copia)[k]
        resultado = aplicar(copia, alvo)
        if resultado is not False:
            saida.append((ast.fix_missing_locations(copia), descricao(alvo) if callable(descricao) else descricao))
    return saida


# alterações de cada categoria

def ops_inicializacao(f):
    out = []
    def inits(fn):
        return [(fn.body, i) for i, s in enumerate(fn.body) if e_init_constante(s)
                and any(isinstance(t, (ast.For, ast.While)) for t in fn.body[i + 1:])]
    def remover(fn, sitio):
        lista, i = sitio
        del lista[i]
    out += mutantes(f, inits, remover, "omite a inicialização antes do laço")
    def com_none(fn, sitio):
        lista, i = sitio
        s = lista[i]
        if isinstance(s.value, ast.Tuple):
            s.value = ast.Tuple(elts=[ast.Constant(None) for _ in s.value.elts], ctx=ast.Load())
        else:
            s.value = ast.Constant(None)
    out += mutantes(f, inits, com_none, "inicializa com None (tipo incompatível)")
    def outro_tipo(fn, sitio):
        lista, i = sitio
        s = lista[i]
        if isinstance(s.value, ast.Constant) and isinstance(s.value.value, str):
            s.value = ast.List(elts=[], ctx=ast.Load())
        elif isinstance(s.value, ast.Constant):
            s.value = ast.Constant("")
        else:
            return False
    out += mutantes(f, inits, outro_tipo, "inicializa com tipo incompatível")
    def depois(fn, sitio):
        lista, i = sitio
        s = lista.pop(i)
        j = next(j for j in range(i, len(lista)) if isinstance(lista[j], (ast.For, ast.While)))
        lista.insert(j + 1, s)
    out += mutantes(f, inits, depois, "inicializa depois do laço que usa a variável")
    def no_laco(fn, sitio):
        lista, i = sitio
        s = lista.pop(i)
        laco = next(t for t in lista[i:] if isinstance(t, (ast.For, ast.While)))
        laco.body.insert(0, s)
    out += mutantes(f, inits, no_laco, "reinicializa a variável a cada iteração")
    def nome_diferente(fn, sitio):
        lista, i = sitio
        alvo = lista[i].targets[0]
        for nome in [t for t in ast.walk(alvo) if isinstance(t, ast.Name)][:1]:
            nome.id = nome.id + "_inicial"
    out += mutantes(f, inits, nome_diferente, "inicializa variável com nome diferente da usada no laço")
    def omissao_parcial(fn, sitio):
        lista, i = sitio
        s = lista[i]
        if not (isinstance(s.targets[0], ast.Tuple) and len(s.targets[0].elts) > 1):
            return False
        s.targets[0] = s.targets[0].elts[1]
        s.value = s.value.elts[1]
    out += mutantes(f, inits, omissao_parcial, "omite a inicialização de uma das variáveis")
    return out


TROCA_ARIT = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.Div: ast.FloorDiv,
              ast.FloorDiv: ast.Div, ast.Mod: ast.FloorDiv}


def ops_computacao(f):
    out = []
    arit = lambda fn: nos(fn, (ast.BinOp, ast.AugAssign), lambda n: type(n.op) in TROCA_ARIT)
    def trocar(fn, no):
        no.op = TROCA_ARIT[type(no.op)]()
    out += mutantes(f, arit, trocar, lambda no: "operador aritmético trocado")
    def sobrescrever(fn, sitio):
        lista, i = sitio
        s = lista[i]
        lista[i] = ast.Assign(targets=[ast.Name(s.target.id, ast.Store())], value=s.value)
    augs = lambda fn: [(l, i) for l in blocos(fn) for i, s in enumerate(l)
                       if isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name)]
    out += mutantes(f, augs, sobrescrever, "acumulador sobrescrito em vez de atualizado")
    def operando(no):
        return no.right if isinstance(no, ast.BinOp) else no.value

    def consts(fn):
        return [n for n in nos(fn, (ast.BinOp, ast.AugAssign))
                if isinstance(operando(n), ast.Constant) and type(operando(n).value) is int]

    def alterar(fn, no):
        operando(no).value += 1
    out += mutantes(f, consts, alterar, "constante do cálculo alterada")
    nao_comutativos = lambda fn: nos(fn, ast.BinOp, lambda b: isinstance(b.op, (ast.Sub, ast.Div, ast.FloorDiv)))
    def inverter_operandos(fn, b):
        b.left, b.right = b.right, b.left
    out += mutantes(f, nao_comutativos, inverter_operandos, "operandos do cálculo invertidos")
    pares_nomes = lambda fn: nos(fn, ast.BinOp, lambda b: isinstance(b.left, ast.Name) and isinstance(b.right, ast.Name)
                                 and b.left.id != b.right.id)
    def mesmo_operando(fn, b):
        b.right = ast.Name(b.left.id, ast.Load())
    out += mutantes(f, pares_nomes, mesmo_operando, "cálculo usa a mesma variável duas vezes")
    augs_valor = lambda fn: nos(fn, ast.AugAssign, lambda a: not isinstance(a.value, ast.Constant))
    def deslocar_valor(fn, a):
        a.value = ast.BinOp(left=a.value, op=ast.Add(), right=ast.Constant(1))
    out += mutantes(f, augs_valor, deslocar_valor, "valor acumulado deslocado em uma unidade")
    return out


NEGA_CMP = {ast.Lt: ast.GtE, ast.GtE: ast.Lt, ast.Gt: ast.LtE, ast.LtE: ast.Gt, ast.Eq: ast.NotEq,
            ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In}


def ops_controle(f):
    out = []
    cmps = lambda fn: [n.test for n in nos(fn, (ast.If, ast.While))
                       if isinstance(n.test, ast.Compare) and len(n.test.ops) == 1 and type(n.test.ops[0]) in NEGA_CMP]
    def inverter(fn, cmp):
        cmp.ops = [NEGA_CMP[type(cmp.ops[0])]()]
    out += mutantes(f, cmps, inverter, "condição do desvio invertida")
    testes = lambda fn: nos(fn, (ast.If, ast.While))
    def negar(fn, no):
        no.test = ast.UnaryOp(op=ast.Not(), operand=no.test)
    out += mutantes(f, testes, negar, "condição negada (desvio errado)")
    ifs_else = lambda fn: nos(fn, ast.If, lambda n: bool(n.orelse))
    def trocar_ramos(fn, no):
        if len(no.orelse) == 1 and isinstance(no.orelse[0], ast.If):
            return False
        no.body, no.orelse = no.orelse, no.body
    out += mutantes(f, ifs_else, trocar_ramos, "ramos if/else invertidos")
    def sem_atualizacao(fn, laco):
        nomes = nomes_lidos(laco.test)
        novo = [s for s in laco.body if not (isinstance(s, (ast.AugAssign, ast.Assign))
                and any(isinstance(t, ast.Name) and t.id in nomes
                        for t in ast.walk(s.target if isinstance(s, ast.AugAssign) else s.targets[0])))]
        if len(novo) == len(laco.body):
            return False
        laco.body = novo or [ast.Pass()]
    out += mutantes(f, lambda fn: nos(fn, ast.While), sem_atualizacao, "while sem atualização (laço infinito)")
    def break_cedo(fn, laco):
        laco.body.append(ast.Break())
    out += mutantes(f, lambda fn: nos(fn, (ast.For, ast.While)), break_cedo, "break interrompe o laço na primeira iteração")
    def mascarar_or(fn, no):
        no.test = ast.BoolOp(op=ast.Or(), values=[no.test, ast.Constant(True)])
    out += mutantes(f, lambda fn: nos(fn, ast.If), mascarar_or, "condição sempre verdadeira mascarando o desvio")
    def mascarar_and(fn, no):
        no.test = ast.BoolOp(op=ast.And(), values=[no.test, ast.Constant(False)])
    out += mutantes(f, lambda fn: nos(fn, (ast.If, ast.While)), mascarar_and, "condição com 'and' sempre falsa")
    return out


def ops_dados(f):
    out = []
    def limite_range(fn):
        return [c for c in nos(fn, ast.Call) if isinstance(c.func, ast.Name) and c.func.id == "range" and c.args
                and (e_len(c.args[-1]) or isinstance(c.args[-1], ast.Name))]
    def alem(fn, c):
        c.args[-1] = ast.BinOp(left=c.args[-1], op=ast.Add(), right=ast.Constant(1))
    out += mutantes(f, limite_range, alem, "laço passa do intervalo válido (off-by-one)")
    def indices_de_laco(fn):
        vars_laco = {l.target.id for l in nos(fn, ast.For) if isinstance(l.target, ast.Name)}
        return [s for s in nos(fn, ast.Subscript) if isinstance(s.slice, ast.Name) and s.slice.id in vars_laco]
    def deslocar(fn, s):
        s.slice = ast.BinOp(left=s.slice, op=ast.Add(), right=ast.Constant(1))
    out += mutantes(f, indices_de_laco, deslocar, "acessa índice deslocado, fora do intervalo")
    def remover_protecao(fn, no):
        for pai in ast.walk(fn):
            for campo, valor in ast.iter_fields(pai):
                if valor is no:
                    setattr(pai, campo, no.body)
                    return
        return False
    out += mutantes(f, lambda fn: nos(fn, ast.IfExp), remover_protecao, "não trata coleção vazia (divisão ou índice)")
    def len_menos_um(fn):
        return nos(fn, ast.BinOp, lambda b: isinstance(b.op, ast.Sub) and e_len(b.left)
                   and isinstance(b.right, ast.Constant) and b.right.value == 1)
    def sem_menos_um(fn, b):
        for pai in ast.walk(fn):
            for campo, valor in ast.iter_fields(pai):
                if valor is b:
                    setattr(pai, campo, b.left)
                    return
        return False
    out += mutantes(f, len_menos_um, sem_menos_um, "usa len(x) como último índice (fora do intervalo)")
    sequencias = [p for p in parametros(f) if any(
        isinstance(n, ast.For) and isinstance(n.iter, ast.Name) and n.iter.id == p for n in ast.walk(f))
        or any(e_len(c) and isinstance(c.args[0], ast.Name) and c.args[0].id == p for c in nos(f, ast.Call))
        or any(isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "zip"
               and p in nomes_lidos(c) for c in nos(f, ast.Call))]
    retorno_final = f.body[-1].value if isinstance(f.body[-1], ast.Return) else None
    if retorno_final is not None:
        for p in sequencias:
            for indice, desc in (("0", "acessa o primeiro elemento antes de checar se a coleção está vazia"),
                                 ("-1", "acessa o último elemento antes de checar se a coleção está vazia")):
                def acesso(fn, _, p=p, indice=indice):
                    fn.body.insert(0, ast.If(test=expr(f"{p}[{indice}] is None"),
                                             body=[ast.Return(value=copy.deepcopy(retorno_final))], orelse=[]))
                out += mutantes(f, lambda fn: [fn], acesso, desc)
    return out


def ops_desempenho(f):
    out = []
    params = set(parametros(f))
    lacos_sobre_param = lambda fn: nos(fn, ast.For, lambda l: bool(nomes_lidos(l.iter) & params))
    def copia_list(fn, laco):
        p = sorted(nomes_lidos(laco.iter) & params)[0]
        laco.body.insert(0, comando(f"{p} = list({p})"))
    out += mutantes(f, lacos_sobre_param, copia_list, "recria a coleção com list() a cada iteração")
    def copia_fatia(fn, laco):
        p = sorted(nomes_lidos(laco.iter) & params)[0]
        laco.body.insert(0, comando(f"{p} = {p}[:]"))
    out += mutantes(f, lacos_sobre_param, copia_fatia, "copia a coleção por fatiamento a cada iteração")
    for_em_nome = lambda fn: nos(fn, ast.For, lambda l: isinstance(l.iter, ast.Name) and isinstance(l.target, ast.Name))
    def pertence(fn, laco):
        laco.body = [ast.If(test=expr(f"{laco.target.id} in {laco.iter.id}"), body=laco.body, orelse=[])]
    out += mutantes(f, for_em_nome, pertence, "verifica pertencimento na coleção inteira a cada iteração")
    def sem_break(fn, sitio):
        lista, i = sitio
        s = lista[i]
        if isinstance(s, ast.If) and len(s.body) == 1 and isinstance(s.body[0], ast.Break):
            del lista[i]
        else:
            return False
    ifs_break = lambda fn: [(l, i) for l in blocos(fn) for i, s in enumerate(l)
                            if isinstance(s, ast.If) and len(s.body) == 1 and isinstance(s.body[0], ast.Break)]
    out += mutantes(f, ifs_break, sem_break, "remove a saída antecipada e percorre todas as passagens")
    def recalcula_len(fn, laco):
        p = sorted(nomes_lidos(laco.iter) & params)[0]
        laco.body.insert(0, ast.If(test=expr(f"len(sorted({p})) < 0"), body=[ast.Break()], orelse=[]))
    out += mutantes(f, lacos_sobre_param, recalcula_len, "ordena a coleção inteira a cada iteração (sorted() é caro)")
    return out


def ops_excesso(f):
    out = []
    todos_pontos = lambda fn: [(l, i) for l in blocos(fn) for i in range(len(l))]
    def aux(fn, sitio):
        lista, i = sitio
        if isinstance(lista[i], ast.Return):
            return False
        lista.insert(i + 1, comando("auxiliar = 0"))
    out += mutantes(f, todos_pontos, aux, "variável auxiliar criada e nunca usada")
    atribs = lambda fn: [(l, i) for l in blocos(fn) for i, s in enumerate(l)
                         if isinstance(s, (ast.Assign, ast.AugAssign))
                         and isinstance(s.targets[0] if isinstance(s, ast.Assign) else s.target, ast.Name)]
    def auto(fn, sitio):
        lista, i = sitio
        s = lista[i]
        nome = (s.targets[0] if isinstance(s, ast.Assign) else s.target).id
        lista.insert(i + 1, comando(f"{nome} = {nome}"))
    out += mutantes(f, atribs, auto, "reatribuição redundante da variável a ela mesma")
    def falso(fn, sitio):
        lista, i = sitio
        if isinstance(lista[i], ast.Return):
            return False
        lista.insert(i + 1, ast.If(test=ast.Constant(False), body=[copy.deepcopy(lista[i])], orelse=[]))
    out += mutantes(f, todos_pontos, falso, "bloco condicional sempre falso, nunca executado")
    def duplicada(fn, no):
        no.body = [ast.If(test=copy.deepcopy(no.test), body=no.body, orelse=[])]
    out += mutantes(f, lambda fn: nos(fn, ast.If, lambda n: not n.orelse), duplicada, "verificação duplicada da mesma condição")
    augs = lambda fn: [(l, i) for l in blocos(fn) for i, s in enumerate(l)
                       if isinstance(s, ast.AugAssign) and isinstance(s.target, ast.Name)
                       and isinstance(s.op, (ast.Add, ast.Mult))]
    def neutra(fn, sitio):
        lista, i = sitio
        s = lista[i]
        neutro = "0" if isinstance(s.op, ast.Add) else "1"
        lista.insert(i + 1, comando(f"{s.target.id} {'+' if isinstance(s.op, ast.Add) else '*'}= {neutro}"))
    out += mutantes(f, augs, neutra, "operação neutra redundante")
    def morto(fn, sitio):
        lista, i = sitio
        laco = lista[i]
        lista.insert(i + 1, ast.For(target=ast.Name("_", ast.Store()), iter=copy.deepcopy(laco.iter),
                                    body=[ast.Pass()], orelse=[]))
    lacos_topo = lambda fn: [(fn.body, i) for i, s in enumerate(fn.body) if isinstance(s, ast.For)]
    out += mutantes(f, lacos_topo, morto, "laço morto a mais depois do cálculo")
    return out


def ops_comissao(f):
    out = []
    params = parametros(f)
    finais = lambda fn: [fn.body[-1]] if isinstance(fn.body[-1], ast.Return) else []
    locais = sorted({s.id for s in ast.walk(f) if isinstance(s, ast.Name) and isinstance(s.ctx, ast.Store)} - {"_"})
    for nome in locais + params:
        def outra(fn, ret, nome=nome):
            if nomes_lidos(ret.value) == {nome} and isinstance(ret.value, ast.Name):
                return False
            ret.value = ast.Name(nome, ast.Load())
        out += mutantes(f, finais, outra, "devolve outra variável (resultado de outro cálculo)")
    p = params[0]
    for texto, desc in ((f"len({p})", "devolve o tamanho da entrada em vez do resultado especificado"),
                        (f"sorted({p})", "devolve a entrada ordenada (função diferente da especificada)"),
                        (f"{p}[::-1]", "devolve a entrada invertida (operação diferente da especificada)"),
                        (f"sum({p})", "devolve a soma da entrada (fórmula de outro problema)")):
        def trocar(fn, ret, texto=texto):
            ret.value = expr(texto)
        out += mutantes(f, finais, trocar, desc)
    retornos = lambda fn: nos(fn, ast.Return)
    def booleano(fn, ret):
        if ret.value is None or isinstance(ret.value, ast.Constant) or (
                isinstance(ret.value, ast.UnaryOp) and isinstance(ret.value.operand, ast.Constant)):
            return False
        ret.value = ast.Compare(left=ret.value, ops=[ast.IsNot()], comparators=[ast.Constant(None)])
    out += mutantes(f, retornos, booleano, "devolve um booleano em vez do valor especificado")
    return out


OPERADORES = {"inicializacao": ops_inicializacao, "computacao": ops_computacao, "controle": ops_controle,
              "dados": ops_dados, "desempenho": ops_desempenho, "excesso": ops_excesso, "comissao": ops_comissao}


# execução das versões alteradas

class LimiteExcedido(Exception):
    pass


def executar(func, entradas):
    # roda a função em cada entrada e anota o resultado, o erro ou se o laço não terminou
    modulo = ast.fix_missing_locations(ast.Module(body=[func], type_ignores=[]))
    ns = {}
    exec(compile(modulo, "<mutante>", "exec"), ns)
    fn = ns[func.name]
    resultados = []
    for args in entradas:
        passos = [0]

        def rastro(frame, evento, arg):
            if frame.f_code.co_filename != "<mutante>":
                return None
            if evento == "line":
                passos[0] += 1
                if passos[0] > LIMITE_PASSOS:
                    raise LimiteExcedido
            return rastro

        sys.settrace(rastro)
        try:
            resultados.append(("OK", repr(fn(*copy.deepcopy(args)))))
        except LimiteExcedido:
            resultados.append(("LACO",))
        except Exception as e:
            # o erro faz parte do que estamos medindo (ex.: IndexError num defeito de dados)
            resultados.append(("ERRO", type(e).__name__))
        finally:
            sys.settrace(None)
    return resultados


def comportamento_valido(categoria, r_mut, r_ok):
    # o defeito gerado precisa se comportar como a definição da categoria
    difere = r_mut != r_ok
    erros_novos = {m[1] for m, o in zip(r_mut, r_ok) if m[0] == "ERRO" and o[0] != "ERRO"}
    laco = any(m[0] == "LACO" for m in r_mut)
    if categoria in ("desempenho", "excesso"):
        return not difere
    if categoria in ("computacao", "comissao"):
        return difere and not erros_novos and not laco
    if categoria == "dados":
        return bool(erros_novos & {"IndexError", "ZeroDivisionError"}) and not laco
    if categoria == "inicializacao":
        return (difere and not laco and (not erros_novos or erros_novos <= {"NameError", "UnboundLocalError", "TypeError"}))
    if categoria == "controle":
        return difere or laco
    return False


# geração

def corretos():
    saida = {}
    for nome, fn in inspect.getmembers(erros, inspect.isfunction):
        if nome.endswith("_correto"):
            func = ast.parse(inspect.getsource(fn)).body[0]
            saida[nome[:-len("_correto")]] = func
    return saida


def corpo(func):
    linhas = ast.unparse(func).split("\n")
    return textwrap.dedent("\n".join(linhas[1:]))


def codigos_originais():
    # código padronizado das 420 funções escritas pelo grupo, para descartar repetições
    vistos = set()
    for nome, fn in inspect.getmembers(erros, inspect.isfunction):
        func = ast.parse(inspect.getsource(fn)).body[0]
        vistos.add(limpar_codigo(corpo(func), ",".join(parametros(func))))
    return vistos


def gerar():
    base = corretos()
    vistos = codigos_originais()
    candidatos = defaultdict(lambda: defaultdict(list))   # categoria -> algoritmo -> [(função, descrição)]
    estatisticas = defaultdict(lambda: {"gerados": 0, "repetidos": 0, "comportamento_invalido": 0, "aceitos": 0})
    for alg, func in sorted(base.items()):
        r_ok = executar(copy.deepcopy(func), ENTRADAS[alg])
        for cat in CATEGORIAS:
            for mut, desc in OPERADORES[cat](func):
                est = estatisticas[cat]
                est["gerados"] += 1
                try:
                    limpo = limpar_codigo(corpo(mut), ",".join(parametros(mut)))
                    r_mut = executar(copy.deepcopy(mut), ENTRADAS[alg])
                except SyntaxError:
                    est["comportamento_invalido"] += 1
                    continue
                if limpo in vistos:
                    est["repetidos"] += 1
                    continue
                if not comportamento_valido(cat, r_mut, r_ok):
                    est["comportamento_invalido"] += 1
                    continue
                vistos.add(limpo)
                est["aceitos"] += 1
                candidatos[cat][alg].append((mut, desc))
    return candidatos, estatisticas


def selecionar(candidatos):
    # mesmo número de exemplos por categoria, alternando entre os algoritmos
    rng = random.Random(SEMENTE)
    n = min(POR_CATEGORIA_MAX, min(sum(len(v) for v in candidatos[c].values()) for c in CATEGORIAS))
    selecao = {}
    for cat in CATEGORIAS:
        filas = {alg: rng.sample(lst, len(lst)) for alg, lst in sorted(candidatos[cat].items())}
        escolhidos = []
        while len(escolhidos) < n:
            for alg in sorted(filas):
                if filas[alg] and len(escolhidos) < n:
                    escolhidos.append((alg, *filas[alg].pop()))
        selecao[cat] = escolhidos
    return selecao, n


def escrever(selecao):
    linhas = ['"""',
              "Exemplos extras de treino, gerados por gerar_ampliacao.py a partir das versões corretas de erros.py.",
              "Não edite à mão: rode o gerador de novo. Estes exemplos são usados só no treino.",
              '"""', ""]
    for cat in CATEGORIAS:
        linhas += ["", f"# Categoria: {cat} (exemplos gerados)", ""]
        contagem = defaultdict(int)
        for alg, mut, desc in sorted(selecao[cat], key=lambda t: t[0]):
            contagem[alg] += 1
            mut = copy.deepcopy(mut)
            mut.name = f"{alg}_{cat}_a{contagem[alg]}"
            texto = ast.unparse(mut).split("\n")
            linhas.append(texto[0])
            linhas.append(f"    # {desc} [mutação automática]")
            linhas += texto[1:]
            linhas += ["", ""]
    with open(SAIDA, "w", encoding="utf-8") as fh:
        fh.write("\n".join(linhas).rstrip() + "\n")


def main():
    candidatos, est = gerar()
    print("Versões alteradas por categoria (geradas, repetidas, com comportamento que não confere, aceitas):")
    for cat in CATEGORIAS:
        e = est[cat]
        por_alg = {a: len(v) for a, v in sorted(candidatos[cat].items())}
        print(f"  {cat:14s} {e['gerados']:4d}, {e['repetidos']:3d}, {e['comportamento_invalido']:3d}, "
              f"{e['aceitos']:3d}  {por_alg}")
    selecao, n = selecionar(candidatos)
    escrever(selecao)
    estatisticas = {c: {**est[c], "por_algoritmo": {a: len(v) for a, v in sorted(candidatos[c].items())}}
                    for c in CATEGORIAS}
    caminho = os.path.join(AQUI, "..", "resultados", "ampliacao_estatisticas.json")
    with open(caminho, "w", encoding="utf-8") as fh:
        json.dump({"por_categoria_selecionados": n, "total": n * len(CATEGORIAS), "categorias": estatisticas},
                  fh, ensure_ascii=False, indent=2)
    print(f"\nSelecionados {n} exemplos por categoria ({n * len(CATEGORIAS)} no total), gravados em {SAIDA}")


if __name__ == "__main__":
    main()
