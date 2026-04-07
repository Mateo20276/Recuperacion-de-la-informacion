import sys
import re

#--------------------------------------------------------------------

def cargar_texto(path):
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read().lower()

def tokenizar(texto):
    return re.findall(r"[a-záéíóúñ]+", texto)

#--------------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Pasa como unico parametro el archivo a procesar")
        return

    path = sys.argv[1]
    texto = cargar_texto(path)
    tokens = tokenizar(texto)

    vistos = set()
    salida = []

    for i, token in enumerate(tokens, start=1):
        vistos.add(token)
        salida.append((i, len(vistos)))

    archivo_salida = "pares_terminos.txt"
    with open(archivo_salida, "w", encoding="utf-8") as f:
        for n, v in salida:
            f.write(f"{n} {v}\n")

    print("Terminos totales:", len(tokens))
    print("Terminos unicos: ", len(vistos))
    print("Archivo generado:", archivo_salida)

if __name__ == "__main__":
    main()