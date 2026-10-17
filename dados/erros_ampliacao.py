"""
Exemplos extras de treino, gerados por gerar_ampliacao.py a partir das versões corretas de erros.py.
Não edite à mão: rode o gerador de novo. Estes exemplos são usados só no treino.
"""


# Categoria: inicializacao (exemplos gerados)

def busca_binaria_inicializacao_a1(lista, alvo):
    # reinicializa a variável a cada iteração [mutação automática]
    direita = len(lista) - 1
    while esquerda <= direita:
        esquerda = 0
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_a2(lista, alvo):
    # inicializa com tipo incompatível [mutação automática]
    esquerda = ''
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_a3(lista, alvo):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    esquerda_inicial = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_a4(lista, alvo):
    # omite a inicialização antes do laço [mutação automática]
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def calcular_media_inicializacao_a1(numeros):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    soma_inicial = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def contar_vogais_inicializacao_a1(s):
    # inicializa depois do laço que usa a variável [mutação automática]
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    vogais = 'aeiouAEIOU'
    return contador


def contar_vogais_inicializacao_a2(s):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    vogais = 'aeiouAEIOU'
    contador_inicial = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_a3(s):
    # inicializa com tipo incompatível [mutação automática]
    vogais = []
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_a4(s):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    vogais_inicial = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_a5(s):
    # omite a inicialização antes do laço [mutação automática]
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_a6(s):
    # inicializa com None (tipo incompatível) [mutação automática]
    vogais = None
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def fatorial_inicializacao_a1(n):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    resultado_inicial = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fibonacci_inicializacao_a1(n):
    # omite a inicialização de uma das variáveis [mutação automática]
    b = 1
    for _ in range(n):
        a, b = (b, a + b)
    return a


def fibonacci_inicializacao_a2(n):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    a_inicial, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + b)
    return a


def media_ponderada_inicializacao_a1(valores, pesos):
    # inicializa com None (tipo incompatível) [mutação automática]
    soma_valores = 0
    soma_pesos = None
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a2(valores, pesos):
    # reinicializa a variável a cada iteração [mutação automática]
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores = 0
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a3(valores, pesos):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    soma_valores_inicial = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a4(valores, pesos):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    soma_valores = 0
    soma_pesos_inicial = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a5(valores, pesos):
    # reinicializa a variável a cada iteração [mutação automática]
    soma_valores = 0
    for v, p in zip(valores, pesos):
        soma_pesos = 0
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a6(valores, pesos):
    # omite a inicialização antes do laço [mutação automática]
    soma_valores = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_a7(valores, pesos):
    # inicializa depois do laço que usa a variável [mutação automática]
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    soma_valores = 0
    return soma_valores / soma_pesos if soma_pesos else 0


def reverter_string_inicializacao_a1(s):
    # inicializa variável com nome diferente da usada no laço [mutação automática]
    reversa_inicial = ''
    for char in s:
        reversa = char + reversa
    return reversa



# Categoria: computacao (exemplos gerados)

def bubble_sort_computacao_a1(lista):
    # operador aritmético trocado [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j - 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_a2(lista):
    # operandos do cálculo invertidos [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, i - n - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_a3(lista):
    # operador aritmético trocado [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j - 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_a4(lista):
    # constante do cálculo alterada [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 2] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_a5(lista):
    # cálculo usa a mesma variável duas vezes [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - n - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def busca_binaria_computacao_a1(lista, alvo):
    # constante do cálculo alterada [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 2
        else:
            direita = meio - 1
    return -1


def busca_binaria_computacao_a2(lista, alvo):
    # constante do cálculo alterada [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 2
    return -1


def busca_binaria_computacao_a3(lista, alvo):
    # constante do cálculo alterada [mutação automática]
    esquerda = 0
    direita = len(lista) - 2
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def calcular_media_computacao_a1(numeros):
    # valor acumulado deslocado em uma unidade [mutação automática]
    soma = 0
    for num in numeros:
        soma += num + 1
    return soma / len(numeros) if numeros else 0


