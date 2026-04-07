import re
import sys
import numpy as np
from collections import Counter
import matplotlib.pyplot as plt

#--------------------------------------------------------------------

def cargar_texto(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().lower()

def tokenizar(texto):
    return re.findall(r"[a-záéíóúñ]+", texto)

#--------------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Uso: python script.py archivo.txt")
        return

    path = sys.argv[1]

    texto = cargar_texto(path)
    tokens = tokenizar(texto)

    conteo = Counter(tokens)
    frecuencias = sorted(conteo.values(), reverse=True)

    ranks = list(range(1, len(frecuencias) + 1))

    log_ranks = np.log(ranks)
    log_freq = np.log(frecuencias)

    coef = np.polyfit(log_ranks, log_freq, 1)
    ajuste = np.polyval(coef, log_ranks)

    print("Pendiente (Zipf):", coef[0])

    # ---- gráfico lineal ----
    plt.figure()
    plt.plot(ranks, frecuencias, label="Real")
    plt.plot(ranks, np.exp(ajuste), label="Ajuste")
    plt.xlabel("Rank")
    plt.ylabel("Frecuencia")
    plt.title("Zipf - Escala lineal")
    plt.legend()
    plt.show()

    # ---- gráfico log-log ----
    plt.figure()
    plt.plot(log_ranks, log_freq, label="Real")
    plt.plot(log_ranks, ajuste, label="Ajuste")
    plt.xlabel("log(Rank)")
    plt.ylabel("log(Frecuencia)")
    plt.title("Zipf - Escala log-log")
    plt.legend()
    plt.show()


if __name__ == "__main__":
    main()