<div align="center">

<img src="static/amana-logo.png" alt="Amana logo" width="150">

# أمانة | AMANA

### FinTech Payment Simulation & Azure Data Engineering

### STREAMING & BIG DATA PROJECT 

**Synthetic payments · Historical ingestion · Event streaming · Lakehouse analytics**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Azure](https://img.shields.io/badge/Cloud-Microsoft_Azure-0078D4)
![Status](https://img.shields.io/badge/Status-In_Development-orange)

An educational FinTech project that connects a payment simulation application with an evolving Azure data platform.

[Overview](#overview) · [Architecture](#architecture) · [Technology Stack](#technology-stack) · [Data Contract](#data-contract) · [Run Locally](#run-locally) · [Roadmap](#roadmap)

</div>

> **Educational simulation only.** Amana does not transfer or receive real money, operate bank accounts, or connect to payment rails. Amounts, statuses and receipts are simulated. Use fictional names and synthetic identifiers; never enter real personal, banking or card information. Bank and wallet names are reference labels and do not imply integration, endorsement or affiliation.

## Overview

Amana models the data flow behind a simplified financial technology application: a user submits a payment, the backend validates its structure, and a producer publishes the transaction to Azure Event Hubs.

The broader data engineering goal is to combine two complementary sources:

- **Historical data:** a bulk JSON dataset representing transactions that existed before the streaming pipeline.
- **New events:** transactions submitted or generated through the application.

Reference mapping files explain bank, wallet, currency, status and transfer-type identifiers. The planned lakehouse will use these files to enrich transactions and produce understandable analytical datasets.

This repository follows a project-based learning approach inspired by an Uber data engineering tutorial, adapted to a payment simulation domain. AI assistance has supported implementation and documentation.

## Business Questions

The planned analytical layer will help answer questions such as:

- How many transactions were submitted, and how many were successful, failed, pending or cancelled?
- How does transaction activity change by hour or day?
- Which banks, wallets and transfer types account for the most activity?
- What is the total or average simulated payment amount **within each currency**?
- Which records are duplicated, invalid or missing required reference values?

These are analytical questions about synthetic data, not settlement or accounting guarantees.

## Implementation Status

| Component | Current status |
| --- | --- |
| Arabic RTL website, form and simulated receipt | Implemented |
| FastAPI endpoints and Pydantic transaction validation | Implemented |
| Synthetic transaction generator | Implemented |
| Event Hubs producer | Implemented; Azure access configured separately |
| Historical dataset and five reference files | Included in this repository |
| Local setup, launch and temporary sharing scripts | Included |
| Test suite | Included; results must be checked against the current code |
| ADF historical ingestion pipeline | Planned; no exported pipeline is included yet |
| ADLS Gen2 data layout | Planned; provisioned Azure resources are external to this repository |
| Databricks batch and streaming notebooks | Planned |
| PySpark, SQL and Delta transformations | Planned |
| Pandas exploration notebook | Optional planned component; not currently implemented |
| Gold analytical tables and reporting | Planned |

**This is an evolving project.** The architecture below describes the target design, rather than claiming every cloud stage has already been deployed and verified.

## Architecture

The application sends new events to Event Hubs. A separate batch path loads historical and reference files from GitHub. The two paths meet in the lakehouse processing layers.

```mermaid
flowchart TD
    A["Amana web application"] --> B["FastAPI and Python producer"]
    B --> C["Azure Event Hubs"]
    C --> D["Databricks Structured Streaming"]
    E["GitHub: historical JSON and maps"] --> F["Azure Data Factory: copy"]
    F --> G["ADLS Gen2: landing files"]
    D --> H["Bronze: raw Delta tables in ADLS"]
    G --> H
    H --> I["Silver: validated and enriched data"]
    I --> J["Gold: SQL analytical tables"]
```

The Databricks, ADF and lakehouse stages are planned. ADF does not have to sit between Event Hubs and Databricks in the streaming path.

### Historical ingestion: batch / initial load

1. Store `payments_bulk.json` and the reference maps in GitHub.
2. Configure ADF to read accessible raw file URLs over HTTP.
3. Copy the files to an ADLS Gen2 landing location.
4. Read the landed files in Databricks and preserve raw data in Bronze.
5. Validate, enrich and aggregate data through Silver and Gold.

GitHub holds the input files; it does not execute the application. Updating a file in GitHub only affects ADF ingestion when a pipeline run reads that updated source.

### New transactions: event streaming

1. Submit a manual transaction or request generated data from the website.
2. Validate transaction fields through the backend model.
3. Serialize the payload as JSON and publish it to Event Hubs.
4. In the planned pipeline, consume events using Databricks Structured Streaming through the Kafka-compatible endpoint.
5. Preserve event metadata and payloads in Bronze, then process them into Silver and Gold.

Event Hubs retention is a replay window, not permanent storage. Reading an event does not delete it. Long-term copies will live in the lakehouse. The intended demo retention is 48 hours, configured in Azure rather than in application code.

## Technology Stack

| Technology | Role in Amana | Status |
| --- | --- | --- |
| **Python** | Backend, data generation, JSON serialization and producer code | Used |
| **FastAPI** | HTTP endpoints, website serving and API documentation | Used |
| **Uvicorn** | Local ASGI application server | Used |
| **Pydantic** | Schema validation, decimal constraints and transfer rules | Used |
| **Python standard library** | `random`, `uuid`, `json`, `datetime`, `decimal`, `pathlib` and `argparse` | Used |
| **python-dotenv** | Load local Event Hubs configuration from `.env` | Used |
| **Azure Event Hubs SDK** | Create the producer and send event payloads | Used |
| **HTML / CSS / JavaScript** | Arabic RTL form, receipt, generation tools and styling | Used |
| **Git / GitHub** | Version control, documentation and historical file hosting | Used |
| **Cloudflare Tunnel** | Optional temporary HTTPS access to the locally running website | Included helper |
| **Azure Data Factory** | Orchestrate and copy historical/reference datasets | Planned integration |
| **Azure Data Lake Storage Gen2** | Store landing files and lakehouse tables | Planned integration |
| **Azure Databricks** | Execute distributed processing and analytical workloads | Planned |
| **Apache Spark / PySpark** | Read, validate, deduplicate, join and transform data at scale | Planned |
| **Structured Streaming** | Incrementally process new Event Hubs events | Planned |
| **SQL / Spark SQL** | Query curated tables, join dimensions and build aggregates | Planned |
| **Delta Lake** | Store lakehouse tables with transactional table capabilities | Planned |
| **Pandas** | Explore small samples and inspect reference datasets locally | Optional planned use |
| **Faker** | Imported by the current tutorial-style connection file; not used by the active generator | Import dependency |

**Pandas and PySpark have different intended roles.** Pandas can help inspect small datasets on one machine. PySpark is intended for the distributed batch and streaming transformations. Neither is currently used in the committed application code. SQL queries will be added with the Databricks analytical stage.

## Application Features

- Arabic right-to-left interface with Amana branding.
- Manual transfer form with sender, receiver, amount and reference selections.
- Demonstration-only receipt and transaction status.
- Single random transaction generation.
- Bulk generation endpoint accepting between 1 and 100 transactions; default 10.
- Four bank/wallet transfer types.
- Three reference currencies: EGP, USD and EUR.
- Synthetic 11-digit phone-like identifiers beginning with `000`.
- UUID-based identifiers for generated live transactions.
- UTC timestamps and decimal amount validation.
- API health endpoint and interactive OpenAPI documentation.

### Important: event payload shape

The current producer serializes the supplied argument into **one EventData message**.

| API operation | Current Event Hubs body |
| --- | --- |
| Manual transaction | One transaction JSON object |
| Generate one transaction | One transaction JSON object |
| Generate a group of transactions | One JSON array containing the generated transactions |

For example, generating 10 transactions currently produces **one event containing 10 records**, not 10 separate events. Downstream streaming must normalize both body shapes or the producer must be revised to publish one event per transaction. The `batch_size` argument in `connection.py` is retained from the tutorial and is not used to control this behavior.

## Data Sources

### Historical payments

The committed `data/payments_bulk.json` contains:

| Property | Value |
| --- | --- |
| Records | 1,000 |
| Fields per transaction | 13 |
| Unique transaction identifiers | 1,000 |
| Timestamp range | January 1–September 30, 2026, UTC |
| File structure | A formatted JSON array |
| Null `bank_id` values | 250; wallet-only transfers |
| Null `wallet_id` values | 267; bank-only transfers |

The nulls above are business-appropriate, not deliberately corrupted records. When reading this formatted JSON array with Spark, use the appropriate multiline JSON option.

### Reference datasets

| File | Key | Reference values |
| --- | --- | --- |
| `map_banks.json` | `bank_id` | CIB, Banque Misr, National Bank of Egypt, QNB Alahli |
| `map_wallets.json` | `wallet_id` | Vodafone Cash, Orange Cash, e& Cash, Bank Wallet |
| `map_currencies.json` | `currency_id` | 1 = EGP, 2 = USD, 3 = EUR |
| `map_transaction_status.json` | `status_id` | 1 = SUCCESS, 2 = FAILED, 3 = PENDING, 4 = CANCELLED |
| `map_transaction_types.json` | `type_id` | Four bank/wallet transfer combinations |

The maps provide business context. For example, joining on `currency_id` turns an identifier into a readable currency code. They can be updated as reference definitions change.

## Data Contract

| Field | Current application / JSON representation | Meaning |
| --- | --- | --- |
| `transaction_id` | String | Transaction identifier |
| `sender_name` | String | Fictional sender name |
| `sender_phone` | String | Synthetic identifier matching `000` followed by eight digits |
| `receiver_name` | String | Fictional receiver name |
| `receiver_phone` | String | Synthetic identifier matching the same pattern |
| `bank_id` | Integer or null | Bank reference identifier, 1–4 when applicable |
| `wallet_id` | Integer or null | Wallet reference identifier, 1–4 when applicable |
| `status_id` | Integer | Simulated transaction status, 1–4 |
| `type_id` | Integer | Transfer type, 1–4 |
| `currency_id` | Integer | Currency identifier, 1–3 |
| `amount` | Python Decimal, serialized as a JSON string | Positive value with at most 18 digits and two decimal places |
| `transaction_timestamp` | Timezone-aware timestamp serialized as text | UTC event time |
| `reference_number` | String | Transaction reference |

Phone-like identifiers must remain strings to preserve leading zeros. The planned Silver type for amounts is `DECIMAL(18,2)` rather than floating point.

### Example payment event

```json
{
  "transaction_id": "TXN-DEMO-0001",
  "sender_name": "Demo Sender",
  "sender_phone": "00012345678",
  "receiver_name": "Demo Receiver",
  "receiver_phone": "00087654321",
  "bank_id": 1,
  "wallet_id": null,
  "status_id": 1,
  "type_id": 1,
  "currency_id": 1,
  "amount": "250.50",
  "transaction_timestamp": "2026-12-02T10:00:00Z",
  "reference_number": "REF-DEMO-0001"
}
```

### Transfer rules

| `type_id` | Transfer | `bank_id` | `wallet_id` |
| --- | --- | --- | --- |
| 1 | Bank to bank | Required | Must be null |
| 2 | Wallet to wallet | Must be null | Required |
| 3 | Bank to wallet | Required | Required |
| 4 | Wallet to bank | Required | Required |

This is a simplified educational schema: it does not separately identify source and destination banks or wallets. A transaction contains one status snapshot; it is not a sequence of status updates.

## Planned Lakehouse Processing

### Bronze — preserve source data

- Keep historical and streaming source payloads for traceability and replay.
- Record ingestion time, source and relevant event metadata.
- Normalize object and array event payload shapes before extracting transactions.
- Preserve malformed payloads in a separate error location for investigation.

### Silver — validate and enrich

- Apply an explicit schema and convert amounts to `DECIMAL(18,2)`.
- Normalize timestamps to UTC and derive useful date fields.
- Check required fields, allowed IDs, positive amounts and synthetic identifier patterns.
- Preserve valid rail-specific nulls in `bank_id` and `wallet_id`.
- Detect duplicate transaction identifiers, including overlap between historical and live inputs.
- Enrich transactions through joins with the reference maps.
- Separate rejected records from accepted records with meaningful reasons.

A replay strategy and checkpointing will be designed before claiming reliable restart behavior or end-to-end exactly-once processing. Reference tables will initially use a simple current-value / Type 1 approach; SCD Type 2 is outside the initial scope.

### Gold — analytical tables

Planned tables include:

| Proposed table | Analytical grain |
| --- | --- |
| `gold_daily_payment_summary` | Date, currency, transaction status |
| `gold_bank_activity` | Date, bank, currency |
| `gold_wallet_activity` | Date, wallet, currency |
| `gold_transfer_type_summary` | Date, transfer type, currency |

Proposed metrics include transaction count, successful transaction count, success rate, and total/average amounts per currency. Metric definitions must identify which statuses are included. Amounts from different currencies must not be summed into one total without an explicit exchange-rate conversion model.

## API Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/` | Serve the website |
| GET | `/health` | Application health response |
| GET | `/docs` | Interactive API documentation |
| POST | `/transactions` | Validate and publish a supplied transaction |
| POST | `/transactions/generate` | Generate and publish one transaction |
| POST | `/transactions/generate-batch?count=10` | Generate and publish a JSON array; count 1–100 |

The manual endpoint expects the complete transaction contract; the website prepares generated fields before submitting it. Validation failures return HTTP 422. A publishing failure returns HTTP 503. A successful request confirms the producer call completed; it does not demonstrate that Databricks processed the event or that any real payment occurred. `/health` checks application availability, not Event Hubs connectivity.

## Repository Guide

| Path | Responsibility |
| --- | --- |
| `api.py` | Routes, website serving and producer invocation |
| `connection.py` | Tutorial-style Event Hubs publisher |
| `data.py` | Live and historical synthetic data generation |
| `models.py` | Shared Pydantic transaction contract |
| `data/` | Historical JSON and five reference maps |
| `templates/index.html` | Arabic web interface |
| `static/` | CSS, JavaScript, logo and hero image |
| `scripts/generate_bulk.py` | Historical dataset generation CLI |
| `tests/` | Test modules to maintain alongside implementation |
| `docs/` | Supporting notes; check older notes against current code |
| `requirements.txt` | Application dependencies |
| `.env.example` | Configuration template without credentials |
| `.gitignore` | Exclude local credentials, environments and generated caches |
| `setup_mac.command` | Create a local environment and install listed dependencies |
| `run_mac.command` | Start the website locally |
| `share_mac.command` | Start a temporary Cloudflare tunnel |

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/ahmedmido202/Amana-Payment-Project.git
cd Amana-Payment-Project
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install Faker
```

**Current dependency note:** `connection.py` imports Faker, but Faker is missing from the committed `requirements.txt`. The additional install above is required unless the unused import is removed or the dependency list is updated. The active synthetic generator uses Python's standard library rather than Faker.

### 3. Configure Event Hubs

If `.env` does not exist, copy `.env.example` to `.env`. Do not overwrite an existing configured file.

Set these values locally:

```env
CONNECTION_STRING=YOUR_EVENT_HUB_SEND_CONNECTION_STRING
EVENT_HUBNAME=amana-payments
```

Use the full connection string from the target Event Hub's **Send** policy, not the standalone primary key. If the string contains `EntityPath`, it must identify the same Event Hub.

The current connection module does not implement a local simulation switch. An older `SEND_TO_EVENT_HUB` entry may remain in `.env.example`, but this code does not read it. Sending requires valid Azure credentials and an accessible Event Hub. Run from the project root and restart the server after changing configuration.

### 4. Launch the application

```bash
python -m uvicorn api:app --reload
```

Open [the local website](http://127.0.0.1:8000) or [API documentation](http://127.0.0.1:8000/docs).

The included launcher is an alternative:

```bash
bash run_mac.command
```

`setup_mac.command` can automate initial environment setup; the Faker dependency note still applies.

### 5. Verify a demonstration event

1. Open the website and fill a demonstration form.
2. Use fictional names and the generated synthetic identifiers.
3. Submit a transaction.
4. Open `amana-payments` in Azure Event Hubs Data Explorer.
5. Read from the oldest available position to inspect events already sent, or start at the newest position before sending another event.
6. Inspect the event body and compare its `transaction_id` with the application response.

To test the producer directly:

```bash
python connection.py
```

This command generates a transaction and attempts a real Azure publish; it is not an offline preview.

### 6. Optional temporary sharing

With the API still running, open a second terminal in the project directory:

```bash
bash share_mac.command
```

The helper requires `cloudflared` on PATH or in `~/Downloads/`. Share the generated HTTPS URL. The computer, API and tunnel must remain active; restarting a quick tunnel normally generates a new URL. This is a temporary demo setup, not a deployed hosting environment.

### 7. Generate an additional historical sample

```bash
python -m scripts.generate_bulk --count 1000 --seed 42 --output data/payments_bulk_sample.json
```

The generator refuses to replace an existing output unless `--overwrite` is explicitly supplied. Keep the committed historical dataset unchanged unless replacement is intended.

## Azure Resources and Access

| Resource | Project name / setup |
| --- | --- |
| Resource group | `rg-amana` |
| Event Hubs namespace | `amana-events-hub` |
| Event Hub | `amana-payments` |
| Producer access | Event-Hub-scoped Send policy |
| Consumer access | Separate Listen policy for the planned consumer |
| Data Factory | Create/configure for historical file ingestion |
| Storage account | Enable Hierarchical Namespace for ADLS Gen2 |
| Databricks workspace | Configure for batch, streaming and SQL processing |

These are project-specific deployment names, not automatically created resources. No infrastructure-as-code deployment is currently included. Azure credentials and configuration for cloud processing must be supplied separately.

## Security and Responsible Data Handling

- Keep connection strings and access keys outside Git; use a local ignored `.env` for development.
- Keep `.env.example` free of real credentials.
- Scope producer permissions to the target Event Hub and give it Send access only.
- Give consumers their own appropriately scoped reading credentials.
- Do not place Azure credentials in browser JavaScript, screenshots, logs or README examples.
- Synthetic names may resemble real people by coincidence; the project does not claim to anonymize real customer data.
- The `000` identifiers are demonstration values, not phone numbers to contact.
- A public repository publishes its committed datasets and code; upload synthetic data only.
- Production authentication, rate limiting, secret management and payment compliance are outside the current demo implementation.

## Validation and Tests

The repository includes tests for transaction models, generation, API behavior, bulk generation and publishing behavior. To run discovery from the activated environment:

```bash
python -m unittest discover -s tests -v
```

The tutorial-style producer and bulk payload behavior have changed during development. Existing tests and older documentation may reflect earlier contracts; do not assume they all pass or describe current behavior without checking them. This README update does not claim a fresh passing test run or a live cloud integration test.

## Roadmap

- [x] Build the Arabic payment simulation interface.
- [x] Define and validate the 13-field transaction contract.
- [x] Generate live transactions and a 1,000-row historical dataset.
- [x] Add reference maps for banks, wallets, currencies, statuses and types.
- [x] Implement the Event Hubs producer and publish the repository to GitHub.
- [ ] Align dependencies, tests and older notes with the current producer.
- [ ] Decide on a consistent one-record-per-event or array-event contract.
- [ ] Provision/verify ADLS Gen2 and organize landing storage.
- [ ] Build ADF linked services, datasets and copy activities.
- [ ] Add Databricks historical ingestion notebooks using PySpark.
- [ ] Add Event Hubs streaming ingestion and checkpointing.
- [ ] Implement Bronze, Silver and Gold Delta tables.
- [ ] Add Spark SQL queries and documented metric definitions.
- [ ] Optionally add a small Pandas exploration notebook.
- [ ] Document an end-to-end demonstration with measured validation results.

## Scope and Limitations

Amana is a portfolio and learning project. It is not a bank, wallet provider, payment processor or production financial system. It does not implement account balances, debits/credits, double-entry bookkeeping, identity verification, settlement, reconciliation, real payment execution or fraud detection. A selected SUCCESS status is a synthetic label.

Publishing retries may create duplicates or leave an uncertain result; unique identifiers alone do not provide idempotency. The current producer has no complete retry, resource-cleanup or oversized-event batching strategy. Downstream deduplication, monitoring and restart behavior must be designed and tested before reliability guarantees are made.

The current scope deliberately keeps the application simple while making the data engineering concepts visible and explainable.

## Learning Outcomes

This project provides a practical setting for explaining:

- How a web application becomes an event producer.
- How schema and business-rule validation protect a data contract.
- How namespaces, event hubs, producers, consumers and retention differ.
- Why historical and streaming ingestion need separate entry paths.
- How ADF orchestration differs from ADLS storage.
- How reference joins turn technical IDs into business context.
- Where Python, optional Pandas exploration, PySpark and SQL fit in one workflow.
- How raw, curated and analytical data layers serve different purposes.
- Why credentials, replay, deduplication and currency-aware metrics matter.

---

**أمانة — محاكاة تعليمية لمعاملات الدفع وهندسة البيانات على Azure.**
