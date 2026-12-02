import json
from pathlib import Path
import unittest

from data import historical_transactions, generate_payment_transaction
from models import Transaction

ROOT = Path(__file__).resolve().parents[1]


class GeneratorTests(unittest.TestCase):
    def test_1000_historical_rows_are_valid_and_unique(self):
        rows = historical_transactions(1000)
        self.assertEqual(len(rows), 1000)
        self.assertEqual(len({row["transaction_id"] for row in rows}), 1000)
        self.assertEqual(len({row["reference_number"] for row in rows}), 1000)
        for row in rows:
            self.assertEqual(len(row), 13)
            Transaction.model_validate(row)
        self.assertEqual(
            [row["transaction_timestamp"] for row in rows],
            sorted(row["transaction_timestamp"] for row in rows),
        )

    def test_seed_is_reproducible(self):
        self.assertEqual(historical_transactions(20, 7), historical_transactions(20, 7))

    def test_live_ids_are_unique(self):
        transactions = [generate_payment_transaction() for _ in range(100)]
        self.assertEqual(len({item["transaction_id"] for item in transactions}), 100)

    def test_shipped_bulk_and_mapping_references(self):
        rows = json.loads((ROOT / "data" / "payments_bulk.json").read_text())
        self.assertEqual(len(rows), 1000)
        self.assertEqual(len({row["transaction_id"] for row in rows}), 1000)
        mapping_files = {
            "bank_id": "map_banks.json",
            "wallet_id": "map_wallets.json",
            "currency_id": "map_currencies.json",
            "status_id": "map_transaction_status.json",
            "type_id": "map_transaction_types.json",
        }
        for key, filename in mapping_files.items():
            entries = json.loads((ROOT / "data" / filename).read_text())
            keys = [entry[key] for entry in entries]
            self.assertEqual(len(keys), len(set(keys)))
            for row in rows:
                if row[key] is not None:
                    self.assertIn(row[key], keys)
        for row in rows:
            Transaction.model_validate(row)
