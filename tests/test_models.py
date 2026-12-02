import unittest
from datetime import timezone
from decimal import Decimal

from pydantic import ValidationError

from data import generate_payment_transaction
from models import Transaction


class TransactionTests(unittest.TestCase):
    def setUp(self):
        self.payload = generate_payment_transaction()

    def test_egyptian_mobile_numbers_are_rejected(self):
        for prefix in ("010", "011", "012", "015"):
            for field in ("sender_phone", "receiver_phone"):
                payload = {**self.payload, field: prefix + "0" * 8}
                with self.subTest(prefix=prefix, field=field):
                    with self.assertRaises(ValidationError):
                        Transaction.model_validate(payload)

    def test_demo_number_format(self):
        for bad in ("123", "0000000000", "000000000000", "000ABCDEFGH", 12345678901):
            with self.subTest(value=bad):
                with self.assertRaises(ValidationError):
                    Transaction.model_validate({**self.payload, "sender_phone": bad})
        transaction = Transaction.model_validate(
            {**self.payload, "sender_phone": "00000000001"}
        )
        self.assertEqual(transaction.sender_phone, "00000000001")

    def test_invalid_amounts(self):
        for amount in ("0", "-1", "1.234", "NaN", "Infinity", "10000000000000000.00"):
            with self.subTest(amount=amount):
                with self.assertRaises(ValidationError):
                    Transaction.model_validate({**self.payload, "amount": amount})

    def test_money_is_decimal(self):
        transaction = Transaction.model_validate({**self.payload, "amount": "250.25"})
        self.assertEqual(transaction.amount, Decimal("250.25"))
        self.assertEqual(transaction.model_dump(mode="json")["amount"], "250.25")

    def test_requires_timezone_and_normalizes_utc(self):
        with self.assertRaises(ValidationError):
            Transaction.model_validate(
                {**self.payload, "transaction_timestamp": "2026-10-01T12:00:00"}
            )
        transaction = Transaction.model_validate(
            {**self.payload, "transaction_timestamp": "2026-10-01T12:00:00+02:00"}
        )
        self.assertEqual(transaction.transaction_timestamp.hour, 10)
        self.assertEqual(transaction.transaction_timestamp.tzinfo, timezone.utc)

    def test_bank_wallet_contract_for_all_transfer_types(self):
        for kind in (1, 2, 3, 4):
            payload = {
                **self.payload,
                "type_id": kind,
                "bank_id": None if kind == 2 else 1,
                "wallet_id": None if kind == 1 else 1,
            }
            with self.subTest(kind=kind):
                Transaction.model_validate(payload)
                wrong = {**payload, "bank_id": 1 if kind == 2 else None}
                with self.assertRaises(ValidationError):
                    Transaction.model_validate(wrong)
                wrong = {**payload, "wallet_id": 1 if kind == 1 else None}
                with self.assertRaises(ValidationError):
                    Transaction.model_validate(wrong)

    def test_blank_names_and_extra_fields_rejected(self):
        with self.assertRaises(ValidationError):
            Transaction.model_validate({**self.payload, "sender_name": "  "})
        with self.assertRaises(ValidationError):
            Transaction.model_validate({**self.payload, "card_number": "demo"})
