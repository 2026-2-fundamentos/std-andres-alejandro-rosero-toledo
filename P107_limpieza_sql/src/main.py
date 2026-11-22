import sqlite3
from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
DATABASE_FILE = ACTIVITY_DIR / "temp" / "ventas.db"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"

# Catálogo de proveedores: patrón LIKE (insensible a mayúsculas) -> nombre canónico
SUPPLIER_CATALOG = [
    ("abb colombia%", "ABB Colombia Ltda."),
    ("alpina%", "Alpina Productos Alimenticios"),
    ("amazon web services%", "Amazon Web Services Colombia"),
    ("bancolombia%", "Bancolombia S.A."),
    ("cementos argos%", "Cementos Argos S.A."),
    ("claro%", "Claro Colombia"),
    ("corona%", "Corona S.A.S."),
    ("ecopetrol%", "Ecopetrol S.A."),
    ("google%", "Google Colombia Ltda."),
    ("grupo _xito%", "Grupo Éxito S.A."),
    ("ibm%", "IBM Colombia S.A.S."),
    ("microsoft%", "Microsoft Colombia Inc."),
    ("nutresa%", "Nutresa S.A."),
    ("oracle%", "Oracle Colombia Ltda."),
    ("postob_n%", "Postobon S.A."),
    ("sap%", "SAP Colombia S.A.S."),
    ("schneider%", "Schneider Electric"),
    ("siemens%", "Siemens S.A.S."),
    ("sura%", "Sura S.A."),
    ("telef_nica%", "Telefónica Colombia"),
]

