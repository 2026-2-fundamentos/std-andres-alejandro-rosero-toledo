from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def read_table(name):
    """Lee una tabla separada por tabulaciones de la carpeta data/."""
    return pd.read_csv(DATA_DIR / name, sep="\t")


def pregunta_09():
    """
    Retorne la tabla `data/tbl0.tsv` completa con una columna adicional
    llamada `year`, al final, que contenga el año de la fecha de la columna
    `c3` como un texto de cuatro caracteres.

    Ejemplo del formato de la respuesta:

            c0 c1  c2          c3  year
        0    0  E   1  1999-02-28  1999
        1    1  A   2  1999-10-28  1999
        2    2  B   5  1998-05-02  1998
        ...
    """

    table = read_table("tbl0.tsv")
    table["year"] = table["c3"].str[:4]
    return table
