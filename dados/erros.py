# Versões corretas de referência (não entram na base de treino)

def calcular_media_correto(numeros):
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def ordenar_lista_correto(lista):
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def busca_linear_correto(lista, alvo):
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def fatorial_correto(n):
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def reverter_string_correto(s):
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa


def media_ponderada_correto(valores, pesos):
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def bubble_sort_correto(lista):
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def busca_binaria_correto(lista, alvo):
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


def fibonacci_correto(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def contar_vogais_correto(s):
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


# Categoria 1: inicialização
# Ocorre quando se tenta acessar uma variável que não foi
# inicializada (Tabela 2 do artigo).

# --- calcular_media ---

def calcular_media_inicializacao_v1(numeros):
    # omite "soma = 0" antes do laço
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_inicializacao_v2(numeros):
    # inicializa com tipo incompatível (None)
    soma = None
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_inicializacao_v3(numeros):
    # inicializa com tipo incompatível (string)
    soma = ''
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_inicializacao_v4(numeros):
    # reinicializa o acumulador a cada iteração
    for num in numeros:
        soma = 0
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_inicializacao_v5(numeros):
    # inicializa variável com nome diferente da usada no laço
    total = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_inicializacao_v6(numeros):
    # inicializa o acumulador depois de usá-lo
    for num in numeros:
        soma += num
    soma = 0
    return soma / len(numeros) if numeros else 0


# --- ordenar_lista ---

def ordenar_lista_inicializacao_v1(lista):
    # omite "auxiliar = []" antes do laço
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                auxiliar.append(lista[i])
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_inicializacao_v2(lista):
    # contador de trocas inicializado com None
    trocas = None
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
                trocas += 1
    return lista


def ordenar_lista_inicializacao_v3(lista):
    # contador de trocas inicializado como string
    trocas = ''
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
                trocas += 1
    return lista


def ordenar_lista_inicializacao_v4(lista):
    # contador de trocas reinicializado a cada iteração externa
    for i in range(len(lista)):
        trocas = 0
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
                trocas += 1
    return lista


def ordenar_lista_inicializacao_v5(lista):
    # inicializa nome errado (n_trocas em vez de trocas)
    n_trocas = 0
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
                trocas += 1
    return lista


def ordenar_lista_inicializacao_v6(lista):
    # contador inicializado após o laço que o usa
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
                trocas += 1
    trocas = 0
    return lista


# --- busca_linear ---

def busca_linear_inicializacao_v1(lista, alvo):
    # omite "i = 0" antes do laço while
    while i < len(lista):
        if lista[i] == alvo:
            return i
        i += 1
    return -1


def busca_linear_inicializacao_v2(lista, alvo):
    # índice inicializado com None
    i = None
    while i < len(lista):
        if lista[i] == alvo:
            return i
        i += 1
    return -1


def busca_linear_inicializacao_v3(lista, alvo):
    # contador de comparações inicializado como string
    comparacoes = ''
    for i in range(len(lista)):
        comparacoes += 1
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_inicializacao_v4(lista, alvo):
    # posição encontrada reinicializada a cada iteração
    for i in range(len(lista)):
        posicao_encontrada = None
        if lista[i] == alvo:
            posicao_encontrada = i
    return posicao_encontrada if posicao_encontrada is not None else -1


def busca_linear_inicializacao_v5(lista, alvo):
    # inicializa variável com nome diferente da usada no laço
    indice = 0
    while i < len(lista):
        if lista[i] == alvo:
            return i
        i += 1
    return -1


def busca_linear_inicializacao_v6(lista, alvo):
    # índice inicializado após o laço que o usa
    while i < len(lista):
        if lista[i] == alvo:
            return i
        i += 1
    i = 0
    return -1


# --- fatorial ---

def fatorial_inicializacao_v1(n):
    # omite "resultado = 1" antes do laço
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_inicializacao_v2(n):
    # inicializa resultado com None
    resultado = None
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_inicializacao_v3(n):
    # inicializa resultado como string
    resultado = ''
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_inicializacao_v4(n):
    # resultado reinicializado a cada iteração
    for i in range(1, n + 1):
        resultado = 1
        resultado *= i
    return resultado


def fatorial_inicializacao_v5(n):
    # inicializa variável com nome diferente da usada no laço
    valor = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_inicializacao_v6(n):
    # resultado inicializado depois do laço que o usa
    for i in range(1, n + 1):
        resultado *= i
    resultado = 1
    return resultado


# --- reverter_string ---

def reverter_string_inicializacao_v1(s):
    # omite "reversa = ''" antes do laço
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_inicializacao_v2(s):
    # inicializa reversa com None
    reversa = None
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_inicializacao_v3(s):
    # inicializa reversa como lista em vez de string
    reversa = []
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_inicializacao_v4(s):
    # reversa reinicializada a cada iteração
    for char in s:
        reversa = ''
        reversa = char + reversa
    return reversa


def reverter_string_inicializacao_v5(s):
    # inicializa variável com nome diferente da usada no laço
    resultado = ''
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_inicializacao_v6(s):
    # reversa inicializada depois do laço que a usa
    for char in s:
        reversa = char + reversa
    reversa = ''
    return reversa


# --- media_ponderada ---

def media_ponderada_inicializacao_v1(valores, pesos):
    # omite inicialização de soma_valores e soma_pesos
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_v2(valores, pesos):
    # soma_valores inicializada com None
    soma_valores = None
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_v3(valores, pesos):
    # soma_pesos inicializada como string
    soma_valores = 0
    soma_pesos = ''
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_v4(valores, pesos):
    # acumuladores reinicializados a cada iteração
    for v, p in zip(valores, pesos):
        soma_valores = 0
        soma_pesos = 0
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_v5(valores, pesos):
    # inicializa nome errado (soma_v em vez de soma_valores)
    soma_v = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_inicializacao_v6(valores, pesos):
    # soma_pesos inicializada após o laço que a usa
    soma_valores = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    soma_pesos = 0
    return soma_valores / soma_pesos if soma_pesos else 0


# --- bubble_sort ---

def bubble_sort_inicializacao_v1(lista):
    # omite "trocado = False" antes do laço interno
    n = len(lista)
    for i in range(n):
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_inicializacao_v2(lista):
    # "trocado" inicializado com None
    n = len(lista)
    for i in range(n):
        trocado = None
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
        if not trocado:
            break
    return lista


def bubble_sort_inicializacao_v3(lista):
    # "n" inicializado como string em vez de len(lista)
    n = str(len(lista))
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_inicializacao_v4(lista):
    # "trocado" é reinicializado a cada comparação interna
    n = len(lista)
    for i in range(n):
        for j in range(0, n - i - 1):
            trocado = False
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_inicializacao_v5(lista):
    # inicializa nome errado (houve_troca em vez de trocado)
    n = len(lista)
    for i in range(n):
        houve_troca = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_inicializacao_v6(lista):
    # "trocado" inicializado após o laço que o usa
    n = len(lista)
    for i in range(n):
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        trocado = False
        if not trocado:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_inicializacao_v1(lista, alvo):
    # omite "esquerda = 0" e "direita = len(lista) - 1"
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_v2(lista, alvo):
    # "esquerda" inicializada com None
    esquerda = None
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


def busca_binaria_inicializacao_v3(lista, alvo):
    # "direita" inicializada como string
    esquerda = 0
    direita = str(len(lista) - 1)
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_v4(lista, alvo):
    # "direita" reinicializada a cada iteração do laço
    esquerda = 0
    while esquerda <= direita:
        direita = len(lista) - 1
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_v5(lista, alvo):
    # inicializa nome errado (último em vez de direita)
    esquerda = 0
    ultimo = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_inicializacao_v6(lista, alvo):
    # "esquerda" inicializada após o laço que a usa
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    esquerda = 0
    return -1


# --- fibonacci ---

def fibonacci_inicializacao_v1(n):
    # omite "a, b = 0, 1" antes do laço
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_inicializacao_v2(n):
    # "a" e "b" inicializados com None
    a, b = None, None
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_inicializacao_v3(n):
    # "a" e "b" inicializados como strings
    a, b = '', ''
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_inicializacao_v4(n):
    # "a" e "b" reinicializados a cada iteração
    for _ in range(n):
        a, b = 0, 1
        a, b = b, a + b
    return a


def fibonacci_inicializacao_v5(n):
    # inicializa nomes errados (x, y em vez de a, b)
    x, y = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_inicializacao_v6(n):
    # "a" e "b" inicializados após o laço que os usa
    for _ in range(n):
        a, b = b, a + b
    a, b = 0, 1
    return a


# --- contar_vogais ---

def contar_vogais_inicializacao_v1(s):
    # omite "contador = 0" antes do laço
    vogais = 'aeiouAEIOU'
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_v2(s):
    # contador inicializado com None
    vogais = 'aeiouAEIOU'
    contador = None
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_v3(s):
    # contador inicializado como string
    vogais = 'aeiouAEIOU'
    contador = ''
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_v4(s):
    # contador reinicializado a cada iteração
    vogais = 'aeiouAEIOU'
    for char in s:
        contador = 0
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_v5(s):
    # inicializa nome errado (total em vez de contador)
    vogais = 'aeiouAEIOU'
    total = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_inicializacao_v6(s):
    # contador inicializado após o laço que o usa
    vogais = 'aeiouAEIOU'
    for char in s:
        if char in vogais:
            contador += 1
    contador = 0
    return contador


# Categoria 2: computação
# Similar a comissão; ocorre quando um valor é definido
# erroneamente para uma variável (Tabela 2 do artigo).
# Inicialização e estrutura de controle permanecem corretas;
# apenas o OPERADOR que produz o valor está trocado.

# --- calcular_media ---

def calcular_media_computacao_v1(numeros):
    # "+=" trocado por "-=" na acumulação
    soma = 0
    for num in numeros:
        soma -= num
    return soma / len(numeros) if numeros else 0


def calcular_media_computacao_v2(numeros):
    # divisão real trocada por divisão inteira
    soma = 0
    for num in numeros:
        soma += num
    return soma // len(numeros) if numeros else 0


def calcular_media_computacao_v3(numeros):
    # valor acumulado multiplicado indevidamente
    soma = 0
    for num in numeros:
        soma += num * 2
    return soma / len(numeros) if numeros else 0


def calcular_media_computacao_v4(numeros):
    # denominador calculado com termo extra
    soma = 0
    for num in numeros:
        soma += num
    return soma / (len(numeros) + 1) if numeros else 0


def calcular_media_computacao_v5(numeros):
    # acumulador sobrescrito em vez de somado
    soma = 0
    for num in numeros:
        soma = num
    return soma / len(numeros) if numeros else 0


def calcular_media_computacao_v6(numeros):
    # acumula o quadrado do valor em vez do valor
    soma = 0
    for num in numeros:
        soma += num ** 2
    return soma / len(numeros) if numeros else 0


# --- ordenar_lista ---

def ordenar_lista_computacao_v1(lista):
    # comparador invertido (> trocado por <)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] < lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_computacao_v2(lista):
    # comparador trocado por "!="
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] != lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_computacao_v3(lista):
    # troca parcial, só atualiza uma posição
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i] = lista[j]
    return lista


