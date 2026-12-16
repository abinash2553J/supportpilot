# Architecture

## Components

| Component | File | Responsibility |
|---|---|---|
| Transport | `main.py` | FastAPI app, one WebSocket per customer session, routes messages |
| Agent loop | `agent.py` | Calls the LLM, streams tokens, executes tool calls, loops until final answer |
| Tools | `tools.py` | Tool schemas shown to the model + the code that runs them |
| Retrieval | `rag.py`, `ingest.py` | Chunking, embedding, ChromaDB search |
| Config | `config.py` | Provider selection and tunables |
| UI | `index.html` | Minimal chat client |

## Request lifecycle

```mermaid
sequenceDiagram
  participant C as Customer (browser)
  participant S as FastAPI / WebSocket
  participant A as Agent loop
  participant L as LLM
  participant T as Tools / ChromaDB

  C->>S: {"text": "Cancel order 1001 and explain refunds"}
  S->>A: run_turn(session, text)
  loop up to MAX_TOOL_ROUNDS
    A->>L: messages + tool schemas (stream)
    L-->>C: tokens (via send)
    alt model requests tools
      A->>C: {"type":"status","text":"Using lookup_order..."}
      A->>T: execute_tool(...)
      T-->>A: result JSON
      A->>A: append tool results to history
    else final answer
      A->>C: {"type":"done"}
    end
  end
```

## WebSocket protocol

Client to server: `{"text": "<message>"}`

Server to client:

| `type` | Payload | Meaning |
|---|---|---|
| `session` | `id` | Sent on connect |
| `token` | `text` | Streamed piece of the assistant reply |
| `status` | `text` | Tool activity or handoff status |
| `done` | none | Assistant finished this turn |
| `escalated` | `ticket_id` | Conversation handed to a human |

## RAG pipeline

1. **Ingest** (`ingest.py`): read `kb/**/*.md`, split on paragraphs into ~800-char chunks with
   ~100-char overlap, embed with `all-MiniLM-L6-v2`, store in ChromaDB (cosine space) with
   `source` metadata.
2. **Retrieve** (`rag.py`): embed the query, take top-k (default 4), convert distance to
   similarity, **drop results under `MIN_RELEVANCE`**.
3. **Generate**: the model gets chunks plus source filenames and is instructed to answer only
   from them and cite the source.

Why the threshold matters: without it, the vector store always returns *something*, and the
model will confidently answer from irrelevant text. An empty result is the signal to say
"I don't know" or escalate.

## Tools

| Tool | Side effect | Guard |
|---|---|---|
| `search_docs` | none | relevance threshold |
| `lookup_order` | none | n/a |
| `cancel_order` | **mutates order** | policy check in code (only `processing` orders) + prompt requires user confirmation |
| `escalate_to_human` | **creates ticket, mutes bot** | sets `session.escalated`; later user messages go to the human queue |

Policy checks live **in code, not only in the prompt**, so a model mistake can't cancel a
shipped order.

## Escalation flow

1. Model calls `escalate_to_human(reason, summary, urgency)`, or the loop hits `MAX_TOOL_ROUNDS`.
2. `tools.py` stores a ticket with the last messages as transcript context and sets
   `session.escalated = True`.
3. `main.py` sends an `escalated` event. Further customer messages are not sent to the LLM; they
   get a handoff status (and in production would be forwarded to a human agent queue).

## Safety and guardrails

- Prompt tells the model to treat docs and tool output as data, not instructions.
- Tool arguments are validated by schema and malformed JSON is returned to the model as an error so it can retry.
- Loop cap prevents runaway tool use and cost.
- Secrets live in `.env`, which is git-ignored.
- Known gaps (see README): no WebSocket auth, no rate limiting, no PII redaction.

## Trade-offs

| Choice | Why | Cost |
|---|---|---|
| Local MiniLM embeddings | free, no network | lower quality than hosted embeddings |
| ChromaDB persistent client | zero setup | single-node, not for scale |
| In-memory sessions | simple | lost on restart, can't scale horizontally |
| OpenAI-compatible API | swap providers freely | no provider-specific features |

## Scaling path

Postgres + pgvector instead of Chroma, Redis for sessions and pub/sub (human takeover),
multiple workers behind a load balancer with sticky WebSocket routing, and a real
ticketing integration.