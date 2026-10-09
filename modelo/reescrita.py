"""
Reescreve código sem mudar o defeito (comentários extras, variáveis renomeadas) e recalcula os atributos.
É usado no teste de robustez a nomes (generalizacao.py e estudo_decisoes.py).
"""

import ast
import builtins

import pandas as pd

import comum
from preprocessamento import TODAS_FEATURES, analisar_corpo, parse_corpo, texto_corpo

EMBUTIDOS = frozenset(dir(builtins))


class Renomeador(ast.NodeTransformer):
    # renomeia parâmetros, variáveis locais e funções internas; não mexe em nomes do Python nem em globais

    def __init__(self, mapa):
        self.mapa = mapa

    def visit_Name(self, no):
        no.id = self.mapa.get(no.id, no.id)
        return no

    def visit_arg(self, no):
        no.arg = self.mapa.get(no.arg, no.arg)
        return no

    def visit_FunctionDef(self, no):
        if no.name in self.mapa:
            no.name = self.mapa[no.name]
        self.generic_visit(no)
        return no


def nomes_locais(func):
    nomes = [a.arg for a in ast.walk(func) if isinstance(a, ast.arg)]
    for no in ast.walk(func):
        if isinstance(no, ast.Name) and isinstance(no.ctx, ast.Store):
            nomes.append(no.id)
        elif isinstance(no, ast.FunctionDef) and no is not func:
            nomes.append(no.name)
    # '_' é o nome que o Python usa para valor descartado, então fica como está
    return [n for n in dict.fromkeys(nomes) if n not in EMBUTIDOS and n != "_"]


def renomear(corpo, parametros, estilo):
    func = parse_corpo(corpo, parametros)
    locais = nomes_locais(func)
    prefixo = "v" if estilo == "curto" else "variavel_de_trabalho_numero_"
    func = Renomeador({n: f"{prefixo}{i}" for i, n in enumerate(locais)}).visit(func)
    return texto_corpo(func), ",".join(a.arg for a in func.args.args)


def comentar(corpo):
    # insere comentários e linhas em branco (o código continua o mesmo)
    saida = ["# trecho para inspeção", ""]
    for i, linha in enumerate(corpo.split("\n")):
        saida.append(linha + ("  # comentário do desenvolvedor" if i % 2 == 0 and linha.strip() else ""))
        if i % 3 == 2:
            saida.append("")
    return "\n".join(saida)


def features_de(pares, colunas=None):
    # recalcula os atributos (todos os candidatos ou só as colunas pedidas)
    return pd.DataFrame([analisar_corpo(c, p)[0] for c, p in pares])[list(colunas or TODAS_FEATURES)]
