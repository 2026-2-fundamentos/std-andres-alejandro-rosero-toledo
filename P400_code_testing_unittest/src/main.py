"""Calcula la producción total diaria por fábrica a partir de la operación por máquina."""

from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "daily_operations.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "factory_totals.csv"

REQUIRED_COLUMNS = ("factory_id", "machine_id", "daily_units_produced")


def read_daily_operations(input_file):
    """Lee el archivo de operación diaria por máquina."""
    return pd.read_csv(input_file)


def validate_daily_operations(operations):
    """Verifica columnas, valores faltantes, producción no negativa y llave única."""
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(operations.columns))
    if missing_columns:
        raise ValueError(f"Faltan columnas requeridas: {', '.join(missing_columns)}.")

    if operations[list(REQUIRED_COLUMNS)].isna().any().any():
        raise ValueError("Hay valores faltantes en las columnas requeridas.")

    if (operations["daily_units_produced"] < 0).any():
        raise ValueError("La producción diaria no puede ser negativa.")

    if operations.duplicated(subset=["factory_id", "machine_id"]).any():
        raise ValueError("Cada máquina debe aparecer una sola vez por fábrica.")


def compute_factory_totals(operations):
    """Suma la producción de todas las máquinas de cada fábrica."""
    return (
        operations.groupby("factory_id", as_index=False)
        .agg(
            machines=("machine_id", "nunique"),
            total_units_produced=("daily_units_produced", "sum"),
        )
        .sort_values("factory_id")
        .reset_index(drop=True)
    )


def write_factory_totals(factory_totals, output_file):
    """Guarda el resultado creando la carpeta de destino si no existe."""
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    factory_totals.to_csv(output_file, index=False)


def run(input_file, output_file):
    """Ejecuta el flujo completo: lectura, validación, cálculo y escritura."""
    operations = read_daily_operations(input_file)
    validate_daily_operations(operations)
    factory_totals = compute_factory_totals(operations)
    write_factory_totals(factory_totals, output_file)
    return factory_totals


def main():
    run(INPUT_FILE, OUTPUT_FILE)


if __name__ == "__main__":
    main()
