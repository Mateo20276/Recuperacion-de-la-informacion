import os
import re
import argparse

MIN_LEN = 2
MAX_LEN = 100

TERMINOS_PATH = "terminos.txt"
ESTADISTICAS_PATH = "estadisticas.txt"
FRECUENCIAS_PATH = "frecuencias.txt"

#--------------------------------------------------------------------

def tokenize(text):
    tokens = []

    url_pattern = r'(?:https?|ftp)://[^\s]+|www\.[^\s]+'
    email_pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
    abbrev_pattern = r'\b(?:[A-Za-zÁÉÍÓÚÑáéíóúñ]{1,10}\.)+[A-Za-zÁÉÍÓÚÑáéíóúñ]{0,10}(?=\s|$)'
    number_pattern = r'\b\d+(?:[\.,:/-]\d+)*\b'
    proper_name_pattern = r'\b[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?!\.)(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?!\.))+\b'
    word_pattern = r'\b[A-Za-zÁÉÍÓÚÑáéíóúñ]+\b'

    master_pattern = re.compile(
        f'{url_pattern}|{email_pattern}|{abbrev_pattern}|{proper_name_pattern}|{number_pattern}|{word_pattern}'
    )

    for match in master_pattern.finditer(text):
        token = match.group(0).strip()
        if token:
            tokens.append(token)

    return tokens

#--------------------------------------------------------------------
#--------------------------------------------------------------------

def build_collection(directory):
    info = {}
    num_tokens_collection = 0

    doc_token_counts = []
    doc_term_counts = []

    files = [f for f in os.listdir(directory) if f.endswith(".txt")]
    files.sort(key=lambda x: int(re.findall(r'\d+', x)[0]) if re.findall(r'\d+', x) else x)

    for docid, filename in enumerate(files):
        filepath = os.path.join(directory, filename)

        if not os.path.isfile(filepath):
            continue

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            terms = tokenize(f.read())

        filtered_terms = []
        for term in terms:
            normalized_term = term.lower()

            if len(normalized_term) < MIN_LEN:
                continue

            if MAX_LEN is not None and len(normalized_term) > MAX_LEN:
                continue

            filtered_terms.append(term)
            num_tokens_collection += 1

        freqs_in_doc = {}

        if docid % 100 == 0:
            print("Archivo numero: " + str(docid))

        for term in filtered_terms:
            freqs_in_doc[term] = freqs_in_doc.get(term, 0) + 1

        doc_token_counts.append(len(filtered_terms))
        doc_term_counts.append(len(freqs_in_doc))

        for term, freq in freqs_in_doc.items():
            if term not in info:
                info[term] = {
                    "term": term,
                    "docid": [],
                    "freq": [],
                    "df": 0,
                    "cf": 0
                }

            info[term]["docid"].append(docid)
            info[term]["freq"].append(freq)
            info[term]["df"] += 1
            info[term]["cf"] += freq

    statistics = build_statistics(
        info=info,
        num_documents=len(files),
        num_tokens_collection=num_tokens_collection,
        doc_token_counts=doc_token_counts,
        doc_term_counts=doc_term_counts
    )

    return info, statistics


def build_statistics(info, num_documents, num_tokens_collection, doc_token_counts, doc_term_counts):
    num_terms_collection = len(info)

    avg_tokens_per_doc = (
        sum(doc_token_counts) / len(doc_token_counts) if doc_token_counts else 0
    )
    avg_terms_per_doc = (
        sum(doc_term_counts) / len(doc_term_counts) if doc_term_counts else 0
    )

    total_term_length = sum(len(term) for term in info.keys())
    avg_term_length = (
        total_term_length / num_terms_collection if num_terms_collection > 0 else 0
    )

    if doc_token_counts:
        min_tokens_doc = min(doc_token_counts)
        max_tokens_doc = max(doc_token_counts)
    else:
        min_tokens_doc = 0
        max_tokens_doc = 0

    if doc_term_counts:
        min_terms_doc = min(doc_term_counts)
        max_terms_doc = max(doc_term_counts)
    else:
        min_terms_doc = 0
        max_terms_doc = 0

    terms_cf_eq_1 = sum(1 for term_data in info.values() if term_data["cf"] == 1)

    return {
        "num_documents": num_documents,
        "num_tokens_collection": num_tokens_collection,
        "num_terms_collection": num_terms_collection,
        "avg_tokens_per_doc": avg_tokens_per_doc,
        "avg_terms_per_doc": avg_terms_per_doc,
        "avg_term_length": avg_term_length,
        "min_tokens_doc": min_tokens_doc,
        "min_terms_doc": min_terms_doc,
        "max_tokens_doc": max_tokens_doc,
        "max_terms_doc": max_terms_doc,
        "terms_cf_eq_1": terms_cf_eq_1
    }


def write_terminos(info):
    sorted_terms = sorted(info.keys(), key=lambda term: term.lower())

    with open(TERMINOS_PATH, "w", encoding="utf-8") as f:
        for term in sorted_terms:
            cf = info[term]["cf"]
            df = info[term]["df"]
            f.write(f"{term} {cf} {df}\n")


def write_estadisticas(statistics):
    with open(ESTADISTICAS_PATH, "w", encoding="utf-8") as f:
        f.write(f"{statistics['num_documents']}\n")
        f.write(f"{statistics['num_tokens_collection']} {statistics['num_terms_collection']}\n")
        f.write(f"{statistics['avg_tokens_per_doc']:.2f} {statistics['avg_terms_per_doc']:.2f}\n")
        f.write(f"{statistics['avg_term_length']:.2f}\n")
        f.write(f"{statistics['min_tokens_doc']} {statistics['min_terms_doc']}\n")
        f.write(f"{statistics['max_tokens_doc']} {statistics['max_terms_doc']}\n")
        f.write(f"{statistics['terms_cf_eq_1']}\n")


def write_frecuencias(info):
    terms_by_cf_desc = sorted(
        info.items(),
        key=lambda item: (-item[1]["cf"], item[0].lower())
    )

    terms_by_cf_asc = sorted(
        info.items(),
        key=lambda item: (item[1]["cf"], item[0].lower())
    )

    top_10 = terms_by_cf_desc[:10]
    bottom_10 = terms_by_cf_asc[:10]

    with open(FRECUENCIAS_PATH, "w", encoding="utf-8") as f:
        f.write("10 TERMINOS MAS FRECUENTES\n")
        for term, data in top_10:
            f.write(f"{term} {data['cf']}\n")

        f.write("\n")
        f.write("10 TERMINOS MENOS FRECUENTES\n")
        for term, data in bottom_10:
            f.write(f"{term} {data['cf']}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Indice invertido con archivos de salida hardcodeados"
    )

    parser.add_argument(
        "directory",
        help="Directorio con archivos .txt"
    )

    args = parser.parse_args()

    info, statistics = build_collection(args.directory)

    write_terminos(info)
    write_estadisticas(statistics)
    write_frecuencias(info)

    print("Archivos generados:")
    print("- " + TERMINOS_PATH)
    print("- " + ESTADISTICAS_PATH)
    print("- " + FRECUENCIAS_PATH)


if __name__ == "__main__":
    main()