"""Generate synthetic transactions with the same contract as the historical JSON."""

import random
import uuid
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from models import Transaction

NAMES = [
    "Ahmed Ali", "Mona Hassan", "Omar Adel", "Nour Mahmoud", "Salma Ibrahim",
    "Youssef Tarek", "Farah Mostafa", "Khaled Samir", "Hana Ashraf", "Karim Nabil",
]


def generate_payment_transaction(
    rng=None, timestamp=None, transaction_id=None, reference_number=None
):
    rng = rng or random.Random()
    kind = rng.randint(1, 4)
    transaction = Transaction(
        transaction_id=transaction_id or "TXN-" + uuid.uuid4().hex.upper(),
        sender_name=rng.choice(NAMES),
        sender_phone=f"000{rng.randrange(100_000_000):08d}",
        receiver_name=rng.choice(NAMES),
        receiver_phone=f"000{rng.randrange(100_000_000):08d}",
        bank_id=rng.randint(1, 4) if kind in (1, 3, 4) else None,
        wallet_id=rng.randint(1, 4) if kind in (2, 3, 4) else None,
        status_id=rng.choices([1, 2, 3, 4], weights=[80, 10, 7, 3])[0],
        type_id=kind,
        currency_id=rng.choices([1, 2, 3], weights=[90, 7, 3])[0],
        amount=Decimal(rng.randint(1000, 5_000_000)) / Decimal("100"),
        transaction_timestamp=timestamp or datetime.now(timezone.utc),
        reference_number=reference_number or "REF-" + uuid.uuid4().hex.upper(),
    )
    return transaction.model_dump(mode="json")


def historical_transactions(count=1000, seed=42):
    if count < 1:
        raise ValueError("count must be at least 1.")
    rng = random.Random(seed)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 10, 1, tzinfo=timezone.utc)
    period = int((end - start).total_seconds())
    rows = []
    for index in range(count):
        transaction = generate_payment_transaction(
            rng=rng,
            timestamp=start + timedelta(seconds=rng.randrange(period)),
            transaction_id=f"HIST-{index + 1:06d}",
            reference_number=f"REF-HIST-{index + 1:06d}",
        )
        rows.append(transaction)
    return sorted(rows, key=lambda row: row["transaction_timestamp"])
