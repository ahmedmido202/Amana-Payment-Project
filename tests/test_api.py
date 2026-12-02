import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from data import generate_payment_transaction
from api import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.environment = patch.dict(os.environ, {"SEND_TO_EVENT_HUB": "false"})
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.client = TestClient(app)

    def test_website_and_health(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("أمانة", response.text)
        self.assertIn("مشروع تعليمي تجريبي", response.text)
        self.assertIn("/static/amana-hero.jpg", response.text)
        for asset in ("style.css", "app.js", "amana-hero.jpg"):
            self.assertEqual(self.client.get(f"/static/{asset}").status_code, 200)
        self.assertIn('pattern="000[0-9]{8}"', response.text)
        self.assertNotIn('pattern="01[0125][0-9]{8}"', response.text)
        self.assertEqual(self.client.get("/health").json(), {"status": "healthy"})
        self.assertEqual(self.client.get("/docs").status_code, 200)

    def test_manual_transfer_and_all_rails(self):
        payload = generate_payment_transaction()
        for kind in (1, 2, 3, 4):
            tx = {
                **payload,
                "type_id": kind,
                "bank_id": None if kind == 2 else 1,
                "wallet_id": None if kind == 1 else 1,
            }
            response = self.client.post("/transactions", json=tx)
            with self.subTest(kind=kind):
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()["delivery"], "simulation")
                self.assertEqual(response.json()["transaction"], tx)

    def test_real_number_never_reaches_publisher(self):
        payload = generate_payment_transaction()
        for field in ("sender_phone", "receiver_phone"):
            payload_with_phone = {**payload, field: "01" + "0" * 9}
            with patch("api.send_to_event_hub") as publish:
                response = self.client.post("/transactions", json=payload_with_phone)
                self.assertEqual(response.status_code, 422)
                publish.assert_not_called()

    def test_generation_and_batch_limits(self):
        response = self.client.post("/transactions/generate")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["delivery"], "simulation")
        self.assertTrue(response.json()["transaction"]["sender_phone"].startswith("000"))
        response = self.client.post("/transactions/generate-batch?count=10")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["count"], 10)
        self.assertEqual(len(response.json()["results"]), 10)
        for count in ("0", "101", "-1", "abc"):
            with self.subTest(count=count):
                response = self.client.post(f"/transactions/generate-batch?count={count}")
                self.assertEqual(response.status_code, 422)

    def test_publisher_failure_is_reported_without_secrets(self):
        payload = generate_payment_transaction()
        with patch("api.send_to_event_hub", side_effect=RuntimeError("secret-value")):
            response = self.client.post("/transactions", json=payload)
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("secret-value", response.text)

    def test_batch_is_published_in_one_call(self):
        with patch("api.send_to_event_hub", return_value="simulation") as publish:
            response = self.client.post("/transactions/generate-batch?count=10")
        self.assertEqual(response.status_code, 200)
        publish.assert_called_once()
        self.assertEqual(len(publish.call_args.args[0]), 10)


    def test_false_delivery_returns_error_for_single_and_batch(self):
        payload = generate_payment_transaction()
        with patch("api.send_to_event_hub", return_value=False):
            response = self.client.post("/transactions", json=payload)
            self.assertEqual(response.status_code, 503)
            response = self.client.post("/transactions/generate-batch?count=10")
            self.assertEqual(response.status_code, 503)
