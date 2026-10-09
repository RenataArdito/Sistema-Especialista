"""
Gera a frase que explica cada previsão. Para cada categoria usamos os indícios mais relevantes
(lidos de resultados/explicacoes.json, gerado na etapa 5) e mostramos o primeiro que aparece no código.
Se a categoria não tem indício acima do limiar, ou nenhum aparece no trecho, a frase diz isso.
Exemplo: "Classificado como Inicialização: uma variável é usada antes de receber qualquer valor."
"""

import json
import os

from comum import DIR_RESULTADOS

NOMES = {"comissao": "Comissão", "computacao": "Computação", "controle": "Controle", "dados": "Dados",
         "desempenho": "Desempenho", "excesso": "Excesso", "inicializacao": "Inicialização"}

# atributo -> (categoria a que o sinal se refere, frase)
FRASES = {
    # inicialização
    "uso_antes_definicao": ("inicializacao", "uma variável é usada antes de receber qualquer valor"),
    "atrib_none": ("inicializacao", "uma variável é iniciada com None e depois usada como número ou texto"),
    "atrib_str": ("inicializacao", "uma variável é iniciada com texto, mas usada em outro tipo de operação"),
    "reinit_em_laco": ("inicializacao", "uma variável é reiniciada dentro do laço que deveria acumulá-la"),
    # desempenho
    "custosas_em_lacos": ("desempenho", "há uma chamada que percorre a coleção inteira (como sum(), sorted() ou list()) "
                                        "dentro de um laço"),
    "pertence_mesma_colecao": ("desempenho", "o laço testa pertencimento ('in') na mesma coleção que já percorre"),
    "fatias_em_lacos": ("desempenho", "a coleção é copiada por fatiamento a cada iteração do laço"),
    "chamadas_em_lacos": ("desempenho", "há chamadas de função repetidas a cada iteração do laço"),
    "num_chamadas_recursivas": ("desempenho", "o código usa recursão onde um laço simples bastaria"),
    # controle
    "while_sem_atualizacao": ("controle", "o laço while não altera a variável da própria condição (possível laço infinito)"),
    "num_continue": ("controle", "um 'continue' desvia o fluxo do laço"),
    "num_break": ("controle", "um 'break' interrompe o laço"),
    "num_op_not": ("controle", "uma condição é negada com 'not', o que pode inverter o desvio"),
    "num_op_logicos": ("controle", "uma condição combina testes com 'and'/'or', o que pode alterar o desvio"),
    "num_while": ("controle", "o fluxo depende de um laço while e da sua condição de parada"),
    # excesso
    "atribuicoes_mortas": ("excesso", "uma variável recebe um valor que nunca é usado"),
    "if_constante": ("excesso", "há um bloco com condição constante, que nunca (ou sempre) executa"),
    "op_neutra": ("excesso", "há uma operação neutra, como somar 0 ou multiplicar por 1"),
    "lacos_vazios": ("excesso", "há um laço que não faz nada"),
    "expr_sem_efeito": ("excesso", "há uma expressão cujo resultado é descartado"),
    "lacos_var_nao_usada": ("excesso", "há um laço cuja variável de controle não é usada"),
    "operandos_identicos": ("excesso", "há uma operação ou comparação entre valores idênticos"),
    # dados
    "indice_constante_sem_guarda": ("dados", "acessa uma posição fixa (como [0] ou [-1]) sem verificar se a coleção "
                                             "está vazia"),
    "indice_len_direto": ("dados", "usa len(...) como índice, uma posição que não existe"),
    "acesso_vizinho_sem_ajuste": ("dados", "acessa a posição seguinte (i + 1) em um laço que vai até o fim da coleção"),
    "divisao_sem_protecao": ("dados", "divide sem tratar o caso de coleção vazia ou divisor zero"),
    "comparacao_le_len": ("dados", "a condição 'i <= len(...)' deixa passar um índice inexistente"),
    "len_mais_constante": ("dados", "o limite do laço passa do último índice válido (len(...) + constante)"),
    "indice_offset": ("dados", "acessa posições deslocadas (como [i + 1] ou [i - 1])"),
    # computação
    "acumulador_sobrescrito": ("computacao", "o acumulador é sobrescrito em vez de atualizado (= no lugar de +=)"),
    "troca_assimetrica": ("computacao", "a troca de posições está incompleta ou usa índices que não se correspondem"),
    "literal_aritmetico_atipico": ("computacao", "o cálculo usa uma constante incomum (diferente de 0 e 1)"),
    "retorno_aritmetico": ("computacao", "o valor devolvido é resultado de uma conta, que pode estar deslocada"),
    "aug_sub": ("computacao", "o acumulador é atualizado com subtração"),
    "aug_outros": ("computacao", "o acumulador usa uma operação incomum (como //=, **=)"),
    "op_floordiv": ("computacao", "o cálculo usa divisão inteira (//)"),
    "op_pow": ("computacao", "o cálculo usa potência (**)"),
    # comissão
    "retorno_booleano": ("comissao", "devolve verdadeiro/falso em vez do valor esperado"),
    "retorno_colecao": ("comissao", "devolve uma coleção montada na função em vez de um único resultado"),
    "retorno_chamada": ("comissao", "devolve diretamente o resultado de outra função (como sorted() ou len())"),
    "metodos_de_texto": ("comissao", "usa operações de texto (upper, split, join...) que mudam o problema resolvido"),
    "argumentos_nomeados": ("comissao", "muda o critério de uma função com argumentos como reverse= ou key="),
    "usa_modulo": ("comissao", "recorre a um módulo externo (como random ou math) para resolver o problema"),
}

ARQ_EXPLICACOES = os.path.join(DIR_RESULTADOS, "explicacoes.json")
_cache = {}

SEM_INDICIO_NA_CATEGORIA = ("Esta categoria não tem um único indício estrutural dominante nos dados atuais; "
                            "a classificação se baseia no padrão geral do código.")
SEM_INDICIO_NO_TRECHO = ("Nenhum dos indícios típicos dessa categoria aparece neste trecho; a classificação se baseia "
                         "no padrão geral do código, e vale uma revisão manual.")


def atributos_chave():
    # {categoria: [atributos do mais para o menos relevante]}, só os acima do limiar
    if "chave" not in _cache:
        with open(ARQ_EXPLICACOES, encoding="utf-8") as f:
            _cache["chave"] = json.load(f)["atributos_chave"]
    return _cache["chave"]


def gerar_explicacao(categoria_prevista, features):
    # frase curta que justifica a categoria prevista
    nome = NOMES.get(categoria_prevista, categoria_prevista)
    chave = atributos_chave().get(categoria_prevista, [])
    if not chave:
        return f"Classificado como {nome}. {SEM_INDICIO_NA_CATEGORIA}"
    for atributo in chave:
        if features.get(atributo, 0) > 0:
            return f"Classificado como {nome}: {FRASES[atributo][1]}."
    return f"Classificado como {nome}. {SEM_INDICIO_NO_TRECHO}"


def baseada_em_sinal(texto):
    # a explicação aponta um indício do código (e não uma das frases genéricas)?
    return SEM_INDICIO_NA_CATEGORIA not in texto and SEM_INDICIO_NO_TRECHO not in texto
