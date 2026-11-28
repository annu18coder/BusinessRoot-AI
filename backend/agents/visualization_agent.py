
def run_visualization_agent(profile: dict, question: str, analysis: dict):
    """
    Prepare chart specifications based on the user's question
    and available dataset profile.
    """

    product_data = profile.get("product_analysis", [])
    numeric_summary = profile.get("numeric_summary", {})

    question_lower = question.lower()

    chart = None
    metric = None

    # Identify the metric relevant to the question
    if any(word in question_lower for word in ["profit", "profitable"]):
        metric = "total_profit"
        title = "Product-wise Profit"

    elif any(word in question_lower for word in ["sales", "revenue"]):
        metric = "total_sales"
        title = "Product-wise Sales"

    elif any(word in question_lower for word in ["quantity", "units sold", "sold"]):
        metric = "total_quantity"
        title = "Product-wise Quantity Sold"

    # Create product comparison chart
    if metric and product_data:
        chart = {
            "chart_type": "bar",
            "title": title,
            "x_key": "product",
            "y_key": metric,
            "labels": [item["product"] for item in product_data],
            "values": [item[metric] for item in product_data]
        }

    return {
        "agent": "Visualization Agent",
        "status": "success" if chart else "no_chart",
        "charts": [chart] if chart else [],
        "message": (
            "Relevant chart prepared."
            if chart
            else "No suitable chart could be prepared for this question."
        )
    }
