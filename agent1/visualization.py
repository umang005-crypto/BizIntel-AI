import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def create_visualization(columns, rows):
    """Select a visualization from SQL result structure."""

    if not columns or not rows:
        return None

    if len(set(columns)) != len(columns):
        return None

    df = pd.DataFrame(rows, columns=columns)

    # Identify numeric metrics.
    numeric_columns = []

    for column in df.columns:

        name = column.lower()

        if name == "id" or name.endswith("_id"):
            continue

        converted = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        non_null = df[column].notna()

        if (
            non_null.any()
            and converted[non_null].notna().all()
            and not pd.api.types.is_bool_dtype(df[column])
        ):
            df[column] = converted
            numeric_columns.append(column)

    # 1. Single-value KPI.
    if (
        len(df) == 1
        and len(columns) == 1
        and len(numeric_columns) == 1
    ):
        column = numeric_columns[0]

        fig = go.Figure(
            go.Indicator(
                mode="number",
                value=float(df[column].iloc[0]),
                title={
                    "text": column.replace("_", " ").title()
                },
                number={"valueformat": ",.2~f"},
            )
        )

        fig.update_layout(height=250)

        return fig

    # Identify non-numeric dimensions.
    dimensions = [
        column for column in df.columns
        if column not in numeric_columns
        and column.lower() != "id"
        and not column.lower().endswith("_id")
    ]

    # 2. Time-series visualization.
    for column in dimensions:

        name = column.lower()

        if not any(
            word in name
            for word in ("date", "month", "week", "year", "time")
        ):
            continue

        parsed = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        if (
            parsed.notna().all()
            and parsed.is_unique
            and numeric_columns
        ):
            metric = numeric_columns[0]

            df[column] = parsed
            df = df.sort_values(column)

            return px.line(
                df,
                x=column,
                y=metric,
                markers=True,
                title=f"{metric.replace('_', ' ').title()} over time",
                template="plotly_white",
            )

    # 3. Category comparison.
    if dimensions and numeric_columns:

        dimension = dimensions[0]
        metric = numeric_columns[0]

        if (
            df[dimension].is_unique
            and df[dimension].notna().all()
            and len(df) <= 30
        ):
            chart_data = df.sort_values(
                metric,
                ascending=True
            )

            return px.bar(
                chart_data,
                x=metric,
                y=dimension,
                orientation="h",
                title=f"{metric.title()} by {dimension.title()}",
                template="plotly_white",
                text_auto=True,
            )

    # 4. Relationship between numeric metrics.
    if len(numeric_columns) >= 2 and len(df) >= 3:

        return px.scatter(
            df,
            x=numeric_columns[0],
            y=numeric_columns[1],
            title="Relationship between numerical metrics",
            template="plotly_white",
        )

    # Unsupported result structure.
    # The original result table remains available.
    return None