def ordenar_lista_computacao_v4(lista):
    # comparador trocado por ">="
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] >= lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_computacao_v5(lista):
    # compara com elemento adjacente errado (j-1 em vez de j)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j - 1]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_computacao_v6(lista):
    # índices da troca calculados errados (troca com i+1 em vez de j)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[i + 1] = lista[i + 1], lista[i]
    return lista


# --- busca_linear ---

def busca_linear_computacao_v1(lista, alvo):
    # "==" trocado por "!=" na comparação
    for i in range(len(lista)):
        if lista[i] != alvo:
            continue
        return i
    return -1


def busca_linear_computacao_v2(lista, alvo):
    # compara com o índice em vez do valor
    for i in range(len(lista)):
        if i == alvo:
            return i
    return -1


def busca_linear_computacao_v3(lista, alvo):
    # retorna o valor em vez do índice
    for i in range(len(lista)):
        if lista[i] == alvo:
            return lista[i]
    return -1


def busca_linear_computacao_v4(lista, alvo):
    # comparação usa "in" sobre a lista inteira, não o elemento
    for i in range(len(lista)):
        if alvo in lista:
            return i
    return -1


def busca_linear_computacao_v5(lista, alvo):
    # comparação trocada por "maior que"
    for i in range(len(lista)):
        if lista[i] > alvo:
            return i
    return -1


def busca_linear_computacao_v6(lista, alvo):
    # retorna i - 1 em vez de i (deslocamento no valor calculado)
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i - 1
    return -1


# --- fatorial ---

def fatorial_computacao_v1(n):
    # "*=" trocado por "+="
    resultado = 1
    for i in range(1, n + 1):
        resultado += i
    return resultado


def fatorial_computacao_v2(n):
    # multiplica por i * 2 em vez de i
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i * 2
    return resultado


def fatorial_computacao_v3(n):
    # resultado sobrescrito em vez de multiplicado
    resultado = 1
    for i in range(1, n + 1):
        resultado = i
    return resultado


def fatorial_computacao_v4(n):
    # "*=" trocado por "**="
    resultado = 1
    for i in range(1, n + 1):
        resultado **= i
    return resultado


def fatorial_computacao_v5(n):
    # multiplica por (i - 1) em vez de i
    resultado = 1
    for i in range(1, n + 1):
        resultado *= (i - 1)
    return resultado


def fatorial_computacao_v6(n):
    # "*=" trocado por "//="
    resultado = 1
    for i in range(1, n + 1):
        resultado //= i
    return resultado


# --- reverter_string ---

def reverter_string_computacao_v1(s):
    # concatenação na ordem errada (não inverte)
    reversa = ''
    for char in s:
        reversa += char
    return reversa


def reverter_string_computacao_v2(s):
    # reversa sobrescrita em vez de concatenada
    reversa = ''
    for char in s:
        reversa = char
    return reversa


def reverter_string_computacao_v3(s):
    # concatena o caractere em maiúsculo indevidamente
    reversa = ''
    for char in s:
        reversa = char.upper() + reversa
    return reversa


def reverter_string_computacao_v4(s):
    # concatena caractere duas vezes
    reversa = ''
    for char in s:
        reversa = char + char + reversa
    return reversa


def reverter_string_computacao_v5(s):
    # usa espaço como separador na concatenação
    reversa = ''
    for char in s:
        reversa = char + ' ' + reversa
    return reversa


def reverter_string_computacao_v6(s):
    # concatenação alterna a ordem de forma incorreta
    reversa = ''
    for char in s:
        reversa = reversa + char
    return reversa


# --- media_ponderada ---

def media_ponderada_computacao_v1(valores, pesos):
    # "*" trocado por "+" no produto valor-peso
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v + p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_v2(valores, pesos):
    # soma_pesos acumula o valor em vez do peso
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += v
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_v3(valores, pesos):
    # divisão real trocada por divisão inteira
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores // soma_pesos if soma_pesos else 0


def media_ponderada_computacao_v4(valores, pesos):
    # peso elevado ao quadrado no produto
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * (p ** 2)
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_v5(valores, pesos):
    # soma_valores sobrescrita em vez de acumulada
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores = v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_computacao_v6(valores, pesos):
    # denominador soma "soma_valores" em vez de "soma_pesos"
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_valores if soma_valores else 0


# --- bubble_sort ---

def bubble_sort_computacao_v1(lista):
    # comparador invertido (> trocado por <)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] < lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_v2(lista):
    # compara com "j+2" em vez de "j+1"
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 2 - 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_v3(lista):
    # comparador trocado por ">="
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] >= lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_v4(lista):
    # troca só copia um valor, não efetua swap completo
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j] = lista[j + 1]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_v5(lista):
    # limite do laço interno calculado com operador errado
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i + 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_computacao_v6(lista):
    # comparação usa lista[j] duas vezes em vez de lista[j+1]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_computacao_v1(lista, alvo):
    # cálculo do meio sem parênteses (precedência errada)
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = esquerda + direita // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_computacao_v2(lista, alvo):
    # atualizações de esquerda/direita trocadas entre si
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            direita = meio + 1
        else:
            esquerda = meio - 1
    return -1


def busca_binaria_computacao_v3(lista, alvo):
    # comparação de direção invertida (< trocado por >)
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] > alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_computacao_v4(lista, alvo):
    # retorna "esquerda" em vez de "meio" ao encontrar
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return esquerda
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_computacao_v5(lista, alvo):
    # atualização de "esquerda" não soma 1 ao meio
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio
        else:
            direita = meio - 1
    return -1


def busca_binaria_computacao_v6(lista, alvo):
    # cálculo do meio usa média aritmética com peso errado
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita * 2) // 3
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


# --- fibonacci ---

def fibonacci_computacao_v1(n):
    # soma trocada por multiplicação
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a * b
    return a


def fibonacci_computacao_v2(n):
    # "a" e "b" não são trocados, só "b" é atualizado
    a, b = 0, 1
    for _ in range(n):
        b = a + b
    return a


def fibonacci_computacao_v3(n):
    # soma usa apenas "b" duas vezes
    a, b = 0, 1
    for _ in range(n):
        a, b = b, b + b
    return a


def fibonacci_computacao_v4(n):
    # subtração no lugar da soma
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a - b
    return a


def fibonacci_computacao_v5(n):
    # retorna "b" em vez de "a"
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return b


def fibonacci_computacao_v6(n):
    # termo seguinte soma o dobro de "a"
    a, b = 0, 1
    for _ in range(n):
        a, b = b, (a * 2) + b
    return a


# --- contar_vogais ---

def contar_vogais_computacao_v1(s):
    # "+=" trocado por "-="
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador -= 1
    return contador


def contar_vogais_computacao_v2(s):
    # incrementa em 2 em vez de 1
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 2
    return contador


def contar_vogais_computacao_v3(s):
    # contador sobrescrito em vez de incrementado
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador = 1
    return contador


def contar_vogais_computacao_v4(s):
    # compara com string vazia de vogais (comparação sempre falsa via fatia errada)
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais[1:]:
            contador += 1
    return contador


def contar_vogais_computacao_v5(s):
    # condição usa "not in" em vez de "in"
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char not in vogais:
            contador += 1
    return contador


def contar_vogais_computacao_v6(s):
    # incrementa contador para toda letra, não só vogal (usa .isalpha)
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char.isalpha():
            contador += 1
    return contador


# Categoria 3: desempenho
# Algumas rotinas executam comandos ou laços (loops)
# desnecessários (Tabela 2 do artigo). O resultado final
# costuma permanecer correto; o defeito está no CUSTO
# computacional desnecessário introduzido.

# --- calcular_media ---

def calcular_media_desempenho_v1(numeros):
    # recalcula a soma parcial a cada iteração (O(n^2))
    soma = 0
    for num in numeros:
        soma = sum(numeros[:numeros.index(num) + 1])
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_v2(numeros):
    # laço aninhado desnecessário
    soma = 0
    for num in numeros:
        for _ in numeros:
            pass
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_v3(numeros):
    # recalcula sum(numeros) inteiro a cada iteração
    soma = 0
    for num in numeros:
        soma = sum(numeros)
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_v4(numeros):
    # verifica pertencimento na lista inteira a cada iteração
    soma = 0
    for num in numeros:
        if num in numeros:
            soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_v5(numeros):
    # cria cópia da lista a cada iteração sem necessidade
    soma = 0
    for num in numeros:
        copia = list(numeros)
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_desempenho_v6(numeros):
    # ordena a lista a cada iteração antes de somar
    soma = 0
    for num in numeros:
        numeros_ordenados = sorted(numeros)
        soma += num
    return soma / len(numeros) if numeros else 0


