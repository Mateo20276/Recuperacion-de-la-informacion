import re
from collections import Counter

try:
    from langdetect import detect
    usa_langdetect = True
except:
    usa_langdetect = False


def leer_archivo(ruta):
    with open(ruta, "r", encoding="latin-1", errors="ignore") as f:
        return f.read().lower()


def limpiar(texto):
    return re.sub(r"[^a-z]", "", texto)


def modelo_frecuencias(texto):
    texto = limpiar(texto)
    total = len(texto)
    conteo = Counter(texto)
    return conteo, total


def modelo_pares(texto):
    texto = limpiar(texto)
    pares = []
    for i in range(len(texto) - 1):
        pares.append(texto[i] + texto[i + 1])
    total = len(pares)
    conteo = Counter(pares)
    return conteo, total


def puntaje_frecuencias(texto, modelo):
    conteo_modelo, total_modelo = modelo
    texto = limpiar(texto)
    score = 0

    for letra in texto:
        score += conteo_modelo[letra] / (total_modelo + 1)

    return score


def puntaje_pares(texto, modelo):
    conteo_modelo, total_modelo = modelo
    texto = limpiar(texto)
    score = 0

    for i in range(len(texto) - 1):
        par = texto[i] + texto[i + 1]
        score += conteo_modelo[par] / (total_modelo + 1)

    return score


def predecir(texto, modelos, metodo):
    mejor_idioma = None
    mejor_score = -1

    for idioma in modelos:
        if metodo == "frecuencias":
            score = puntaje_frecuencias(texto, modelos[idioma])
        else:
            score = puntaje_pares(texto, modelos[idioma])

        if score > mejor_score:
            mejor_score = score
            mejor_idioma = idioma

    return mejor_idioma


# -----------------------------
# entrenamiento
# -----------------------------
english = leer_archivo("English")
french = leer_archivo("French")
italian = leer_archivo("Italian")

modelos_freq = {
    "English": modelo_frecuencias(english),
    "French": modelo_frecuencias(french),
    "Italian": modelo_frecuencias(italian),
}

modelos_pares = {
    "English": modelo_pares(english),
    "French": modelo_pares(french),
    "Italian": modelo_pares(italian),
}

# -----------------------------
# test
# -----------------------------
with open("test", "r", encoding="latin-1", errors="ignore") as f:
    textos_test = [line.strip() for line in f if line.strip()]

with open("solution", "r", encoding="latin-1", errors="ignore") as f:
    soluciones = [line.strip().split()[1] for line in f if line.strip()]

# -----------------------------
# evaluación
# -----------------------------
aciertos_freq = 0
aciertos_pares = 0
aciertos_langdetect = 0

for i in range(len(textos_test)):
    texto = textos_test[i]
    real = soluciones[i]

    pred_freq = predecir(texto, modelos_freq, "frecuencias")
    pred_pares = predecir(texto, modelos_pares, "pares")

    if pred_freq == real:
        aciertos_freq += 1

    if pred_pares == real:
        aciertos_pares += 1

    if usa_langdetect:
        try:
            ld = detect(texto)
            if ld == "en":
                pred_ld = "English"
            elif ld == "fr":
                pred_ld = "French"
            elif ld == "it":
                pred_ld = "Italian"
            else:
                pred_ld = "Otro"

            if pred_ld == real:
                aciertos_langdetect += 1
        except:
            pass

    print(i + 1, "| real:", real, "| freq:", pred_freq, "| pares:", pred_pares)

print("\nResultados finales")
print("Frecuencia de letras:", aciertos_freq, "/", len(textos_test))
print("Pares de letras:", aciertos_pares, "/", len(textos_test))

if usa_langdetect:
    print("langdetect:", aciertos_langdetect, "/", len(textos_test))
else:
    print("langdetect no está instalado")