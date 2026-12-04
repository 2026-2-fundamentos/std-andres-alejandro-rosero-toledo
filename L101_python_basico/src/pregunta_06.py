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


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    values = {}
    for row in read_records():
        for key, value in parse_metrics(row[4]):
            values.setdefault(key, []).append(value)
    return [(key, min(items), max(items)) for key, items in sorted(values.items())]
