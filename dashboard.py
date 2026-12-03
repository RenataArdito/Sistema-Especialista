# -*- coding: utf-8 -*-
"""
Etapa 7 do pipeline (parte 1): gera o dashboard.html, uma página só que abre direto no navegador.
Mostra os resultados do modelo final, três cenários de uso e todas as previsões do teste com a explicação.
Os números são lidos de resultados/. Para rodar: python dashboard.py
"""

import base64
import html
import json
import os
import sys
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "resultados")
SAIDA = os.path.join(BASE, "dashboard.html")
sys.path.insert(0, os.path.join(BASE, "preprocessamento"))
from preprocessamento import DESCRICAO_ATRIBUTOS, GRUPOS_ATRIBUTOS_FINAIS

NOMES = {"comissao": "Comissão", "computacao": "Computação", "controle": "Controle", "dados": "Dados",
         "desempenho": "Desempenho", "excesso": "Excesso", "inicializacao": "Inicialização"}
NOMES_GRUPOS = {"tamanho do trecho": "Tamanho do trecho", "lacos e fluxo de execucao": "Laços e fluxo de execução",
                "condicoes de controle": "Condições de controle", "inicializacao de variaveis": "Inicialização de variáveis",
                "operacoes aritmeticas": "Operações aritméticas", "acesso a dados": "Acesso a dados",
                "custo computacional": "Custo computacional", "codigo redundante": "Código redundante"}
DEFINICOES = {
    "comissao": "implementação diferente do que foi especificado",
    "inicializacao": "variável usada sem ter sido inicializada corretamente",
    "computacao": "um valor é calculado ou atribuído de forma errada",
    "desempenho": "comandos ou laços desnecessários que deixam o código lento",
    "controle": "desvio condicional ou condição de laço usados de forma incorreta",
    "excesso": "trechos irrelevantes e desnecessários",
    "dados": "estrutura de dados manipulada de forma incorreta (ex.: índice inexistente)",
}
AJUDA_REVISOR = {
    "inicializacao": "o revisor vai direto à variável sem valor inicial, em vez de reler a função inteira.",
    "desempenho": "aponta um custo escondido que os testes funcionais não pegam, porque o resultado está correto.",
    "dados": "sugere testar a função com entrada vazia ou no limite, casos que costumam faltar nos testes.",
    "controle": "indica conferir a condição do laço ou do desvio, onde costuma estar o erro de fluxo.",
    "excesso": "indica um trecho que pode ser removido sem mudar o resultado, simplificando o código.",
    "computacao": "indica revisar a conta ou a atualização do valor, e não a estrutura da função.",
    "comissao": "indica comparar o que a função devolve com o que foi especificado.",
}
SEM_SINAL = ("não tem um único indício", "Nenhum dos indícios típicos")


def ler(nome):
    with open(os.path.join(RES, nome), encoding="utf-8") as f:
        return json.load(f)


def img(nome, alt):
    caminho = os.path.join(RES, nome)
    if not os.path.exists(caminho):
        return ""
    with open(caminho, "rb") as f:
        dados = base64.b64encode(f.read()).decode()
    return f'<img src="data:image/png;base64,{dados}" alt="{html.escape(alt)}">'


def n(x, casas=2):
    return f"{x:.{casas}f}".replace(".", ",")


def pc(x, casas=0):
    return f"{x * 100:.{casas}f}%".replace(".", ",")


def esc(t):
    return html.escape(str(t))


def tabela(cab, linhas):
    th = "".join(f"<th>{esc(c)}</th>" for c in cab)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas)
    return f'<div class="tabela"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def com_sinal(texto):
    return not any(s in texto for s in SEM_SINAL)