def calcular_media_computacao_a2(numeros):
    # operandos do cálculo invertidos [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
    return len(numeros) / soma if numeros else 0


def fatorial_computacao_a1(n):
    # operador aritmético trocado [mutação automática]
    resultado = 1
    for i in range(1, n - 1):
        resultado *= i
    return resultado


def fatorial_computacao_a2(n):
    # valor acumulado deslocado em uma unidade [mutação automática]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i + 1
    return resultado


def fatorial_computacao_a3(n):
    # constante do cálculo alterada [mutação automática]
    resultado = 1
    for i in range(1, n + 2):
        resultado *= i
    return resultado


def fibonacci_computacao_a1(n):
    # cálculo usa a mesma variável duas vezes [mutação automática]
    a, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + a)
    return a


def media_ponderada_computacao_a1(valores, pesos):
    # cálculo usa a mesma variável duas vezes [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_valores if soma_pesos else 0


def media_ponderada_computacao_a2(valores, pesos):
    # valor acumulado deslocado em uma unidade [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p + 1
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_a3(valores, pesos):
    # valor acumulado deslocado em uma unidade [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p + 1
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_a4(valores, pesos):
    # acumulador sobrescrito em vez de atualizado [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos = p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_a5(valores, pesos):
    # cálculo usa a mesma variável duas vezes [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * v
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def ordenar_lista_computacao_a1(lista):
    # constante do cálculo alterada [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 2, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_computacao_a2(lista):
    # operador aritmético trocado [mutação automática]
    for i in range(len(lista)):
        for j in range(i - 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def reverter_string_computacao_a1(s):
    # cálculo usa a mesma variável duas vezes [mutação automática]
    reversa = ''
    for char in s:
        reversa = char + char
    return reversa



# Categoria: controle (exemplos gerados)

def bubble_sort_controle_a1(lista):
    # condição com 'and' sempre falsa [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1] and False:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_controle_a2(lista):
    # condição negada (desvio errado) [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if not lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_controle_a3(lista):
    # condição sempre verdadeira mascarando o desvio [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado or True:
            break
    return lista


def bubble_sort_controle_a4(lista):
    # break interrompe o laço na primeira iteração [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
        break
    return lista


def bubble_sort_controle_a5(lista):
    # condição sempre verdadeira mascarando o desvio [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1] or True:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def busca_binaria_controle_a1(lista, alvo):
    # condição com 'and' sempre falsa [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo and False:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_a2(lista, alvo):
    # condição sempre verdadeira mascarando o desvio [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo or True:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_a3(lista, alvo):
    # condição do desvio invertida [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda > direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_a4(lista, alvo):
    # ramos if/else invertidos [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            direita = meio - 1
        else:
            esquerda = meio + 1
    return -1


def busca_binaria_controle_a5(lista, alvo):
    # break interrompe o laço na primeira iteração [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
        break
    return -1


def busca_linear_controle_a1(lista, alvo):
    # break interrompe o laço na primeira iteração [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
        break
    return -1


def busca_linear_controle_a2(lista, alvo):
    # condição negada (desvio errado) [mutação automática]
    for i in range(len(lista)):
        if not lista[i] == alvo:
            return i
    return -1


def busca_linear_controle_a3(lista, alvo):
    # condição com 'and' sempre falsa [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo and False:
            return i
    return -1


def busca_linear_controle_a4(lista, alvo):
    # condição sempre verdadeira mascarando o desvio [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo or True:
            return i
    return -1


def calcular_media_controle_a1(numeros):
    # break interrompe o laço na primeira iteração [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
        break
    return soma / len(numeros) if numeros else 0


def contar_vogais_controle_a1(s):
    # condição sempre verdadeira mascarando o desvio [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais or True:
            contador += 1
    return contador


def contar_vogais_controle_a2(s):
    # condição com 'and' sempre falsa [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais and False:
            contador += 1
    return contador


def contar_vogais_controle_a3(s):
    # condição negada (desvio errado) [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if not char in vogais:
            contador += 1
    return contador


def ordenar_lista_controle_a1(lista):
    # condição negada (desvio errado) [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if not lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_controle_a2(lista):
    # condição com 'and' sempre falsa [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j] and False:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_controle_a3(lista):
    # condição do desvio invertida [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] <= lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_controle_a4(lista):
    # break interrompe o laço na primeira iteração [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
        break
    return lista



# Categoria: dados (exemplos gerados)

def bubble_sort_dados_a1(lista):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[-1] is None:
        return lista
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_dados_a2(lista):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[0] is None:
        return lista
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def busca_binaria_dados_a1(lista, alvo):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[0] is None:
        return -1
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_dados_a2(lista, alvo):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[-1] is None:
        return -1
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_linear_dados_a1(lista, alvo):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[-1] is None:
        return -1
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_dados_a2(lista, alvo):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[0] is None:
        return -1
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def calcular_media_dados_a1(numeros):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if numeros[-1] is None:
        return soma / len(numeros) if numeros else 0
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_dados_a2(numeros):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if numeros[0] is None:
        return soma / len(numeros) if numeros else 0
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def contar_vogais_dados_a1(s):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if s[0] is None:
        return contador
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_dados_a2(s):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if s[-1] is None:
        return contador
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def media_ponderada_dados_a1(valores, pesos):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if pesos[0] is None:
        return soma_valores / soma_pesos if soma_pesos else 0
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_a2(valores, pesos):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if valores[0] is None:
        return soma_valores / soma_pesos if soma_pesos else 0
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_a3(valores, pesos):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if valores[-1] is None:
        return soma_valores / soma_pesos if soma_pesos else 0
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_a4(valores, pesos):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if pesos[-1] is None:
        return soma_valores / soma_pesos if soma_pesos else 0
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def ordenar_lista_dados_a1(lista):
    # acessa índice deslocado, fora do intervalo [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j + 1]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_dados_a2(lista):
    # acessa índice deslocado, fora do intervalo [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j + 1] = (lista[j], lista[i])
    return lista


def ordenar_lista_dados_a3(lista):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[-1] is None:
        return lista
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_dados_a4(lista):
    # laço passa do intervalo válido (off-by-one) [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista) + 1):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_dados_a5(lista):
    # acessa índice deslocado, fora do intervalo [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j + 1], lista[i])
    return lista


def ordenar_lista_dados_a6(lista):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if lista[0] is None:
        return lista
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def reverter_string_dados_a1(s):
    # acessa o último elemento antes de checar se a coleção está vazia [mutação automática]
    if s[-1] is None:
        return reversa
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_dados_a2(s):
    # acessa o primeiro elemento antes de checar se a coleção está vazia [mutação automática]
    if s[0] is None:
        return reversa
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa



# Categoria: desempenho (exemplos gerados)

def bubble_sort_desempenho_a1(lista):
    # remove a saída antecipada e percorre todas as passagens [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
    return lista


def busca_linear_desempenho_a1(lista, alvo):
    # recria a coleção com list() a cada iteração [mutação automática]
    for i in range(len(lista)):
        lista = list(lista)
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_desempenho_a2(lista, alvo):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    for i in range(len(lista)):
        if len(sorted(lista)) < 0:
            break
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_desempenho_a3(lista, alvo):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    for i in range(len(lista)):
        lista = lista[:]
        if lista[i] == alvo:
            return i
    return -1


def calcular_media_desempenho_a1(numeros):
    # recria a coleção com list() a cada iteração [mutação automática]
    soma = 0
    for num in numeros:
        numeros = list(numeros)
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_a2(numeros):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    soma = 0
    for num in numeros:
        numeros = numeros[:]
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_a3(numeros):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    soma = 0
    for num in numeros:
        if len(sorted(numeros)) < 0:
            break
        soma += num
    return soma / len(numeros) if numeros else 0


def contar_vogais_desempenho_a1(s):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if len(sorted(s)) < 0:
            break
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_desempenho_a2(s):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        s = s[:]
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_desempenho_a3(s):
    # verifica pertencimento na coleção inteira a cada iteração [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in s:
            if char in vogais:
                contador += 1
    return contador


def contar_vogais_desempenho_a4(s):
    # recria a coleção com list() a cada iteração [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        s = list(s)
        if char in vogais:
            contador += 1
    return contador


def media_ponderada_desempenho_a1(valores, pesos):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        if len(sorted(pesos)) < 0:
            break
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_a2(valores, pesos):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        pesos = pesos[:]
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_a3(valores, pesos):
    # recria a coleção com list() a cada iteração [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        pesos = list(pesos)
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def ordenar_lista_desempenho_a1(lista):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    for i in range(len(lista)):
        if len(sorted(lista)) < 0:
            break
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_desempenho_a2(lista):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if len(sorted(lista)) < 0:
                break
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_desempenho_a3(lista):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    for i in range(len(lista)):
        lista = lista[:]
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_desempenho_a4(lista):
    # recria a coleção com list() a cada iteração [mutação automática]
    for i in range(len(lista)):
        lista = list(lista)
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def ordenar_lista_desempenho_a5(lista):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            lista = lista[:]
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista


def reverter_string_desempenho_a1(s):
    # copia a coleção por fatiamento a cada iteração [mutação automática]
    reversa = ''
    for char in s:
        s = s[:]
        reversa = char + reversa
    return reversa


def reverter_string_desempenho_a2(s):
    # recria a coleção com list() a cada iteração [mutação automática]
    reversa = ''
    for char in s:
        s = list(s)
        reversa = char + reversa
    return reversa


def reverter_string_desempenho_a3(s):
    # ordena a coleção inteira a cada iteração (sorted() é caro) [mutação automática]
    reversa = ''
    for char in s:
        if len(sorted(s)) < 0:
            break
        reversa = char + reversa
    return reversa



# Categoria: excesso (exemplos gerados)

def bubble_sort_excesso_a1(lista):
    # variável auxiliar criada e nunca usada [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        auxiliar = 0
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_excesso_a2(lista):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        if False:
            trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_excesso_a3(lista):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    n = len(lista)
    if False:
        n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista


def busca_binaria_excesso_a1(lista, alvo):
    # variável auxiliar criada e nunca usada [mutação automática]
    esquerda = 0
    auxiliar = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_a2(lista, alvo):
    # variável auxiliar criada e nunca usada [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    auxiliar = 0
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_a3(lista, alvo):
    # variável auxiliar criada e nunca usada [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
            auxiliar = 0
    return -1


def busca_linear_excesso_a1(lista, alvo):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    if False:
        for i in range(len(lista)):
            if lista[i] == alvo:
                return i
    return -1


def busca_linear_excesso_a2(lista, alvo):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
        if False:
            if lista[i] == alvo:
                return i
    return -1


def calcular_media_excesso_a1(numeros):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
    if False:
        for num in numeros:
            soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_a2(numeros):
    # laço morto a mais depois do cálculo [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
    for _ in numeros:
        pass
    return soma / len(numeros) if numeros else 0


def contar_vogais_excesso_a1(s):
    # verificação duplicada da mesma condição [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            if char in vogais:
                contador += 1
    return contador


def contar_vogais_excesso_a2(s):
    # reatribuição redundante da variável a ela mesma [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    contador = contador
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def fatorial_excesso_a1(n):
    # variável auxiliar criada e nunca usada [mutação automática]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        auxiliar = 0
    return resultado


def fatorial_excesso_a2(n):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    resultado = 1
    if False:
        resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fibonacci_excesso_a1(n):
    # variável auxiliar criada e nunca usada [mutação automática]
    a, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + b)
    auxiliar = 0
    return a


