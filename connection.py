import random
import uuid
import json
from datetime import datetime, timedelta
from faker import Faker
from azure.eventhub import EventHubProducerClient, EventData
import logging
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file
import os

# Pulling Data Generator Function
from data import generate_payment_transaction

CONNECTION_STRING = os.getenv("CONNECTION_STRING")
EVENT_HUBNAME = os.getenv("EVENT_HUBNAME")


def send_to_event_hub(payment_data=None, batch_size=1):

    try:
        # Initialize Event Hub Producer Client
        producer = EventHubProducerClient.from_connection_string(
            CONNECTION_STRING,
            eventhub_name=EVENT_HUBNAME
        )

        # Prepare payment records
        payment_json = json.dumps(payment_data)

        # Create batch of events
        event_batch = producer.create_batch()

        # Create event with payment data
        event = EventData(payment_json)

        # Add event to batch
        event_batch.add(event)

        # Send batch to Event Hub
        producer.send_batch(event_batch)

        producer.close()

        return "Successfully sent to Event Hub"

    except Exception as e:
        print(f"Error sending data to Event Hub: {str(e)}")
        return False


if __name__ == "__main__":

    print("=" * 80)
    print("SINGLE PAYMENT TRANSACTION")
    print("=" * 80)
    payment = generate_payment_transaction()
    print(json.dumps(payment, indent=2))

    print("\n" + "=" * 80)
    print("SENDING SINGLE PAYMENT TO EVENT HUB")
    result = send_to_event_hub(payment)
    print(f"Single payment sent to Event Hub: {result}")
