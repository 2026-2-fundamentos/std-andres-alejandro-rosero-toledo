import csv
import gzip
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"


def read_records():
    """Lee el archivo separado por tabulaciones y retorna una lista de filas."""
    with gzip.open(DATA_FILE, "rt", encoding="utf-8", newline="") as file:
        return [row for row in csv.reader(file, delimiter="\t") if row]


def parse_metrics(text):
    """Convierte "aaa:1,bbb:2" en [("aaa", 1), ("bbb", 2)]."""
    pairs = []
    for item in text.split(","):
        key, value = item.split(":")
        pairs.append((key, int(value)))
    return pairs


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    totals = {}
    for row in read_records():
        metrics_sum = sum(value for _, value in parse_metrics(row[4]))
        totals[row[0]] = totals.get(row[0], 0) + metrics_sum
    return dict(sorted(totals.items()))
