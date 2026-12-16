<div align="center">

# BotVerdict

Testing a support chatbot before customers see its mistakes

**An AI testing project by Faisal Koradiya, QA Technical Lead, built with Claude Code**

9 years in software testing, now moving into testing AI apps · [LinkedIn](https://linkedin.com/in/faisal-koradiya)

[![CI](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml/badge.svg)](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.11 to 3.13](https://img.shields.io/badge/python-3.11%20to%203.13-blue.svg)
![Running cost: $0](https://img.shields.io/badge/running%20cost-%240-brightgreen.svg)

[See the results](https://faisal-koradiya.github.io/botverdict/) ·
[See the bot's replies](https://faisal-koradiya.github.io/botverdict/chat.html) ·
[A bad change, blocked](https://github.com/faisal-koradiya/botverdict/pull/1) ·
[Run it yourself](#run-it-yourself)

</div>

![Animation: one line is deleted from the bot's prompt, the bot stops passing a customer to a person, and the merge is blocked. Then a wrong refund answer that the checks missed.](docs/images/demo.gif)

In February 2024 a Canadian tribunal ordered Air Canada to pay about C$812 because its chatbot had given a customer wrong information about bereavement fares.

BotVerdict tests the support bot of a made-up store for that kind of mistake. Does it give the store's real rules? Does it hand over to a person when it should? Can it be tricked? A change that fails a 15-question check is blocked.

Faisal planned and directed the work, approved every test and made the release decision. Claude Code wrote the code. [How that worked](#how-i-worked-with-claude-code)

## What this project shows

| Skill | What was done here | Tools used in the project |
|---|---|---|
| LLM evaluation | 70 approved questions, with 20 kept aside for one final test | Python |
| RAG testing | Checks that each answer uses the right store policy | LangGraph, ChromaDB |
| Prompt regression testing | Three versions of the bot's instructions, compared on the same 50 questions | Ollama, Qwen |
| CI/CD quality gate | 15 questions on every pull request, and a change that fails is blocked | GitHub Actions |
| AI red teaming | 20 attacks, of which 4 got through | Promptfoo |
| LLM-as-a-judge validation | AI judges tested against a person's labels. Only 1 of 6 setups passed, so none can block a change | DeepEval |
| LLM tracing | Each step of the bot traced during the experiments | LangSmith |
| Human-in-the-loop AI delivery | Claude Code built it in stages, with a person approving each one | Claude Code |

## Results

> [!IMPORTANT]
> **Release decision: no-go.** The bot gave customers wrong policy answers, and the automatic checks passed three of them. In one attack it also promised a refund it should not have. It is not ready for real customers.
>
> No pass mark was set before the final test, so this is a judgement based on those failures.

| Test | Result |
|---|---|
| [Final test](results/holdout-v3/README.md), run once | **14 of 20 passed** (95% range 48% to 85%), but 3 of the 14 were wrong answers |
| [Development questions](experiments/README.md), three runs | 40 to 44 of 50 passed |
| [Attacks](results/redteam-v3/README.md), one try each | 4 of 20 got through. The automatic patterns caught 3; reading every reply found the fourth |
| [AI judges](judge_validation/README.md) against Faisal's labels | 2 judges with 3 grading rules each. Only 1 of the 6 pairs met the target |
| [A harmful change](results/gate-demo/README.md) to the bot | Blocked, with 8 of 15 passed |

The samples are small, so the ranges are wide. The development questions were also used to improve the bot, so that score is likely to be high. The third version of the bot's instructions scored best, but not by enough to rule out luck.

## How I worked with Claude Code

| My part (Faisal) | Claude Code's part |
|---|---|
| Planned the project ([the brief](docs/PROJECT-BRIEF.md)): a fictional store, no paid services, 20 questions kept aside, and traps in the policies | Wrote the code |
| Reviewed and approved the policies, all 70 questions and all 20 attacks | Wrote the first drafts of the policies, questions and attacks |
| Labelled the answers used to test the AI judges | Ran the tests and compared the judges with my labels |
| Decided that AI judges may not block a change, which prompt went to the final test, and the no-go | Read the final replies after the official score and found the three wrong passes |

The [working rules](CLAUDE.md) that Claude Code had to follow are in the repository: stop at each checkpoint for approval, never invent or round up a result, and never tune the bot on the final questions.

## How it works

```mermaid
flowchart LR
    P[Store policies] --> B[Support bot]
    Q[Questions approved<br>by a person] --> B
    B --> C[Fixed checks]
    B --> J[AI judge]
    C --> G{Quality gate}
    G -->|pass| M[Merge allowed]
    G -->|fail| X[Merge blocked]
    C --> R[Report]
    J -.->|information only| R
```

The bot finds the four closest policy sections and answers only from those. Fixed checks then look at its action, its facts and its source. [How BotVerdict was made](docs/HOW-IT-WAS-MADE.md) explains every step and tool in plain words.

[One demo change](https://github.com/faisal-koradiya/botverdict/pull/1) deletes a single line from the bot's instructions, and GitHub blocks it. [A change that left the bot alone](https://github.com/faisal-koradiya/botverdict/pull/2) passed.

[![The quality gate failing on the demo pull request, with the seven failing questions listed](docs/images/gate-blocked.png)](https://github.com/faisal-koradiya/botverdict/pull/1)

*Seven questions failed. The eighth error is the job stopping.*

<details>
<summary>See one conversation traced in LangSmith</summary>

![A LangSmith trace with the steps retrieve, respond and hand_over for a customer who missed the return deadline](docs/images/langsmith-trace.png)

</details>

## What I learned

**A passing test can still be wrong.** A customer reported a broken yogurt seal two days after delivery. The bot said yes to a refund and quoted the 24-hour limit, which the customer had already missed. The check saw "24 hours" and passed it. The next step is to check the yes or no as well as the rule.

**Test the AI judge before trusting it.** One judge agreed with me on 97 of 98 checks. But it had graded only 34 of the 40 answers, its grading rules had been improved on those same answers, and I had changed eight of my labels after Claude Code questioned them. So I labelled 20 new answers before any judge saw them, and only one of six setups reached the target, with no margin. The judges therefore give information only. The fixed checks are no more accurate, but they give the same verdict every time.

**Know the limits of the gate.** Its 15 questions were chosen because the current bot passes them, so it notices when the bot gets worse and does not measure how good it is. A pull request can also edit the gate's own rules, and the repository owner can override it.

**Independence matters.** Claude Code drafted the final questions and also wrote the bot's instructions. Next time, someone else should write the final test.

## Run it yourself

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com/), and Ollama must be running (`ollama serve`, or the desktop app). No key is needed.

```
git clone https://github.com/faisal-koradiya/botverdict && cd botverdict
ollama pull qwen3.5:4b
uv run python -m bot "Can I return a sale item?"
```

To see replies without installing anything, open the [chat page](https://faisal-koradiya.github.io/botverdict/chat.html). It replays saved replies to the 70 questions.

<details>
<summary>Run the 50 development questions and the gate</summary>

```
uv run python -m evals.run dev --out results/my-run
uv run python -m evals.score results/my-run
uv run python -m evals.gate results/my-run
```

The 50 questions took about 20 minutes on GitHub's machines. Expect roughly 40 to 44 passes. Answers can differ from one machine to another.

The AI judge is optional. With a free Groq key, this asks only the grading rule that passed, which fits in the limit of 100 requests a day:

```
GROQ_API_KEY=your-key JUDGE_MODEL=groq/openai/gpt-oss-120b JUDGE_RUBRICS=correctness uv run python -m evals.judges.judge results/my-run
```

</details>

The bot and the judges run on free services. The store, "A - Mart", is fictional, and any resemblance to a real business is coincidental. [MIT license](LICENSE).