def fibonacci_excesso_a2(n):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    a, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + b)
    if False:
        for _ in range(n):
            a, b = (b, a + b)
    return a


def media_ponderada_excesso_a1(valores, pesos):
    # reatribuição redundante da variável a ela mesma [mutação automática]
    soma_valores = 0
    soma_valores = soma_valores
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_a2(valores, pesos):
    # variável auxiliar criada e nunca usada [mutação automática]
    soma_valores = 0
    auxiliar = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def ordenar_lista_excesso_a1(lista):
    # laço morto a mais depois do cálculo [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    for _ in range(len(lista)):
        pass
    return lista


def ordenar_lista_excesso_a2(lista):
    # variável auxiliar criada e nunca usada [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
            auxiliar = 0
    return lista


def reverter_string_excesso_a1(s):
    # bloco condicional sempre falso, nunca executado [mutação automática]
    reversa = ''
    if False:
        reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_excesso_a2(s):
    # variável auxiliar criada e nunca usada [mutação automática]
    reversa = ''
    for char in s:
        reversa = char + reversa
        auxiliar = 0
    return reversa



# Categoria: comissao (exemplos gerados)

def bubble_sort_comissao_a1(lista):
    # devolve um booleano em vez do valor especificado [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista is not None


def bubble_sort_comissao_a2(lista):
    # devolve a entrada invertida (operação diferente da especificada) [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return lista[::-1]


