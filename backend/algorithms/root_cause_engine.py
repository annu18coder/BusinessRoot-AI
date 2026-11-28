
import pandas as pd


def find_column(df, possible_names):
    """Find a column using case-insensitive matching."""
    column_map = {
        str(col).lower().strip(): col
        for col in df.columns
    }

    for name in possible_names:
        if name.lower().strip() in column_map:
            return column_map[name.lower().strip()]

    return None


def investigate_segments(df, metric_column):
    """Compare metric performance across business segments."""
    segment_columns = [
        "product", "category", "segment",
        "region", "city", "customer"
    ]

    findings = []

    for name in segment_columns:
        column = find_column(df, [name])

        if column is None:
            continue

        grouped = (
            df.groupby(column)[metric_column]
            .agg(["sum", "mean", "count"])
            .reset_index()
            .sort_values("sum")
        )

        if len(grouped) < 2:
            continue

        worst = grouped.iloc[0]
        best = grouped.iloc[-1]

        findings.append({
            "factor": str(column),
            "type": "segment_comparison",
            "lowest_performing_segment": str(worst[column]),
            "lowest_metric_value": round(float(worst["sum"]), 2),
            "highest_performing_segment": str(best[column]),
            "highest_metric_value": round(float(best["sum"]), 2),
            "evidence": (
                f"{best[column]} has the highest total "
                f"{metric_column}, while {worst[column]} has "
                f"the lowest."
            )
        })

    return findings



def investigate_correlations(df, metric_column):
    """Find meaningful numeric factors associated with the target metric."""

    numeric_df = df.select_dtypes(include="number")

    if metric_column not in numeric_df.columns:
        return []

    # Exclude identifier columns
    identifier_names = [
        "id", "order_id", "customer_id",
        "product_id", "row_id", "index"
    ]

    excluded_columns = [
        column for column in numeric_df.columns
        if column.lower().strip() in identifier_names
        or column.lower().strip().endswith("_id")
    ]

    numeric_df = numeric_df.drop(
        columns=excluded_columns,
        errors="ignore"
    )

    if metric_column not in numeric_df.columns:
        return []

    correlations = numeric_df.corr()[metric_column]
    findings = []

    for column, value in correlations.items():

        if column == metric_column or pd.isna(value):
            continue

        if abs(value) < 0.30:
            continue

        relationship = "positive" if value > 0 else "negative"

        findings.append({
            "factor": str(column),
            "type": "correlation",
            "correlation": round(float(value), 3),
            "relationship": relationship,
            "evidence": (
                f"{column} has a {relationship} association "
                f"with {metric_column}."
            ),
            "warning": "Correlation does not prove causation."
        })

    findings.sort(
        key=lambda item: abs(item["correlation"]),
        reverse=True
    )

    return findings



def investigate_time_changes(df, metric_column):
    """Identify significant changes across months when dates exist."""
    date_column = find_column(
        df,
        ["order_date", "date", "order date", "transaction_date"]
    )

    if date_column is None:
        return []

    working_df = df.copy()
    working_df[date_column] = pd.to_datetime(
        working_df[date_column],
        errors="coerce"
    )

    working_df = working_df.dropna(
        subset=[date_column, metric_column]
    )

    if working_df.empty:
        return []

    working_df["month"] = (
        working_df[date_column].dt.to_period("M").astype(str)
    )

    monthly = (
        working_df.groupby("month")[metric_column]
        .sum()
        .sort_index()
    )

    if len(monthly) < 2:
        return []

    changes = monthly.diff().dropna()

    if changes.empty:
        return []

    worst_month = changes.idxmin()
    change_value = float(changes.loc[worst_month])

    previous_value = float(monthly.shift(1).loc[worst_month])

    percentage_change = None

    if previous_value != 0:
        percentage_change = round(
            (change_value / abs(previous_value)) * 100, 2
        )

    return [{
        "factor": "monthly_performance",
        "type": "time_change",
        "month": worst_month,
        "absolute_change": round(change_value, 2),
        "percentage_change": percentage_change,
        "evidence": (
            f"The largest month-to-month decline occurred in "
            f"{worst_month}."
            if change_value < 0
            else f"The smallest month-to-month change occurred in "
                 f"{worst_month}, but it was not a decline."
        )
    }]


