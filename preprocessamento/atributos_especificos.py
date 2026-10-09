"""
Atributos candidatos para comissão, computação e dados, as categorias que mais se confundiam.
Cada um olha só a estrutura do código (nunca nomes de variáveis ou comentários).
É usado por preprocessamento.py; alguns deles entraram nos 30 atributos do modelo final.
"""

import ast

# dados: x[0] sem checar se está vazia, x[len(x)], x[i + 1] num laço até o fim, i <= len(x), divisão sem proteção
# computação: acumulador sobrescrito (soma = num), troca incompleta, constantes estranhas (j + 2), return com conta
# comissão: devolve bool, coleção ou o resultado de outra função; métodos de texto; reverse=/key=; módulos externos
GRUPOS_ESPECIFICOS = {
    "sinais de dados": ["indice_constante_sem_guarda", "indice_len_direto", "acesso_vizinho_sem_ajuste",
                        "comparacao_le_len", "divisao_sem_protecao"],
    "sinais de computacao": ["acumulador_sobrescrito", "troca_assimetrica", "literal_aritmetico_atipico",
                             "retorno_aritmetico"],
    "sinais de comissao": ["retorno_booleano", "retorno_colecao", "retorno_chamada", "metodos_de_texto",
                           "argumentos_nomeados", "usa_modulo"],
}
FEATURES_ESPECIFICOS = [f for grupo in GRUPOS_ESPECIFICOS.values() for f in grupo]

METODOS_TEXTO = frozenset({"upper", "lower", "split", "join", "replace", "strip", "isalpha", "isdigit", "title",
                           "capitalize", "find", "startswith", "endswith", "isupper", "islower", "swapcase"})


def _e_len(no):
    return isinstance(no, ast.Call) and isinstance(no.func, ast.Name) and no.func.id == "len"


def _inteiro(no):
    # valor de uma constante inteira (o -1 aparece como UnaryOp na AST) ou None
    if isinstance(no, ast.Constant) and isinstance(no.value, int) and not isinstance(no.value, bool):
        return no.value
    if isinstance(no, ast.UnaryOp) and isinstance(no.op, ast.USub):
        v = _inteiro(no.operand)
        return -v if v is not None else None
    return None


def _lidos(no):
    return {s.id for s in ast.walk(no) if isinstance(s, ast.Name) and isinstance(s.ctx, ast.Load)}


def _testes(func):
    # (linha, nomes lidos) de cada condição da função: if, while, ternário, assert e and/or
    testes = []
    for no in ast.walk(func):
        if isinstance(no, (ast.If, ast.While, ast.IfExp)):
            testes.append((no.test.lineno, _lidos(no.test)))
        elif isinstance(no, ast.Assert):
            testes.append((no.lineno, _lidos(no.test)))
        elif isinstance(no, ast.BoolOp):
            testes.append((no.lineno, _lidos(no)))
    return testes


def _protegido(nomes, linha, testes):
    # há alguma condição, até a linha dada, que lê algum dos nomes?
    return any(l <= linha and (nomes & lidos) for l, lidos in testes)


def _nomes_de_len(func):
    # variáveis atribuídas diretamente com len(...): n = len(lista)
    return {a.targets[0].id for a in ast.walk(func)
            if isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)
            and _e_len(a.value)}


def _e_limite_len(no, nomes_len):
    return _e_len(no) or (isinstance(no, ast.Name) and no.id in nomes_len)


def _sinais_dados(func, testes):
    f = dict.fromkeys(GRUPOS_ESPECIFICOS["sinais de dados"], 0)
    nomes_len = _nomes_de_len(func)
    for no in ast.walk(func):
        if isinstance(no, ast.Subscript) and not isinstance(no.slice, ast.Slice):
            indice = no.slice
            if isinstance(no.value, ast.Name) and _inteiro(indice) is not None:
                if not _protegido({no.value.id}, no.lineno, testes):
                    f["indice_constante_sem_guarda"] += 1
            if _e_limite_len(indice, nomes_len) or (
                    isinstance(indice, ast.BinOp) and isinstance(indice.op, ast.Add)
                    and _e_limite_len(indice.left, nomes_len) and (_inteiro(indice.right) or 0) >= 0):
                f["indice_len_direto"] += 1
        elif isinstance(no, ast.For) and isinstance(no.target, ast.Name):
            it = no.iter
            if (isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.func.id == "range" and it.args
                    and _e_limite_len(it.args[0] if len(it.args) == 1 else it.args[1], nomes_len)):
                var = no.target.id
                for sub in ast.walk(ast.Module(body=no.body, type_ignores=[])):
                    if (isinstance(sub, ast.Subscript) and isinstance(sub.slice, ast.BinOp)
                            and isinstance(sub.slice.op, ast.Add) and isinstance(sub.slice.left, ast.Name)
                            and sub.slice.left.id == var and (_inteiro(sub.slice.right) or 0) > 0):
                        f["acesso_vizinho_sem_ajuste"] += 1
        elif isinstance(no, ast.Compare):
            for esq, op, dir_ in zip([no.left] + no.comparators[:-1], no.ops, no.comparators):
                if ((isinstance(op, ast.LtE) and _e_limite_len(dir_, nomes_len))
                        or (isinstance(op, ast.GtE) and _e_limite_len(esq, nomes_len))):
                    f["comparacao_le_len"] += 1
        elif isinstance(no, ast.BinOp) and isinstance(no.op, (ast.Div, ast.FloorDiv, ast.Mod)):
            divisor = no.right
            if _e_len(divisor) or isinstance(divisor, ast.Name):
                if not _protegido(_lidos(divisor), no.lineno, testes):
                    f["divisao_sem_protecao"] += 1
    return f


