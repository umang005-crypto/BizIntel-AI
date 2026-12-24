from decimal import Decimal, InvalidOperation


def to_number(value):
    """Convert valid numeric values without losing decimal precision."""

    if value is None or isinstance(value, bool):
        return None

    try:
        number = Decimal(str(value))
        return number if number.is_finite() else None

    except (InvalidOperation, ValueError, TypeError):
        return None


def analyze_results(columns, rows, additive_metrics=()):
    """
    Generate deterministic statistics from approved SQL results.

    Only explicitly identified additive metrics are summed.
    """

    summary = {
        "row_count": len(rows),
        "column_count": len(columns),
        "columns": list(columns),
        "metrics": [],
    }

    if not rows or not columns:
        return summary

    additive_metrics = {
        name.lower() for name in additive_metrics
    }

    for index, column in enumerate(columns):

        # Do not treat identifiers as business metrics.
        name = column.lower()

        if name == "id" or name.endswith("_id"):
            continue

        values = [
            to_number(row[index])
            for row in rows
        ]

        valid_values = [
            value for value in values
            if value is not None
        ]

        if not valid_values:
            continue

        # Skip mixed numeric and non-numeric columns.
        if any(
            row[index] is not None and value is None
            for row, value in zip(rows, values)
        ):
            continue

        metric = {
            "name": column,
            "valid_count": len(valid_values),
            "missing_count": len(rows) - len(valid_values),
            "minimum": str(min(valid_values)),
            "maximum": str(max(valid_values)),
            "mean_of_returned_values": str(
                sum(valid_values) / len(valid_values)
            ),
        }

        if len(rows) == 1:
            metric["value"] = str(valid_values[0])

        # Sum only metrics known to be additive.
        if name in additive_metrics:

            total = sum(valid_values)
            metric["total"] = str(total)

            # Calculate contribution only for
            # non-negative values with a positive total.
            if total > 0 and all(
                value >= 0 for value in valid_values
            ):
                metric["largest_value_share_pct"] = str(
                    round(max(valid_values) / total * 100, 2)
                )

        summary["metrics"].append(metric)

    return summary