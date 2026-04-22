# Account Confirmation Service (Sample Project)

## Overview

This project demonstrates an end-to-end automated workflow for processing account confirmation requests.

It showcases how to:

* Retrieve pending requests from a source system
* Call external APIs to retrieve account details
* Generate documents using XML templates
* Decode and secure PDF files
* Send notification emails with attachments
* Log processing events to a monitoring platform
* Handle retries, failures, and status updates

 **Note:**
All sensitive data, endpoints, credentials, and business-specific logic have been replaced with placeholders for security purposes.

---

## Architecture

The solution follows a modular and scalable design:

```
account-confirmation-service-sample/
│
├── runner.py                      # Main orchestration logic
├── request_processor.py           # Core processing & business logic
├── document_service.py            # SOAP/XML document service integration
├── document_payload_builder.py    # XML template processing
├── email_client.py                # Email sending utility
├── notification_api_client.py     # External API communication
├── monitoring.py                  # Event logging (e.g., Splunk-style)
├── request_source.py              # Data source abstraction (mock/real)
├── account_repository.py          # Data access layer (DB abstraction)
├── config.py                      # Central configuration
├── config_example.ini             # Example configuration file
├── templates/                     # XML templates
├── tests/                         # Unit tests (optional)
└── README.md
```

---

## Process Flow

1. Fetch pending requests from the request source
2. Validate and build a processing record
3. Call account API to retrieve account details
4. Enrich data (e.g., account type, branch, opened date)
5. Generate XML payload using a template
6. Send request to document service
7. Extract Base64-encoded PDF from response
8. Decode and password-protect the PDF
9. Send email with the document attached
10. Log success/failure to monitoring system

---

## Configuration

Create a `config.ini` file locally (do NOT commit this file):

```ini
[EMAIL]
smtp_host = smtp.example.com
sender_email = sender@example.com

[API]
base_url = https://api.example.com
client_id = your-client-id
client_secret = your-client-secret

[DOCUMENT]
template_dir = ./templates
template_id = sample-template

[MONITORING]
url = https://monitoring.example.com
auth_token = your-token
```

A sample version is provided in `config_example.ini`.

---

## How to Run

```bash
python runner.py
```

Make sure:

* `config.ini` exists locally
* required dependencies are installed
* templates are available in `/templates`

---

## Features Demonstrated

* Modular Python architecture
* API integration (REST + SOAP/XML)
* Base64 encoding/decoding
* PDF processing and encryption
* Retry logic for API calls
* Email automation
* Configuration management
* Logging and monitoring patterns
* Clean separation of concerns

---

## Security Considerations

This repository:

* Does NOT contain real credentials
* Uses placeholder endpoints
* Abstracts sensitive integrations
* Demonstrates secure configuration handling via `.ini` files

---

## Purpose

This project is a **portfolio sample** designed to demonstrate:

* real-world automation patterns
* system integration skills
* production-style coding practices

---

## Author

Duduzile
Python Automation Engineer

---
