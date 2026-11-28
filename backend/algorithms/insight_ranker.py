
def calculate_insight_score(impact, evidence, completeness):
    """
    Custom weighted scoring formula.

    All inputs are normalized between 0 and 100.
    """

    score = (
        0.40 * impact
        + 0.30 * evidence
        + 0.30 * completeness
    )

    return round(score, 2)


def classify_priority(score):
    if score >= 80:
        return "high"
    elif score >= 60:
        return "medium"
    else:
        return "low"


def rank_business_insights(insights):
    """
    Rank generated business insights using
    impact, evidence strength and completeness.
    """

    ranked = []

    for insight in insights:

        impact = max(0, min(100, insight.get("impact", 0)))
        evidence = max(0, min(100, insight.get("evidence", 0)))
        completeness = max(
            0, min(100, insight.get("completeness", 0))
        )

        score = calculate_insight_score(
            impact,
            evidence,
            completeness
        )

        ranked.append({
            "title": insight.get("title", "Business Insight"),
            "description": insight.get("description", ""),
            "impact_score": impact,
            "evidence_score": evidence,
            "completeness_score": completeness,
            "priority_score": score,
            "priority": classify_priority(score)
        })

    ranked.sort(
        key=lambda item: item["priority_score"],
        reverse=True
    )

    for index, insight in enumerate(ranked, start=1):
        insight["rank"] = index

    return {
        "agent": "Insight Ranker",
        "status": "success",
        "scoring_method": "Weighted Multi-Criteria Scoring",
        "weights": {
            "impact": 0.40,
            "evidence": 0.30,
            "completeness": 0.30
        },
        "total_insights": len(ranked),
        "ranked_insights": ranked
    }


if __name__ == "__main__":

    sample_insights = [
        {
            "title": "Laptop generates highest profit",
            "description": "Laptop generated 27000 total profit.",
            "impact": 90,
            "evidence": 100,
            "completeness": 100
        },
        {
            "title": "Sales and profit are strongly correlated",
            "description": "Correlation coefficient is 0.9872.",
            "impact": 80,
            "evidence": 75,
            "completeness": 90
        },
        {
            "title": "No unusual profit observations detected",
            "description": "IQR method detected zero outliers.",
            "impact": 50,
            "evidence": 100,
            "completeness": 100
        },
        {
            "title": "Profit shows monthly fluctuations",
            "description": "Monthly profit changes considerably.",
            "impact": 85,
            "evidence": 70,
            "completeness": 85
        }
    ]

    print("BUSINESSROOT AI - INSIGHT RANKER")
    print("=" * 55)

    result = rank_business_insights(sample_insights)

    for insight in result["ranked_insights"]:
        print(f"\nRank: {insight['rank']}")
        print("Insight:", insight["title"])
        print("Score:", insight["priority_score"])
        print("Priority:", insight["priority"])

    print("\n" + "=" * 55)
    print("INSIGHT RANKER TEST COMPLETED")
