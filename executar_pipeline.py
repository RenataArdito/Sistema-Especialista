"""
Roda o projeto inteiro, nas 7 etapas, em ordem. Se uma etapa falhar, o pipeline para.
No fim ficam prontos os resultados em resultados/, o dashboard.html e o Relatorio_do_Projeto.docx,
e o dashboard.html (o relatório em HTML) abre no navegador.
Para rodar: python executar_pipeline.py
Para não abrir o navegador: python executar_pipeline.py --sem-abrir
"""

import os
import subprocess
import sys
import time
import webbrowser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ETAPAS = [
    ("base de dados", [("dados", "gerar_ampliacao.py"), ("dados", "construir_dataset.py")]),
    ("pré-processamento e atributos", [("preprocessamento", "preprocessamento.py")]),
    ("treino e avaliação", [("modelo", "treinar_avaliar.py")]),
    ("comparação com outros algoritmos, baselines e teste estatístico", [("modelo", "comparacao_algoritmos.py")]),
    ("relevância dos atributos e explicação", [("modelo", "relevancia_explicacao.py")]),
    ("generalização com algoritmo nunca visto", [("modelo", "generalizacao.py")]),
    ("dashboard e relatório", [(".", "dashboard.py"), ("relatorio", "gerar_relatorio.py")]),
]


def main():
    inicio_total = time.time()
    ambiente = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONWARNINGS="ignore")
    for numero, (titulo, scripts) in enumerate(ETAPAS, 1):
        print(f"\nEtapa {numero} de {len(ETAPAS)}: {titulo}", flush=True)
        inicio = time.time()
        for subpasta, script in scripts:
            resultado = subprocess.run([sys.executable, script], cwd=os.path.join(BASE_DIR, subpasta), env=ambiente)
            if resultado.returncode != 0:
                print(f"\nErro: {script} terminou com código {resultado.returncode}. Pipeline interrompido.", flush=True)
                sys.exit(resultado.returncode)
        print(f"Etapa concluída em {time.time() - inicio:.1f} s".replace(".", ","), flush=True)
    print(f"\nPipeline concluído em {time.time() - inicio_total:.0f} s", flush=True)
    print("Resultados em resultados/, dashboard em dashboard.html, relatório em Relatorio_do_Projeto.docx", flush=True)
    if "--sem-abrir" not in sys.argv:
        caminho = os.path.join(BASE_DIR, "dashboard.html")
        print("Abrindo o dashboard.html no navegador", flush=True)
        webbrowser.open("file:///" + caminho.replace("\\", "/"))


if __name__ == "__main__":
    main()
