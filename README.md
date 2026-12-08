# CivicAgent AI — Multi-Agent Public-Service Assistant

CivicAgent AI routes a question to one of four specialist agents (Education, Transport, Civic, General). Each agent combines local official-document RAG with optional external data connections. Qwen through Ollama is the primary LLM.

## Run locally

1. Install Python 3.11 and Ollama.
2. Pull the model once: `ollama pull qwen2.5:3b`
3. Create and activate a virtual environment.
4. Install dependencies: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env`. Leave optional API values blank until you have the exact provider endpoint and credentials.
6. Terminal 1: `python -m uvicorn backend.main:app --reload`
7. Terminal 2: `python -m streamlit run frontend/app.py`

Open Streamlit at `http://localhost:8501`, API docs at `http://127.0.0.1:8000/docs`, health at `/health`, and integration status at `/integrations`.

## API integrations — important distinction

There is no single free public API that provides all Indian education, transport, UDID, municipal and grievance services. This project does not pretend that a portal link is a live API.

### Data.gov.in
- Portal: https://data.gov.in/
- Register/request an API key through the portal.
- Find a dataset and copy its **resource ID** (not just the dataset page URL).
- Put the key and the matching resource ID in `.env`:
  - `DATA_GOV_IN_API_KEY`
  - `EDUCATION_RESOURCE_ID`
  - `TRANSPORT_RESOURCE_ID`
  - `CIVIC_RESOURCE_ID`
  - `GENERAL_RESOURCE_ID`
- A key without a resource ID cannot identify which dataset to query. Dataset fields and filters vary.

### API Setu
- Directory: https://directory.apisetu.gov.in/
- Search for the exact service/API (for example, education, driving licence, vehicle registration or e-District).
- API Setu is a directory/platform, not one universal endpoint. Each provider API has its own endpoint, subscription/approval requirements, request format and authentication.
- After a provider approves access, put the exact endpoint in the relevant `*_API_URL`. For bearer-token APIs, put the token in the corresponding `*_API_KEY`.
- The current adapter sends a GET request with `?q=<question>` by default. If the provider expects a different query parameter, set `PUBLIC_API_QUERY_PARAMETER`. If it needs a POST body, OAuth flow, client certificate, or custom headers, its adapter must be implemented specifically; do not paste credentials into source code.

### Optional direct REST endpoint configuration
- `EDUCATION_API_URL` / `EDUCATION_API_KEY`
- `TRANSPORT_API_URL` / `TRANSPORT_API_KEY`
- `CIVIC_API_URL` / `CIVIC_API_KEY`
- `GENERAL_API_URL` / `GENERAL_API_KEY`

Only configure endpoints that the provider explicitly permits you to call. Never put passwords, Aadhaar numbers, personal tokens or other secrets in questions, documents, logs or source code.

## Official source links used as discovery/fallback references

- Education: https://scholarships.gov.in/ , https://www.education.gov.in/ , https://www.ugc.gov.in/ , https://www.aicte-india.org/
- Transport: https://parivahan.gov.in/ , https://morth.nic.in/ , https://www.indianrail.gov.in/ , https://www.irctc.co.in/
- Civic/welfare: https://www.myscheme.gov.in/ , https://services.india.gov.in/ , https://pgportal.gov.in/ , https://depwd.gov.in/ , https://swavlambancard.gov.in/
- General: https://www.india.gov.in/ , https://data.gov.in/

These links are official places to verify information; their presence does not mean an API was called.

## Fallback behavior

When an API is not configured, requires credentials, times out or fails, the agent receives an explicit unavailable status and continues using its local domain-specific RAG documents and official portal references. It must not claim that a live API was queried or that it submitted an application/complaint.

Municipal procedures are city-specific. UDID and disability welfare questions route to Civic; disability-scholarship questions route to Education; transport-concession questions route to Transport.

## Current limitations

- The Data.gov.in adapter requires both an API key and dataset resource ID.
- The generic REST adapter supports simple GET APIs with an optional bearer token and a configurable query parameter. Provider-specific OAuth, POST, signatures and custom payloads need a dedicated adapter.
- API Setu access depends on each provider's approval and terms.
- This app does not access private citizen records, submit applications, book tickets, or lodge/track grievances.
- Keep local documents current and prefer official government publications.
