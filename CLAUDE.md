# BotVerdict: working rules

Evaluation suite for a support chatbot of a fictional store, "A - Mart (fictional)". Plan: docs/PROJECT-BRIEF.md.

- Clean room: no employer or client material, and no real store's policies or names. Write everything fresh.
- No paid API. The bot runs on an open model in GitHub Actions; the judge uses a free tier. Claude Code only builds.
- The owner approves policies and every test case before the bot is run against them. Stop at each checkpoint.
- Never invent, round up or hand-edit results. Every published number comes from a committed results file.
- Never tune on holdout.yaml. Never copy smoke/ questions into a dataset.
- Keys live only in .env (ignored) and GitHub secrets.
- Run `python scripts/check_facts.py` after changing anything in policies/.