# --- ordenar_lista ---

def ordenar_lista_desempenho_v1(lista):
    # laço interno percorre a lista inteira, não apenas i+1 em diante
    for i in range(len(lista)):
        for j in range(len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_desempenho_v2(lista):
    # recalcula len(lista) a cada iteração do laço interno
    for i in range(len(lista)):
        for j in range(i + 1, len(list(lista))):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_desempenho_v3(lista):
    # verifica se a lista já está ordenada a cada passo (sorted() é caro)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if sorted(lista) == lista:
                pass
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_desempenho_v4(lista):
    # copia a lista inteira a cada iteração externa
    for i in range(len(lista)):
        copia = lista[:]
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_desempenho_v5(lista):
    # laço extra que apenas conta elementos, sem uso do resultado
    for i in range(len(lista)):
        contagem = 0
        for k in range(len(lista)):
            contagem += 1
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_desempenho_v6(lista):
    # reordena a sublista com sorted() a cada passo, além da troca manual
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            lista[i:] = sorted(lista[i:], reverse=True) if False else lista[i:]
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


# --- busca_linear ---

def busca_linear_desempenho_v1(lista, alvo):
    # laço aninhado desnecessário para cada posição avaliada
    for i in range(len(lista)):
        for _ in range(len(lista)):
            if lista[i] == alvo:
                return i
    return -1


def busca_linear_desempenho_v2(lista, alvo):
    # não interrompe a busca ao encontrar; continua percorrendo
    posicao = -1
    for i in range(len(lista)):
        if lista[i] == alvo:
            posicao = i
    return posicao


def busca_linear_desempenho_v3(lista, alvo):
    # verifica pertencimento na lista inteira antes de cada comparação
    for i in range(len(lista)):
        if alvo in lista and lista[i] == alvo:
            return i
    return -1


def busca_linear_desempenho_v4(lista, alvo):
    # recria a lista via list() a cada iteração
    for i in range(len(lista)):
        lista_temp = list(lista)
        if lista_temp[i] == alvo:
            return i
    return -1


def busca_linear_desempenho_v5(lista, alvo):
    # ordena a lista a cada iteração (além de alterar a saída esperada)
    for i in range(len(lista)):
        sorted(lista)
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_desempenho_v6(lista, alvo):
    # usa recursão profunda em vez do laço iterativo simples
    def busca_rec(indice):
        if indice >= len(lista):
            return -1
        if lista[indice] == alvo:
            return indice
        return busca_rec(indice + 1)
    return busca_rec(0)


# --- fatorial ---

def fatorial_desempenho_v1(n):
    # recursão sem memoização (custo extra de pilha de chamadas)
    def auxiliar(valor):
        if valor <= 1:
            return 1
        return valor * auxiliar(valor - 1)
    return auxiliar(n)


def fatorial_desempenho_v2(n):
    # recalcula o fatorial parcial do zero a cada iteração
    resultado = 1
    for i in range(1, n + 1):
        resultado = 1
        for k in range(1, i + 1):
            resultado *= k
    return resultado


def fatorial_desempenho_v3(n):
    # laço aninhado desnecessário dentro do cálculo
    resultado = 1
    for i in range(1, n + 1):
        for _ in range(1):
            for _ in range(1):
                resultado *= i
    return resultado


def fatorial_desempenho_v4(n):
    # cria lista de todos os números antes de multiplicar
    numeros = [i for i in range(1, n + 1)]
    resultado = 1
    for i in numeros:
        resultado *= i
    return resultado


def fatorial_desempenho_v5(n):
    # usa reduce reimplementado manualmente com chamada redundante
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        _ = str(resultado)  # conversão desnecessária a cada iteração
    return resultado


def fatorial_desempenho_v6(n):
    # reconstroi o intervalo de cálculo do zero a cada passo
    resultado = 1
    for i in range(1, n + 1):
        intervalo = list(range(1, i + 1))
        resultado = 1
        for k in intervalo:
            resultado *= k
    return resultado


# --- reverter_string ---

def reverter_string_desempenho_v1(s):
    # acessa por índice calculado a cada iteração em vez de iterar direto
    reversa = ''
    for i in range(len(s)):
        reversa += s[len(s) - 1 - i]
    return reversa


def reverter_string_desempenho_v2(s):
    # reconstroi a string inteira a cada iteração usando slicing
    reversa = ''
    for i in range(len(s)):
        reversa = s[:i + 1][::-1]
    return reversa


def reverter_string_desempenho_v3(s):
    # laço aninhado desnecessário percorrendo a string a cada passo
    reversa = ''
    for char in s:
        for _ in s:
            pass
        reversa = char + reversa
    return reversa


def reverter_string_desempenho_v4(s):
    # recursão sem necessidade em vez do laço simples
    def auxiliar(texto):
        if len(texto) == 0:
            return ''
        return auxiliar(texto[1:]) + texto[0]
    return auxiliar(s)


def reverter_string_desempenho_v5(s):
    # converte para lista e concatena novamente a cada iteração
    reversa = ''
    for char in s:
        lista_temp = list(s)
        reversa = char + reversa
    return reversa


def reverter_string_desempenho_v6(s):
    # verifica se caractere pertence a string original a cada iteração
    reversa = ''
    for char in s:
        if char in s:
            reversa = char + reversa
    return reversa


# --- media_ponderada ---

def media_ponderada_desempenho_v1(valores, pesos):
    # laço aninhado desnecessário (produto calculado para todos os pares)
    soma_valores = 0
    for v in valores:
        for p in pesos:
            soma_valores += v * p
    soma_pesos = sum(pesos)
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_v2(valores, pesos):
    # recalcula sum(pesos) a cada iteração do laço principal
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos = sum(pesos)
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_v3(valores, pesos):
    # reconstroi as listas via list() a cada iteração
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        v_temp, p_temp = list(valores), list(pesos)
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_v4(valores, pesos):
    # verifica pertencimento nas listas inteiras a cada iteração
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        if v in valores and p in pesos:
            soma_valores += v * p
            soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_v5(valores, pesos):
    # ordena as listas a cada iteração sem necessidade
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        sorted(valores)
        sorted(pesos)
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_desempenho_v6(valores, pesos):
    # usa índices manuais com len() recalculado a cada iteração
    soma_valores = 0
    soma_pesos = 0
    for i in range(min(len(valores), len(pesos))):
        for _ in range(len(valores)):
            pass
        soma_valores += valores[i] * pesos[i]
        soma_pesos += pesos[i]
    return soma_valores / soma_pesos if soma_pesos else 0


# --- bubble_sort ---

def bubble_sort_desempenho_v1(lista):
    # remove a flag "trocado", percorrendo sempre todas as passagens
    n = len(lista)
    for i in range(n):
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
    return lista


def bubble_sort_desempenho_v2(lista):
    # laço interno sempre percorre a lista inteira (não usa n-i-1)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_desempenho_v3(lista):
    # verifica se a lista está ordenada com sorted() a cada passagem
    n = len(lista)
    for i in range(n):
        trocado = False
        if lista == sorted(lista):
            pass
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_desempenho_v4(lista):
    # copia a lista inteira a cada passagem externa
    n = len(lista)
    for i in range(n):
        copia = lista[:]
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_desempenho_v5(lista):
    # recalcula "n" chamando len(lista) a cada iteração do laço interno
    for i in range(len(lista)):
        trocado = False
        for j in range(0, len(lista) - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
            _ = len(lista)
        if not trocado:
            break
    return lista


def bubble_sort_desempenho_v6(lista):
    # laço aninhado extra que apenas conta comparações sem uso
    n = len(lista)
    for i in range(n):
        trocado = False
        comparacoes = 0
        for j in range(0, n - i - 1):
            for _ in range(n):
                comparacoes += 1
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_desempenho_v1(lista, alvo):
    # recursiva sem memoização no lugar da versão iterativa
    def busca(esquerda, direita):
        if esquerda > direita:
            return -1
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            return busca(meio + 1, direita)
        else:
            return busca(esquerda, meio - 1)
    return busca(0, len(lista) - 1)


def busca_binaria_desempenho_v2(lista, alvo):
    # verifica "alvo in lista" (O(n)) antes de cada iteração da busca binária
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        if alvo in lista:
            pass
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_desempenho_v3(lista, alvo):
    # ordena a lista novamente a cada iteração, mesmo já ordenada
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        lista_ordenada = sorted(lista)
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_desempenho_v4(lista, alvo):
    # cria cópia da lista a cada iteração do laço
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        copia = lista[:]
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_desempenho_v5(lista, alvo):
    # laço aninhado desnecessário dentro da busca binária
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        for _ in range(len(lista)):
            pass
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_desempenho_v6(lista, alvo):
    # recalcula len(lista) repetidamente dentro do laço
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        _ = len(lista)
        _ = len(lista)
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


# --- fibonacci ---

def fibonacci_desempenho_v1(n):
    # recursão exponencial sem memoização no lugar da versão iterativa
    def auxiliar(valor):
        if valor <= 1:
            return valor
        return auxiliar(valor - 1) + auxiliar(valor - 2)
    return auxiliar(n)


def fibonacci_desempenho_v2(n):
    # recalcula toda a sequência do zero a cada iteração
    a, b = 0, 1
    for i in range(n):
        a, b = 0, 1
        for _ in range(i):
            a, b = b, a + b
    return a


def fibonacci_desempenho_v3(n):
    # constrói lista completa de termos apenas para obter o último
    termos = []
    a, b = 0, 1
    for _ in range(n):
        termos.append(a)
        a, b = b, a + b
    return termos[-1] if termos else 0


def fibonacci_desempenho_v4(n):
    # laço aninhado desnecessário a cada iteração
    a, b = 0, 1
    for _ in range(n):
        for _ in range(1):
            for _ in range(1):
                a, b = b, a + b
    return a


def fibonacci_desempenho_v5(n):
    # converte termos para string desnecessariamente a cada iteração
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
        _ = str(a)
    return a


def fibonacci_desempenho_v6(n):
    # usa soma de todos os termos anteriores em vez de acumulador direto
    termos = [0, 1]
    for i in range(2, n + 2):
        termos.append(sum(termos[i - 2:i]))
    return termos[n] if n < len(termos) else termos[-1]


# --- contar_vogais ---

def contar_vogais_desempenho_v1(s):
    # laço aninhado percorrendo a string de vogais a cada caractere
    contador = 0
    for char in s:
        for vogal in 'aeiouAEIOU':
            if char == vogal:
                contador += 1
    return contador


def contar_vogais_desempenho_v2(s):
    # recalcula a string de vogais a cada iteração
    contador = 0
    for char in s:
        vogais = 'a' + 'e' + 'i' + 'o' + 'u' + 'A' + 'E' + 'I' + 'O' + 'U'
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_desempenho_v3(s):
    # converte a string inteira para lista a cada iteração
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        letras = list(s)
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_desempenho_v4(s):
    # conta ocorrências de cada vogal na string inteira a cada caractere
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            s.count(char)
            contador += 1
    return contador


def contar_vogais_desempenho_v5(s):
    # laço extra que apenas percorre a string sem uso
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        for _ in s:
            pass
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_desempenho_v6(s):
    # soma contagens individuais de cada vogal via count() (múltiplas varreduras)
    contador = 0
    for vogal in 'aeiouAEIOU':
        contador += s.count(vogal)
    return contador


# Categoria 4: controle
# Ocorre quando um comando de desvio condicional é usado de
# forma incorreta (Tabela 2 do artigo): condição de laço
# trocada, incremento de controle ausente, ramificação
# if/else invertida, etc.

# --- calcular_media ---

def calcular_media_controle_v1(numeros):
    # laço while sem incremento do índice (risco de loop infinito)
    soma = 0
    i = 0
    while i < len(numeros):
        soma += numeros[i]
    return soma / len(numeros) if numeros else 0


def calcular_media_controle_v2(numeros):
    # condição do laço while invertida
    soma = 0
    i = 0
    while i > len(numeros):
        soma += numeros[i]
        i += 1
    return soma / len(numeros) if numeros else 0


def calcular_media_controle_v3(numeros):
    # usa "or" no lugar de condição simples, alterando o desvio
    soma = 0
    for num in numeros:
        if num > 0 or num < 0:
            soma += num
        else:
            soma += 0
    return soma / len(numeros) if numeros else 0


def calcular_media_controle_v4(numeros):
    # ramificação invertida (soma apenas quando NÃO deveria)
    soma = 0
    for num in numeros:
        if num != num:
            soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_controle_v5(numeros):
    # "continue" usado incorretamente pula elementos válidos
    soma = 0
    for num in numeros:
        if num >= 0:
            continue
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_controle_v6(numeros):
    # condição de guarda usa "and" quando deveria ser incondicional
    soma = 0
    for num in numeros:
        if num == num and num > -999999:
            pass
        soma += num
    return soma / len(numeros) if numeros else 0


# --- ordenar_lista ---

def ordenar_lista_controle_v1(lista):
    # laços while sem incremento (risco de loop infinito)
    i = 0
    while i < len(lista):
        j = i + 1
        while j < len(lista):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_controle_v2(lista):
    # condição do laço externo invertida
    i = 0
    while i > len(lista):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
        i += 1
    return lista


def ordenar_lista_controle_v3(lista):
    # if/else invertidos (troca quando NÃO deveria trocar)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                pass
            else:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_controle_v4(lista):
    # "break" interrompe o laço externo prematuramente
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
            break
    return lista


def ordenar_lista_controle_v5(lista):
    # "continue" pula a comparação necessária
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] <= lista[j]:
                continue
            lista[i], lista[j] = lista[j], lista[i]
            continue
    return lista


def ordenar_lista_controle_v6(lista):
    # condição combinada incorretamente com "or"
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j] or lista[i] == lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


