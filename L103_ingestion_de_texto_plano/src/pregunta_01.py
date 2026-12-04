import re
from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
REPORT_FILE = ACTIVITY_DIR / "data" / "clusters_report.txt"

# Línea que abre un clúster: número, cantidad, porcentaje ("15,9 %") y el inicio
# de la lista de palabras clave
CLUSTER_START = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s+(.*)$")


def read_report_lines(report_file):
    """Lee el reporte y descarta el encabezado, que termina en la línea de guiones."""
    lines = Path(report_file).read_text(encoding="utf-8").splitlines()
    separator = next(i for i, line in enumerate(lines) if line.startswith("---"))
    return lines[separator + 1 :]


def group_clusters(lines):
    """Agrupa cada clúster con sus líneas de continuación de palabras clave."""
    clusters = []
    for line in lines:
        match = CLUSTER_START.match(line)
        if match:
            number, count, percentage, keywords = match.groups()
            clusters.append(
                {
                    "cluster": int(number),
                    "cantidad_de_palabras_clave": int(count),
                    "porcentaje_de_palabras_clave": float(percentage.replace(",", ".")),
                    "keyword_lines": [keywords],
                }
            )
        elif line.strip() and clusters:
            clusters[-1]["keyword_lines"].append(line)
    return clusters


def normalize_keywords(keyword_lines):
    """Une las líneas, colapsa espacios y separa las palabras clave con ", "."""
    text = re.sub(r"\s+", " ", " ".join(keyword_lines)).strip().rstrip(".")
    keywords = [keyword.strip() for keyword in text.split(",") if keyword.strip()]
    return ", ".join(keywords)


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    clusters = group_clusters(read_report_lines(REPORT_FILE))
    for cluster in clusters:
        cluster["principales_palabras_clave"] = normalize_keywords(
            cluster.pop("keyword_lines")
        )
    return pd.DataFrame(
        clusters,
        columns=[
            "cluster",
            "cantidad_de_palabras_clave",
            "porcentaje_de_palabras_clave",
            "principales_palabras_clave",
        ],
    )
