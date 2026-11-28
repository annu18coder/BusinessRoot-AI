
def select_business_analyses(classification: dict, available_columns: list):
    """
    Adaptive Analysis Selector

    Selects suitable analytical techniques based on:
    1. User's business intent
    2. Requested metric
    3. Dataset columns
    """

    intent = classification.get("intent", "general")
    metric = classification.get("primary_metric")
    operation = classification.get("operation", "analyze")

    columns = [str(col).lower().strip() for col in available_columns]

    selected_analyses = []
    reasons = []

    def add_analysis(name, reason, required_columns=None):
        required_columns = required_columns or []

        # Only select an analysis if its required columns exist
        if all(col.lower() in columns for col in required_columns):
            selected_analyses.append(name)
            reasons.append({
                "analysis": name,
                "reason": reason
            })

    # 1. RANKING ANALYSIS
    if intent == "ranking" or operation in ["maximum", "minimum"]:
        add_analysis(
            "ranking",
            "Identify highest or lowest performing business entities."
        )

    # 2. COMPARISON ANALYSIS
    if intent == "comparison" or operation == "compare":
        add_analysis(
            "comparison",
            "Compare performance across available business categories."
        )

    # 3. ROOT CAUSE INVESTIGATION
    if intent == "root_cause" or operation == "investigate":
        add_analysis(
            "root_cause_investigation",
            "Investigate possible factors contributing to business performance."
        )
        add_analysis(
            "segment_comparison",
            "Compare business segments to identify performance differences."
        )
        add_analysis(
            "correlation",
            "Check relationships between available numeric variables."
        )

    # 4. RELATIONSHIP ANALYSIS
    if intent == "relationship":
        add_analysis(
            "correlation",
            "Measure relationships between relevant numeric variables."
        )

    # 5. ANOMALY DETECTION
    if intent == "anomaly":
        add_analysis(
            "anomaly_detection",
            "Identify unusual values and observations in numeric data."
        )

    # 6. TREND ANALYSIS
    if intent == "trend":
        date_columns = [
            col for col in columns
            if any(word in col for word in ["date", "time", "month", "year"])
        ]

        if date_columns:
            add_analysis(
                "trend_analysis",
                "Analyze changes in business metrics over time."
            )
        else:
            reasons.append({
                "analysis": "trend_analysis",
                "reason": "Skipped: no recognizable date or time column found."
            })

    # 7. BUSINESS INSIGHT DISCOVERY
    if intent == "discovery":
        add_analysis(
            "descriptive_statistics",
            "Summarize important statistical patterns in the dataset."
        )
        add_analysis(
            "ranking",
            "Identify top and bottom performing entities."
        )
        add_analysis(
            "anomaly_detection",
            "Check for unusual business observations."
        )
        add_analysis(
            "correlation",
            "Explore relationships between numeric variables."
        )

    # 8. SUMMARY ANALYSIS
    if intent == "summary":
        add_analysis(
            "descriptive_statistics",
            "Generate an overall statistical summary."
        )
        add_analysis(
            "ranking",
            "Identify important high and low performing entities."
        )

    # 9. GENERAL ANALYSIS
    if intent == "general":
        add_analysis(
            "descriptive_statistics",
            "Generate basic descriptive statistics."
        )

    # 10. METRIC-SPECIFIC ANALYSIS
    if metric:
        add_analysis(
            "metric_analysis",
            f"Analyze available data related to {metric}."
        )

    # Remove duplicate analyses while preserving order
    selected_analyses = list(dict.fromkeys(selected_analyses))

    if not selected_analyses:
        selected_analyses.append("descriptive_statistics")
        reasons.append({
            "analysis": "descriptive_statistics",
            "reason": "Fallback analysis selected."
        })

    return {
        "agent": "Adaptive Analysis Selector",
        "status": "success",
        "intent": intent,
        "primary_metric": metric,
        "operation": operation,
        "selected_analyses": selected_analyses,
        "selection_reasons": reasons,
        "total_analyses_selected": len(selected_analyses)
    }


if __name__ == "__main__":

    test_cases = [
        {
            "intent": "ranking",
            "primary_metric": "profit",
            "operation": "maximum"
        },
        {
            "intent": "root_cause",
            "primary_metric": "sales",
            "operation": "investigate"
        },
        {
            "intent": "relationship",
            "primary_metric": "profit",
            "operation": "analyze"
        },
        {
            "intent": "anomaly",
            "primary_metric": "sales",
            "operation": "analyze"
        },
        {
            "intent": "discovery",
            "primary_metric": None,
            "operation": "analyze"
        },
        {
            "intent": "trend",
            "primary_metric": "sales",
            "operation": "trend"
        }
    ]

    sample_columns = [
        "order_id",
        "product",
        "sales",
        "profit",
        "quantity",
        "discount",
        "order_date"
    ]

    print("BUSINESSROOT AI - ADAPTIVE ANALYSIS SELECTOR")
    print("=" * 55)

    for i, classification in enumerate(test_cases, start=1):

        result = select_business_analyses(
            classification,
            sample_columns
        )

        print(f"\nTEST {i}")
        print("Intent:", result["intent"])
        print("Selected Analyses:", result["selected_analyses"])
        print("Total Selected:", result["total_analyses_selected"])

        for reason in result["selection_reasons"]:
            print("-", reason["analysis"], ":", reason["reason"])

    print("\n" + "=" * 55)
    print("ALL SELECTOR TESTS COMPLETED")