def bubble_sort_comissao_a3(lista):
    # devolve o tamanho da entrada em vez do resultado especificado [mutação automática]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = (lista[j + 1], lista[j])
                trocado = True
        if not trocado:
            break
    return len(lista)


def busca_binaria_comissao_a1(lista, alvo):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return alvo


def busca_binaria_comissao_a2(lista, alvo):
    # devolve o tamanho da entrada em vez do resultado especificado [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return len(lista)


def busca_binaria_comissao_a3(lista, alvo):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return direita


def busca_linear_comissao_a1(lista, alvo):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return alvo


def busca_linear_comissao_a2(lista, alvo):
    # devolve a soma da entrada (fórmula de outro problema) [mutação automática]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return sum(lista)


def calcular_media_comissao_a1(numeros):
    # devolve a entrada invertida (operação diferente da especificada) [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
    return numeros[::-1]


def calcular_media_comissao_a2(numeros):
    # devolve a entrada ordenada (função diferente da especificada) [mutação automática]
    soma = 0
    for num in numeros:
        soma += num
    return sorted(numeros)


def contar_vogais_comissao_a1(s):
    # devolve um booleano em vez do valor especificado [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador is not None


def contar_vogais_comissao_a2(s):
    # devolve a entrada invertida (operação diferente da especificada) [mutação automática]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return s[::-1]


