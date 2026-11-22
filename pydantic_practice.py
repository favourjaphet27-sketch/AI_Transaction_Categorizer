from typing import Literal
from pydantic import BaseModel, ValidationError


class TransactionResult(BaseModel):
    category: Literal["Transportation", "Entertainment", "Food", "Shopping", "Unknown"]
    reason: str


good = TransactionResult(category="Food", reason="KFC is a restaurant")
print(good)
print(good.category)
try:
    TransactionResult(category="Fuel", reason="Adnoc is a fuel station")
except ValidationError as error:
    print("Experiment 2 failed:")
    print(error)

try:
    TransactionResult(category="Food")
except ValidationError as error:
    print("Experiment 3 failed:")
    print(error)

model_reply = '{"category": "Transportation", "reason": "Uber is a ride service"}'
result = TransactionResult.model_validate_json(model_reply)
print(result.category)
print(result.reason)

broken_1 = '{"category": "Transportation"}'  # missing reason
broken_2 = 'Sure! Here is your JSON: {"category": ...'  # not JSON at all

for text in (broken_1, broken_2):
    try:
        TransactionResult.model_validate_json(text)
    except ValidationError as error:
        print("Rejected:", error)
