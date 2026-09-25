"""
executar_pipeline.py
======================
Executa, com um unico comando, todas as etapas desta entrega (20/09 a 26/09):

  1. Base de dados             dados/construir_dataset.py
  2. Pre-processamento e       preprocessamento/preprocessamento.py
     extracao de features
  3. Primeira avaliacao 80/20  modelo/primeira_avaliacao.py
  4. Relatorio (DOCX)          relatorio/gerar_relatorio_semanal.py

Uso:
    python executar_pipeline.py
Dependencias: pandas, numpy, scikit-learn, matplotlib, seaborn, python-docx.
"""

import os
import subprocess
import sys
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ETAPAS = [
    ("1/4 - Base de dados", "dados", "construir_dataset.py"),
    ("2/4 - Pre-processamento e extracao de features (AST)", "preprocessamento", "preprocessamento.py"),
    ("3/4 - Random Forest: primeira avaliacao (divisao 80/20)", "modelo", "primeira_avaliacao.py"),
    ("4/4 - Relatorio tecnico (DOCX)", "relatorio", "gerar_relatorio_semanal.py"),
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
    print("Resultados: resultados/ | Relatorio: Relatorio_Implementacao.docx", flush=True)


if __name__ == "__main__":
    main()