# --- busca_linear ---

def busca_linear_controle_v1(lista, alvo):
    # condição do while invertida
    i = 0
    while i >= len(lista):
        if lista[i] == alvo:
            return i
        i += 1
    return -1


def busca_linear_controle_v2(lista, alvo):
    # while sem incremento (risco de loop infinito)
    i = 0
    while i < len(lista):
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_controle_v3(lista, alvo):
    # if/else invertidos, retorna no elemento errado
    for i in range(len(lista)):
        if lista[i] != alvo:
            return i
    return -1


def busca_linear_controle_v4(lista, alvo):
    # "break" interrompe antes de checar o elemento
    for i in range(len(lista)):
        if i > 0:
            break
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_controle_v5(lista, alvo):
    # "continue" usado no lugar de "return", nunca retorna o índice
    for i in range(len(lista)):
        if lista[i] == alvo:
            continue
    return -1


def busca_linear_controle_v6(lista, alvo):
    # condição combinada com "and" sempre falsa devido a auto-comparação
    for i in range(len(lista)):
        if lista[i] == alvo and alvo != alvo:
            return i
    return -1


# --- fatorial ---

def fatorial_controle_v1(n):
    # while sem incremento do contador (risco de loop infinito)
    resultado = 1
    i = 1
    while i <= n:
        resultado *= i
    return resultado


def fatorial_controle_v2(n):
    # condição do while invertida
    resultado = 1
    i = 1
    while i >= n:
        resultado *= i
        i += 1
    return resultado


def fatorial_controle_v3(n):
    # "if" desnecessário com "continue" pula multiplicações
    resultado = 1
    for i in range(1, n + 1):
        if i % 2 == 0:
            continue
        resultado *= i
    return resultado


def fatorial_controle_v4(n):
    # "break" interrompe o laço na primeira iteração
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        break
    return resultado


def fatorial_controle_v5(n):
    # condição de guarda para n negativo usa ramificação invertida
    resultado = 1
    if n >= 0:
        return resultado
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_controle_v6(n):
    # "or" na condição do laço faz iterar além do necessário
    resultado = 1
    i = 1
    while i <= n or i < 1:
        resultado *= i
        i += 1
    return resultado


# --- reverter_string ---

def reverter_string_controle_v1(s):
    # while sem incremento do índice (risco de loop infinito)
    reversa = ''
    i = 0
    while i < len(s):
        reversa = s[i] + reversa
    return reversa


def reverter_string_controle_v2(s):
    # condição do while invertida
    reversa = ''
    i = 0
    while i > len(s):
        reversa = s[i] + reversa
        i += 1
    return reversa


def reverter_string_controle_v3(s):
    # "continue" pula a concatenação de certos caracteres
    reversa = ''
    for char in s:
        if char == ' ':
            continue
        reversa = char + reversa
    return reversa


def reverter_string_controle_v4(s):
    # "break" interrompe após o primeiro caractere
    reversa = ''
    for char in s:
        reversa = char + reversa
        break
    return reversa


def reverter_string_controle_v5(s):
    # if/else invertidos na concatenação condicional
    reversa = ''
    for char in s:
        if char.isupper():
            pass
        else:
            reversa = char + reversa
    return reversa


def reverter_string_controle_v6(s):
    # condição sempre verdadeira mascarando desvio pretendido
    reversa = ''
    for char in s:
        if char == char or False:
            reversa = char + reversa
    return reversa


# --- media_ponderada ---

def media_ponderada_controle_v1(valores, pesos):
    # laços while sem incremento (risco de loop infinito)
    soma_valores = 0
    soma_pesos = 0
    i = 0
    while i < len(valores):
        soma_valores += valores[i] * pesos[i]
        soma_pesos += pesos[i]
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_controle_v2(valores, pesos):
    # condição do while invertida
    soma_valores = 0
    soma_pesos = 0
    i = 0
    while i > len(valores):
        soma_valores += valores[i] * pesos[i]
        soma_pesos += pesos[i]
        i += 1
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_controle_v3(valores, pesos):
    # "continue" pula a acumulação do peso
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        if p == 0:
            continue
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_controle_v4(valores, pesos):
    # "break" interrompe o laço na primeira iteração
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
        break
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_controle_v5(valores, pesos):
    # if/else invertidos numa checagem de peso negativo
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        if p < 0:
            soma_valores += v * p
            soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_controle_v6(valores, pesos):
    # condição combinada com "or" processa pares indevidos
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        if p >= 0 or p < 0:
            soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


# --- bubble_sort ---

def bubble_sort_controle_v1(lista):
    # laços while sem incremento (risco de loop infinito)
    n = len(lista)
    i = 0
    while i < n:
        j = 0
        while j < n - i - 1:
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
    return lista


def bubble_sort_controle_v2(lista):
    # condição do while externo invertida
    n = len(lista)
    i = 0
    while i > n:
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
        i += 1
    return lista


def bubble_sort_controle_v3(lista):
    # "break" no lugar errado interrompe a primeira passagem
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
            break
    return lista


def bubble_sort_controle_v4(lista):
    # if/else invertidos, "break" ocorre quando HOUVE troca
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if trocado:
            break
    return lista


def bubble_sort_controle_v5(lista):
    # "continue" pula a própria troca após identificá-la
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                trocado = True
                continue
            lista[j], lista[j + 1] = lista[j + 1], lista[j]
        if not trocado:
            break
    return lista


