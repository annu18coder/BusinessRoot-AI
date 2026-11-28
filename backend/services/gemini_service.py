
import os
import time
import json

from dotenv import load_dotenv
from google import genai


# Load environment variables from backend/.env
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in backend/.env")

client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


def analyze_business_data(profile: dict, question: str):

    if not question or not question.strip():
        raise ValueError("Please provide a business question.")

    dataset = json.dumps(profile, indent=2, default=str)

    prompt = f"""
You are BusinessRoot AI, an intelligent business data analyst.

YOUR MAIN RESPONSIBILITY:
Answer the user's specific business question.
Do not generate a generic business report unless requested.

========================
USER'S QUESTION
========================

{question}

========================
AVAILABLE DATASET
========================

{dataset}

========================
ANALYSIS INSTRUCTIONS
========================

1. First understand exactly what the user is asking.

2. Identify the relevant products, metrics, and data fields
   needed to answer that question.

3. Answer the user's question directly in the beginning.

4. Use only relevant figures from the provided dataset.

5. Do not automatically compare all products.

6. Do not automatically discuss total sales, total profit,
   and quantity sold unless they are relevant to the question.

7. If the user asks about a specific product, focus on that product.

8. If the user asks to compare specific products, compare
   only those products.

9. If the user asks for the highest or lowest value,
   identify it using the available data.

10. If the user asks WHY something happened, do not assume
    a cause from correlation or limited data.
    Separate confirmed facts from possible explanations.

11. Never invent numbers, customer behavior, market trends,
    missing columns, or business facts.

12. If the dataset does not contain enough information,
    clearly explain what is missing.

13. Keep recommendations relevant to the user's question.

14. Avoid repeating the same generic recommendations
    in every response.

========================
RESPONSE FORMAT
========================

### Direct Answer
Answer the exact question clearly.

### Data Evidence
Present only the relevant data and figures.

### Business Interpretation
Explain what the available evidence means.
Clearly distinguish facts from hypotheses.

### Recommended Next Steps
Suggest practical actions related to the question.

### Data Limitations
Mention relevant missing information, if any.

========================
FINAL INSTRUCTION
========================

Before generating your answer, check:

- Am I answering the exact user question?
- Am I using relevant dataset figures?
- Have I avoided unrelated product comparisons?
- Have I avoided unsupported assumptions?

If the question asks about one product, do not turn
the answer into a comparison of every product.

If the question asks about a specific metric, focus
on that metric.

The user's question must determine the analysis.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise ValueError("Gemini returned an empty response.")

            return response.text

        except Exception as error:
            error_message = str(error)

            is_temporary = (
                "503" in error_message
                or "UNAVAILABLE" in error_message
            )

            if not is_temporary or attempt == 2:
                raise

            wait_seconds = 2 ** (attempt + 2)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_seconds} seconds..."
            )

            time.sleep(wait_seconds)
