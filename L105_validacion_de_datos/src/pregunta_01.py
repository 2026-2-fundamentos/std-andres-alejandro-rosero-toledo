import json
import re
from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv.gz"
REPORT_FILE = ACTIVITY_DIR / "submission" / "data_quality_report.json"

REQUIRED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]
MISSING_MARKERS = {"", "N/A"}
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_raw_data(input_file):
    """Lee todo como texto, sin convertir marcadores en NaN ni recortar espacios."""
    return pd.read_csv(input_file, dtype=str, keep_default_na=False, encoding="utf-8")


def normalize_column_names(columns):
    """Minúsculas, sin BOM ni espacios externos y con "_" en los internos."""
    return (
        columns.str.replace("﻿", "", regex=False)
        .str.strip()
        .str.lower()
        .str.replace(r"\s+", "_", regex=True)
    )


def is_missing(series):
    return series.str.strip().isin(MISSING_MARKERS)


def count_invalid_emails(emails):
    present = emails[~is_missing(emails)]
    return int((~present.str.strip().str.match(EMAIL_PATTERN)).sum())


def count_invalid_units(units):
    """Cuenta valores numéricos que no son enteros positivos (ignora faltantes)."""
    numeric = pd.to_numeric(units[~is_missing(units)], errors="coerce").dropna()
    return int(((numeric <= 0) | (numeric % 1 != 0)).sum())


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    data = read_raw_data(INPUT_FILE)
    data.columns = normalize_column_names(data.columns)

    report = {
        "row_count": int(len(data)),
        "column_count": int(data.shape[1]),
        "missing_required_columns": sorted(set(REQUIRED_COLUMNS) - set(data.columns)),
        "unexpected_columns": sorted(set(data.columns) - set(REQUIRED_COLUMNS)),
        "duplicate_row_count": int(data.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            data["supplier_id"].duplicated(keep=False).sum()
        ),
        "missing_value_count_by_column": {
            column: int(is_missing(data[column]).sum()) for column in data.columns
        },
        "invalid_email_count": count_invalid_emails(data["contact_email"]),
        "invalid_unit_count": count_invalid_units(data["units"]),
        "country_values": sorted(data["country"].unique().tolist()),
    }

    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report
