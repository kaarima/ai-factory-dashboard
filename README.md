# AI Factory Dashboard

An industrial monitoring demo that combines an n8n workflow, anomaly detection, and an AI-generated diagnosis dashboard.

## What It Does

- Generates simulated factory sensor readings.
- Detects anomalies from the incoming telemetry.
- Sends the results to Groq for a short diagnosis.
- Displays the latest readings and AI analysis in a Flask-based dashboard.

## Project Files

- `My workflow 2.json` - n8n workflow export.
- `api_server.py` - Flask app that serves the dashboard and stores the latest payload.
- `app.py` - Application entrypoint used by Docker.
- `docker-compose.yml` - Starts the dashboard and n8n containers.
- `dashboard.html` / `dashboard-with-api.html` - Static dashboard variants.

## Run With Docker

1. Build and start the dashboard:

```bash
docker compose up --build
```

2. Open the dashboard in your browser:

```text
http://localhost:5000
```

3. Open n8n if you need to import or activate the workflow:

```text
http://localhost:5678
```

## Run Locally With Python

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the app:

```bash
python app.py
```

3. Open the dashboard:

```text
http://localhost:5000
```

## Notes

- The dashboard expects incoming data at `/api/data`.
- The n8n workflow is configured to run on a schedule and post results to the Flask API.
- If you import the workflow into n8n, make sure the workflow is activated so the schedule trigger runs.
