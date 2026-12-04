from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "solicitudes_de_credito.csv.gz"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "solicitudes_de_credito.csv"

COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]
TEXT_COLUMNS = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]
OPTIONAL_COLUMNS = ["comuna_ciudadano"]
DATE_FORMATS = ["%d/%m/%Y", "%Y/%m/%d"]


def read_raw_data(input_file):
    """La primera columna es un índice exportado por error y se usa como índice."""
    return pd.read_csv(input_file, sep=";", index_col=0)


def clean_text_columns(data):
    # "MICROEMPRESARIAL", "comidas-rapidas", "fabrica de " -> minúsculas y
    # palabras separadas por un único espacio
    for column in TEXT_COLUMNS:
        data[column] = (
            data[column]
            .str.lower()
            .str.replace(r"[_\-]", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
    return data


def clean_estrato(data):
    # "02" -> 2
    data["estrato"] = data["estrato"].astype(int)
    return data


def clean_comuna(data):
    # "4.0" -> 4, conservando los faltantes originales
    data["comuna_ciudadano"] = data["comuna_ciudadano"].astype("Int64")
    return data


def clean_dates(data):
    # "28/03/2017" y "2017/03/28" -> "2017-03-28"
    values = data["fecha_de_beneficio"].str.strip()
    dates = pd.Series(pd.NaT, index=data.index)
    for date_format in DATE_FORMATS:
        dates = dates.fillna(pd.to_datetime(values, format=date_format, errors="coerce"))
    data["fecha_de_beneficio"] = dates.dt.strftime("%Y-%m-%d")
    return data


def clean_amount(data):
    # "$ 7,800,000.00" -> 7800000
    data["monto_del_credito"] = (
        data["monto_del_credito"]
        .astype(str)
        .str.replace(r"[\$,\s]", "", regex=True)
        .astype(float)
        .round()
        .astype("int64")
    )
    return data


def drop_incomplete_and_duplicated(data):
    # Los duplicados se eliminan después de normalizar, porque dos registros
    # pueden ser iguales aunque estén escritos de formas distintas
    required = [column for column in COLUMNS if column not in OPTIONAL_COLUMNS]
    return data.dropna(subset=required).drop_duplicates().reset_index(drop=True)


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    data = read_raw_data(INPUT_FILE)[COLUMNS]
    data = clean_text_columns(data)
    data = clean_estrato(data)
    data = clean_comuna(data)
    data = clean_dates(data)
    data = clean_amount(data)
    data = drop_incomplete_and_duplicated(data)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(OUTPUT_FILE, sep=";", index=False)
