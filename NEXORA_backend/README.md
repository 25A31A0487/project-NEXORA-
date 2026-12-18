# NEXORA Backend

FastAPI backend for the existing NEXORA frontend.

## Setup

1. Install Python 3.12+ and PostgreSQL.
2. Create a PostgreSQL database named `nexora`.
3. Copy `.env.example` to `.env` and enter real credentials.
4. Install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

5. Run the API from this directory:

   ```bash
   uvicorn main:app --reload
   ```

6. Open `http://127.0.0.1:8000/docs`.

## Endpoints

- `GET /health`
- `POST /chat`
- `GET /chat/history/{conversation_id}`
- `POST /memory/retain`
- `POST /memory/recall`
- `POST /classify`
- `POST /escalation`

## Example chat request

```json
{
  "customer_id": "customer-001",
  "customer_email": "customer@example.com",
  "message": "I need help with a refund"
}
```

The first chat response returns a `conversation_id`. Send that ID with subsequent
messages to continue the same conversation.

## Database

SQLAlchemy creates these tables at startup: customers, conversations, messages,
and escalations. For production deployments, use Alembic migrations rather than
`create_all`.

## Important production notes

- Add user authentication and authorization before exposing customer records.
- Restrict CORS to the exact frontend origin used in deployment.
- Add rate limiting, request tracing, retention policies, and secret rotation.
- A successful `/health` response confirms the API process is running; it does
  not independently prove Gemini, Hindsight, or PostgreSQL availability.
- Hindsight bank creation is attempted at startup. If it already exists, the
  service logs the result and uses the configured bank ID.
- Escalation records are stored in PostgreSQL; connect this to a staffed support
  workflow (email/ticketing/dashboard) before claiming a human agent has been notified.
- Run tests with `pytest`. The included tests cover health and request validation;
  live Gemini/Hindsight integration tests require real credentials and should be
  added in a staging environment.
