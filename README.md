# ai factory dashboard

fake factory sensors, real anomaly detection, and an LLM that explains what broke. calmer than any shift lead.

## what it does

- makes up factory sensor readings
- spots the weird ones
- asks Groq for a short "here's what's wrong"
- shows it all on a Flask dashboard

the n8n workflow runs on a schedule and posts results to the Flask API at `/api/data`.

## files

- `My workflow 2.json`: the n8n workflow (yes, that's the name)
- `api_server.py`: Flask app, serves the dashboard and keeps the latest data
- `app.py`: what Docker runs
- `docker-compose.yml`: starts the dashboard and n8n
- `dashboard.html` / `dashboard-with-api.html`: two versions of the page

## run it

with docker:

```bash
docker compose up --build
```

then open http://localhost:5000 for the dashboard and http://localhost:5678 for n8n.

without docker:

```bash
pip install -r requirements.txt
python app.py
```

and open http://localhost:5000.

**heads up:** if you import the workflow into n8n, turn it on (activate it), or the schedule never runs
and you'll stare at an empty dashboard wondering what you did wrong. ask me how i know.
