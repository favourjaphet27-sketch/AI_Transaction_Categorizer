import os, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from typing import get_args
from pydantic import ValidationError
from categories import Category
from schemas import TransactionResult
from rules import categorize_with_rules

values = get_args(Category)
category_list = ", ".join(f"'{v}'" for v in values)

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in the environment variables.")
client = genai.Client(api_key=api_key)  # creates the api client

MODEL = "gemini-3-flash-preview"
CONFIG = types.GenerateContentConfig(
    temperature=0,
    response_mime_type="application/json",
    response_schema=TransactionResult,
)

MAX_ATTEMPTS = 3


def categorize_with_ai(description):
    prompt = f"""
    Classify this bank transaction.

    Transaction description: {description}

    Choose exactly one category from:
    ({category_list})

    If there is insufficient evidence to determine the category,
    choose Unknown.

    Return a JSON object with these keys:
    - category
    - reason

    Both values must be strings.
    """
    last_error = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = client.models.generate_content(
                model=MODEL, contents=prompt, config=CONFIG
            )
            data = parse_transaction_response(response.text)
            data["source"] = "AI"
            return data
        except Exception as error:
            last_error = error
            if "PerDay" in str(error):
                break  # daily quota reached should stop the function
            if attempt < MAX_ATTEMPTS:
                time.sleep(2**attempt)  # wait 2s, then 4s

    # rate-limit, network failure, bad output, etc
    return {
        "category": "Unknown",
        "reason": f"AI step failed after {MAX_ATTEMPTS} attempts, needs human review: {last_error}",
        "source": "ai_error",
    }


def parse_transaction_response(response_text):
    if not response_text:
        raise ValueError("The model returned an empty response.")

    try:
        result = TransactionResult.model_validate_json(response_text)
    except ValidationError as error:
        raise ValueError(f"The model returned invalid output: {error}")
    return result.model_dump()  # converts the Pydantic object to a normal dictionary



def categorize_transaction(description):
    response = categorize_with_rules(description)
    if response is None:
        response = categorize_with_ai(description)
    return response


if __name__ == "__main__":
    print(categorize_with_rules("UBER TRIP 8 OCT"))
    print(categorize_with_rules("NETFLIX SUBSCRIPTION"))
    print(categorize_with_rules("UNKNOWN MERCHANT"))
    print(categorize_with_rules("BOLTON HARDWARE"))
    print(categorize_with_rules("BOLT FOOD ORDER"))
    print(categorize_with_rules("UBER EATS ORDER"))
