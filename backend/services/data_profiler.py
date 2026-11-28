
import pandas as pd


def clean_numeric(series):
    """Convert numeric-looking values into actual numbers."""
    cleaned = (
        series.astype(str)
        .str.replace(r"[$₹,]", "", regex=True)
        .str.strip()
    )

    return pd.to_numeric(cleaned, errors="coerce")


def format_number(value):
    value = float(value)

    if value.is_integer():
        return int(value)

    return round(value, 2)


def profile_dataframe(df: pd.DataFrame):

    total_rows = len(df)
    total_columns = len(df.columns)

    column_profiles = []

    for column in df.columns:
        series = df[column]

        column_profiles.append({
            "column": column,
            "data_type": str(series.dtype),
            "missing_values": int(series.isna().sum()),
            "missing_percentage": round(
                float(series.isna().mean() * 100), 2
            ),
            "unique_values": int(series.nunique()),
            "sample_values": [
                str(value) for value in series.dropna().head(3)
            ]
        })

    # Overall numeric statistics
    numeric_summary = {}

    for column in df.columns:

        numeric_series = clean_numeric(df[column])
        valid_values = numeric_series.dropna()

        if len(valid_values) == 0:
            continue

        numeric_summary[column] = {
            "minimum": format_number(valid_values.min()),
            "maximum": format_number(valid_values.max()),
            "average": round(float(valid_values.mean()), 2),
            "sum": format_number(valid_values.sum())
        }

    # Product-wise analysis
    product_analysis = []

    column_map = {
        str(column).lower(): column
        for column in df.columns
    }

    required_columns = {"product", "sales", "profit", "quantity"}

    if required_columns.issubset(column_map):

        product_col = column_map["product"]
        sales_col = column_map["sales"]
        profit_col = column_map["profit"]
        quantity_col = column_map["quantity"]

        working_df = pd.DataFrame({
            "product": df[product_col],
            "sales": clean_numeric(df[sales_col]),
            "profit": clean_numeric(df[profit_col]),
            "quantity": clean_numeric(df[quantity_col])
        })

        grouped = working_df.groupby("product").agg(
            total_sales=("sales", "sum"),
            total_profit=("profit", "sum"),
            total_quantity=("quantity", "sum")
        )

        for product, row in grouped.iterrows():

            product_analysis.append({
                "product": str(product),
                "total_sales": format_number(row["total_sales"]),
                "total_profit": format_number(row["total_profit"]),
                "total_quantity": format_number(row["total_quantity"])
            })

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": column_profiles,
        "numeric_summary": numeric_summary,
        "product_analysis": product_analysis
    }
