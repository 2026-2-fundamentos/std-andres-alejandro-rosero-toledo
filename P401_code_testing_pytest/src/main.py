"""Calcula las horas y millas totales de los conductores certificados."""

from pathlib import Path

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
DRIVERS_FILE = ACTIVITY_DIR / "data" / "drivers.csv"
TIMESHEET_FILE = ACTIVITY_DIR / "data" / "timesheet.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "certified_driver_totals.csv"

DRIVER_COLUMNS = ("driverId", "name", "certified")
TIMESHEET_COLUMNS = ("driverId", "week", "hours-logged", "miles-logged")


def validate_columns(data, required_columns, table_name):
    """Falla con un mensaje claro si faltan columnas requeridas."""
    missing_columns = sorted(set(required_columns) - set(data.columns))
    if missing_columns:
        raise ValueError(
            f"Faltan columnas en {table_name}: {', '.join(missing_columns)}."
        )


def read_drivers(drivers_file):
    """Lee solo las columnas necesarias; ssn y location son datos sensibles."""
    drivers = pd.read_csv(drivers_file)
    validate_columns(drivers, DRIVER_COLUMNS, "drivers")
    if not drivers["driverId"].is_unique:
        raise ValueError("El identificador de conductor está duplicado.")
    return drivers[list(DRIVER_COLUMNS)]


def read_timesheet(timesheet_file):
    """Lee la bitácora semanal y verifica que no tenga valores negativos."""
    timesheet = pd.read_csv(timesheet_file)
    validate_columns(timesheet, TIMESHEET_COLUMNS, "timesheet")
    if (timesheet[["hours-logged", "miles-logged"]] < 0).any().any():
        raise ValueError("Las horas y millas registradas no pueden ser negativas.")
    return timesheet[list(TIMESHEET_COLUMNS)]


def select_certified_drivers(drivers):
    """Conserva los conductores certificados (certified == 'Y')."""
    certified = drivers["certified"].astype(str).str.strip().str.upper().eq("Y")
    return drivers.loc[certified, ["driverId", "name"]]


def compute_certified_driver_totals(drivers, timesheet):
    """Suma horas y millas por conductor certificado."""
    certified_drivers = select_certified_drivers(drivers)
    totals = timesheet.groupby("driverId", as_index=False)[
        ["hours-logged", "miles-logged"]
    ].sum()
    return (
        totals.merge(certified_drivers, on="driverId", how="inner", validate="one_to_one")
        .sort_values("driverId")
        .reset_index(drop=True)
    )


def write_totals(totals, output_file):
    """Guarda el resultado creando la carpeta de destino si no existe."""
    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    totals.to_csv(output_file, index=False)


def run(drivers_file, timesheet_file, output_file):
    """Ejecuta el flujo completo: lectura, validación, cálculo y escritura."""
    drivers = read_drivers(drivers_file)
    timesheet = read_timesheet(timesheet_file)
    totals = compute_certified_driver_totals(drivers, timesheet)
    write_totals(totals, output_file)
    return totals


def main():
    run(DRIVERS_FILE, TIMESHEET_FILE, OUTPUT_FILE)


if __name__ == "__main__":
    main()