def rank_root_causes(findings):
    """Rank investigation findings by strength of available evidence."""
    for finding in findings:
        if finding["type"] == "correlation":
            score = abs(finding["correlation"]) * 100

        elif finding["type"] == "segment_comparison":
            score = 70

        elif finding["type"] == "time_change":
            score = (
                80 if finding["absolute_change"] < 0 else 40
            )

        else:
            score = 0

        finding["evidence_score"] = round(score, 2)

    return sorted(
        findings,
        key=lambda item: item["evidence_score"],
        reverse=True
    )


def run_root_cause_engine(df, metric="profit"):
    """Run the complete root cause investigation pipeline."""
    if df is None or df.empty:
        return {
            "agent": "Root Cause Engine",
            "status": "error",
            "message": "Dataset is empty."
        }

    metric_aliases = {
        "profit": ["profit", "total_profit"],
        "sales": ["sales", "revenue", "total_sales"],
        "quantity": ["quantity", "units_sold"]
    }

    possible_names = metric_aliases.get(
        metric.lower(),
        [metric]
    )

    metric_column = find_column(df, possible_names)

    if metric_column is None:
        return {
            "agent": "Root Cause Engine",
            "status": "error",
            "message": f"Metric column '{metric}' was not found."
        }

    working_df = df.copy()
    working_df[metric_column] = pd.to_numeric(
        working_df[metric_column],
        errors="coerce"
    )
    working_df = working_df.dropna(subset=[metric_column])

    if working_df.empty:
        return {
            "agent": "Root Cause Engine",
            "status": "error",
            "message": "No valid numeric values found."
        }

    findings = []

    findings.extend(
        investigate_segments(working_df, metric_column)
    )

    findings.extend(
        investigate_correlations(working_df, metric_column)
    )

    findings.extend(
        investigate_time_changes(working_df, metric_column)
    )

    ranked_findings = rank_root_causes(findings)

    return {
        "agent": "Root Cause Engine",
        "status": "success",
        "target_metric": metric_column,
        "total_findings": len(ranked_findings),
        "investigation_findings": ranked_findings,
        "limitation": (
            "These findings identify possible contributing factors. "
            "They do not establish causation."
        )
    }


if __name__ == "__main__":
    sample_data = {
        "order_date": [
            "2026-01-05", "2026-01-15",
            "2026-02-05", "2026-02-15",
            "2026-03-05", "2026-03-15",
            "2026-04-05", "2026-04-15"
        ],
        "product": [
            "Laptop", "Laptop", "Phone", "Phone",
            "Mouse", "Mouse", "Keyboard", "Keyboard"
        ],
        "sales": [
            100000, 80000, 40000, 45000,
            2000, 2500, 5000, 6000
        ],
        "profit": [
            15000, 12000, 8000, 9000,
            400, 500, 1000, 1200
        ],
        "quantity": [2, 2, 3, 3, 10, 12, 4, 5],
        "discount": [5, 6, 3, 4, 8, 10, 6, 7]
    }

    df = pd.DataFrame(sample_data)

    print("BUSINESSROOT AI - ROOT CAUSE ENGINE")
    print("=" * 55)

    result = run_root_cause_engine(df, metric="profit")

    print("Status:", result["status"])
    print("Target Metric:", result.get("target_metric"))
    print("Total Findings:", result.get("total_findings"))

    for index, finding in enumerate(
        result.get("investigation_findings", []),
        start=1
    ):
        print(f"\nFinding {index}")
        print("Factor:", finding["factor"])
        print("Type:", finding["type"])
        print("Evidence:", finding["evidence"])
        print("Evidence Score:", finding["evidence_score"])

    print("\nLimitation:", result.get("limitation", ""))
    print("\nROOT CAUSE ENGINE TEST COMPLETED")