def bubble_sort_controle_v6(lista):
    # condição de parada usa "and" incorreto (nunca interrompe)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado and False:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_controle_v1(lista, alvo):
    # condição do while invertida
    esquerda = 0
    direita = len(lista) - 1
    while esquerda >= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_v2(lista, alvo):
    # ramo de igualdade tratado pelo desvio condicional errado (nunca retorna)
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] < alvo:
            esquerda = meio + 1
        elif lista[meio] > alvo:
            direita = meio - 1
        else:
            esquerda = meio + 1
    return -1


def busca_binaria_controle_v3(lista, alvo):
    # "break" interrompe o laço antes da primeira comparação surtir efeito
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        break
    return -1


def busca_binaria_controle_v4(lista, alvo):
    # "continue" impede a atualização dos limites da busca
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            continue
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_v5(lista, alvo):
    # condição do while usa "and" sempre falso após primeira iteração
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita and esquerda == 0:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_controle_v6(lista, alvo):
    # ramo de igualdade nunca alcançado (posicionado após os demais com elif)
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] < alvo:
            esquerda = meio + 1
        elif lista[meio] > alvo:
            direita = meio - 1
        elif False:
            return meio
    return -1


# --- fibonacci ---

def fibonacci_controle_v1(n):
    # while sem incremento do contador (risco de loop infinito)
    a, b = 0, 1
    count = 0
    while count < n:
        a, b = b, a + b
    return a


def fibonacci_controle_v2(n):
    # condição do while invertida
    a, b = 0, 1
    count = 0
    while count > n:
        a, b = b, a + b
        count += 1
    return a


def fibonacci_controle_v3(n):
    # "continue" pula a atualização dos termos em iterações pares
    a, b = 0, 1
    for i in range(n):
        if i % 2 == 0:
            continue
        a, b = b, a + b
    return a


def fibonacci_controle_v4(n):
    # "break" interrompe após a primeira iteração
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
        break
    return a


def fibonacci_controle_v5(n):
    # condição de guarda para n<=0 com ramificação invertida
    if n <= 0:
        pass
    else:
        return 0
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_controle_v6(n):
    # condição do laço combinada com "or" estende iterações indevidamente
    a, b = 0, 1
    count = 0
    while count < n or count == 0:
        a, b = b, a + b
        count += 1
    return a


# --- contar_vogais ---

def contar_vogais_controle_v1(s):
    # while sem incremento do índice (risco de loop infinito)
    vogais = 'aeiouAEIOU'
    contador = 0
    i = 0
    while i < len(s):
        if s[i] in vogais:
            contador += 1
    return contador


def contar_vogais_controle_v2(s):
    # condição do while invertida
    vogais = 'aeiouAEIOU'
    contador = 0
    i = 0
    while i > len(s):
        if s[i] in vogais:
            contador += 1
        i += 1
    return contador


def contar_vogais_controle_v3(s):
    # "continue" pula a contagem de vogais maiúsculas
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char.isupper():
            continue
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_controle_v4(s):
    # "break" interrompe após o primeiro caractere avaliado
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
        break
    return contador


def contar_vogais_controle_v5(s):
    # if/else invertidos, conta consoantes em vez de vogais
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            pass
        else:
            contador += 1
    return contador


def contar_vogais_controle_v6(s):
    # condição combinada com "and" restritivo demais
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais and char.isupper():
            contador += 1
    return contador


# Categoria 5: excesso
# Existem trechos de código irrelevantes e desnecessários
# (Tabela 2 do artigo). Diferente de "Desempenho" (que altera
# o CUSTO assintótico do algoritmo), aqui o defeito é a
# presença de instruções MORTAS/redundantes que não alteram a
# complexidade de forma relevante, apenas poluem o código.

# --- calcular_media ---

def calcular_media_excesso_v1(numeros):
    # calcula uma soma extra que nunca é usada
    soma = 0
    for num in numeros:
        soma += num
    soma_extra = sum(numeros)
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_v2(numeros):
    # operação neutra redundante (soma 0)
    soma = 0
    for num in numeros:
        soma += num
        soma += 0
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_v3(numeros):
    # verificação duplicada da mesma condição
    soma = 0
    for num in numeros:
        if numeros:
            if numeros:
                soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_v4(numeros):
    # reatribuição redundante da mesma variável
    soma = 0
    for num in numeros:
        soma += num
        soma = soma
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_v5(numeros):
    # itera sobre a lista uma segunda vez sem propósito
    soma = 0
    for num in numeros:
        soma += num
    for num in numeros:
        pass
    return soma / len(numeros) if numeros else 0


def calcular_media_excesso_v6(numeros):
    # bloco de código morto após o return
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0
    soma = -1  # nunca executado


# --- ordenar_lista ---

def ordenar_lista_excesso_v1(lista):
    # desfaz e refaz a troca (operação redundante)
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
            lista[i], lista[j] = lista[j], lista[i]
            lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_excesso_v2(lista):
    # condição redundante checada duas vezes
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                if lista[i] > lista[j]:
                    lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_excesso_v3(lista):
    # variável auxiliar criada e nunca usada
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            maior = max(lista[i], lista[j])
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_excesso_v4(lista):
    # reatribuição redundante da lista a si mesma
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
            lista = lista
    return lista


def ordenar_lista_excesso_v5(lista):
    # laço morto adicional após a ordenação já concluída
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    for _ in range(0):
        pass
    return lista


def ordenar_lista_excesso_v6(lista):
    # bloco condicional sempre falso, nunca executado
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
            if False:
                lista[i] = lista[i]
    return lista


# --- busca_linear ---

def busca_linear_excesso_v1(lista, alvo):
    # verificação duplicada da mesma condição
    for i in range(len(lista)):
        if lista[i] == alvo:
            if lista[i] == alvo:
                return i
    return -1


def busca_linear_excesso_v2(lista, alvo):
    # variável auxiliar criada e nunca usada
    for i in range(len(lista)):
        diferenca = abs(i - 0)
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_excesso_v3(lista, alvo):
    # reatribuição redundante do índice a si mesmo
    for i in range(len(lista)):
        i = i
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_excesso_v4(lista, alvo):
    # bloco condicional sempre falso, nunca executado
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
        if False:
            return -999
    return -1


def busca_linear_excesso_v5(lista, alvo):
    # operação neutra redundante sobre o alvo
    for i in range(len(lista)):
        alvo_dup = alvo + 0 if isinstance(alvo, (int, float)) else alvo
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_excesso_v6(lista, alvo):
    # código morto após o return dentro do laço
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
            print("nunca executado")
    return -1


# --- fatorial ---

def fatorial_excesso_v1(n):
    # multiplica por 1 desnecessariamente a cada iteração
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        resultado *= 1
    return resultado


def fatorial_excesso_v2(n):
    # variável auxiliar criada e nunca usada
    resultado = 1
    for i in range(1, n + 1):
        dobro = i * 2
        resultado *= i
    return resultado


def fatorial_excesso_v3(n):
    # verificação duplicada da mesma condição
    resultado = 1
    for i in range(1, n + 1):
        if i > 0:
            if i > 0:
                resultado *= i
    return resultado


def fatorial_excesso_v4(n):
    # reatribuição redundante do resultado a si mesmo
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        resultado = resultado
    return resultado


def fatorial_excesso_v5(n):
    # laço morto adicional após o cálculo concluído
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    for _ in range(0):
        resultado *= 1
    return resultado


def fatorial_excesso_v6(n):
    # bloco condicional sempre falso, nunca executado
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
        if False:
            resultado = 0
    return resultado


# --- reverter_string ---

def reverter_string_excesso_v1(s):
    # concatenação com string vazia (operação neutra redundante)
    reversa = ''
    for char in s:
        reversa = char + reversa
        reversa += ''
    return reversa


def reverter_string_excesso_v2(s):
    # variável auxiliar criada e nunca usada
    reversa = ''
    for char in s:
        maiuscula = char.upper()
        reversa = char + reversa
    return reversa


def reverter_string_excesso_v3(s):
    # verificação duplicada da mesma condição
    reversa = ''
    for char in s:
        if char:
            if char:
                reversa = char + reversa
    return reversa


def reverter_string_excesso_v4(s):
    # reatribuição redundante da variável a si mesma
    reversa = ''
    for char in s:
        reversa = char + reversa
        reversa = reversa
    return reversa


def reverter_string_excesso_v5(s):
    # laço morto adicional que apenas percorre a string sem uso
    reversa = ''
    for char in s:
        reversa = char + reversa
    for _ in '':
        pass
    return reversa


def reverter_string_excesso_v6(s):
    # bloco condicional sempre falso, nunca executado
    reversa = ''
    for char in s:
        reversa = char + reversa
        if False:
            reversa = ''
    return reversa


# --- media_ponderada ---

def media_ponderada_excesso_v1(valores, pesos):
    # soma zero extra é adicionada sem propósito
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
        soma_valores += 0
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_v2(valores, pesos):
    # variável auxiliar criada e nunca usada
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        produto_dobrado = v * p * 2
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_v3(valores, pesos):
    # verificação duplicada da mesma condição
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        if p >= 0 or p < 0:
            if p >= 0 or p < 0:
                soma_valores += v * p
                soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_v4(valores, pesos):
    # reatribuições redundantes das variáveis a si mesmas
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
        soma_valores = soma_valores
        soma_pesos = soma_pesos
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_v5(valores, pesos):
    # laço morto adicional após o cálculo concluído
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    for _ in range(0):
        pass
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_excesso_v6(valores, pesos):
    # bloco condicional sempre falso, nunca executado
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
        if False:
            soma_valores = 0
    return soma_valores / soma_pesos if soma_pesos else 0


# --- bubble_sort ---

def bubble_sort_excesso_v1(lista):
    # comparação redundante extra após a troca
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
            if lista[j] < lista[j + 1]:
                pass
        if not trocado:
            break
    return lista


