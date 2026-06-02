# DevOps Monitoring API

FastAPI CRUD API for registering servers and checking their health status.

## Project Structure

```text
day2-lab/
├── __init__.py
├── main.py
├── models.py
├── health.py
├── config.py
├── servers.json
└── requirements.txt
```

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload --port 8000
```

Swagger UI:

```text
http://localhost:8000/docs
```

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | API health check |
| POST | `/servers` | Register a server |
| GET | `/servers` | List all servers, optionally filtered by status |
| GET | `/servers/{server_id}` | Get one server |
| DELETE | `/servers/{server_id}` | Delete one server |
| POST | `/servers/{server_id}/check` | Trigger a server health check |

## Example Payload

```json
{
  "name": "api-prod-1",
  "host": "httpbin.org",
  "port": 443,
  "tags": ["api", "prod"]
}
```