def _sinais_computacao(func):
    f = dict.fromkeys(GRUPOS_ESPECIFICOS["sinais de computacao"], 0)
    # acumulador sobrescrito: iniciado com constante no nível da função, antes de um for
    iniciados = set()
    for stmt in func.body:
        if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name)
                and isinstance(stmt.value, (ast.Constant, ast.List, ast.Tuple)) and not getattr(stmt.value, "elts", None)):
            iniciados.add(stmt.targets[0].id)
        elif isinstance(stmt, ast.For):
            for sub in ast.walk(ast.Module(body=stmt.body, type_ignores=[])):
                if (isinstance(sub, ast.Assign) and len(sub.targets) == 1 and isinstance(sub.targets[0], ast.Name)
                        and sub.targets[0].id in iniciados and not isinstance(sub.value, ast.Constant)
                        and sub.targets[0].id not in _lidos(sub.value)):
                    f["acumulador_sobrescrito"] += 1
    for no in ast.walk(func):
        if isinstance(no, ast.Assign) and len(no.targets) == 1:
            alvo, valor = no.targets[0], no.value
            if (isinstance(alvo, ast.Tuple) and isinstance(valor, ast.Tuple) and len(alvo.elts) == 2
                    and len(valor.elts) == 2 and all(isinstance(e, ast.Subscript) for e in alvo.elts + valor.elts)):
                a, b = (ast.unparse(e) for e in alvo.elts)
                c, d = (ast.unparse(e) for e in valor.elts)
                if not (a == d and b == c):
                    f["troca_assimetrica"] += 1
            elif (isinstance(alvo, ast.Subscript) and isinstance(valor, ast.Subscript)
                  and isinstance(alvo.value, ast.Name) and isinstance(valor.value, ast.Name)
                  and alvo.value.id == valor.value.id):
                f["troca_assimetrica"] += 1
        operandos = []
        if isinstance(no, ast.BinOp):
            operandos = [no.left, no.right]
        elif isinstance(no, ast.AugAssign):
            operandos = [no.value]
        f["literal_aritmetico_atipico"] += sum(1 for o in operandos if (_inteiro(o) or 0) not in (0, 1, -1)
                                                and _inteiro(o) is not None)
        if isinstance(no, ast.Return) and isinstance(no.value, ast.BinOp):
            f["retorno_aritmetico"] += 1
    return f


def _sinais_comissao(func, parametros):
    f = dict.fromkeys(GRUPOS_ESPECIFICOS["sinais de comissao"], 0)
    colecoes_locais = {a.targets[0].id for a in ast.walk(func)
                       if isinstance(a, ast.Assign) and len(a.targets) == 1 and isinstance(a.targets[0], ast.Name)
                       and (isinstance(a.value, (ast.List, ast.Set, ast.Dict, ast.ListComp, ast.SetComp))
                            or (isinstance(a.value, ast.Call) and isinstance(a.value.func, ast.Name)
                                and a.value.func.id in ("list", "set", "dict")))}
    locais = {s.id for s in ast.walk(func) if isinstance(s, ast.Name) and isinstance(s.ctx, ast.Store)} | parametros
    for no in ast.walk(func):
        if isinstance(no, ast.Return) and no.value is not None:
            v = no.value
            if ((isinstance(v, ast.Constant) and isinstance(v.value, bool)) or isinstance(v, (ast.Compare, ast.BoolOp))
                    or (isinstance(v, ast.UnaryOp) and isinstance(v.op, ast.Not))
                    or (isinstance(v, ast.Call) and isinstance(v.func, ast.Name) and v.func.id == "bool")):
                f["retorno_booleano"] += 1
            elif (isinstance(v, (ast.List, ast.Tuple, ast.Set, ast.Dict, ast.ListComp, ast.SetComp, ast.GeneratorExp))
                  or (isinstance(v, ast.Name) and v.id in colecoes_locais)):
                f["retorno_colecao"] += 1
            elif isinstance(v, ast.Call):
                f["retorno_chamada"] += 1
        elif isinstance(no, ast.Call):
            f["argumentos_nomeados"] += len(no.keywords)
            if isinstance(no.func, ast.Attribute):
                if no.func.attr in METODOS_TEXTO:
                    f["metodos_de_texto"] += 1
                if isinstance(no.func.value, ast.Name) and no.func.value.id not in locais:
                    f["usa_modulo"] += 1
        elif isinstance(no, (ast.Import, ast.ImportFrom)):
            f["usa_modulo"] += 1
    return f


def atributos_especificos(func):
    # atributos de FEATURES_ESPECIFICOS para uma função (AST já sem docstring)
    args = func.args
    parametros = {a.arg for a in args.posonlyargs + args.args + args.kwonlyargs}
    testes = _testes(func)
    f = {}
    f.update(_sinais_dados(func, testes))
    f.update(_sinais_computacao(func))
    f.update(_sinais_comissao(func, parametros))
    return f
