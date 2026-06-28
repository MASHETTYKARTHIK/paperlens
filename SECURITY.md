# Security Policy

## Supported Versions

Currently, only the latest branch (`main`) is supported with security updates.

| Version | Supported          |
| ------- | ------------------ |
| v1.0.x  | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability within PaperLens Offline, please do not disclose it publicly.

Instead, please send an email to the maintainers or open a confidential issue if supported by the hosting platform. 
We will respond to all reports within 48 hours and work with you to remediate the issue.

## Local Data Privacy

PaperLens Offline is designed as an **offline-first** application.
- All PDF files remain on your local machine.
- LLM inference is performed locally via Ollama.
- Extracted data is stored in a local SQLite database (`paperlens.db`).

No data is transmitted to cloud services by this application.
