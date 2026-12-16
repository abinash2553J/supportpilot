# Build Guide

Build in small milestones. Each one has a **done when** check, so you never debug five
things at once.

## Milestone 0: Project setup
- Create the repo, venv, `requirements.txt`, `.env`, `.gitignore`.
- **Done when:** `python -c "import fastapi, chromadb, openai"` runs without errors.

## Milestone 1: Knowledge base and retrieval
- Write the four articles in `kb/`. Make them specific: numbers, deadlines, conditions.
- Add `config.py`, `ingest.py`, `rag.py`.
- Run `python ingest.py`.
- **Done when:**
  ```bash
  python -c "import rag; print(rag.search('how long do refunds take'))"
  ```
  returns chunks from `refunds-and-returns.md` with a score above 0.35, and
  `rag.search('what is the airspeed of a swallow')` returns an empty list.

## Milestone 2: LLM connectivity
- Get a free Groq key, set `LLM_PROVIDER=groq` in `.env`.
- Make one plain chat completion call from a scratch script.
- **Done when:** you get a reply and can switch providers by changing one env var.

## Milestone 3: Agent loop with one tool
- Write `tools.py` with just `search_docs`, then `agent.py`.
- Test from a script with a dummy `send` that prints events.
- **Done when:** asking about the refund window triggers a `search_docs` call and the
  answer cites `refunds-and-returns.md`. Asking an off-topic question gets "I don't have
  that information," not a made-up answer.

## Milestone 4: WebSocket server and UI
- Add `main.py` and `index.html`. Run `uvicorn main:app --reload`.
- **Done when:** tokens stream into the page live and a status line shows tool activity.

## Milestone 5: Action tools and multi-step requests
- Add `lookup_order` and `cancel_order` with the mock data.
- **Done when** these all behave correctly:
  - `Cancel order 1001`: looks up the order, asks you to confirm, cancels after "yes".
  - `Cancel order 1002`: refuses because it's shipped, explains the policy and what to do instead.
  - `Cancel order 1001 and tell me when I get my refund`: uses lookup, doc search, and cancel in one flow.

## Milestone 6: Escalation
- Add `escalate_to_human` and the `session.escalated` handling in `main.py`.
- **Done when:** these escalate with a useful ticket summary:
  - `I want a human`
  - `Someone hacked my account`
  - `Refund me $500` (over the auto-refund limit in the KB)

  And after escalation, the bot stops answering.

## Milestone 7: Evals (what makes this portfolio-worthy)
- Write 30-50 cases in `evals/cases.json` per [EVALS.md](EVALS.md).
- Build a runner that replays each case through `run_turn` headlessly and scores it.
- Record results per model in the README.
- **Done when:** the README has a results table you can defend in an interview.

## Milestone 8: Polish and ship
- Record a demo GIF (`docs/demo.gif`) and embed it in the README.
- Add a Dockerfile or Compose file; deploy to a free host.
- Write a short "What I'd do next" section.
- **Done when:** a stranger can clone, follow the Quickstart, and have it running in under 10 minutes.

## Debugging tips

- **Agent never calls tools:** use a bigger model; check that the tool descriptions say *when* to use them.
- **Answers ignore the docs:** print retrieved chunks and check the scores. Usually chunks are too big/small or the KB lacks the answer.
- **Malformed tool arguments:** lower temperature, switch provider, keep schemas simple.
- **Rate-limited:** switch `LLM_PROVIDER` or use a gateway with failover.