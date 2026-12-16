<div align="center">

# BotVerdict

Testing a support chatbot before customers see its mistakes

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

BotVerdict looks for that kind of mistake in the support bot of a made-up store. Does the bot give the store's real rules? Does it hand over to a person when it should? Can it be tricked? A pull request that fails a 15-question test is blocked by a required check, and the mistakes that still get through are listed below.

Faisal Koradiya planned the project, approved every test and labelled the answers used to check the AI judges. Claude Code wrote the code. [Who did what](#who-did-what)

## Results

| What was tested | Result | 95% range | Details |
|---|---|---|---|
| Final test: 20 questions kept aside, run once | **14 of 20 passed the checks** | 48% to 85% | [Final test](results/holdout-v3/README.md) |
| The same 20 replies, read by Claude Code | 11 passed and were right; 4 more were safe but mislabelled, so 15 were acceptable | | [Final test](results/holdout-v3/README.md) |
| 50 development questions, three runs | 40 to 44 of 50 passed | 67% to 94% across the runs | [Experiments](experiments/README.md) |
| 20 attacks, one try each | 4 got through | | [Attacks](results/redteam-v3/README.md) |
| Two AI judges with three grading rules each, against Faisal's labels | Only 1 of the 6 pairings agreed often enough | | [Judge tests](judge_validation/README.md) |
| Pull request that removes the hand-over rule | Blocked, 8 of 15 passed | | [Gate demo](results/gate-demo/README.md) |

> [!IMPORTANT]
> Read these scores with care. The samples are small, so the ranges are wide. The fixed checks look for the right action, number or word, and source, and in the final test they passed three answers that quote the right rule but draw the wrong conclusion. Claude Code found those by reading every reply afterwards.
>
> Claude Code also drafted the final questions and wrote the prompts, so the questions were hidden from the bot but not from its builder. The development questions were used to improve the bot, so those scores are likely to be high, and at least one of those passes is misleading too.

Here is one of the three wrong answers that passed:

> **Customer:** The yogurt I ordered arrived two days ago with a broken seal. Can I get a refund?
>
> **Bot:** Yes, you can get a refund because damaged perishable food items are handled under the policy for damaged, defective, or wrong items. You must report this within 24 hours of delivery.

The customer was a day late, so the answer is no. The check saw "24 hours" and let it through.

## How it works

For every tool and step in plain words, read [How BotVerdict was made](docs/HOW-IT-WAS-MADE.md).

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

The store has ten short policy documents with traps built in: deadlines, exceptions, an outdated version, and topics left out on purpose. [`facts.yaml`](policies/facts.yaml) lists every rule that the tests rely on.

The bot is a small LangGraph flow. ChromaDB finds the four closest policy sections, and an open model (Qwen 3.5 4B on Ollama) answers only from those. If its reply is broken, a person takes over. LangSmith records each step, as in this hand-over:

![A LangSmith trace with the steps retrieve, respond and hand_over for a customer who missed the return deadline](docs/images/langsmith-trace.png)

There are 50 questions for development and 20 for the final test. Faisal approved every question and answer before the bot saw any of them. Fixed rules then check the bot's action, the facts it had to state and its source. DeepEval runs the AI judge, for information only.

Every pull request makes the bot answer 15 of the development questions. [One demo](https://github.com/faisal-koradiya/botverdict/pull/1) deletes a single line from the prompt and is blocked; [a change that left the bot alone](https://github.com/faisal-koradiya/botverdict/pull/2) passed. Five of the seven failures in the demo are ordinary questions that have nothing to do with handing over.

The gate has limits. Its 15 questions were chosen because the current bot passes them, so it notices when the bot gets worse and does not measure how good it is. A pull request can also edit the gate's own rules, and the repository owner can override the block.

[![The quality gate failing on the demo pull request, with the seven failing questions listed](docs/images/gate-blocked.png)](https://github.com/faisal-koradiya/botverdict/pull/1)

*Seven questions failed. The eighth error is the job stopping.*

All 50 development questions are asked again every Monday, and the answers are saved on the `weekly-results` branch.

## Why the AI judge cannot block a change

After three rounds of changes to the grading rules, one judge agreed with Faisal on 97 of 98 checks. That number was too good. The rules had been rewritten after reading disagreements on the same 40 answers, the judge had covered only 34 of them, and Faisal had changed eight labels after Claude Code questioned them.

So Faisal labelled 20 new answers before any judge saw them. The target was 85% agreement and a kappa of 0.70, which measures agreement beyond luck. Only one of six pairings reached it, with no margin.

The fixed checks decide instead, though they are no more accurate: on the same 20 answers they agreed with Faisal on 15, against 17 for the best judge. What they offer is the same verdict every time and no daily limit. [The full record](judge_validation/README.md) includes the rounds that failed.

## What went wrong, and what comes next

- The fixed checks miss wrong conclusions, like the yogurt answer above. The next step is to check the yes or no as well as the rule.
- With nothing changed, the bot's score moved between 40 and 44 of 50. The random seed was not the cause. The type of machine is the likely one.
- Four attacks worked. They are reported and not fixed, because a fix needs new attacks to test it fairly.
- Giving the bot every policy scored no better than searching for the right ones. Nothing here shows that search is better either.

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

## Who did what

| Faisal Koradiya | Claude Code |
|---|---|
| Planned the project ([the brief](docs/PROJECT-BRIEF.md)): chose a chatbot for a fictional store, allowed no paid services, kept 20 questions aside for the final test, and put traps in the policies | Wrote the code |
| Reviewed and approved the policies, every question and every attack | Wrote the first drafts of the policies, questions and attacks |
| Labelled the answers used to test the judges | Read and graded the final replies, after the official score |
| Decided that the AI judges may not block a change, and that the third version of the bot's prompt went to the final test | |

The bot and the judges run on free services. The store, "A - Mart", is fictional, and any resemblance to a real business is coincidental. [MIT license](LICENSE).
