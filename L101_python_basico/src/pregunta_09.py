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


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    counts = {}
    for row in read_records():
        for key, _ in parse_metrics(row[4]):
            counts[key] = counts.get(key, 0) + 1
    return dict(sorted(counts.items()))
