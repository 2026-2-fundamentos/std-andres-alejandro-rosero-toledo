from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_table(name):
    """Lee una tabla separada por tabulaciones de la carpeta data/."""
    return pd.read_csv(DATA_DIR / name, sep="\t")


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """

    merged = read_table("tbl0.tsv").merge(read_table("tbl2.tsv"), on="c0")
    return merged.groupby("c1")["c5b"].sum().sort_index()
