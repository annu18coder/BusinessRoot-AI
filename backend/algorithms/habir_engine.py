from algorithms.query_classifier import classify_business_question
from algorithms.analysis_selector import select_business_analyses
from algorithms.insight_generator import run_insight_generator
from algorithms.root_cause_engine import run_root_cause_engine
from algorithms.insight_ranker import rank_business_insights




def convert_findings_to_insights(
    analysis_results,
    root_cause_results,
    intent="ranking"
):
    """Convert findings into insights with intent-aware scoring."""

    insights = []

    # Ranking results
    ranking_results = analysis_results.get("ranking", [])

    for index, result in enumerate(ranking_results):
        if not isinstance(result, dict):
            continue

        # Higher-ranked results receive higher impact scores
        total = len(ranking_results)
        impact = 100 - (index / max(total, 1)) * 30

        relevance = 100 if intent == "ranking" else 60

        insights.append({
            "title": f"{result.get('category', 'Business')} ranking",
            "description": (
                f"{result.get('category')} has a "
                f"{result.get('value')} value for the selected metric."
            ),
            "impact": round(impact, 2),
            "evidence": 100,
            "completeness": relevance
        })

    # Root cause findings
    for finding in root_cause_results.get(
        "investigation_findings", []
    ):
        evidence_score = finding.get("evidence_score", 50)

        relevance = 100 if intent == "root_cause" else 60

        insights.append({
            "title": f"Possible factor: {finding['factor']}",
            "description": finding["evidence"],
            "impact": evidence_score,
            "evidence": evidence_score,
            "completeness": relevance
        })

    return insights




def run_habir_engine(df, question):
    """Execute the complete HABIR business investigation pipeline."""

    if df is None or df.empty:
        return {
            "agent": "HABIR Engine",
            "status": "error",
            "message": "Dataset is empty."
        }

    # STEP 1: Classify the user's question
    classification = classify_business_question(question)

    # STEP 2: Select suitable analyses
    selected = select_business_analyses(
        classification,
        list(df.columns)
    )

    selected_analyses = selected.get("selected_analyses", [])

    # STEP 3: Generate statistical insights
    generated = run_insight_generator(
        df,
        classification,
        selected_analyses
    )

    if generated.get("status") == "error":
        return {
            "agent": "HABIR Engine",
            "status": "error",
            "message": generated.get("message", "Analysis failed.")
        }

    analysis_results = generated.get("results", generated)

    # STEP 4: Investigate possible root causes
    metric = classification.get("primary_metric") or "profit"

    root_cause_results = run_root_cause_engine(
        df,
        metric=metric
    )

    # STEP 5: Convert findings into rankable insights
    insights = convert_findings_to_insights(
        analysis_results,
        root_cause_results,
        classification.get("intent", "ranking")
    )

    # STEP 6: Rank the generated insights
    ranking_results = rank_business_insights(insights)

    return {
        "agent": "HABIR Engine",
        "status": "success",
        "algorithm_name": "Hybrid Adaptive Business Insight and Root Cause Analysis",
        "classification": classification,
        "analysis_selection": selected,
        "statistical_analysis": generated,
        "root_cause_analysis": root_cause_results,
        "insight_ranking": ranking_results
    }


if __name__ == "__main__":
    import pandas as pd

    sample_data = {
        "product": [
            "Laptop", "Phone", "Mouse", "Keyboard",
            "Laptop", "Phone", "Mouse", "Keyboard"
        ],
        "sales": [
            100000, 40000, 2000, 5000,
            80000, 45000, 2500, 6000
        ],
        "profit": [
            15000, 8000, 400, 1000,
            12000, 9000, 500, 1200
        ],
        "quantity": [2, 3, 10, 4, 2, 3, 12, 5]
    }

    df = pd.DataFrame(sample_data)

    question = "Which product generates the highest profit?"

    print("BUSINESSROOT AI - HABIR ENGINE")
    print("=" * 55)

    result = run_habir_engine(df, question)

    print("Status:", result["status"])
    print("Algorithm:", result.get("algorithm_name"))
    print("\nClassification:")
    print(result.get("classification"))

    print("\nSelected Analyses:")
    print(result.get("analysis_selection", {}).get("selected_analyses"))

    print("\nRanked Insights:")
    for insight in result.get(
        "insight_ranking", {}
    ).get("ranked_insights", []):
        print(
            insight["rank"],
            insight["title"],
            insight["priority_score"],
            insight["priority"]
        )

    print("\nHABIR ENGINE TEST COMPLETED")