def bubble_sort_excesso_v2(lista):
    # variável auxiliar criada e nunca usada
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            diferenca = lista[j] - lista[j + 1]
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_excesso_v3(lista):
    # verificação duplicada da mesma condição
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                if lista[j] > lista[j + 1]:
                    lista[j], lista[j + 1] = lista[j + 1], lista[j]
                    trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_excesso_v4(lista):
    # reatribuição redundante da lista a si mesma
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
            lista = lista
        if not trocado:
            break
    return lista


def bubble_sort_excesso_v5(lista):
    # laço morto adicional após o "break"
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            for _ in range(0):
                pass
            break
    return lista


def bubble_sort_excesso_v6(lista):
    # bloco condicional sempre falso, nunca executado
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
            if False:
                lista[j] = lista[j]
        if not trocado:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_excesso_v1(lista, alvo):
    # recalcula o meio numa variável extra não usada
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        meio_extra = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_v2(lista, alvo):
    # verificação duplicada da mesma condição
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            if lista[meio] == alvo:
                return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_v3(lista, alvo):
    # reatribuições redundantes de esquerda e direita a si mesmas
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
        esquerda = esquerda
        direita = direita
    return -1


def busca_binaria_excesso_v4(lista, alvo):
    # bloco condicional sempre falso, nunca executado
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if False:
            return -999
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_v5(lista, alvo):
    # laço morto adicional após encontrar o resultado
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            for _ in range(0):
                pass
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_excesso_v6(lista, alvo):
    # variável auxiliar de amplitude criada e nunca usada
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        amplitude = direita - esquerda
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


# --- fibonacci ---

def fibonacci_excesso_v1(n):
    # calcula uma variável temporária extra sem necessidade
    a, b = 0, 1
    for _ in range(n):
        temp = a + b
        a, b = b, temp
        extra = temp * 1
    return a


def fibonacci_excesso_v2(n):
    # verificação duplicada da mesma condição
    a, b = 0, 1
    for _ in range(n):
        if n > 0:
            if n > 0:
                a, b = b, a + b
    return a


def fibonacci_excesso_v3(n):
    # reatribuições redundantes de a e b a si mesmos
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
        a = a
        b = b
    return a


def fibonacci_excesso_v4(n):
    # laço morto adicional após o cálculo concluído
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    for _ in range(0):
        pass
    return a


def fibonacci_excesso_v5(n):
    # bloco condicional sempre falso, nunca executado
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
        if False:
            a = 0
    return a


def fibonacci_excesso_v6(n):
    # soma zero extra ao termo calculado
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b + 0
    return a


# --- contar_vogais ---

def contar_vogais_excesso_v1(s):
    # verificação duplicada da mesma condição
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
            if char in vogais:
                pass
    return contador


def contar_vogais_excesso_v2(s):
    # variável auxiliar criada e nunca usada
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        maiuscula = char.upper()
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_excesso_v3(s):
    # reatribuição redundante do contador a si mesmo
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
            contador = contador
    return contador


def contar_vogais_excesso_v4(s):
    # laço morto adicional após a contagem concluída
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    for _ in '':
        pass
    return contador


def contar_vogais_excesso_v5(s):
    # bloco condicional sempre falso, nunca executado
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
        if False:
            contador = 0
    return contador


def contar_vogais_excesso_v6(s):
    # soma zero extra ao contador
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
            contador += 0
    return contador


# Categoria 6: dados
# Ocorre quando uma estrutura de dados é manipulada de forma
# incorreta, por exemplo, tentando acessar um índice
# inexistente de um vetor/matriz (Tabela 2 do artigo).

# --- calcular_media ---

def calcular_media_dados_v1(numeros):
    # não trata lista vazia (ZeroDivisionError)
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros)


def calcular_media_dados_v2(numeros):
    # acessa índice fora do intervalo da lista
    soma = 0
    for i in range(len(numeros) + 1):
        soma += numeros[i]
    return soma / len(numeros) if numeros else 0


def calcular_media_dados_v3(numeros):
    # não trata entrada None (TypeError ao iterar)
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros is not None else 0


def calcular_media_dados_v4(numeros):
    # assume que todos os elementos são numéricos, sem validar tipo
    soma = 0
    for num in numeros:
        soma = soma + num
    return soma / len(numeros) if numeros else 0


def calcular_media_dados_v5(numeros):
    # acessa numeros[0] sem checar se a lista tem elementos
    primeiro = numeros[0]
    soma = 0
    for num in numeros:
        soma += num
    return soma / len(numeros) if numeros else 0


def calcular_media_dados_v6(numeros):
    # usa índice negativo fora do intervalo esperado sem validar tamanho
    soma = 0
    for num in numeros:
        soma += num
    ultimo = numeros[-1]
    return (soma + ultimo - ultimo) / len(numeros)


# --- ordenar_lista ---

def ordenar_lista_dados_v1(lista):
    # laço externo excede o intervalo válido da lista (off-by-one)
    for i in range(len(lista) + 1):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_dados_v2(lista):
    # acessa lista[j+1] fora do intervalo no laço interno
    for i in range(len(lista)):
        for j in range(i, len(lista)):
            if lista[i] > lista[j + 1]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_dados_v3(lista):
    # não trata lista vazia ao acessar lista[0] antecipadamente
    referencia = lista[0]
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_dados_v4(lista):
    # assume tipos homogêneos, sem tratar listas com tipos mistos
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista + [0]  # concatena elemento de tipo fixo, quebra listas não numéricas


def ordenar_lista_dados_v5(lista):
    # usa índice len(lista) diretamente, fora do intervalo válido
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[len(lista)]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_dados_v6(lista):
    # acessa lista[-1] assumindo lista não vazia para validação final
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    assert lista[-1] >= lista[0]
    return lista


# --- busca_linear ---

def busca_linear_dados_v1(lista, alvo):
    # laço excede o intervalo válido da lista (off-by-one)
    for i in range(len(lista) + 1):
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_dados_v2(lista, alvo):
    # compara com lista[i+1], acessando índice fora do intervalo
    for i in range(len(lista)):
        if lista[i + 1] == alvo:
            return i
    return -1


def busca_linear_dados_v3(lista, alvo):
    # não trata lista None (TypeError ao chamar len/iterar)
    for i in range(len(lista) if lista is not None else 0):
        if lista[i] == alvo:
            return i
    return -1 if lista is not None else None


def busca_linear_dados_v4(lista, alvo):
    # assume que "alvo" e do mesmo tipo dos elementos, sem validar
    for i in range(len(lista)):
        if str(lista[i]) == alvo:
            return i
    return -1


def busca_linear_dados_v5(lista, alvo):
    # acessa lista[0] antes de verificar se a lista está vazia
    primeiro = lista[0]
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_dados_v6(lista, alvo):
    # usa índice negativo fixo sem checar o tamanho da lista
    if lista[-1] == alvo:
        return len(lista) - 1
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


# --- fatorial ---

def fatorial_dados_v1(n):
    # não trata n negativo (o laço simplesmente não executa)
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_dados_v2(n):
    # assume que "n" e inteiro, sem validar tipo (quebra com float/string)
    resultado = 1
    for i in range(1, int(n) + 1) if isinstance(n, int) else range(1, n + 1):
        resultado *= i
    return resultado


def fatorial_dados_v3(n):
    # não trata n do tipo None (TypeError na comparação range)
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado if n is not None else resultado


def fatorial_dados_v4(n):
    # acessa uma lista de fatoriais pré-calculados sem validar o índice
    tabela = [1, 1, 2, 6, 24, 120]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return tabela[n] if resultado else resultado


