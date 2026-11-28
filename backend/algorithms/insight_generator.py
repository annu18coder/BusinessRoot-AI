
import pandas as pd


def find_column(df, possible_names):
    column_map = {
        str(col).lower().strip(): col
        for col in df.columns
    }

    for name in possible_names:
        if name.lower().strip() in column_map:
            return column_map[name.lower().strip()]

    return None


def get_metric_column(df, metric):
    aliases = {
        "profit": ["profit", "total_profit"],
        "sales": ["sales", "revenue", "total_sales"],
        "quantity": ["quantity", "units_sold"]
    }

    return find_column(df, aliases.get(metric, [metric]))


def descriptive_statistics(df):
    numeric_df = df.select_dtypes(include="number")

    results = {}

    for column in numeric_df.columns:
        series = numeric_df[column].dropna()

        if series.empty:
            continue

        results[column] = {
            "count": int(series.count()),
            "sum": round(float(series.sum()), 2),
            "average": round(float(series.mean()), 2),
            "minimum": round(float(series.min()), 2),
            "maximum": round(float(series.max()), 2),
            "median": round(float(series.median()), 2)
        }

    return results


def ranking_analysis(df, metric):
    metric_column = get_metric_column(df, metric)
    product_column = find_column(
        df, ["product", "category", "segment"]
    )

    if metric_column is None or product_column is None:
        return []

    result = (
        df.groupby(product_column)[metric_column]
        .sum()
        .sort_values(ascending=False)
    )

    return [
        {
            "category": str(category),
            "value": round(float(value), 2)
        }
        for category, value in result.items()
    ]


def comparison_analysis(df, metric):
    return ranking_analysis(df, metric)


def correlation_analysis(df):
    numeric_df = df.select_dtypes(include="number")

    if len(numeric_df.columns) < 2:
        return []

    correlation_matrix = numeric_df.corr(numeric_only=True)
    results = []

    for column in correlation_matrix.columns:
        for other in correlation_matrix.columns:
            if column >= other:
                continue

            value = correlation_matrix.loc[column, other]

            if pd.isna(value):
                continue

            results.append({
                "first_metric": str(column),
                "second_metric": str(other),
                "correlation": round(float(value), 4)
            })

    return results


def anomaly_detection(df):
    results = {}

    for column in df.select_dtypes(include="number").columns:
        series = df[column].dropna()

        if len(series) < 4:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        outliers = series[
            (series < lower) | (series > upper)
        ]

        results[column] = {
            "outlier_count": int(len(outliers)),
            "outlier_values": [
                round(float(value), 2)
                for value in outliers.tolist()
            ],
            "lower_bound": round(float(lower), 2),
            "upper_bound": round(float(upper), 2)
        }

    return results


def trend_analysis(df, metric):
    date_column = find_column(
        df, ["order_date", "date", "transaction_date"]
    )
    metric_column = get_metric_column(df, metric)

    if date_column is None or metric_column is None:
        return {
            "status": "unavailable",
            "reason": "Date or metric column not found."
        }

    working_df = df.copy()

    working_df[date_column] = pd.to_datetime(
        working_df[date_column],
        errors="coerce"
    )

    working_df = working_df.dropna(
        subset=[date_column, metric_column]
    )

    if working_df.empty:
        return {
            "status": "unavailable",
            "reason": "No valid date records."
        }

    working_df["month"] = (
        working_df[date_column].dt.to_period("M").astype(str)
    )

    monthly = (
        working_df.groupby("month")[metric_column]
        .sum()
        .sort_index()
    )

    return {
        "status": "success",
        "monthly_values": {
            str(month): round(float(value), 2)
            for month, value in monthly.items()
        }
    }


def root_cause_investigation(df, metric):
    return {
        "segment_comparison": ranking_analysis(df, metric),
        "correlations": correlation_analysis(df)
    }


def run_insight_generator(df, classification, selected_analyses):

    metric = classification.get("primary_metric") or "profit"

    results = {}

    for analysis in selected_analyses:

        if analysis == "descriptive_statistics":
            results[analysis] = descriptive_statistics(df)

        elif analysis == "ranking":
            results[analysis] = ranking_analysis(df, metric)

        elif analysis == "comparison":
            results[analysis] = comparison_analysis(df, metric)

        elif analysis == "correlation":
            results[analysis] = correlation_analysis(df)

        elif analysis == "anomaly_detection":
            results[analysis] = anomaly_detection(df)

        elif analysis == "trend_analysis":
            results[analysis] = trend_analysis(df, metric)

        elif analysis == "root_cause_investigation":
            results[analysis] = root_cause_investigation(
                df, metric
            )

        elif analysis == "metric_analysis":
            column = get_metric_column(df, metric)

            if column is not None:
                results[analysis] = descriptive_statistics(
                    df[[column]]
                )

    return {
        "agent": "Statistical Insight Generator",
        "status": "success",
        "primary_metric": metric,
        "executed_analyses": list(results.keys()),
        "results": results
    }
