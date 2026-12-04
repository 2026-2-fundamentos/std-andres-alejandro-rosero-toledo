import csv
import gzip
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"


def read_records():
    """Lee el archivo separado por tabulaciones y retorna una lista de filas."""
    with gzip.open(DATA_FILE, "rt", encoding="utf-8", newline="") as file:
        return [row for row in csv.reader(file, delimiter="\t") if row]


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """

    counts = {}
    for row in read_records():
        counts[row[0]] = counts.get(row[0], 0) + 1
    return sorted(counts.items())