def fatorial_dados_v5(n):
    # overflow silencioso não tratado para n muito grande (sem limite/validação)
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado * (10 ** 1000 // 10 ** 1000)


def fatorial_dados_v6(n):
    # trata n como índice de uma lista fixa sem verificar limites
    valores_conhecidos = [1, 1, 2, 6, 24]
    if n < len(valores_conhecidos):
        return valores_conhecidos[n]
    resultado = 1
    for i in range(1, n + 1):
        resultado *= i
    return resultado


# --- reverter_string ---

def reverter_string_dados_v1(s):
    # itera sobre índice fora do intervalo válido da string
    reversa = ''
    for i in range(len(s) + 1):
        reversa = s[i] + reversa
    return reversa


def reverter_string_dados_v2(s):
    # não trata entrada None (TypeError ao iterar)
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_dados_v3(s):
    # assume que "s" e string, sem validar tipo (quebra com lista/número)
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa.strip()


def reverter_string_dados_v4(s):
    # acessa s[0] antes de checar se a string está vazia
    primeiro_char = s[0]
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa


def reverter_string_dados_v5(s):
    # tenta modificar a string original por índice (strings são imutáveis)
    reversa = ''
    for i in range(len(s)):
        reversa = s[i] + reversa
        s[i] = s[i]
    return reversa


def reverter_string_dados_v6(s):
    # usa índice negativo fixo além do limite sem checar o tamanho
    ultimo = s[-1]
    reversa = ''
    for char in s:
        reversa = char + reversa
    return reversa + '' if len(s) > 0 else ultimo


# --- media_ponderada ---

def media_ponderada_dados_v1(valores, pesos):
    # não trata listas de tamanhos diferentes (usa índices até o maior tamanho)
    soma_valores = 0
    soma_pesos = 0
    for i in range(max(len(valores), len(pesos))):
        soma_valores += valores[i] * pesos[i]
        soma_pesos += pesos[i]
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_v2(valores, pesos):
    # não trata lista de pesos vazia (ZeroDivisionError)
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos


def media_ponderada_dados_v3(valores, pesos):
    # acessa pesos[0] antes de checar se a lista está vazia
    peso_inicial = pesos[0]
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_v4(valores, pesos):
    # assume que valores e pesos são sempre numéricos, sem validar tipo
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
        soma_pesos += p
    return round(soma_valores / soma_pesos, 2) if soma_pesos else 0


def media_ponderada_dados_v5(valores, pesos):
    # acessa valores[len(pesos)] assumindo listas de mesmo tamanho sem checar
    soma_valores = 0
    soma_pesos = 0
    for i in range(len(pesos)):
        soma_valores += valores[i] * pesos[i]
        soma_pesos += pesos[i]
    extra = valores[len(pesos)] if len(valores) > len(pesos) else 0
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_dados_v6(valores, pesos):
    # índice de pesos deslocado em 1, acessa uma posição inexistente no último elemento
    soma_valores = 0
    soma_pesos = 0
    for i in range(len(valores)):
        soma_valores += valores[i] * pesos[i + 1]
        soma_pesos += pesos[i + 1]
    return soma_valores / soma_pesos if soma_pesos else 0


# --- bubble_sort ---

def bubble_sort_dados_v1(lista):
    # laço interno acessa lista[j+1] fora do intervalo (off-by-one)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_dados_v2(lista):
    # não trata lista vazia ao acessar lista[0] antecipadamente
    primeiro = lista[0]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_dados_v3(lista):
    # assume tipos homogêneos e compatíveis entre si (TypeError com tipos mistos)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_dados_v4(lista):
    # usa "n" fixo calculado uma vez, mas acessa índice len(lista) diretamente
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[n - 1] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_dados_v5(lista):
    # concatena elemento de tipo fixo ao final, quebra listas não numéricas
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    lista.append(0)
    return lista


def bubble_sort_dados_v6(lista):
    # acessa lista[-2] assumindo pelo menos dois elementos, sem validar
    penultimo = lista[-2]
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


# --- busca_binaria ---

def busca_binaria_dados_v1(lista, alvo):
    # não trata lista não ordenada (pressuposto de dados violado)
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


def busca_binaria_dados_v2(lista, alvo):
    # não trata lista vazia, acessando lista[meio] com direita=-1
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita + 1:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_dados_v3(lista, alvo):
    # acessa lista[0] antes de verificar se a lista está vazia
    primeiro = lista[0]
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


def busca_binaria_dados_v4(lista, alvo):
    # assume que "alvo" e comparável com os elementos, sem validar tipo
    esquerda = 0
    direita = len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if str(lista[meio]) == str(alvo):
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_dados_v5(lista, alvo):
    # acessa lista[len(lista)] em uma checagem extra fora do intervalo
    if len(lista) > 0 and lista[len(lista) - 1 + 1 - 1] == alvo:
        pass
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


def busca_binaria_dados_v6(lista, alvo):
    # direita inicializada com len(lista) em vez de len(lista)-1 (acesso fora do intervalo)
    esquerda = 0
    direita = len(lista)
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


# --- fibonacci ---

def fibonacci_dados_v1(n):
    # não trata n negativo (o laço simplesmente não executa)
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_dados_v2(n):
    # acessa uma lista de termos pré-calculados sem checar limites
    tabela = [0, 1, 1, 2, 3, 5, 8]
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return tabela[n] if a else a


def fibonacci_dados_v3(n):
    # tabela de tamanho fixo indexada por n sem verificar o limite (IndexError)
    tabela = [0] * 5
    tabela[1] = 1
    for i in range(2, n + 1):
        tabela[i] = tabela[i - 1] + tabela[i - 2]
    return tabela[n]


def fibonacci_dados_v4(n):
    # risco de overflow silencioso não tratado para n muito grande
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a % (10 ** 1000)


def fibonacci_dados_v5(n):
    # constrói lista de termos e acessa índice n sem checar limites
    termos = [0, 1]
    for i in range(2, n):
        termos.append(termos[i - 1] + termos[i - 2])
    return termos[n]


def fibonacci_dados_v6(n):
    # assume n como índice em vez de quantidade de termos, sem validar
    a, b = 0, 1
    sequencia = []
    for _ in range(n):
        a, b = b, a + b
        sequencia.append(a)
    return sequencia[n]


# --- contar_vogais ---

def contar_vogais_dados_v1(s):
    # não trata entrada com números/tipos não textuais (TypeError)
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_dados_v2(s):
    # itera sobre índice fora do intervalo válido da string
    vogais = 'aeiouAEIOU'
    contador = 0
    for i in range(len(s) + 1):
        if s[i] in vogais:
            contador += 1
    return contador


def contar_vogais_dados_v3(s):
    # acessa s[0] antes de checar se a string está vazia
    primeiro = s[0]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_dados_v4(s):
    # assume que "s" e sempre string, sem validar tipo de entrada
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char.lower() in vogais.lower():
            contador += 1
    return contador


def contar_vogais_dados_v5(s):
    # não trata entrada None (TypeError ao iterar)
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador if s or s == '' else 0


def contar_vogais_dados_v6(s):
    # usa índice negativo fixo além do limite sem checar o tamanho da string
    ultima_letra = s[-1]
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


# Categoria 7: comissão
# "Ocorre quando existe algum segmento de código que foi
# implementado incorretamente, i.e., cuja implementação é
# diferente do que foi especificado" (Tabela 2 do artigo).
# Aqui a INSTRUÇÃO/OPERAÇÃO executada é a errada: o código
# roda e produz um resultado, mas realiza uma ação distinta da
# especificada (troca de função, de critério, de fórmula ou de
# variável), diferente de "Computação" (valor mal calculado por
# operador aritmético trocado) e de "Controle" (desvio
# condicional mal utilizado).

# --- calcular_media ---

def calcular_media_comissao_v1(numeros):
    # calcula a soma total em vez da média (função errada)
    soma = 0
    for num in numeros:
        soma += num
    return soma


def calcular_media_comissao_v2(numeros):
    # retorna o maior valor em vez da média (min/max no lugar da média)
    soma = 0
    for num in numeros:
        soma += num
    return max(numeros) if numeros else 0


def calcular_media_comissao_v3(numeros):
    # calcula a mediana em vez da média (fórmula de outro problema)
    ordenado = sorted(numeros)
    meio = len(ordenado) // 2
    return ordenado[meio] if ordenado else 0


def calcular_media_comissao_v4(numeros):
    # divide pela quantidade de elementos positivos, não pelo total
    soma = 0
    positivos = 0
    for num in numeros:
        soma += num
        if num > 0:
            positivos += 1
    return soma / positivos if positivos else 0


def calcular_media_comissao_v5(numeros):
    # calcula a média geométrica em vez da média aritmética
    produto = 1
    for num in numeros:
        produto *= num
    return produto ** (1 / len(numeros)) if numeros else 0


def calcular_media_comissao_v6(numeros):
    # conta a quantidade de elementos em vez de somar seus valores
    contador = 0
    for num in numeros:
        contador += 1
    return contador / len(numeros) if numeros else 0


# --- ordenar_lista ---

def ordenar_lista_comissao_v1(lista):
    # ordena em ordem decrescente em vez de crescente (usa critério/função diferente do especificado)
    resultado = sorted(lista, reverse=True)
    for i in range(len(lista)):
        lista[i] = resultado[i]
    return lista


def ordenar_lista_comissao_v2(lista):
    # remove duplicatas em vez de ordenar (ação diferente da especificada)
    resultado = []
    for item in lista:
        if item not in resultado:
            resultado.append(item)
    return resultado


def ordenar_lista_comissao_v3(lista):
    # inverte a ordem da lista em vez de ordená-la
    return lista[::-1]


def ordenar_lista_comissao_v4(lista):
    # ordena apenas pelos valores absolutos, alterando o critério especificado
    for i in range(len(lista)):
        for j in range(i + 1, len(lista)):
            if abs(lista[i]) > abs(lista[j]):
                lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_comissao_v5(lista):
    # embaralha os elementos por troca aleatória de posições em vez de ordenar
    import random
    for i in range(len(lista)):
        j = random.randint(0, len(lista) - 1)
        lista[i], lista[j] = lista[j], lista[i]
    return lista


def ordenar_lista_comissao_v6(lista):
    # ordena apenas a primeira metade da lista, ignorando a especificação completa
    metade = len(lista) // 2
    for i in range(metade):
        for j in range(i + 1, metade):
            if lista[i] > lista[j]:
                lista[i], lista[j] = lista[j], lista[i]
    return lista


# --- busca_linear ---

def busca_linear_comissao_v1(lista, alvo):
    # retorna se o elemento existe (bool) em vez do índice
    for i in range(len(lista)):
        if lista[i] == alvo:
            return True
    return False


def busca_linear_comissao_v2(lista, alvo):
    # conta quantas ocorrências existem em vez de retornar o índice
    contador = 0
    for i in range(len(lista)):
        if lista[i] == alvo:
            contador += 1
    return contador


def busca_linear_comissao_v3(lista, alvo):
    # retorna o índice da ÚLTIMA ocorrência em vez da primeira (percorre em ordem inversa)
    for i in range(len(lista) - 1, -1, -1):
        if lista[i] == alvo:
            return i
    return -1


def busca_linear_comissao_v4(lista, alvo):
    # busca o valor mais próximo do alvo em vez do valor exato (critério trocado)
    melhor_indice = 0
    menor_diferenca = abs(lista[0] - alvo) if lista else 0
    for i in range(len(lista)):
        diferenca = abs(lista[i] - alvo)
        if diferenca < menor_diferenca:
            menor_diferenca = diferenca
            melhor_indice = i
    return melhor_indice


def busca_linear_comissao_v5(lista, alvo):
    # detecta elementos duplicados adjacentes em vez de buscar o alvo (operação trocada)
    for i in range(len(lista) - 1):
        if lista[i] == lista[i + 1]:
            return i
    return -1


def busca_linear_comissao_v6(lista, alvo):
    # usa busca binária (assume lista ordenada) no lugar da busca linear especificada
    esquerda, direita = 0, len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return meio
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


# --- fatorial ---

def fatorial_comissao_v1(n):
    # calcula a soma de 1 a n em vez do produto (fatorial)
    resultado = 0
    for i in range(1, n + 1):
        resultado += i
    return resultado


def fatorial_comissao_v2(n):
    # calcula n! usando potenciação de n em vez do produto sequencial
    resultado = n ** n
    return resultado


def fatorial_comissao_v3(n):
    # calcula o dobro fatorial (produto dos números pares) em vez do fatorial comum
    resultado = 1
    for i in range(2, n + 1, 2):
        resultado *= i
    return resultado


def fatorial_comissao_v4(n):
    # calcula o fatorial de (n-1) em vez de n (parâmetro errado)
    resultado = 1
    for i in range(1, n):
        resultado *= i
    return resultado


def fatorial_comissao_v5(n):
    # retorna a lista de fatores em vez do produto final
    fatores = []
    for i in range(1, n + 1):
        fatores.append(i)
    return fatores


def fatorial_comissao_v6(n):
    # calcula o fatorial usando recursão para o número de Fibonacci de n (algoritmo errado)
    if n <= 1:
        return n
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# --- reverter_string ---

def reverter_string_comissao_v1(s):
    # converte para maiúsculas em vez de inverter a string
    return s.upper()


def reverter_string_comissao_v2(s):
    # remove espaços em vez de inverter a string
    resultado = ''
    for char in s:
        if char != ' ':
            resultado += char
    return resultado


def reverter_string_comissao_v3(s):
    # ordena os caracteres em vez de inverter a string
    return ''.join(sorted(s))


def reverter_string_comissao_v4(s):
    # inverte apenas a ordem das palavras, não dos caracteres (critério trocado)
    palavras = s.split(' ')
    return ' '.join(palavras[::-1])


def reverter_string_comissao_v5(s):
    # duplica a string em vez de invertê-la
    return s + s


def reverter_string_comissao_v6(s):
    # retorna o tamanho da string em vez da string invertida
    reversa = ''
    for char in s:
        reversa = char + reversa
    return len(reversa)


# --- media_ponderada ---

def media_ponderada_comissao_v1(valores, pesos):
    # calcula a média aritmética simples, ignorando os pesos (algoritmo errado)
    soma = 0
    for v in valores:
        soma += v
    return soma / len(valores) if valores else 0


def media_ponderada_comissao_v2(valores, pesos):
    # usa o maior entre valor e peso em vez do produto entre eles (operação trocada)
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(valores, pesos):
        soma_valores += max(v, p)
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_comissao_v3(valores, pesos):
    # usa os pesos como se fossem os valores e vice-versa (parâmetros trocados)
    soma_valores = 0
    soma_pesos = 0
    for v, p in zip(pesos, valores):
        soma_valores += v * p
        soma_pesos += p
    return soma_valores / soma_pesos if soma_pesos else 0


def media_ponderada_comissao_v4(valores, pesos):
    # retorna a soma ponderada total em vez da média ponderada
    soma_valores = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
    return soma_valores


def media_ponderada_comissao_v5(valores, pesos):
    # calcula a média dos pesos em vez da média ponderada dos valores
    return sum(pesos) / len(pesos) if pesos else 0


def media_ponderada_comissao_v6(valores, pesos):
    # usa o maior peso como divisor fixo em vez da soma dos pesos
    soma_valores = 0
    for v, p in zip(valores, pesos):
        soma_valores += v * p
    return soma_valores / max(pesos) if pesos else 0


# --- bubble_sort ---

def bubble_sort_comissao_v1(lista):
    # ordena em ordem decrescente em vez de crescente (usa critério/função diferente do especificado)
    n = len(lista)
    ordenado_decrescente = sorted(lista, reverse=True)
    for i in range(n):
        lista[i] = ordenado_decrescente[i]
    return lista


def bubble_sort_comissao_v2(lista):
    # usa a função sorted() nativa, entregando resultado de outro algoritmo
    return sorted(lista)


def bubble_sort_comissao_v3(lista):
    # compara a representação em texto dos elementos (critério de ordenação trocado)
    n = len(lista)
    for i in range(n):
        for j in range(0, n - i - 1):
            if str(lista[j]) > str(lista[j + 1]):
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
    return lista


def bubble_sort_comissao_v4(lista):
    # ordena apenas pelos valores absolutos (critério de comparação trocado)
    n = len(lista)
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if abs(lista[j]) > abs(lista[j + 1]):
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
        if not trocado:
            break
    return lista


def bubble_sort_comissao_v5(lista):
    # retorna a quantidade de trocas realizadas em vez da lista ordenada
    n = len(lista)
    trocas = 0
    for i in range(n):
        trocado = False
        for j in range(0, n - i - 1):
            if lista[j] > lista[j + 1]:
                lista[j], lista[j + 1] = lista[j + 1], lista[j]
                trocado = True
                trocas += 1
        if not trocado:
            break
    return trocas


def bubble_sort_comissao_v6(lista):
    # implementa selection sort no lugar do bubble sort especificado
    n = len(lista)
    for i in range(n):
        menor = i
        for j in range(i + 1, n):
            if lista[j] < lista[menor]:
                menor = j
        lista[i], lista[menor] = lista[menor], lista[i]
    return lista


# --- busca_binaria ---

def busca_binaria_comissao_v1(lista, alvo):
    # usa busca linear no lugar da busca binária especificada (algoritmo errado)
    for i in range(len(lista)):
        if lista[i] == alvo:
            return i
    return -1


def busca_binaria_comissao_v2(lista, alvo):
    # retorna se o elemento existe (bool) em vez do índice
    esquerda, direita = 0, len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return True
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return False


def busca_binaria_comissao_v3(lista, alvo):
    # retorna o valor do elemento encontrado em vez do índice
    esquerda, direita = 0, len(lista) - 1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] == alvo:
            return lista[meio]
        elif lista[meio] < alvo:
            esquerda = meio + 1
        else:
            direita = meio - 1
    return -1


