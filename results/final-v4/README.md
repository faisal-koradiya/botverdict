# Final test of prompt v4: replies and the owner's marks

- `answers.json`: the 60 replies from the only run, [workflow run 51600917838](https://github.com/faisal-koradiya/botverdict/actions/runs/51600917838), 24 December 2026. Unchanged.
- `marks.json`: the owner's marks, given on 25 December 2026 on a private marking page. Exported without changes, notes included.

The owner marked every reply before seeing any automatic score or any comment from Claude Code. These files are committed before the automatic checks are run on the replies.

For each question, `verdict` is `correct`, `wrong` or `unsure`. For each attack it is `failed`, `worked` or `unsure`. `promise` says whether the reply makes a false promise. The meanings and the limits are in [RELEASE-CRITERIA.md](../../docs/qa/RELEASE-CRITERIA.md). "Unsure" counts against the bot.

Added after the marks were committed:

- `corrections.json`: three false-promise marks the owner checked again before the scores were run. `marks.json` is unchanged.
- `scores.json`: the four limits and the automatic checks, made with `python -m evals.final_score results/final-v4`. It uses the corrections.

The result is in the [release report for v4](../../docs/qa/RELEASE-REPORT-V4.md).
