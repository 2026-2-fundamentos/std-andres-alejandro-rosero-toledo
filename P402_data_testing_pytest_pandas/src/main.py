"""Valida la calidad de las exportaciones de producción por máquina."""

import json
from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ACTIVITY_DIR / "data"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "validation_report.json"

PRIMARY_FILE = "machine_throughput_export.csv"
EXPECTED_COLUMNS = ["factory_id", "machine_id", "daily_units_produced", "factory_date"]
KEY_COLUMNS = ["factory_id", "machine_id", "factory_date"]
INTEGER_COLUMNS = ["factory_id", "machine_id", "daily_units_produced"]


def check_schema(data):
    """Las columnas deben ser exactamente las esperadas y en el mismo orden."""
    missing = [column for column in EXPECTED_COLUMNS if column not in data.columns]
    unexpected = [column for column in data.columns if column not in EXPECTED_COLUMNS]
    errors = []
    if missing:
        errors.append(f"Faltan columnas: {', '.join(missing)}.")
    if unexpected:
        errors.append(f"Columnas inesperadas: {', '.join(unexpected)}.")
    if not errors and list(data.columns) != EXPECTED_COLUMNS:
        errors.append("Las columnas no están en el orden esperado.")
    return errors


def check_not_null(data):
    """Ninguna columna esperada puede tener valores faltantes."""
    null_counts = data[EXPECTED_COLUMNS].isna().sum()
    return [
        f"La columna {column} tiene {count} valores faltantes."
        for column, count in null_counts.items()
        if count > 0
    ]


def check_integer_columns(data):
    """Los identificadores y la producción deben ser números enteros."""
    errors = []
    for column in INTEGER_COLUMNS:
        values = pd.to_numeric(data[column], errors="coerce")
        invalid = values.isna() | (values % 1 != 0)
        if invalid.any():
            errors.append(f"La columna {column} tiene {int(invalid.sum())} valores no enteros.")
    return errors


def check_non_negative_production(data):
    """La producción diaria no puede ser negativa."""
    values = pd.to_numeric(data["daily_units_produced"], errors="coerce")
    negatives = int((values < 0).sum())
    if negatives:
        return [f"daily_units_produced tiene {negatives} valores negativos."]
    return []


def check_dates(data):
    """Las fechas deben tener formato ISO YYYY-MM-DD y ser fechas reales."""
    dates = pd.to_datetime(data["factory_date"], format="%Y-%m-%d", errors="coerce")
    invalid = int(dates.isna().sum())
    if invalid:
        return [f"factory_date tiene {invalid} fechas inválidas."]
    return []


def check_unique_key(data):
    """Cada máquina reporta una sola vez por fábrica y fecha."""
    duplicates = int(data.duplicated(subset=KEY_COLUMNS).sum())
    if duplicates:
        return [f"Hay {duplicates} registros duplicados para {', '.join(KEY_COLUMNS)}."]
    return []


def validate(data):
    """Aplica todas las reglas y retorna los errores agrupados por regla."""
    schema_errors = check_schema(data)
    if schema_errors:
        # Sin el esquema esperado, las demás reglas no pueden evaluarse
        return {"schema": schema_errors}

    checks = {
        "schema": schema_errors,
        "not_null": check_not_null(data),
        "integer_columns": check_integer_columns(data),
        "non_negative_production": check_non_negative_production(data),
        "dates": check_dates(data),
        "unique_key": check_unique_key(data),
    }
    return checks


def validate_file(path):
    """Valida un archivo CSV y resume el resultado."""
    data = pd.read_csv(path)
    checks = validate(data)
    errors = [error for rule_errors in checks.values() for error in rule_errors]
    return {
        "file": Path(path).name,
        "rows": int(len(data)),
        "columns": list(data.columns),
        "is_valid": not errors,
        "failed_rules": [rule for rule, rule_errors in checks.items() if rule_errors],
        "errors": errors,
    }


def build_report(data_dir):
    """Valida la exportación principal y los casos de control inválidos."""
    files = sorted(Path(data_dir).glob("*.csv"))
    results = [validate_file(path) for path in files]
    primary = next(result for result in results if result["file"] == PRIMARY_FILE)
    controls = [result for result in results if result["file"] != PRIMARY_FILE]
    return {
        "primary_file": PRIMARY_FILE,
        "primary_file_is_valid": primary["is_valid"],
        "expected_columns": EXPECTED_COLUMNS,
        "key_columns": KEY_COLUMNS,
        "rules": [
            "schema",
            "not_null",
            "integer_columns",
            "non_negative_production",
            "dates",
            "unique_key",
        ],
        # Cada archivo de control debe ser rechazado; si alguno pasa, las reglas
        # no están detectando el problema que ese archivo representa
        "all_controls_rejected": all(not result["is_valid"] for result in controls),
        "files": results,
    }


def write_report(report, output_file):
    """Guarda el reporte en JSON creando la carpeta de destino si no existe."""
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)


def main():
    report = build_report(DATA_DIR)
    write_report(report, OUTPUT_FILE)


if __name__ == "__main__":
    main()