CLEANING_QUERY = """
WITH trimmed AS (
    SELECT
        rowid AS row_id,
        TRIM(supplier_id) AS supplier_id,
        REPLACE(REPLACE(TRIM(supplier), '  ', ' '), '  ', ' ') AS supplier,
        TRIM(country) AS country,
        TRIM(city) AS city,
        TRIM(purchase_date) AS purchase_date,
        TRIM(amount) AS amount,
        REPLACE(TRIM(discount), '%', '') AS discount,
        REPLACE(TRIM(weight), ',', '.') AS weight,
        TRIM(units) AS units,
        REPLACE(REPLACE(TRIM(unit_price), '$', ''), ',', '') AS unit_price,
        LOWER(TRIM(contact_email)) AS contact_email
    FROM raw_sales
),
cleaned AS (
    SELECT
        CAST(t.supplier_id AS INTEGER) AS supplier_id,

        COALESCE(c.supplier, t.supplier) AS supplier,

        CASE
            WHEN UPPER(t.country) IN ('CO', 'COL', 'COLOMBIA') THEN 'COL'
        END AS country,

        CASE
            WHEN t.city LIKE 'bogot%' THEN 'Bogotá'
            WHEN t.city LIKE 'medell%' THEN 'Medellín'
            WHEN t.city LIKE 'sop%' THEN 'Sopó'
            WHEN t.city LIKE 'tenjo' THEN 'Tenjo'
        END AS city,

        -- Formatos: YYYY-MM-DD, YYYY/MM/DD, DD/MM/YYYY (o MM/DD/YYYY si el
        -- segundo campo supera 12), DD.MM.YYYY y DD-MM-YY
        CASE
            WHEN t.purchase_date GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                THEN t.purchase_date
            WHEN t.purchase_date GLOB '[0-9][0-9][0-9][0-9]/[0-9][0-9]/[0-9][0-9]'
                THEN REPLACE(t.purchase_date, '/', '-')
            WHEN t.purchase_date GLOB '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'
                THEN CASE
                    WHEN CAST(SUBSTR(t.purchase_date, 4, 2) AS INTEGER) > 12
                        THEN SUBSTR(t.purchase_date, 7, 4) || '-'
                            || SUBSTR(t.purchase_date, 1, 2) || '-'
                            || SUBSTR(t.purchase_date, 4, 2)
                    ELSE SUBSTR(t.purchase_date, 7, 4) || '-'
                        || SUBSTR(t.purchase_date, 4, 2) || '-'
                        || SUBSTR(t.purchase_date, 1, 2)
                END
            WHEN t.purchase_date GLOB '[0-9][0-9].[0-9][0-9].[0-9][0-9][0-9][0-9]'
                THEN SUBSTR(t.purchase_date, 7, 4) || '-'
                    || SUBSTR(t.purchase_date, 4, 2) || '-'
                    || SUBSTR(t.purchase_date, 1, 2)
            WHEN t.purchase_date GLOB '[0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
                THEN '20' || SUBSTR(t.purchase_date, 7, 2) || '-'
                    || SUBSTR(t.purchase_date, 4, 2) || '-'
                    || SUBSTR(t.purchase_date, 1, 2)
        END AS purchase_date,

        -- "1250.00K" -> 1250000; "COP 1,250,000", "$1,250,000", "1.250.000" -> 1250000
        CASE
            WHEN t.amount LIKE '%K'
                THEN CAST(REPLACE(t.amount, 'K', '') AS REAL) * 1000
            ELSE CAST(
                REPLACE(REPLACE(REPLACE(REPLACE(t.amount, 'COP', ''), '$', ''), ',', ''), '.', '')
                AS REAL
            )
        END AS amount,

        -- Porcentajes ("20%", "20") se llevan a proporción (0.2)
        CASE
            WHEN CAST(t.discount AS REAL) > 1 THEN CAST(t.discount AS REAL) / 100
            ELSE CAST(t.discount AS REAL)
        END AS discount,

        -- Peso normalizado a kilogramos
        ROUND(
            CASE
                WHEN t.weight LIKE '% ton' THEN CAST(t.weight AS REAL) * 1000
                WHEN t.weight LIKE '% kg' THEN CAST(t.weight AS REAL)
                WHEN t.weight LIKE '% g' THEN CAST(t.weight AS REAL) / 1000
                ELSE CAST(t.weight AS REAL)
            END,
            4
        ) AS weight,

        CAST(t.units AS INTEGER) AS units,

        -- "1.250.000.00" -> 1250000.00: se quitan los puntos de miles y se
        -- conservan los dos decimales. El signo negativo es un error de digitación.
        ABS(
            CAST(
                REPLACE(SUBSTR(t.unit_price, 1, LENGTH(t.unit_price) - 3), '.', '')
                || SUBSTR(t.unit_price, -3)
                AS REAL
            )
        ) AS unit_price,

        CASE
            WHEN t.contact_email LIKE '%_@_%' THEN t.contact_email
        END AS contact_email,

        t.row_id
    FROM trimmed AS t
    LEFT JOIN supplier_catalog AS c
        ON t.supplier LIKE c.pattern
)
SELECT
    supplier_id,
    supplier,
    country,
    city,
    purchase_date,
    amount,
    discount,
    weight,
    units,
    unit_price,
    contact_email
FROM cleaned
GROUP BY
    supplier_id, supplier, country, city, purchase_date, amount,
    discount, weight, units, unit_price, contact_email
ORDER BY MIN(row_id)
"""


def clean_column_names(df):
    # ' Supplier ID ' -> "supplier_id", 'Purchase Date' -> "purchase_date"
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df


def load_raw_sales(connection):
    # Se carga todo como texto para que las reglas de limpieza vivan en SQL
    df = pd.read_csv(INPUT_FILE, dtype=str)
    df = clean_column_names(df)
    df.to_sql("raw_sales", connection, if_exists="replace", index=False)


def load_supplier_catalog(connection):
    connection.execute("DROP TABLE IF EXISTS supplier_catalog")
    connection.execute("CREATE TABLE supplier_catalog (pattern TEXT, supplier TEXT)")
    connection.executemany(
        "INSERT INTO supplier_catalog (pattern, supplier) VALUES (?, ?)",
        SUPPLIER_CATALOG,
    )
    connection.commit()


def clean_sales(connection):
    # Aplica las reglas de limpieza y elimina registros duplicados
    df = pd.read_sql_query(CLEANING_QUERY, connection)
    df["units"] = df["units"].astype("Int64")
    return df


def main():
    DATABASE_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DATABASE_FILE) as connection:
        load_raw_sales(connection)
        load_supplier_catalog(connection)
        df = clean_sales(connection)

    df.to_csv(OUTPUT_FILE, index=False)


if __name__ == "__main__":
    main()
