"""Amana website and payment-simulation endpoints."""

from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from connection import send_to_event_hub
from data import generate_payment_transaction
from models import Transaction

BASE = Path(__file__).resolve().parent
app = FastAPI(
    title="أمانة | Amana",
    version="1.2.0",
    description=(
        "Educational payment simulation. No real money is transferred. "
        "Use synthetic names and numbers only."
    ),
)
app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")


@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/health")
def health():
    return {"status": "healthy"}


def send(transaction: Transaction):
    try:
        delivery = send_to_event_hub(transaction.model_dump(mode="json"))
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="تعذر تأكيد إرسال الحدث. راجع حالة الإرسال قبل إعادة المحاولة.",
        ) from exc
    if delivery is False:
        raise HTTPException(
            status_code=503,
            detail="تعذر تأكيد إرسال الحدث. راجع حالة الإرسال قبل إعادة المحاولة.",
        )
    return {
        "delivery": delivery,
        "transaction": transaction.model_dump(mode="json"),
    }


@app.post("/transactions")
def transaction(transaction: Transaction):
    return send(transaction)


@app.post("/transactions/generate")
def generate():
    payment = generate_payment_transaction()
    return send(Transaction.model_validate(payment))


@app.post("/transactions/generate-batch")
def generate_batch(count: Annotated[int, Query(ge=1, le=100)] = 10):
    transactions = [generate_payment_transaction() for _ in range(count)]
    try:
        delivery = send_to_event_hub(transactions)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail="تعذر تأكيد إرسال الدفعة. راجع حالة الإرسال قبل إعادة المحاولة.",
        ) from exc
    if delivery is False:
        raise HTTPException(
            status_code=503,
            detail="تعذر تأكيد إرسال الدفعة. راجع حالة الإرسال قبل إعادة المحاولة.",
        )
    return {
        "count": count,
        "results": [
            {"delivery": delivery, "transaction": item}
            for item in transactions
        ],
    }