def escolher_cenarios(preds):
    # três acertos de categorias diferentes, com indício presente no código e trecho curto
    cenarios = []
    for prefer in ("inicializacao", "desempenho", "controle", "excesso", "dados", "computacao", "comissao"):
        for p in preds:
            if (p["acertou"] and p["prevista"] == prefer and com_sinal(p["explicacao"])
                    and len(p["codigo"].split("\n")) <= 12):
                cenarios.append(p)
                break
        if len(cenarios) == 3:
            break
    return cenarios


def main():
    av = ler("avaliacao_final.json")
    comp = ler("comparacao_algoritmos.json")
    gen = ler("generalizacao.json")
    preds = ler("predicoes_teste.json")
    expl = ler("explicacoes.json")
    est = ler("estudo_decisoes.json")
    amp = ler("ampliacao_estatisticas.json")

    passos = est["passos"]
    ini = passos[0]
    final_passo = next(p for p in passos if p["passo"].startswith("6."))
    antes_simplificar = next(p for p in passos if p["passo"].startswith("4b."))
    sem_extras = next(p for p in passos if p["passo"].startswith("7."))
    alt = est["taxonomia_alternativa"]
    g_fim, g_ini = gen["final"], gen["inicial"]
    curva = {c["k"]: c for c in est["curva_selecao"]}
    k_total = max(curva)

    tiles = f"""
    <div class="tiles">
      <div class="tile"><div class="rot">Acurácia no teste</div><div class="val">{pc(av['teste_acuracia'])}</div>
        <div class="sub">84 trechos nunca vistos no treino · antes: {pc(ini['teste_acuracia'])} · acaso: 14%</div></div>
      <div class="tile"><div class="rot">F1-score no teste</div><div class="val">{n(av['teste_f1'])}</div>
        <div class="sub">média das 7 categorias · antes: {n(ini['teste_f1'])}</div></div>
      <div class="tile destaque"><div class="rot">F1 com algoritmo nunca visto</div><div class="val">{n(g_fim['f1_nunca_visto'])}</div>
        <div class="sub">contra {n(g_fim['f1_visto'])} com o algoritmo visto · antes: {n(g_ini['f1_nunca_visto'])}</div></div>
      <div class="tile"><div class="rot">Previsões estáveis ao renomear variáveis</div><div class="val">{pc(gen['robustez']['nomes longos'])}</div>
        <div class="sub">antes: {pc(est['robustez_inicial'])}</div></div>
    </div>"""

    linhas_evo = [[esc(p["passo"]), n(p["f1_validacao"], 3), n(p["f1_algoritmo_nunca_visto"], 3),
                   pc(p["robustez_nomes"]), n(p["teste_f1"], 3),
                   '<span class="ok">mantido</span>' if p["adotado"] else '<span class="nao">não adotado</span>']
                  for p in passos]

    linhas_atr = []
    for g, atrs in GRUPOS_ATRIBUTOS_FINAIS.items():
        for i, a in enumerate(atrs):
            linhas_atr.append([f"<b>{NOMES_GRUPOS[g]}</b>" if i == 0 else "", f"<code>{a}</code>", esc(DESCRICAO_ATRIBUTOS[a])])

    ordem_cat = sorted(av["teste_por_categoria"], key=lambda c: -av["teste_por_categoria"][c]["f1"])
    linhas_cat = [[f"<b>{NOMES[c]}</b><br><small>{DEFINICOES[c]}</small>",
                   n(av["teste_por_categoria"][c]["precisao"]), n(av["teste_por_categoria"][c]["recall"]),
                   n(av["teste_por_categoria"][c]["f1"])] for c in ordem_cat]
    frases = "".join(f"<li>{esc(d['frase'][0].upper() + d['frase'][1:])}.</li>" for d in av["pares_confundidos"][:5])

    linhas_comp = [[f"<b>{esc(k)}</b>", f"{n(v['f1_media'])} ± {n(v['f1_desvio'])}", pc(v["teste_acuracia"]),
                    n(v["teste_f1"])] for k, v in comp["algoritmos"].items()]
    linhas_comp += [[f"<small>Baseline:</small> {esc(k)}", f"{n(v['f1_media'])} ± {n(v['f1_desvio'])}",
                     pc(v["teste_acuracia"]), n(v["teste_f1"])] for k, v in comp["baselines"].items()]
    rf = comp["algoritmos"]["Random Forest"]
    outros = {k: v for k, v in comp["algoritmos"].items() if k != "Random Forest"}
    melhor_outro = max(outros, key=lambda k: outros[k]["f1_media"])
    if rf["f1_media"] >= outros[melhor_outro]["f1_media"]:
        txt_comp = (f"O Random Forest teve o melhor F1 médio na validação ({n(rf['f1_media'])}), à frente da "
                    f"{melhor_outro} ({n(outros[melhor_outro]['f1_media'])}). A Árvore de Decisão isolada fica abaixo, "
                    "o que mostra o ganho de combinar muitas árvores.")
    else:
        txt_comp = (f"A {melhor_outro} teve F1 médio um pouco maior ({n(outros[melhor_outro]['f1_media'])}) que o Random "
                    f"Forest ({n(rf['f1_media'])}). O Random Forest foi mantido por ser o modelo do artigo e por fornecer "
                    "a relevância usada nas explicações.")
    base = comp["baselines"]
    txt_comp += (f" Os baselines dão a escala: regras sobre a AST, escritas a partir das definições das categorias, "
                 f"chegam a {n(base['Regras sobre a AST']['f1_media'])}, e o Dummy fica entre "
                 f"{n(base['Dummy (mais frequente)']['f1_media'])} e {n(base['Dummy (estratificado)']['f1_media'])}.")
    txt_pareado = " ".join(
        f"Contra a {k}, o Random Forest foi melhor em {v['vitorias_rf']} das {v['particoes']} partições "
        f"(t corrigido: p = {n(v['p_t_corrigido'], 3)}; Wilcoxon: p = {n(v['p_wilcoxon'], 4)})."
        for k, v in comp["teste_pareado"].items())

    por_alg = g_fim["por_algoritmo"]
    pior = min(por_alg, key=lambda a: por_alg[a]["nunca_visto"])

    linhas_chave = [[f"<b>{NOMES[c]}</b>", ", ".join(f"<code>{a}</code>" for a in v) or
                     "<i>nenhum acima do limiar, usa a frase genérica</i>"] for c, v in expl["atributos_chave"].items()]

    cenarios = escolher_cenarios(preds)
    html_cen = ""
    for i, p in enumerate(cenarios, 1):
        html_cen += f"""
      <div class="cenario">
        <div class="cen-cab">Cenário {i} · função <code>{esc(p['algoritmo'])}({esc(p['parametros'].replace(',', ', '))})</code></div>
        <pre><code>{esc(p['codigo'])}</code></pre>
        <p><span class="pill">{NOMES[p['prevista']]}</span> confiança de {pc(p['confianca'])}</p>
        <p class="expl">{esc(p['explicacao'])}</p>
        <p class="ajuda"><b>Como ajuda o revisor:</b> {AJUDA_REVISOR[p['prevista']]}</p>
      </div>"""

    linhas_demo = []
    for p in sorted(preds, key=lambda p: (not p["acertou"], p["real"])):
        marca = '<span class="ok">acerto</span>' if p["acertou"] else '<span class="nao">erro</span>'
        linhas_demo.append([f"<details><summary>{esc(p['id'].rsplit('_', 2)[0])}</summary><pre><code>{esc(p['codigo'])}"
                            "</code></pre></details>", NOMES[p["real"]], NOMES[p["prevista"]], marca, esc(p["explicacao"])])
    acertos = sum(p["acertou"] for p in preds)
    n_sinal = sum(com_sinal(p["explicacao"]) for p in preds)

    pagina = f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Inspeção de Código com ML</title>
