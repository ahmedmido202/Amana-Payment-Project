# أمانة | Amana
### Payment Simulation & Azure Data Engineering Project

Amana is an educational payment simulator built with Python and FastAPI.
It generates synthetic payment transactions and publishes them to Azure Event Hubs.

The project is being developed to combine historical data ingestion with
real-time event processing.

> Educational simulation only. No real money is transferred.
> Use fictional names and synthetic phone numbers only.

## Features

- Arabic right-to-left web interface.
- Manual payment transaction submission.
- Random transaction generation.
- Generation of 10 transactions from the web interface.
- Azure Event Hubs integration.
- Historical payment dataset and reference mapping files.
- Synthetic phone numbers beginning with `000`.

## Technology Stack

- Python
- FastAPI and Uvicorn
- Pydantic
- HTML, CSS and JavaScript
- Azure Event Hubs

## Data Engineering Roadmap

The following components are planned or under development:

- Azure Data Factory: copy historical and reference files to Azure storage.
- Azure Data Lake Storage Gen2: store project datasets.
- Azure Databricks and PySpark: process historical and streaming data.
- Bronze, Silver and Gold layers: organize data processing stages.

## Data Sources

| Source | Purpose |
|---|---|
| Web application | Generate new payment events |
| `data/payments_bulk.json` | Historical payment dataset |
| Mapping files in `data/` | Bank, wallet, currency, status and transfer type definitions |

## Project Files

| File or folder | Purpose |
|---|---|
| `api.py` | FastAPI application and endpoints |
| `connection.py` | Publish payment events to Azure Event Hubs |
| `data.py` | Generate synthetic transactions |
| `models.py` | Define and validate transaction data |
| `templates/` | Website HTML |
| `static/` | Styles, JavaScript and images |
| `data/` | Historical and reference datasets |
| `scripts/` | Supporting scripts |
| `tests/` | Project tests |
| `.env.example` | Configuration template without credentials |

## Run Locally on macOS

From the project directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If `.env` does not already exist, copy `.env.example` to `.env`.

Configure the following values locally:

```env
CONNECTION_STRING=YOUR_EVENT_HUB_SEND_CONNECTION_STRING
EVENT_HUBNAME=amana-payments
```

Use the full connection string from a policy with Send permission,
rather than the standalone primary key.

Start the application:

```bash
python -m uvicorn api:app --reload
```

Open:

- Website: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

Restart the application after changing `.env`.

## Configuration and Privacy

- Keep Azure credentials in the local `.env` file.
- Never commit connection strings or access keys.
- Keep `.env.example` free of real credentials.
- Use synthetic data throughout demonstrations.
- Receipts and transaction statuses are simulated and do not prove payment.

## Learning Goals

- Understand event producers and consumers.
- Apply separate Send and Listen permissions.
- Combine historical data with new events.
- Build and explain an Azure data processing pipeline.