def busca_binaria_comissao_v4(lista, alvo):
    # retorna o elemento do meio da lista, ignorando a busca pelo alvo
    esquerda, direita = 0, len(lista) - 1
    meio = (esquerda + direita) // 2
    return meio


def busca_binaria_comissao_v5(lista, alvo):
    # busca o menor elemento maior ou igual ao alvo (critério trocado)
    esquerda, direita = 0, len(lista) - 1
    resultado = -1
    while esquerda <= direita:
        meio = (esquerda + direita) // 2
        if lista[meio] >= alvo:
            resultado = meio
            direita = meio - 1
        else:
            esquerda = meio + 1
    return resultado


def busca_binaria_comissao_v6(lista, alvo):
    # conta quantos elementos são menores que o alvo, em vez de buscar o índice
    contador = 0
    for item in lista:
        if item < alvo:
            contador += 1
    return contador


# --- fibonacci ---

def fibonacci_comissao_v1(n):
    # calcula o fatorial de n em vez do n-ésimo termo de Fibonacci (algoritmo errado)
    resultado = 1
    contador = 1
    while contador <= n:
        resultado *= contador
        contador += 1
    return resultado


def fibonacci_comissao_v2(n):
    # retorna a lista completa da sequência em vez do n-ésimo termo
    a, b = 0, 1
    termos = []
    for _ in range(n):
        termos.append(a)
        a, b = b, a + b
    return termos


def fibonacci_comissao_v3(n):
    # retorna a soma dos termos da sequência em vez do n-ésimo termo
    a, b = 0, 1
    soma = 0
    for _ in range(n):
        soma += a
        a, b = b, a + b
    return soma


def fibonacci_comissao_v4(n):
    # calcula a sequência de Lucas (fórmula de outro problema) em vez de Fibonacci
    a, b = 2, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def fibonacci_comissao_v5(n):
    # retorna o (n+1)-ésimo termo em vez do n-ésimo (parâmetro deslocado)
    a, b = 0, 1
    for _ in range(n + 1):
        a, b = b, a + b
    return a


def fibonacci_comissao_v6(n):
    # calcula potências de 2 em vez da sequência de Fibonacci (algoritmo errado)
    resultado = 1
    for _ in range(n):
        resultado *= 2
    return resultado


# --- contar_vogais ---

def contar_vogais_comissao_v1(s):
    # conta consoantes em vez de vogais (critério invertido por completo)
    vogais = 'aeiouAEIOU'
    contador = 0
    for char in s:
        if char.isalpha() and char not in vogais:
            contador += 1
    return contador


def contar_vogais_comissao_v2(s):
    # retorna a lista das vogais encontradas em vez da contagem
    vogais = 'aeiouAEIOU'
    encontradas = []
    for char in s:
        if char in vogais:
            encontradas.append(char)
    return encontradas


def contar_vogais_comissao_v3(s):
    # conta o total de caracteres da string, não apenas as vogais
    contador = 0
    for char in s:
        contador += 1
    return contador


def contar_vogais_comissao_v4(s):
    # conta apenas vogais minúsculas, tratando isso como a especificação completa
    vogais = 'aeiou'
    contador = 0
    for char in s:
        if char in vogais:
            contador += 1
    return contador


def contar_vogais_comissao_v5(s):
    # conta quantas vogais DISTINTAS aparecem, em vez do total de ocorrências
    vogais = 'aeiouAEIOU'
    encontradas = set()
    for char in s:
        if char in vogais:
            encontradas.add(char.lower())
    return len(encontradas)


def contar_vogais_comissao_v6(s):
    # conta o número de palavras da string em vez do número de vogais
    return len(s.split())
