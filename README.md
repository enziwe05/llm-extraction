# LLM Extraction

Two small FastAPI services that turn unstructured human text into validated, structured JSON using the Anthropic Claude API.

Both solve the same underlying problem: **an LLM will happily return something that looks like JSON but isn't safe to use.** These services enforce a contract at the boundary so downstream code never receives malformed data.

---

## The services

### `support-ticket-triage/`

`POST /support-ticket` — takes a raw support ticket and returns its category and urgency.

```json
// in
{ "raw_ticket": "hi our card machine has been offline since this morning and we cant take payments" }

// out
{ "support_type": "hardware", "urgency": "high" }
```

Intended for routing: classify inbound tickets automatically so they land with the right team at the right priority, instead of being triaged by hand.

### `lead-qualifier/`

`POST /qualify-lead` — takes a raw enquiry message and returns the service requested, urgency, and a suggested reply.

```json
// in
{ "raw_message": "Hi, I need a website for my plumbing business, ideally before the end of the month" }

// out
{
  "service_type": "website build",
  "urgency": "high",
  "suggested_reply": "..."
}
```

Built for a freelance/agency context — qualify inbound leads and draft a first response without reading every message manually.

---

## How reliability is handled

The interesting part of both services isn't the prompt, it's what happens to the response.

**1. Pydantic validation on both sides.** Requests are validated on the way in; the model's output is validated against a declared schema on the way out. If Claude returns the right JSON shape with a missing field, the service fails loudly rather than passing bad data downstream.

**2. Defensive JSON extraction.** LLMs sometimes wrap JSON in markdown fences, or add an explanatory sentence after the closing brace. Both are valid model behaviour and both crash `json.loads()`. So the response is sliced between the first `{` and the last `}` before parsing:

```python
start = intake.find("{")
end   = intake.rfind("}")
clean_json = intake[start:end+1]
```

A prompt instruction is a request the model may ignore; parsing code is deterministic. The fix belongs in code.

**3. Async client.** Both use `AsyncAnthropic`, so the API call doesn't block the event loop — the services can handle concurrent requests rather than serialising on network latency.

---

## Stack

- **Python 3.11+**
- **FastAPI** — routing and request validation
- **Pydantic** — schema enforcement on inputs and model outputs
- **Anthropic Claude API** (`claude-haiku-4-5`) — extraction, chosen for latency and cost on high-volume classification

## Running locally

```bash
cd support-ticket-triage        # or lead-qualifier
python -m venv venv
venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

Create a `.env` file in the service folder:

```
ANTHROPIC_API_KEY=your-key-here
```

Then:

```bash
uvicorn main:app --reload
```

Interactive docs at `http://127.0.0.1:8000/docs`.

---

Built by [Enziwe Dlamini](https://linkedin.com/in/enziwe-dlamini) · [github.com/enziwe05](https://github.com/enziwe05)
