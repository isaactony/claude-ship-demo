# claude-ship-demo

A deliberately small orders API (FastAPI + SQLite) used as a hands-on test bed for
[Claude Ship](https://claude.com/product/claude-ship): Code Review, PR Steward and
Claude Approvals.

It's written up in the ByteSizedBets newsletter issue *Inside Claude Ship: anatomy of an
agentic PR pipeline*. The pull requests on this repo are real test runs: some contain
intentional bugs so we can see what the agents catch, fix and route.

**This is not production code. Don't deploy it.**

```bash
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```
