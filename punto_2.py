import os
import re
import argparse

MIN_LEN = 2
MAX_LEN = 23

#--------------------------------------------------------------------

def load_stopwords(filepath):
    stopwords = set()

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip().lower()
            if line:
                stopwords.update(tokenize(line))

    return stopwords


def tokenize(text):
    return re.findall(r"[a-z]+", text.lower())

#--------------------------------------------------------------------
#--------------------------------------------------------------------

def build_terms(directory, stopwords=None):
    info = {}
    files = [f for f in os.listdir(directory) if f.endswith(".txt")]

    num_docs = 0
    total_tokens = 0
    total_terms = 0
    total_term_length = 0

    shortest_doc_tokens = None
    shortest_doc_terms = None
    longest_doc_tokens = None
    longest_doc_terms = None

    for docid, filename in enumerate(files):
        filepath = os.path.join(directory, filename)

        if not os.path.isfile(filepath):
            continue

        if docid % 100 == 0:
            print("Archivo numero: " + str(docid))

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            terms = tokenize(f.read())

        filtered_terms = []
        for term in terms:
            if len(term) < MIN_LEN:
                continue

            if MAX_LEN is not None and len(term) > MAX_LEN:
                continue

            if stopwords and term in stopwords:
                continue

            filtered_terms.append(term)
            total_term_length += len(term)

        freqs_in_doc = {}
        for term in filtered_terms:
            freqs_in_doc[term] = freqs_in_doc.get(term, 0) + 1

        doc_tokens = len(filtered_terms)
        doc_terms = len(freqs_in_doc)

        total_tokens += doc_tokens
        total_terms += doc_terms
        num_docs += 1

        if shortest_doc_tokens is None or doc_tokens < shortest_doc_tokens:
            shortest_doc_tokens = doc_tokens
            shortest_doc_terms = doc_terms

        if longest_doc_tokens is None or doc_tokens > longest_doc_tokens:
            longest_doc_tokens = doc_tokens
            longest_doc_terms = doc_terms

        for term, freq in freqs_in_doc.items():
            if term not in info:
                info[term] = {
                    "cf": 0,
                    "df": 0
                }

            info[term]["cf"] += freq
            info[term]["df"] += 1

    terms_once = 0
    for term in info:
        if info[term]["cf"] == 1:
            terms_once += 1

    stats = {
        "num_docs": num_docs,
        "total_tokens": total_tokens,
        "total_terms": total_terms,
        "avg_tokens_per_doc": (float(total_tokens) / num_docs) if num_docs > 0 else 0,
        "avg_terms_per_doc": (float(total_terms) / num_docs) if num_docs > 0 else 0,
        "avg_term_length": (float(total_term_length) / total_tokens) if total_tokens > 0 else 0,
        "shortest_doc_tokens": shortest_doc_tokens if shortest_doc_tokens is not None else 0,
        "shortest_doc_terms": shortest_doc_terms if shortest_doc_terms is not None else 0,
        "longest_doc_tokens": longest_doc_tokens if longest_doc_tokens is not None else 0,
        "longest_doc_terms": longest_doc_terms if longest_doc_terms is not None else 0,
        "terms_once": terms_once
    }

    return info, stats

#--------------------------------------------------------------------

def write_terms_file(info):
    with open("terminos.txt", "w", encoding="utf-8") as f:
        for term in sorted(info.keys()):
            cf = info[term]["cf"]
            df = info[term]["df"]
            f.write(term + " " + str(cf) + " " + str(df) + "\n")


def write_statistics_file(stats):
    with open("estadisticas.txt", "w", encoding="utf-8") as f:
        f.write("documentos " + str(stats["num_docs"]) + "\n")
        f.write("tokens " + str(stats["total_tokens"]) + " terminos " + str(stats["total_terms"]) + "\n")
        f.write("promedio_tokens_doc " + str(stats["avg_tokens_per_doc"]) + "\n")
        f.write("promedio_terminos_doc " + str(stats["avg_terms_per_doc"]) + "\n")
        f.write("largo_promedio_termino " + str(stats["avg_term_length"]) + "\n")
        f.write(
            "documento_mas_corto "
            + str(stats["shortest_doc_tokens"])
            + " "
            + str(stats["shortest_doc_terms"])
            + "\n"
        )
        f.write(
            "documento_mas_largo "
            + str(stats["longest_doc_tokens"])
            + " "
            + str(stats["longest_doc_terms"])
            + "\n"
        )
        f.write("terminos_con_cf_1 " + str(stats["terms_once"]) + "\n")


def write_frequencies_file(info):
    items = [(term, values["cf"]) for term, values in info.items()]

    most_frequent = sorted(items, key=lambda x: (-x[1], x[0]))[:10]
    least_frequent = sorted(items, key=lambda x: (x[1], x[0]))[:10]

    with open("frecuencias.txt", "w", encoding="utf-8") as f:
        f.write("10_TERMINOS_MAS_FRECUENTES\n")
        for term, cf in most_frequent:
            f.write(term + " " + str(cf) + "\n")

        f.write("\n10_TERMINOS_MENOS_FRECUENTES\n")
        for term, cf in least_frequent:
            f.write(term + " " + str(cf) + "\n")

#--------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Analisis lexico sobre coleccion de documentos"
    )

    parser.add_argument(
        "directory",
        help="Directorio donde se encuentran los documentos"
    )

    parser.add_argument(
        "--stopwords",
        help="Archivo con palabras vacias",
        default=None
    )

    args = parser.parse_args()

    stopwords = None
    if args.stopwords:
        stopwords = load_stopwords(args.stopwords)

    info, stats = build_terms(
        args.directory,
        stopwords=stopwords
    )

    write_terms_file(info)
    write_statistics_file(stats)
    write_frequencies_file(info)

    print("Archivo generado en: terminos.txt")
    print("Archivo generado en: estadisticas.txt")
    print("Archivo generado en: frecuencias.txt")


if __name__ == "__main__":
    main()