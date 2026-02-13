# customer-enquiry-ai

Lightweight FastAPI service that uses OpenAI to parse customer enquiries, identify intent, draft empathetic replies, ask follow-up questions, and avoid hallucinations.

## Overview

- Input: free-form customer enquiry text
- Output: JSON with `intent` and `reply` fields
- Components: prompt layer, OpenAI call, validation layer to reduce hallucinations and unsafe advice

## Requirements

- Python 3.10+
- An OpenAI API key set as `OPENAI_API_KEY` (see `.env.example`)

## Setup

1. Create a virtual environment and install:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.

## Run the server

```bash
uvicorn app.main:app --reload
```

POST to `/enquiry` with JSON body:

```json
{
  "message": "Hi, I am getting damp patches on my bedroom wall after rains. What should I do?"
}
```

Example curl:

```bash
curl -X POST http://localhost:8000/enquiry -H "Content-Type: application/json" \
  -d '{"message":"Hi, I am getting damp patches on my bedroom wall after rains. What should I do?"}'
```

## Hallucination prevention

- System prompt instructs the model to avoid inventing policies or guarantees.
- A validation layer (`app/validator.py`) scans replies for absolute guarantees, invented policy-language, or unsafe instructions and appends a cautious disclaimer if issues are detected.
- Responses are truncated to 250 words to keep them concise.

## Known limitations

- The service relies on model outputs being parseable as JSON. If the model diverges, the system falls back to using raw text.
- Validation uses pattern matching and is conservative — it can produce false positives.
- The implementation uses the `openai` package and the `gpt-4` model; adapt if your account uses different model names or SDK.

## What would improve with more time

- Stronger semantic validation rather than keyword matching.
- A retry loop with prompt refinement when parsing fails.
- A structured few-shot example set to further reduce hallucinations.
- Integration tests that hit the real API in a controlled environment.

## Recording a short Loom video

- Explain architecture: `app/prompts.py` → `app/workflow.py` → OpenAI → `app/validator.py` → API output.
- Show the validation layer and explain patterns it looks for and how the disclaimer is applied.
- Explain prompt strategy: system-level constraints, JSON-only output, word-limit.
- Mention limitations: dependency on model fidelity and simple pattern-based validation.
# prjAi
