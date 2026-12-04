from pathlib import Path

import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    activity_dir = Path(__file__).resolve().parents[1]
    submission_dir = activity_dir / "submission"

    # El archivo usa ";" como separador, coma decimal y marca BOM
    orders = pd.read_csv(
        activity_dir / "data" / "superstore_orders.csv.gz",
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )
    orders["is_loss"] = orders["Profit"] < 0
    orders["loss_amount"] = -orders["Profit"].where(orders["is_loss"], 0.0)

    bands = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    orders["discount_band"] = np.select(
        [
            orders["Discount"] <= 0,
            orders["Discount"] <= 0.05,
            orders["Discount"] <= 0.10,
        ],
        bands[:3],
        default=bands[3],
    )

    def summarize(groups):
        summary = groups.agg(
            lines=("Profit", "size"),
            sales=("Sales", "sum"),
            profit=("Profit", "sum"),
            loss_lines=("is_loss", "sum"),
            lost_profit=("loss_amount", "sum"),
        )
        summary["profit_margin"] = summary["profit"] / summary["sales"]
        summary["loss_line_rate"] = summary["loss_lines"] / summary["lines"]
        return summary

    totals = summarize(orders.assign(total="all").groupby("total"))
    totals.insert(1, "orders", orders["Order ID"].nunique())
    profitability_summary = totals[
        [
            "lines",
            "orders",
            "sales",
            "profit",
            "profit_margin",
            "loss_lines",
            "loss_line_rate",
            "lost_profit",
        ]
    ].reset_index(drop=True)

    discount_summary = (
        summarize(orders.groupby("discount_band"))
        .reindex(bands)
        .rename_axis("discount_band")
        .reset_index()[
            [
                "discount_band",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "loss_line_rate",
                "lost_profit",
            ]
        ]
    )

    segments = summarize(orders.groupby(["Customer Segment", "Product Category"]))
    priority_segments = (
        segments[segments["lines"] >= 100]
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index()[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
    )

    tables = {
        "profitability_summary.csv": profitability_summary,
        "discount_summary.csv": discount_summary,
        "priority_segments.csv": priority_segments,
    }
    submission_dir.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table[table.select_dtypes("number").columns] = table.select_dtypes("number").round(4)
        table.to_csv(submission_dir / name, index=False)

    return profitability_summary, discount_summary, priority_segments
