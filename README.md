# AI Transaction Categorizer

I built this to see how AI fits into a real system. You give it a bank transaction, it suggests a category, and a person checks the suggestion before it counts.

I didn't want the AI doing everything. Simple rules run first, and the AI only steps in when the rules can't tell. A human always has the final say.

## What happens to a transaction

1. A transaction comes in.
2. The app checks if I've already seen it. If I have, it stops right there.
3. The rules try first. Netflix is always Entertainment, so there's no reason to ask an AI.
4. If no rule matches, the AI picks a category and gives a reason.
5. The suggestion is saved as pending.
6. A person approves it or changes it.
7. A report shows how often the rules and the AI got it right.

If the AI call fails, the transaction is saved with no category and flagged.

## Tools I used

- **Python 3.13**
- **FastAPI** for the API
- **PostgreSQL** for the database
- **SQLAlchemy** to talk to the database from Python
- **Alembic** to manage database changes
- **Pydantic** to check the AI's answers before I trust them
- **Google Gemini API** for the AI part
- **pytest** for the tests
- **python-dotenv** and **uvicorn** to load settings and run the server

## Endpoints

| Method | Path                      | What it does                                  |
| ------ | ------------------------- | --------------------------------------------- |
| POST   | /suggestions              | Add a transaction and get a suggestion back   |
| GET    | /suggestions              | List suggestions (pending ones by default)    |
| POST   | /suggestions/{id}/approve | Approve a suggestion                          |
| POST   | /suggestions/{id}/correct | Change the category                           |
| GET    | /reports/accuracy         | See how often the rules and the AI were right |

## Running it

You'll need Python and PostgreSQL installed.

1. Install the packages: `python -m pip install -r requirements.txt`
2. Create two PostgreSQL databases: `ai_categorizer` and `ai_categorizer_test`
3. Copy `.env.example` to `.env` and fill in these three:
   - `GEMINI_API_KEY`
   - `DATABASE_URL`
   - `TEST_DATABASE_URL`
   - `API_KEY` (any long random string, sent in the `X-API-Key` header)
4. Create the tables: `alembic upgrade head`
5. Start the server: `python -m uvicorn main:app --reload`
6. Open http://127.0.0.1:8000/docs, click **Authorize** and enter your `API_KEY`

## Running the tests

`python -m pytest -v`

The tests never call the real AI, so they cost nothing. They run on the test database, which gets wiped every time. The app still needs `GEMINI_API_KEY` set to start, even for tests.

## Checking the AI

`python run_eval.py` runs 25 transactions I labelled myself and shows what it got right and wrong. It uses about 17 AI requests, and the free Gemini tier only gives me 20 a day, so I don't run it often.
Latest result: 25/25 correct (8 by rules, 17 by AI, no failed calls).
This is a small test set, so it doesn't show how accurate the app is on real bank data.

## Things worth knowing

- A transaction counts as a duplicate if the description, date, amount and account all match.
- The AI's first answer is never overwritten. The person's decision is saved next to it.
- The accuracy report says "not enough data" until there are 30 reviews, because a percentage from a handful of rows doesn't mean much.

## Not built yet

- Only 5 spending categories, so nothing for income, transfers or fees
- The AI only sees the description, not the amount
- No way to upload a whole bank statement yet
