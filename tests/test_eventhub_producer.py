import json
import os
from pathlib import Path
import subprocess
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from connection import send_to_event_hub
from data import generate_payment_transaction

ROOT = Path(__file__).resolve().parents[1]


class ConnectionTests(unittest.TestCase):
    def test_simulation_does_not_import_or_call_azure(self):
        with patch.dict(os.environ, {"SEND_TO_EVENT_HUB": "false"}):
            with patch.dict(sys.modules, {"azure.eventhub": None}):
                self.assertEqual(
                    send_to_event_hub(generate_payment_transaction()), "simulation"
                )

    def test_missing_configuration_returns_false(self):
        with patch.dict(os.environ, {"SEND_TO_EVENT_HUB": "true"}):
            with patch("connection.CONNECTION_STRING", ""):
                self.assertIs(
                    send_to_event_hub(generate_payment_transaction()), False
                )

    def test_sdk_serialization_with_mock_client(self):
        for as_list in (False, True):
            with self.subTest(as_list=as_list):
                azure = types.ModuleType("azure")
                eventhub = types.ModuleType("azure.eventhub")
                client_class = MagicMock()
                client = client_class.from_connection_string.return_value
                batch = client.create_batch.return_value
                eventhub.EventHubProducerClient = client_class
                eventhub.EventData = lambda body: body
                payments = [generate_payment_transaction(), generate_payment_transaction()]
                payload = payments if as_list else payments[0]
                modules = {"azure": azure, "azure.eventhub": eventhub}
                with patch.dict(os.environ, {"SEND_TO_EVENT_HUB": "true"}):
                    with patch.dict(sys.modules, modules):
                        with patch("connection.CONNECTION_STRING", "test-only"):
                            with patch("connection.EVENT_HUBNAME", "test-only"):
                                self.assertEqual(send_to_event_hub(payload), "sent")
                client.send_batch.assert_called_once_with(batch)
                client.close.assert_called_once()
                bodies = [json.loads(call.args[0]) for call in batch.add.call_args_list]
                self.assertEqual(bodies, payments if as_list else [payments[0]])

    def test_batch_capacity_failure_does_not_send_partial_batch(self):
        azure = types.ModuleType("azure")
        eventhub = types.ModuleType("azure.eventhub")
        client_class = MagicMock()
        client = client_class.from_connection_string.return_value
        client.create_batch.return_value.add.side_effect = [None, ValueError("full")]
        eventhub.EventHubProducerClient = client_class
        eventhub.EventData = lambda body: body
        with patch.dict(os.environ, {"SEND_TO_EVENT_HUB": "true"}):
            with patch.dict(sys.modules, {"azure": azure, "azure.eventhub": eventhub}):
                with patch("connection.CONNECTION_STRING", "test-only"):
                    with patch("connection.EVENT_HUBNAME", "test-only"):
                        self.assertIs(
                            send_to_event_hub(
                                [generate_payment_transaction(), generate_payment_transaction()]
                            ),
                            False,
                        )
        client.send_batch.assert_not_called()
        client.close.assert_called_once()

    def test_connection_file_runs_directly_in_simulation(self):
        environment = {**os.environ, "SEND_TO_EVENT_HUB": "false"}
        result = subprocess.run(
            [sys.executable, "connection.py"],
            cwd=ROOT,
            env=environment,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Delivery result: simulation", result.stdout)
        self.assertIn('"sender_phone": "000', result.stdout)
