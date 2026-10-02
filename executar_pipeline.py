"""
executar_pipeline.py
======================

   1. Base de dados                  dados/construir_dataset.py
   2. Pre-processamento e features   preprocessamento/preprocessamento.py
   3. Primeira avaliacao 80/20       modelo/primeira_avaliacao.py
   4. Relatorio da etapa (DOCX)      relatorio/gerar_relatorio_semanal.py
  27/09 a 03/10 (aprofundamento da avaliacao e refinamento do modelo)
   5. Comparacao de algoritmos       modelo/comparacao_algoritmos.py
   6. Ajuste de parametros           modelo/ajuste_parametros.py
   7. Relevancia das features        modelo/relevancia_features.py
   8. Desempenho por categoria       modelo/analise_por_categoria.py
   9. Testes de generalizacao        modelo/generalizacao.py
  10. Relatorio da etapa (DOCX)      relatorio/gerar_relatorio_refinamento.py

Uso:
    python executar_pipeline.py
Dependencias: pandas, numpy, scipy, scikit-learn, matplotlib, seaborn, python-docx.
"""

import os
import subprocess
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ETAPAS = [
    ("1/10 - Base de dados", "dados", "construir_dataset.py"),
    ("2/10 - Pre-processamento e extracao de features (AST)", "preprocessamento", "preprocessamento.py"),
    ("3/10 - Random Forest: primeira avaliacao (divisao 80/20)", "modelo", "primeira_avaliacao.py"),
    ("4/10 - Relatorio tecnico 20/09 a 26/09 (DOCX)", "relatorio", "gerar_relatorio_semanal.py"),
    ("5/10 - Comparacao com outros algoritmos de classificacao", "modelo", "comparacao_algoritmos.py"),
    ("6/10 - Ajuste dos parametros do modelo (busca em grade)", "modelo", "ajuste_parametros.py"),
    ("7/10 - Relevancia das features", "modelo", "relevancia_features.py"),
    ("8/10 - Desempenho por categoria", "modelo", "analise_por_categoria.py"),
    ("9/10 - Inicio dos testes de generalizacao", "modelo", "generalizacao.py"),
    ("10/10 - Relatorio tecnico 27/09 a 03/10 (DOCX)", "relatorio", "gerar_relatorio_refinamento.py"),
]


def main() -> None:
    inicio_total = time.time()
    ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
    for titulo, subpasta, script in ETAPAS:
        print("\n" + "=" * 70, flush=True)
        print(titulo, flush=True)
        print("=" * 70, flush=True)
        inicio = time.time()
        resultado = subprocess.run([sys.executable, script], cwd=os.path.join(BASE_DIR, subpasta), env=ambiente)
        if resultado.returncode != 0:
            print(f"\nERRO: '{script}' terminou com codigo {resultado.returncode}. Pipeline interrompido.", flush=True)
            sys.exit(resultado.returncode)
        print(f"\n[OK] {script} concluido em {time.time() - inicio:.1f}s", flush=True)
    print("\n" + "=" * 70, flush=True)
    print(f"PIPELINE CONCLUIDO em {time.time() - inicio_total:.0f}s", flush=True)
    print("Resultados: resultados/ | Relatorios: Relatorio_Implementacao.docx (20/09 a 26/09) e "
          "Relatorio_Implementacao_27-09_a_03-10.docx (27/09 a 03/10)", flush=True)


if __name__ == "__main__":
    main()
