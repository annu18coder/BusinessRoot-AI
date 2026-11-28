
def classify_business_question(question: str):
    q = question.lower().strip()

    # BUSINESS INTENT KEYWORDS
    intent_keywords = {
        "root_cause": [
            "why", "reason", "cause", "because",
            "decreasing", "declining", "drop",
            "dropped", "falling", "fall",
            "reduced", "reduction", "loss",
            "problem", "issue", "underperforming",
            "poor performance", "what went wrong"
        ],
        "relationship": [
            "correlation", "relationship", "impact",
            "related", "affect", "effect",
            "influence", "influences", "connection",
            "associated", "depend", "dependency",
            "linked", "how does", "does"
        ],
        "anomaly": [
            "unusual", "anomaly", "anomalies",
            "outlier", "outliers", "abnormal",
            "unexpected", "irregular", "suspicious",
            "deviation", "spike", "sudden change"
        ],
        "discovery": [
            "insights", "discover", "identify",
            "investigate", "suggest", "recommend",
            "opportunity", "opportunities",
            "improve", "improvement", "what should",
            "action", "actions", "strategies"
        ],
        "comparison": [
            "compare", "comparison", "versus",
            "vs", "difference", "differences",
            "better than", "worse than"
        ],
        "ranking": [
            "highest", "lowest", "maximum",
            "minimum", "most", "least",
            "best", "worst", "top", "bottom",
            "leading", "performing"
        ],
        "trend": [
            "trend", "over time", "monthly",
            "weekly", "daily", "yearly",
            "growth", "seasonality", "increase",
            "increasing", "rising", "progress"
        ],
        "summary": [
            "summarize", "summary", "overview",
            "overall", "total performance",
            "business performance"
        ]
    }

    # PRIORITY-BASED INTENT CLASSIFICATION
    priority = [
        "root_cause", "relationship", "anomaly",
        "trend", "comparison", "ranking",
        "discovery", "summary"
    ]

    intent = "general"

    for category in priority:
        if any(word in q for word in intent_keywords[category]):
            intent = category
            break

    # METRIC IDENTIFICATION
    metric_keywords = {
        "profit": [
            "profit", "profitable", "profitability",
            "margin", "loss", "earnings"
        ],
        "sales": [
            "sales", "revenue", "turnover",
            "income", "selling"
        ],
        "quantity": [
            "quantity", "units sold", "volume",
            "number of units", "orders"
        ],
        "discount": [
            "discount", "discounts", "markdown",
            "price reduction"
        ],
        "cost": [
            "cost", "expense", "expenses",
            "spending", "expenditure"
        ],
        "customer": [
            "customer", "customers", "client",
            "clients", "buyer", "buyers"
        ],
        "product": [
            "product", "products", "item", "items"
        ],
        "price": [
            "price", "pricing", "selling price"
        ]
    }

    metrics = []

    for metric, keywords in metric_keywords.items():
        if any(word in q for word in keywords):
            metrics.append(metric)

    primary_metric = metrics[0] if metrics else None

    # OPERATION IDENTIFICATION
    operation_keywords = {
        "maximum": [
            "highest", "maximum", "most",
            "best", "top", "largest"
        ],
        "minimum": [
            "lowest", "minimum", "least",
            "worst", "smallest"
        ],
        "average": [
            "average", "mean", "typically"
        ],
        "compare": [
            "compare", "comparison", "versus", "vs"
        ],
        "count": [
            "count", "number of", "how many"
        ],
        "sum": [
            "total", "sum", "overall amount"
        ],
        "trend": [
            "trend", "growth", "over time"
        ],
        "investigate": [
            "why", "reason", "cause",
            "investigate", "analyze", "analyse"
        ]
    }

    operation = "analyze"

    for op, keywords in operation_keywords.items():
        if any(word in q for word in keywords):
            operation = op
            break

    return {
        "intent": intent,
        "primary_metric": primary_metric,
        "detected_metrics": metrics,
        "operation": operation,
        "question": question
    }


if __name__ == "__main__":
    print("BUSINESSROOT AI - QUERY CLASSIFIER STARTED")
    print("=" * 50)

    test_questions = [
        "Which product has the highest profit?",
        "Why is profit decreasing?",
        "Does discount affect profit?",
        "Identify unusual sales",
        "Compare product sales",
        "What is the average revenue?",
        "Show monthly sales trends",
        "Which product has the lowest sales?",
        "How can we improve business performance?",
        "Give me an overall business summary",
        "Which customer generates maximum revenue?",
        "What is causing the loss?",
        "Identify sales growth opportunities",
        "How many orders were placed?",
        "What is the total cost?",
        "Which products are underperforming?",
        "Is there any relationship between price and sales?",
        "Show the top performing products"
    ]

    for i, question in enumerate(test_questions, start=1):
        result = classify_business_question(question)

        print(f"\nTEST {i}")
        print("Question:", question)
        print("Intent:", result["intent"])
        print("Primary Metric:", result["primary_metric"])
        print("Detected Metrics:", result["detected_metrics"])
        print("Operation:", result["operation"])

    print("\n" + "=" * 50)
    print("ALL TESTS COMPLETED")
