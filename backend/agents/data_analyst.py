'''
Abhi tak humne verify kiya:
1. CSV upload and profiling — working.
2. Gemini API — working.
3. Data Analyst Agent — working.
4. FastAPI → Agent → Gemini connection — working.
'''

from services.gemini_service import analyze_business_data


def run_data_analyst(profile: dict, question: str):
    """
    Analyze business data using Gemini.
    """

    if not profile:
        raise ValueError("Dataset profile is empty.")

    if not question.strip():
        raise ValueError("Business question cannot be empty.")

    analysis = analyze_business_data(
        profile,
        question
    )

    return {
        "agent": "Data Analyst",
        "status": "success",
        "analysis": analysis
    }
