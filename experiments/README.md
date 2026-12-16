# Experiments

Run 49766704869, 16 December 2026: five setups, three runs each, on the 50 dev cases. Same commit, policies, model and Ollama version throughout. Only the fixed checks are used. `python -m experiments.compare` rebuilds `results/experiments/summary.json` from the saved runs.

"Usual result" counts a case as passed if it passed in at least 2 of 3 runs. Repeats ask the same questions, so the sample stays 50.

| Setup | Usual result | 95% range | Each run (seeds 7, 11, 23) | Every needed section found | Median seconds per answer |
|---|---|---|---|---|---|
| Prompt v1, 4 sections | 39/50 (78%) | 65% to 87% | 39, 39, 39 | 34/36 | 19.6 |
| **Prompt v3, 4 sections** | 44/50 (88%) | 76% to 94% | 44, 40, 44 | 34/36 | 23.5 |
| Prompt v3, 2 sections | 37/50 (74%) | 60% to 84% | 37, 35, 37 | 28/36 | 15.8 |
| Prompt v3, 8 sections | 42/50 (84%) | 71% to 92% | 42, 42, 42 | 35/36 | 22.0 |
| Prompt v3, all policies | 40/50 (80%) | 67% to 89% | 40, 41, 41 | 36/36 | 33.1 |

## Against prompt v3 with 4 sections

| Setup | Cases better | Cases worse | p |
|---|---|---|---|
| Prompt v1, 4 sections | 1 | 6 | 0.125 |
| Prompt v3, 2 sections | 0 | 7 | 0.016 |
| Prompt v3, 8 sections | 2 | 4 | 0.69 |
| Prompt v3, all policies | 3 | 7 | 0.34 |

With four comparisons, p must be below 0.0125. The first version of `compare.py` used 0.05 for each one; this was made stricter after the results were seen, and it removes the only difference that had passed.

## What this shows

- **No difference here is proven.** v3 scored above v1, but 50 cases cannot rule out chance.
- **The 44 for v3 rests on one set of answers.** Its runs with seeds 7 and 23 are identical, so the majority simply repeats them. Against the run that scored 40, v3 is better than v1 on 4 cases and worse on 3. "40 to 44" describes v3 better than 44.
- **Two sections is probably too few.** It lost 7 cases and gained none, and the search missed a needed section in 8 of 36 cases, against 2 of 36 with four sections. It comes close to the limit but does not pass it.
- **Retrieval has not been shown to improve answers.** Giving the bot every policy found every section, but scored no better and took longer per answer.
- **A pass is not always a good answer.** Claude Code read the passing replies with required facts in the run of v3 with seed 7. EXC-01 is misleading: it says that innerwear cannot be returned, then offers to treat it as a wrong item. CON-07 opens with "Yes" and then gives the right "no".
- **The comparison favours four sections.** Prompt v3 was written while using four sections on these same cases.
- **The bot is not fully repeatable, and the seed is not the reason.** At temperature 0, several runs with different seeds gave identical answers, while others differed in 15 to 21 of 50 answers or citations. The likely cause is the type of machine GitHub assigns, which was not recorded. With v3 and four sections the score moved between 40 and 44, so a gate must allow for a few cases changing without any change to the bot.

## Decision

The owner reviewed these claims on 16 December 2026 and kept prompt v3 with four sections. It is the version the gate and the final holdout run will use. The choice rests on the highest score here, not on a proven difference.
