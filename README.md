# SupportPilot

An AI customer-support agent that answers from your documentation, takes
multi-step actions with tools, and hands off to a human when it should.
Runs entirely on free services: local embeddings, a local vector store,
and any free OpenAI-compatible LLM tier.

<!-- Add a 20-30s GIF of a multi-step conversation here: docs/demo.gif -->

## What it does

| Capability | How |
|---|---|
| Answers from company docs | RAG: chunk, embed (MiniLM), retrieve from ChromaDB, grounded answer with source citations |
| Searches knowledge bases | `search_docs` tool the model can call repeatedly with different queries |
| Handles multi-step requests | Tool-calling loop: look up order, check policy, confirm with user, act |
| Escalates to humans | `escalate_to_human` tool creates a ticket with a summary and stops the bot |
| Real-time UX | WebSocket streaming of tokens and tool-status updates |

## Architecture

```mermaid
flowchart LR
  U[Browser] <-->|WebSocket| API[FastAPI]
  API --> A[Agent loop]
  A <-->|OpenAI-compatible API| LLM[LLM provider]
  A --> T{Tools}
  T --> R[search_docs -> ChromaDB]
  T --> O[lookup_order / cancel_order]
  T --> H[escalate_to_human -> ticket]
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Quickstart

Requirements: Python 3.10+, a free API key from [Groq](https://console.groq.com)
(or [Ollama](https://ollama.com) for fully local).

```bash
git clone <your-repo-url> && cd supportpilot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env        # add your GROQ_API_KEY
python ingest.py            # index the files in kb/
uvicorn main:app --reload   # open http://localhost:8000
```

Try these:

1. `How long do refunds take?`  (RAG with citation)
2. `Cancel order 1001 and tell me when I'll get my money back`  (multi-step)
3. `Cancel order 1002`  (policy blocks it, so the agent explains why and offers options)
4. `I want to talk to a person`  (escalation)

## Configuration

| Variable | Purpose | Default |
|---|---|---|
| `LLM_PROVIDER` | `groq`, `ollama`, `openrouter`, `freellm` | `groq` |
| `LLM_MODEL` | Override the provider's default model | provider default |
| `MIN_RELEVANCE` (config.py) | Retrieval score below which docs are treated as "not found" | `0.35` |
| `MAX_TOOL_ROUNDS` (config.py) | Safety cap on tool loops before auto-escalation | `6` |

## Project structure

```
config.py   providers + tunables        rag.py     vector search
ingest.py   chunk + embed kb/           tools.py   tool schemas + execution
agent.py    LLM tool-calling loop       main.py    FastAPI + WebSocket server
kb/         knowledge base articles     docs/      design + build + eval docs
```

## Design decisions

- **Grounding over fluency.** The model must call `search_docs` before answering policy
  questions. If retrieval scores fall below a threshold, the tool returns "no relevant
  documentation," and the prompt tells the model to say so or escalate instead of guessing.
- **Confirm before side effects.** Destructive tools (`cancel_order`) require explicit
  customer confirmation in the conversation.
- **Bounded autonomy.** The loop is capped at N rounds. If the agent can't finish,
  it escalates rather than spinning.
- **Provider-agnostic.** Uses the OpenAI-compatible chat format, so swapping providers is a
  config change.
- **Free-by-default.** Embeddings and vector store run locally. Only the LLM call
  leaves your machine.

## Limitations (honest version)

- Orders and tickets are in-memory mocks; swap `tools.py` internals for a real DB or helpdesk API.
- Free LLM tiers are rate-limited and smaller models are less reliable at tool calling.
- No auth on the WebSocket and no persistence across restarts.
- Human handoff creates a ticket but there's no agent dashboard yet.

## Roadmap

- [ ] Eval harness with a scored test set ([docs/EVALS.md](docs/EVALS.md))
- [ ] Hybrid retrieval (BM25 + embeddings) and reranking
- [ ] Human-agent dashboard with live takeover over WebSocket
- [ ] Persistent sessions and tickets (SQLite or Postgres)
- [ ] Docker Compose deployment
- [ ] Prompt-injection test suite

## License

MIT