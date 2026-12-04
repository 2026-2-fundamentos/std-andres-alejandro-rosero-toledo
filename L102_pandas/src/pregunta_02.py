from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_table(name):
    """Lee una tabla separada por tabulaciones de la carpeta data/."""
    return pd.read_csv(DATA_DIR / name, sep="\t")


def pregunta_02():
    """
    ¿Cuántas columnas tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
    como un número entero.

    Ejemplo del formato de la respuesta:

        4
    """

    return read_table("tbl0.tsv").shape[1]
