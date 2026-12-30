from fastapi import FastAPI
from fastapi import Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from repository import transaction_suggestion_list, get_accuracy_report
from schemas import (
    TransactionSuggestionResponse,
    SuggestionCorrectionRequest,
    TransactionSuggestionRequest,
    TransactionCreationResponse,
    AccuracyReportResponse,
)
from exceptions import (
    SuggestionNotReviewableError,
    SuggestionNotFoundError,
    SuggestionUnchangedError,
    DuplicateTransactionError,
)
from service import (
    approve_suggestion_service,
    correct_suggestion_service,
    process_transaction,
)
from auth import require_api_key
from categories import status
from db import get_db

app = FastAPI(dependencies=[Depends(require_api_key)])


@app.exception_handler(SuggestionNotReviewableError)
def suggestion_not_reviewable_exception_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(SuggestionNotFoundError)
def suggestion_not_found_exception_handler(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(SuggestionUnchangedError)
def suggestion_unchanged_exception_handler(request, exc):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(DuplicateTransactionError)
def duplicate_transaction_exception_handler(request, exc):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/suggestions", response_model=list[TransactionSuggestionResponse])
def get_suggestions(status: status = "pending", db: Session = Depends(get_db)):
    return transaction_suggestion_list(db, status=status)


@app.post(
    "/suggestions/{suggestion_id}/approve", response_model=TransactionSuggestionResponse
)
def approve_suggestion(suggestion_id: int, db: Session = Depends(get_db)):
    return approve_suggestion_service(db, suggestion_id)


@app.post(
    "/suggestions/{suggestion_id}/correct", response_model=TransactionSuggestionResponse
)
def correct_suggestion(
    suggestion_id: int, body: SuggestionCorrectionRequest, db: Session = Depends(get_db)
):
    return correct_suggestion_service(db, suggestion_id, body)


@app.post("/suggestions", status_code=201, response_model=TransactionCreationResponse)
def create_suggestion(
    body: TransactionSuggestionRequest, db: Session = Depends(get_db)
):
    return process_transaction(
        db, body.description, body.transaction_date, body.amount, body.account_reference
    )


@app.get("/reports/accuracy", response_model=list[AccuracyReportResponse])
def accuracy_report(db: Session = Depends(get_db)):
    return get_accuracy_report(db)
