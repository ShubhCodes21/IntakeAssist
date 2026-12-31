# Deploying the public demo (Render + Neon)

Shubh does every step that involves an account or a secret. Claude Code never sees the
database URL, the API key or the access code. Synthetic data only: the demo banner tells
visitors not to enter real health information.

What runs: one Docker container on Render's free plan (Singapore). Inside it, FastAPI
listens on `127.0.0.1:8001` only (never public) and Streamlit is the public page on
`0.0.0.0:$PORT`. The database is a free Neon Postgres (AWS Singapore).

Safety rails built into the app (Task 13):

- **Access code.** Every visitor must enter it first. Five wrong tries lock that browser
  session. If `DEMO_MODE` is on and the code is empty, the container refuses to start.
- **Daily spend cap.** Every uncached LLM call is recorded in `llm_usage`. When today's
  total (India time) reaches `DAILY_BUDGET_USD` (default $0.50), or `MAX_SESSIONS_PER_DAY`
  chats (default 40) have started, visitors see "Demo limit reached for today. Please try
  again tomorrow." No LLM call is made after that.
- **Visitor isolation.** Each browser session gets a random id. The doctor queue shows
  the 4 seeded synthetic examples (read-only) plus that visitor's own chats.
- **Cleanup.** Visitor chats older than 24 hours are deleted at startup and every hour.
- **No tracebacks** are shown to visitors, and the editable API URL box is hidden.
- **Langfuse is off** in the deployed app: just don't set `LANGFUSE_*` keys on Render.

## 1. Neon (database)

1. Sign in at neon.tech → **New project**.
2. Name `intakeassist-demo`, Postgres 16, region **AWS Asia Pacific (Singapore)**.
3. Open **Connection details** → turn **Connection pooling off** (the app needs the
   *direct* URL, not the `-pooler` one) → copy the connection string. It must end with
   `?sslmode=require` (add it if missing). Keep it only in your password manager.
4. In the compute settings, set maximum compute to 0.25 CU if the option is available.
   Leave scale-to-zero on: Neon suspends after 5 idle minutes and the app reconnects by
   itself (its pool checks each connection before use and holds none while idle).
5. Nothing else: the app creates its tables and seeds the synthetic data at startup.

## 2. Anthropic (a separate key)

1. console.anthropic.com → **API keys** → **Create key**, name it `intakeassist-demo`.
   Use it only for this demo, so you can revoke it without touching anything else.
2. Optional but wise: **Limits** → set a low monthly spend limit on the workspace.

## 3. Render (the web service)

1. render.com → **New** → **Blueprint** → connect the private GitHub repo
   `ShubhCodes21/IntakeAssist`. Render reads `render.yaml` (one Docker web service, free
   plan, Singapore, auto-deploy off).
2. When it asks for the environment variables, type the values yourself:

   | key | value |
   |---|---|
   | `DEMO_MODE` | `true` |
   | `DEMO_ACCESS_CODE` | a code you will share with visitors (at least 12 characters) |
   | `ANTHROPIC_API_KEY` | the `intakeassist-demo` key |
   | `DATABASE_URL` | the Neon direct URL with `?sslmode=require` |
   | `DAILY_BUDGET_USD` | optional, default `0.50` |
   | `MAX_SESSIONS_PER_DAY` | optional, default `40` |

   Do **not** set any `LANGFUSE_*` variable.
3. **Apply** → then **Manual Deploy → Deploy latest commit** (auto-deploy is off, so a
   push never deploys by itself).
4. Watch the logs. A good start prints, in order: `ran 001_schema.sql, 002_demo.sql, 003_priority.sql`,
   `checkpointer tables ready`, `patients upserted: 20`, four `seeded example ...` lines
   (only on the first start), `Application startup complete`, then Streamlit's
   `You can now view your Streamlit app`. If it says `refusing to start: ...`, fix that
   variable and deploy again.
5. Open the service URL: you should see the access-code page. Health check:
   `https://<your-service>.onrender.com/_stcore/health` → `ok`.

Free-plan note: the service sleeps when idle, so the first visit after a while can take
a minute to load.

## 4. Seeding

Automatic and free (no LLM call): at every start the container upserts the 20 synthetic
patients and seeds the 4 example cases if they are not there yet. To rebuild the
examples, run `python -m intakeassist.demo_examples --reset` against the database (for
example locally, with `DATABASE_URL` set to the Neon URL in your own shell).

## 5. Changing or revoking things

- **Share a new access code:** change `DEMO_ACCESS_CODE` in Render → Environment →
  Save; Render restarts the service.
- **Stop all spending at once:** console.anthropic.com → API keys → `intakeassist-demo`
  → **Revoke**. The demo keeps loading but chats fail; set `DAILY_BUDGET_USD` to `0` to
  show the polite limit message instead.
- **Take the demo down:** Render → the service → **Suspend** (or delete it). Neon: delete
  the project to remove all demo data.

## Local check (what Claude Code verified, no accounts)

```bash
docker build -t intakeassist-demo:local .
# refuses to start without a code:
docker run --rm -e DATABASE_URL=postgresql://intake:intake_dev_only@host.docker.internal:5434/intakeassist intakeassist-demo:local
# runs against the local Postgres (budget 0 shows the limit message):
docker run --rm -p 127.0.0.1:8601:8501 -e DEMO_ACCESS_CODE=dummy-code-123 -e DAILY_BUDGET_USD=0 \
  -e DATABASE_URL=postgresql://intake:intake_dev_only@host.docker.internal:5434/intakeassist \
  intakeassist-demo:local
# then open http://127.0.0.1:8601
```