def fatorial_comissao_a1(n):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return n


def fatorial_comissao_a2(n):
    # devolve um booleano em vez do valor especificado [mutação automática]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado is not None


def fibonacci_comissao_a1(n):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    a, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + b)
    return n


def fibonacci_comissao_a2(n):
    # devolve um booleano em vez do valor especificado [mutação automática]
    a, b = (0, 1)
    for _ in range(n):
        a, b = (b, a + b)
    return a is not None


def media_ponderada_comissao_a1(valores, pesos):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_pesos


def media_ponderada_comissao_a2(valores, pesos):
    # devolve um booleano em vez do valor especificado [mutação automática]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return (soma_valores / soma_pesos if soma_pesos else 0) is not None


def ordenar_lista_comissao_a1(lista):
    # devolve a soma da entrada (fórmula de outro problema) [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return sum(lista)


def ordenar_lista_comissao_a2(lista):
    # devolve um booleano em vez do valor especificado [mutação automática]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = (lista[j], lista[i])
    return lista is not None


def reverter_string_comissao_a1(s):
    # devolve outra variável (resultado de outro cálculo) [mutação automática]
    reversa = ''
    for char in s:
        reversa = char + reversa
    return s


def reverter_string_comissao_a2(s):
    # devolve um booleano em vez do valor especificado [mutação automática]
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa is not None
