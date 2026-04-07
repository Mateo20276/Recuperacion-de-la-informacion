import sys
import re
import time
from nltk.stem import PorterStemmer, LancasterStemmer

#--------------------------------------------------------------------

def leer_trec(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        contenido = f.read()

    # elimina tags tipo <docno>
    texto = re.sub(r"<[^>]+>", " ", contenido)

    return texto


def tokenizar(texto):
    return re.findall(r"[a-zA-Z]+", texto.lower())

#--------------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Uso: python script.py ruta_al_archivo")
        return

    path = sys.argv[1]

    texto = leer_trec(path)
    tokens = tokenizar(texto)
    tokens_unicos = set(tokens)

    porter = PorterStemmer()
    lancaster = LancasterStemmer()

    # PORTER
    t0 = time.time()
    porter_stems = [porter.stem(t) for t in tokens]
    t1 = time.time()

    # LANCASTER
    t2 = time.time()
    lancaster_stems = [lancaster.stem(t) for t in tokens]
    t3 = time.time()

    porter_unicos = set(porter_stems)
    lancaster_unicos = set(lancaster_stems)

    print("Tokens únicos originales:", len(tokens_unicos))
    print("Tokens únicos Porter:", len(porter_unicos))
    print("Tokens únicos Lancaster:", len(lancaster_unicos))

    print("Tiempo Porter:", t1 - t0)
    print("Tiempo Lancaster:", t3 - t2)

    # ---- Comparación 1 a 1 ----
    print("\nEjemplos (token -> porter / lancaster):")
    for t in list(tokens_unicos)[:20]:
        print(f"{t} -> {porter.stem(t)} / {lancaster.stem(t)}")


if __name__ == "__main__":
    main()