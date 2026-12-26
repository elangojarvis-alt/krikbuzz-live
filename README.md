# Krikbuzz Live

[Open the simulated T20 match](https://krikbuzz-live-fwqj.onrender.com) · [Architecture and walkthrough](ARCHITECTURE.md)

## Setup

Use Python 3.12 or later in a virtual environment. Run from the repository root.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python test_live.py
python app.py
```

Open http://localhost:8080. Windows users can activate with .venv/Scripts/activate.bat in Command Prompt. Set environment variables in the shell or hosting dashboard as listed in .env.example. No dotenv loader is needed. Run one process. Render build command is pip install -r requirements.txt and start command is python app.py.

## Test logins

Watch without signing in. For a fan session select Sign in → Create account with a new email, display name and unique test password. Example local test data is Fan, fan@example.test, local-fan-827. Register first. There are no preconfigured public accounts or public admin credentials. To exercise admin locally, register the example user and run the following against your local test database, then sign in.

```sql
UPDATE users SET role='admin' WHERE email='fan@example.test';
```

## Feature status

- Public GET /api/health, /api/matches, /api/matches/demo/balls?since=0, /api/matches/demo/leaderboard and /api/matches/demo/chat. Connect to /ws?matchId=demo&since=0. Only ball events advance the cursor.
- POST /api/auth/signup and /api/auth/login issue bearer tokens. POST predictions, chat, ask and admin-only simulate under /api/matches/demo/. Chat limits each user to five accepted messages in ten seconds.
- Simulated deliveries every 2.5 seconds while running. Local test exercises 50 simultaneous clients for three deliveries and compares replay with HTTP. This measures loopback performance only.
- Cached last scorecard after an online visit. Voice input requires browser speech recognition and permission. Three statistical highlights are attached to completed innings. No push notifications or Redis.
- SQLite survives process restarts on persistent storage. Free Render instances may sleep and lose data on redeploy or replacement. Mount a persistent volume and set DB_PATH to its database file for durability.
- AI is optional at runtime. Set AI_KEY privately and configure AI_URL and AI_MODEL for an OpenAI-compatible chat completions endpoint. This sends chat text, match questions and commentary candidates to the configured provider. Budget for about 1,440 commentary requests per active hour plus fan interactions. No provider key was included or tested. The default deployment uses rule-based fallbacks.

## AI usage log

ChatGPT Codex generated the Python service, simulator, HTML/CSS/JS client, tests and documentation from the supplied Round 2 brief, ran local checks, corrected an over-locking bug and configured deployment. Runtime AI uses constrained selection for commentary, intent classification for answers and allow/block moderation. See ARCHITECTURE.md for the limitations and trade-offs.
