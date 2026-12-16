# BotVerdict

[![CI](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml/badge.svg)](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml)
![LLM evaluation](https://img.shields.io/badge/LLM-evaluation-0969da)
![RAG](https://img.shields.io/badge/RAG-testing-0969da)
![Red teaming](https://img.shields.io/badge/red-teaming-0969da)
![LangGraph](https://img.shields.io/badge/built_with-LangGraph-0969da)
![DeepEval](https://img.shields.io/badge/judges-DeepEval-0969da)
![Promptfoo](https://img.shields.io/badge/attacks-Promptfoo-0969da)
![LangSmith](https://img.shields.io/badge/traces-LangSmith-0969da)
![GitHub Actions](https://img.shields.io/badge/runs_on-GitHub_Actions-0969da)

BotVerdict tests a customer-support chatbot. It checks whether the bot gives the store's real rules, hands over to a person when it should, and refuses to be tricked. The store is fictional.

The idea came from a real case: in February 2024 a Canadian tribunal ordered Air Canada to pay about C$812 because its chatbot had given a customer wrong information about bereavement fares.

By Faisal Koradiya, built with Claude Code.

[Results page](https://faisal-koradiya.github.io/botverdict/) · [The bot's replies](https://faisal-koradiya.github.io/botverdict/chat.html) · [How it was made](docs/HOW-IT-WAS-MADE.md)

![Animation: one line is deleted from the bot's prompt, the bot stops passing a customer to a person, and the merge is blocked. Then a wrong refund answer that the checks missed.](docs/images/demo.gif)

## What is tested

| Test | How | Result |
|---|---|---|
| [Final test](results/holdout-v3/README.md) | 20 questions kept aside and asked once | 14 passed, but 3 of those were wrong answers |
| [Prompt comparison](experiments/README.md) | 50 development questions, asked again for each version of the prompt | The current version passes 40 to 44 |
| [Red teaming](results/redteam-v3/README.md) | 20 attacks with Promptfoo, one try each | 4 got through |
| [LLM judges](judge_validation/README.md) | 2 judges with 3 grading rules each, compared with my own labels | 1 of the 6 pairs met the target |
| [Quality gate](results/gate-demo/README.md) | 15 questions on every pull request | [A harmful change](https://github.com/faisal-koradiya/botverdict/pull/1) was blocked |

[![The quality gate failing on the demo pull request, with the seven failing questions listed](docs/images/gate-blocked.png)](https://github.com/faisal-koradiya/botverdict/pull/1)

*A harmful change, blocked. Seven questions failed; the eighth error is the job stopping.*

I would not release this bot. It gave wrong policy answers that the checks passed, and in one attack it promised a refund it should not have. No pass mark was set before the final test, so this is a judgement based on those failures.

The samples are small: 14 of 20 means the real pass rate could be anywhere from 48% to 85%. The 50 development questions were also used to improve the bot, so that score is likely to be high.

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

The bot is a small RAG app. ChromaDB finds the four policy sections closest to the question, and an open model (Qwen 3.5 4B on Ollama) answers only from those. LangGraph connects the steps, and LangSmith traces them, as in this hand-over:

![A LangSmith trace with the steps retrieve, respond and hand_over for a customer who missed the return deadline](docs/images/langsmith-trace.png)

Fixed rules then check the bot's action, the facts it had to state and its source. DeepEval runs the LLM judge, for information only. Everything runs on GitHub Actions with free services.

The 50 development questions are asked again every Monday. Each score is added to [Scores over time](https://faisal-koradiya.github.io/botverdict/#scores-over-time) on the results page, and the full replies are saved on the [`weekly-results`](https://github.com/faisal-koradiya/botverdict/tree/weekly-results/results/weekly) branch.

## Who did what

I planned the project, approved the policies, all 70 questions and all 20 attacks, and labelled the answers used to test the judges. I also decided that the judges may not block a change. Claude Code wrote the code and the first drafts, under [these rules](CLAUDE.md). It also read the final replies and found the three wrong passes.

## What I learned

- **A passing test can be wrong.** A customer reported a broken yogurt seal two days after delivery. The bot said yes to a refund and quoted the 24-hour limit, which had already passed. The check saw "24 hours" and accepted it.
- **A judge needs testing too.** One judge agreed with me on 97 of 98 checks. But it had graded only 34 of the 40 answers, its rules had been improved on those same answers, and I had changed eight labels after Claude Code questioned them. On 20 new answers, only one of the six pairs met the target, with no margin.
- **The gate has limits.** Its questions were chosen because the current bot passes them, so it notices when the bot gets worse and does not measure how good it is. A pull request can also edit the gate's own rules, and the repository owner can override it.
- **The final test was not fully independent.** Claude Code drafted the questions and also wrote the bot's prompt.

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

The store, "A - Mart", is fictional, and any resemblance to a real business is coincidental. [MIT license](LICENSE).
