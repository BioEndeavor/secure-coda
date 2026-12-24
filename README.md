# SecureCoda

SecureCoda is a self-hosted scanner for Coda. It reads the documents your API token can reach, flags sensitive information and stale documents, and gives you a dashboard to review each finding and act on it.

## Overview

A background scheduler scans every reachable document at a fixed interval and looks at two kinds of content:

- **Page text** — paragraphs, headings and code blocks.
- **Table cells** — both the values and the column labels, so a column named `SSN` is treated as sensitive even when a cell looks ordinary.

Each match becomes a finding with a type, a severity, a source and a suggested remediation. Findings live in memory for the life of the process and appear on the dashboard, which refreshes every few seconds and shows totals for high and medium severity above the full list. Restarting the server clears them; the next scheduled scan repopulates the dashboard.

Scanning never writes to Coda. Remediation is a deliberate second step on a finding you have reviewed:

- **Redact** masks the matched values in a page line, or replaces the whole cell when it sits in a sensitive column.
- **Delete document** removes an unused document outright, including its pages and tables.

Both ask for confirmation first, and both change the source document in Coda for everyone with access. Start with a test document containing synthetic data.

## Set up

Run the commands from the repository root, alongside the Dockerfile.

1. Create a Coda API token with access to the documents you want to scan. Redaction requires edit access. Start with a test document containing synthetic data.
2. Create a local configuration file. This command preserves an existing `.env`.

   ```sh
   cp -n .env.example .env
   ```

3. Edit `.env` and replace the token placeholder. Keep this file out of version control.

   ```dotenv
   CODA_API_TOKEN=replace_with_your_token
   CODA_BASE_URL=https://coda.io/apis/v1
   SCAN_INTERVAL_SECONDS=60
   UNUSED_DOCUMENT_DAYS=30
   ```

Only `CODA_API_TOKEN` is required. The URL and intervals above are the defaults. Set the interval to a positive whole number of seconds. For example, `20` schedules a scan every 20 seconds. Restart the local process or recreate the container after changing the configuration.

## Run the application

### Docker

Start Docker Desktop or Docker Engine, then run the following commands.

```sh
docker build -t secure-coda .
docker run -d --name secure-coda --env-file .env -p 127.0.0.1:8000:8000 secure-coda
```


### Local Python

Use Python 3.12 to match the Docker image. These commands use a macOS or Linux shell. Stop any container already using port 8000 first.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Use one Uvicorn worker. Each process starts its own scheduler and keeps its own findings in memory. Press Ctrl+C to stop the server.

### Verify the first scan

Open the [dashboard](http://127.0.0.1:8000/) and wait one configured interval plus scan time. Dashes mean the first result is unavailable. A zero means a completed scan returned no findings.

For a quick check, add `Contact demo@example.org` to a line in a test document. After the next successful scan, look for a medium-severity email finding. You can also inspect [scheduled findings](http://127.0.0.1:8000/findings) or open the [interactive API docs](http://127.0.0.1:8000/docs).

## Architecture and detection

FastAPI serves the dashboard. APScheduler runs scans using HTTPX to read Coda documents. The dashboard polls `GET /findings` for the latest results, which are stored in memory.

- **Sensitive data** — Patterns flag passwords, email addresses, SSNs, credit card numbers and bank account numbers. Redaction masks matches in text and replaces the entire cell in designated sensitive columns.
- **Unused documents** — Documents unchanged for more than `UNUSED_DOCUMENT_DAYS` are flagged as low severity, or high if the same document has sensitive findings.

**Delete document** removes the entire Coda document, including its pages and tables. Check the document before confirming. The last edit date does not indicate when someone last read it.