<style>
:root {{
  --bg:#fcfcfb; --card:#ffffff; --ink:#0b0b0b; --ink2:#52514e; --muted:#8a8984; --linha:#e6e5e0;
  --azul:#2a78d6; --azul-claro:#e8f0fb; --ok:#008300; --nao:#c0392b; --code:#f4f3ef;
}}
@media (prefers-color-scheme: dark) {{
  :root:not([data-theme="light"]) {{
    --bg:#1a1a19; --card:#232322; --ink:#ffffff; --ink2:#c3c2b7; --muted:#9a998f; --linha:#3a3a37;
    --azul:#3987e5; --azul-claro:#1f2b3b; --ok:#4fbf4f; --nao:#e66767; --code:#2b2b29;
  }}
}}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }}
main {{ max-width:1040px; margin:0 auto; padding:24px 16px 64px; }}
header {{ border-bottom:1px solid var(--linha); padding-bottom:16px; margin-bottom:8px; }}
h1 {{ font-size:1.6rem; line-height:1.25; margin:0 0 6px; }}
h2 {{ font-size:1.25rem; margin:40px 0 8px; padding-top:8px; border-top:1px solid var(--linha); }}
h3 {{ font-size:1.05rem; margin:20px 0 6px; }}
p, li {{ color:var(--ink2); }}
b, strong {{ color:var(--ink); }}
.meta {{ color:var(--muted); font-size:.9rem; }}
nav {{ display:flex; flex-wrap:wrap; gap:6px 14px; font-size:.9rem; margin:12px 0 0; }}
nav a {{ color:var(--azul); text-decoration:none; }}
.tiles {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:12px; margin:16px 0; }}
.tile {{ background:var(--card); border:1px solid var(--linha); border-radius:10px; padding:14px; }}
.tile.destaque {{ border-color:var(--azul); background:var(--azul-claro); }}
.tile .rot {{ font-size:.85rem; color:var(--ink2); }}
.tile .val {{ font-size:1.9rem; font-weight:650; font-variant-numeric:tabular-nums; }}
.tile .sub {{ font-size:.8rem; color:var(--muted); }}
.tabela {{ overflow-x:auto; margin:12px 0; }}
table {{ border-collapse:collapse; width:100%; font-size:.9rem; background:var(--card); }}
th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--linha); vertical-align:top; }}
th {{ font-weight:600; color:var(--ink); background:var(--code); }}
td {{ font-variant-numeric:tabular-nums; color:var(--ink2); }}
small {{ color:var(--muted); }}
.ok {{ color:var(--ok); font-weight:600; }} .nao {{ color:var(--nao); font-weight:600; }}
figure {{ margin:12px 0; background:#fff; border:1px solid var(--linha); border-radius:10px; padding:8px; }}
figure img {{ width:100%; height:auto; display:block; }}
figcaption {{ font-size:.82rem; color:#52514e; padding:4px 6px 0; }}
.grade2 {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(300px,1fr)); gap:12px; }}
pre {{ background:var(--code); border-radius:8px; padding:10px 12px; overflow-x:auto; font-size:.82rem; line-height:1.45; margin:8px 0; }}
code {{ font-family:Consolas,"SF Mono",Menlo,monospace; }}
.cenarios {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(290px,1fr)); gap:12px; }}
.cenario pre {{ white-space:pre-wrap; word-break:break-word; }}
.cenario {{ background:var(--card); border:1px solid var(--linha); border-radius:10px; padding:14px; }}
.cen-cab {{ font-size:.85rem; color:var(--muted); }}
.pill {{ display:inline-block; background:var(--azul); color:#fff; border-radius:999px; padding:1px 10px; font-size:.85rem; font-weight:600; }}
.expl {{ color:var(--ink); }}
.ajuda {{ font-size:.9rem; }}
.passos {{ counter-reset:p; list-style:none; padding:0; display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:8px; }}
.passos li {{ background:var(--card); border:1px solid var(--linha); border-radius:10px; padding:10px 12px; font-size:.9rem; }}
.passos li::before {{ counter-increment:p; content:counter(p); display:inline-block; width:1.5em; height:1.5em; border-radius:50%;
  background:var(--azul); color:#fff; text-align:center; font-size:.8rem; line-height:1.5em; margin-right:6px; }}
.nota {{ border-left:3px solid var(--azul); padding:4px 12px; background:var(--card); }}
details summary {{ cursor:pointer; color:var(--azul); }}
</style>
</head>
<body>
<main>
<header>
  <h1>Sistema Especialista Baseado em Machine Learning para Auxílio na Inspeção de Código Fonte e Classificação de Defeitos de Software</h1>
  <div class="meta">TCC, Universidade Presbiteriana Mackenzie (FCI) · Caroline Begiato Cabral, Guilherme Ponciano Voz, Renata Freire Ardito ·
  Orientador: Luiz Carlos Machi Lozano · resultados gerados em {datetime.now():%d/%m/%Y}</div>
  <nav><a href="#oque">O que faz</a><a href="#como">Como funciona</a><a href="#resultados">Resultados</a>
  <a href="#evolucao">Como chegamos aqui</a><a href="#atributos">Atributos</a><a href="#categorias">Categorias</a>
  <a href="#comparacao">Comparação</a><a href="#generalizacao">Generalização</a><a href="#explicacao">Explicação</a>
  <a href="#cenarios">Cenários de uso</a><a href="#demo">Demonstração</a><a href="#limites">Limitações</a></nav>
</header>

<h2 id="oque">O que o sistema faz</h2>
<p>O sistema recebe um trecho de código Python (uma função) e indica a qual de sete categorias de defeito ele mais se parece
(comissão, inicialização, computação, desempenho, controle, excesso ou dados), junto com uma frase que explica a classificação.
A ideia é apoiar a inspeção de código: em vez de revisar uma função inteira sem pista, o revisor recebe uma hipótese do tipo de
defeito e, quando existe, o indício do código que motivou essa hipótese.</p>
<p class="nota">O modelo foi treinado apenas com código que contém defeito. Ele não decide se um trecho está certo ou errado:
indica <b>que tipo de defeito</b> o trecho mais provavelmente tem.</p>

<h2 id="como">Como funciona</h2>
<ol class="passos">
  <li><b>Base de dados.</b> 420 funções com defeitos inseridos pelo grupo (10 algoritmos × 7 categorias × 6 variantes), mais {amp['total']} exemplos extras usados só no treino.</li>
  <li><b>Padronização.</b> O código é convertido em árvore sintática (AST); comentários e o nome da função são descartados, para que a resposta não vaze.</li>
  <li><b>Atributos.</b> {len(DESCRICAO_ATRIBUTOS)} medidas simples da estrutura do código, como laços, comparações e variáveis usadas antes de receber valor.</li>
  <li><b>Random Forest.</b> 300 árvores de decisão votam na categoria mais provável.</li>
  <li><b>Explicação.</b> O sistema aponta o indício do código que mais pesa para a categoria prevista, quando ele existe.</li>
</ol>
<p><b>Os exemplos extras.</b> Para ter mais exemplos de treino, um programa pega a versão correta de cada algoritmo e faz pequenas
alterações, uma de cada vez, do mesmo tipo das que o grupo fez à mão (por exemplo, trocar um + por um −, ou apagar a linha que dá
valor inicial a uma variável). Cada versão alterada é executada para confirmar que o defeito é mesmo daquela categoria, e versões
repetidas são descartadas. Os {amp['total']} exemplos obtidos ({amp['por_categoria_selecionados']} por categoria) entram só no treino;
toda avaliação usa apenas os 420 exemplos escritos pelo grupo.</p>
<p>O “conhecimento especializado” do sistema não foi escrito à mão em regras: ele é extraído dos dados. A análise de relevância
mede quais atributos o modelo mais usa para reconhecer cada categoria, e são esses atributos que viram as frases de explicação.</p>

<h2 id="resultados">Resultados principais</h2>
{tiles}
<p>“Antes” é o ponto de partida do projeto (86 atributos, sem exemplos extras). Os números do teste foram lidos uma única vez
por configuração; todas as escolhas foram feitas com os 336 exemplos de treino.</p>
<p class="nota">O teste tem 84 exemplos, 12 por categoria, então cada acerto vale cerca de 1,2 ponto percentual. A diferença no
teste ({n(ini['teste_f1'], 3)} para {n(av['teste_f1'], 3)}) equivale a poucos exemplos e deve ser lida como indício, não como
prova. A evidência principal da melhora, que é modesta, está na validação cruzada ({n(ini['f1_validacao'], 3)} para
{n(final_passo['f1_validacao'], 3)}).</p>

<h2 id="evolucao">Como chegamos aqui</h2>
<p>Cada mudança foi testada isoladamente e só foi mantida se melhorasse as métricas medidas no treino (validação e teste com
algoritmo nunca visto). A coluna do teste aparece só para registro.</p>
{tabela(["Passo", "F1 validação", "F1 algoritmo nunca visto", "Estável ao renomear", "F1 teste", "Decisão"], linhas_evo)}
<figure>{img("estudo_evolucao.png", "Evolução passo a passo")}<figcaption>F1 na validação e com algoritmo nunca visto, ambos no treino. Faixas cinza: mudanças testadas e não adotadas.</figcaption></figure>
<p>Os ganhos vieram de duas mudanças: retirar <code>num_caracteres</code> (o tamanho do texto, que mudava só por trocar o nome de
uma variável) e acrescentar os exemplos extras ao treino. No passo 6 o modelo foi <b>simplificado</b> de {k_total} para
{final_passo['n_atributos']} atributos, para que cada um possa ser explicado: isso custou {n(antes_simplificar['f1_validacao'] - final_passo['f1_validacao'], 3)}
de F1 na validação, uma troca consciente de um pouco de desempenho por simplicidade. O passo 7 mostra que os exemplos extras
continuam valendo a pena com poucos atributos: o maior ganho na validação ({n(sem_extras['f1_validacao'], 3)} para
{n(final_passo['f1_validacao'], 3)}) vem deles. Como eles são criados por alterações parecidas com as dos exemplos escritos à mão,
com algoritmo nunca visto o ganho é pequeno ({n(sem_extras['f1_algoritmo_nunca_visto'], 3)} para
{n(final_passo['f1_algoritmo_nunca_visto'], 3)}): ajudam bastante em código parecido com o da base e pouco em programas novos.</p>
<p><small>Sobre os dois números de “nunca visto”: nesta tabela ele é medido só no treino (336 exemplos), durante as decisões
({n(ini['f1_algoritmo_nunca_visto'], 3)} para {n(final_passo['f1_algoritmo_nunca_visto'], 3)}); na seção Generalização é medido nos
420 exemplos ({n(g_ini['f1_nunca_visto'], 3)} para {n(g_fim['f1_nunca_visto'], 3)}). São duas medidas do mesmo conceito, feitas
sobre conjuntos diferentes, por isso os valores não coincidem.</small></p>

<h2 id="atributos">Os {len(DESCRICAO_ATRIBUTOS)} atributos do modelo</h2>
<div class="grade2">
<div>{tabela(["Grupo", "Atributo", "O que mede"], linhas_atr)}</div>
<figure>{img("estudo_curva_selecao.png", "Curva de seleção de atributos")}<figcaption>Desempenho com os k atributos mais relevantes. Faixa cinza: de 20 a 30 atributos, tamanho em que o grupo consegue explicar cada um. Foi escolhido o melhor equilíbrio dentro dessa faixa.</figcaption></figure>
</div>

<h2 id="categorias">Desempenho por categoria</h2>
<div class="grade2">
<div>{tabela(["Categoria", "Precisão", "Recall", "F1"], linhas_cat)}
<p><small>Teste: 12 exemplos por categoria. Precisão: dos exemplos que o modelo colocou na categoria, quantos eram dela. Recall: dos exemplos da categoria, quantos o modelo encontrou.</small></p></div>
<figure>{img("avaliacao_confusao.png", "Matriz de confusão")}<figcaption>Cada linha mostra para onde vão os exemplos de uma categoria (exemplos de treino, cada um classificado por um modelo que não o viu).</figcaption></figure>
</div>
<h3>Onde o modelo mais se confunde</h3>
<ul>{frases}</ul>
<p>Comissão, computação e dados são definidas pelo <i>significado</i> do código (o que ele deveria fazer), e não só pela sua forma.
Um índice deslocado, por exemplo, pode ser um erro de cálculo (computação) ou um acesso fora da lista (dados), dependendo da intenção.</p>
<p class="nota"><b>Decisão sobre as categorias.</b> O projeto mantém as <b>7 categorias</b> da Tabela 2 do artigo-base. Unir
comissão e computação, as duas que mais se confundem, foi testado: o F1 no treino subiria de {n(final_passo['f1_validacao'])} para
{n(alt['f1_validacao'])}, mas parte desse ganho vem só de o problema ter uma categoria a menos (o acaso sobe de 14% para 17%), e mudar
a taxonomia do artigo de referência está fora do escopo deste trabalho. O teste fica registrado como limitação discutida.</p>

<h2 id="comparacao">Comparação com outros algoritmos</h2>
<div class="grade2">
<div>{tabela(["Algoritmo", "F1 validação (média ± desvio)", "Acurácia teste", "F1 teste"], linhas_comp)}
<p>{txt_comp}</p>
<p><b>Teste pareado nas 15 partições.</b> {txt_pareado} O t corrigido de Nadeau e Bengio (2003) leva em conta que as
partições compartilham exemplos; o Wilcoxon trata as 15 medidas como independentes e por isso tende a indicar significância
com mais facilidade. Como os resultados vêm de uma única base, sintética, não se afirma superioridade geral de um modelo.</p></div>
<figure>{img("comparacao_algoritmos.png", "Comparação de algoritmos")}<figcaption>Barras: média do F1 em 15 rodadas de validação; traço: variação entre as rodadas.</figcaption></figure>
</div>

<h2 id="generalizacao">Generalização para algoritmos que o modelo nunca viu</h2>
<p>Cada exemplo do teste tem “irmãos” no treino: o mesmo algoritmo com o mesmo tipo de defeito. Para saber se o modelo aprendeu o
<b>defeito</b>, ele foi treinado com 9 dos 10 algoritmos e testado no algoritmo que ficou de fora, repetindo para os 10.</p>
<div class="grade2">
<figure>{img("generalizacao_visto_nao_visto.png", "F1 com algoritmo visto e não visto")}<figcaption>F1 com o algoritmo presente no treino e com o algoritmo nunca visto, antes e depois do refinamento.</figcaption></figure>
<div><p>Com algoritmos nunca vistos, o F1 do modelo final é {n(g_fim['f1_nunca_visto'])}, contra {n(g_fim['f1_visto'])} quando o
algoritmo aparece no treino. Parte do acerto ainda vem de reconhecer programas parecidos. Essa é uma limitação real do trabalho,
que diminuiu com o refinamento (antes: {n(g_ini['f1_nunca_visto'])}), mas não desapareceu. O baseline por regras sobre a AST,
que não aprende com os dados, fica em {n(gen['regras_ast']['f1_macro'])} nas mesmas 420 funções.</p>
<p><small>Este “nunca visto” é medido nos 420 exemplos; o da seção “Como chegamos aqui” é medido só no treino, por isso os
valores são um pouco diferentes.</small></p>
<p>O caso mais difícil é <code>{esc(pior)}</code>: quando fica de fora, a acurácia é {pc(por_alg[pior]['nunca_visto'])},
contra {pc(por_alg[pior]['visto'])} quando outras variantes dele estão no treino.</p></div>
</div>

<h2 id="explicacao">Relevância dos atributos e explicação</h2>
<figure>{img("relevancia_gini_permutacao.png", "Relevância dos atributos")}<figcaption>À esquerda, quanto as árvores usaram cada atributo (Gini, medido no treino); à direita, quanto o desempenho cai quando o atributo é embaralhado em dados que o modelo não viu (permutação).</figcaption></figure>
<p>A explicação de cada previsão usa o atributo mais relevante <b>para aquela categoria</b> que aparece no trecho. Só contam
atributos cujo efeito passa de {n(expl['limiar'], 3)} no F1 da categoria: esse limiar é o maior entre 0,02 e a variação normal
da relevância entre as partes da validação. Abaixo dele, o efeito não se distingue do acaso, e o sistema usa uma frase genérica
honesta em vez de inventar um motivo.</p>
<p>Um ponto de atenção: <code>num_linhas</code> é o atributo mais relevante por permutação, mas mede tamanho, e o tamanho pode
refletir qual algoritmo é, e não o tipo de defeito. Tirá-lo piorou as duas métricas de treino, por isso ele foi mantido, mas o
caso lembra o de <code>num_caracteres</code>.</p>
{tabela(["Categoria", "Indícios usados na explicação (do mais para o menos relevante)"], linhas_chave)}

<h2 id="cenarios">Cenários de uso</h2>
<p>Três trechos do conjunto de teste, como o sistema os apresentaria a quem está revisando o código.</p>
<div class="cenarios">{html_cen}</div>

<h2 id="demo">Demonstração: todas as previsões do teste</h2>
<p>{acertos} de {len(preds)} trechos classificados corretamente. Em {n_sinal} dos {len(preds)} casos a explicação aponta um indício
presente no código; nos demais, o sistema diz que a classificação se baseia no padrão geral do código. Os erros também aparecem abaixo.</p>
{tabela(["Trecho (clique para ver)", "Categoria real", "Prevista", "Resultado", "Explicação gerada"], linhas_demo)}

<h2 id="limites">Limitações e próximos passos</h2>
<ul>
  <li>A base é sintética: os defeitos foram escritos pelo grupo sobre 10 algoritmos curtos. O desempenho em código real, de outros
  autores, ainda não foi medido.</li>
  <li>Comissão, computação e dados dependem da intenção do programador, que não está no código; por isso continuam as mais
  difíceis e quase não têm indícios próprios para a explicação.</li>
  <li>O modelo indica o tipo de defeito, mas não detecta se o código tem ou não defeito.</li>
  <li>Os exemplos extras explicam a maior parte do ganho na validação, mas ajudam pouco com algoritmos nunca vistos.</li>
  <li>A estabilidade a nomes de variáveis (100% das previsões iguais) é consequência do desenho: os atributos não leem nomes.</li>
  <li>A checagem com código real (por exemplo, a base pública QuixBugs) fica como trabalho futuro.</li>
</ul>
<h3>Próximos passos</h3>
<ol>
  <li>Validar o sistema com trechos de código reais (por exemplo, defeitos de bases públicas).</li>
  <li>Ampliar a base com mais algoritmos-base, o que mais pode reduzir a dependência do programa específico.</li>
  <li>Revisar com o orientador a fronteira entre comissão e computação.</li>
</ol>
</main>
</body>
</html>"""
    with open(SAIDA, "w", encoding="utf-8") as f:
        f.write(pagina)
    print(f"Dashboard gerado em: {SAIDA}")


if __name__ == "__main__":
    main()
