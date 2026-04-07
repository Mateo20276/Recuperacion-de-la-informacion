import os
import re
import json
import argparse

#--------------------------------------------------------------------
#--------------------------------------------------------------------

def build_collection(directory):
    info = {}
    num_tokens = 0

    files = [f for f in os.listdir(directory) if f.endswith(".txt")]
    files.sort(key=lambda x: int(re.findall(r'\d+', x)[0]))

    for docid, filename in enumerate(files):
        filepath = os.path.join(directory, filename)

        if not os.path.isfile(filepath):
            continue

        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            # solo letras a-z en minúscula
            terms = re.findall(r"[a-z]+", f.read().lower())
            num_tokens += len(terms)

        freqs_in_doc = {}

        if docid % 100 == 0:
            print("Archivo numero: " + str(docid))

        for term in terms:
            freqs_in_doc[term] = freqs_in_doc.get(term, 0) + 1

        for term, freq in freqs_in_doc.items():
            if term not in info:
                info[term] = {
                    "term": term,
                    "docid": [],
                    "freq": [],
                    "df": 0
                }

            info[term]["docid"].append(docid)
            info[term]["freq"].append(freq)
            info[term]["df"] += 1

    data = []

    # ordenar por df (de menor a mayor)
    terms_sorted = sorted(
        info.keys(),
        key=lambda term: info[term]["df"]
    )

    for term in terms_sorted:
        postings = sorted(
            zip(info[term]["docid"], info[term]["freq"]),
            key=lambda x: x[0]
        )

        data.append({
            "term": term,
            "docid": [docid for docid, _ in postings],
            "freq": [freq for _, freq in postings],
            "df": len(postings)
        })

    return {
        "data": data,
        "statistics": {
            "N": len(files),
            "num_terms": len(info),
            "num_tokens": num_tokens
        }
    }

#--------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Genera un índice invertido en JSON"
    )

    parser.add_argument(
        "directory",
        help="Directorio con archivos .txt"
    )

    parser.add_argument(
        "-o",
        "--output",
        default="collection_data.json",
        help="Archivo JSON de salida"
    )

    args = parser.parse_args()

    result = build_collection(args.directory)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print("JSON generado en: " + args.output)


if __name__ == "__main__":
    main()