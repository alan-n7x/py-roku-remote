import os

# Permite executar os testes de interface sem servidor gráfico (CI e terminais).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
