import re
import sys
import numpy as np
from collections import Counter
import nltk
from nltk.corpus import stopwords

nltk.download('stopwords')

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
    frecuencias = sorted(conteo.items(), key=lambda x: x[1], reverse=True)
    total_palabras = sum(conteo.values())
    vocabulario = len(conteo)

    print("Total palabras:    ", total_palabras)
    print("Tamaño vocabulario:", vocabulario)

    def porcentaje_cubierto(k):
        top = frecuencias[:k]
        suma = sum(freq for _, freq in top)
        return suma / total_palabras

    porcentajes = [0.1, 0.2, 0.3]

    for p in porcentajes:
        k = int(vocabulario * p)
        cobertura_real = porcentaje_cubierto(k)

        print(f"\nTop {int(p*100)}% vocabulario ({k} palabras):")
        print("Cobertura real:", round(cobertura_real, 4))

    stopwords_es = set(stopwords.words("spanish"))

    for p in porcentajes:
        k = int(vocabulario * p)
        podadas = [palabra for palabra, _ in frecuencias[:k]]

        stop = [w for w in podadas if w in stopwords_es]
        no_stop = [w for w in podadas if w not in stopwords_es]

        print(f"\n--- PODA {int(p*100)}% ---")
        print("Total podadas:", len(podadas))
        print("Stopwords:", len(stop), f"({len(stop)/len(podadas):.2%})")

        print("\nEjemplos NO stopwords:")
        print(no_stop[:20])


if __name__ == "__main__":
    main()