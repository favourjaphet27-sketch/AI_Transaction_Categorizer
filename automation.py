import os
import json
import requests  # library for making http calls
import logging
import time
from dotenv import load_dotenv

load_dotenv()
WEBHOOK_URL = os.getenv("WEBHOOK_URL")  # Get the webhook URL from environment variable
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
ALLOWED_CURRENCIES = ["AED", "USD", "EUR", "GBP"]
ALLOWED_STATUSES = ["paid", "pending", "failed"]

logging.basicConfig(
    filename="payouts.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)


def validate_payout(payout):
    problems = []

    if not payout.get("property"):
        problems.append("Property is mising or empty")

    if not payout.get("payout_id"):
        problems.append("Payout id is missing")

    amount = payout.get("amount")
    if not isinstance(amount, (int, float)):
        problems.append("Amount is not a number")
    elif amount < 0:
        problems.append("Amount is negative")

    if payout.get("currency") not in ALLOWED_CURRENCIES:
        problems.append("currency is not recognised")

    if payout.get("status") not in ALLOWED_STATUSES:
        problems.append("status is not recognised")

    return problems


def send_payout(payout):
    try:
        response = requests.post(
            WEBHOOK_URL, headers={"X-Webhook-Secret": WEBHOOK_SECRET}, json=payout
        )
        response.raise_for_status()  # Raise an error for bad responses (4xx and 5xx)
        return True
    except requests.exceptions.RequestException as error:
        logging.error("Delivery failed for %s: %s", payout, error)
        return False


MAX_ATTEMPTS = 3


def send_with_retry(payout):
    wait_seconds = 1
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(
                WEBHOOK_URL,
                headers={"X-Webhook-Secret": WEBHOOK_SECRET},
                json=payout,
                timeout=10,
            )
            if 400 <= response.status_code < 500 and response.status_code != 429:
                logging.error(
                    "Permanent failure %d for %s", response.status_code, payout
                )
            response.raise_for_status()  # Raise an error for bad responses (4xx and 5xx)
            return True
        except requests.exceptions.RequestException as error:
            logging.warning(
                "Attempt %d of %d failed for %s: %s",
                attempt,
                MAX_ATTEMPTS,
                payout.get("payout.id"),
                error,
            )
            if attempt < MAX_ATTEMPTS:
                time.sleep(wait_seconds)
                wait_seconds *= 2  # Exponential backoff
    logging.error(
        "Gave up on %s after %d attempts", payout.get("payout.id"), MAX_ATTEMPTS
    )
    return False


payouts = [
    {
        "payout_id": "PO-3001",
        "property": "Marina Apartment 1",
        "amount": 1250.50,
        "currency": "AED",
        "status": "paid",
    },
    {
        "payout_id": "PO-3002",
        "property": "Downtown Studio 2",
        "amount": 980.00,
        "currency": "AED",
        "status": "paid",
    },
    {
        "payout_id": "PO-3003",
        "property": "Palm Villa 3",
        "amount": -50,
        "currency": "AED",
        "status": "paid",
    },
    {
        "payout_id": "PO-4001",
        "property": "Marina Apartment 1",
        "amount": 1450.50,
        "currency": "AED",
        "status": "paid",
    },
]

"""payouts = [
    {
        "payout_id": "PO-4001",
        "property": "Marina Apartment 1",
        "amount": 1450.50,
        "currency": "AED",
        "status": "paid",
    }
]"""
rejected = []
failed = []
sent_count = 0

logging.info("Run started with %d payouts", len(payouts))

for payout in payouts:
    problems = validate_payout(payout)
    if problems:
        logging.warning("Rejected %s: %s", payout, problems)
        rejected.append({"payout": payout, "problems": problems})
        continue  # Skip to the next payout if there are problems
    if send_with_retry(payout):
        sent_count += 1
    else:
        failed.append(payout)

# Write the rejected and failed payouts to JSON files for further analysis
with open("rejected_payouts.json", "w") as f:
    json.dump(rejected, f, indent=2)
with open("failed_payouts.json", "w") as f:
    json.dump(failed, f, indent=2)

logging.info(
    "Run finished %d sent, %d rejected, %d failed",
    sent_count,
    len(rejected),
    len(failed),
)
print(payouts)

# requests.post(WEBHOOK_URL, json={"payout_id": "PO-3001", "property": "Test", "amount": 100, "currency": "AED", "status": "paid"})
