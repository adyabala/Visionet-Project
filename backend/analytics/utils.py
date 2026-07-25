from typing import Tuple, List
import math

def extract_metric(statement: dict, metric_name: str) -> Tuple[List[str], List[float]]:
    years = []
    values = []

    for year, metrics in statement.items():

        if metric_name not in metrics:
            continue

        value = metrics[metric_name]

        if value is None:
            continue

        try:
            value = float(value)
        except (TypeError, ValueError):
            continue

        if math.isnan(value):
            continue

        if not math.isfinite(value):
            continue

        years.append(str(year)[:4])
        values.append(float(value))

    years.reverse()
    values.reverse()

    return years, values