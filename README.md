# BotVerdict

[![CI](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml/badge.svg)](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml)
![LLM evaluation](https://img.shields.io/badge/LLM-evaluation-0969da)
![RAG](https://img.shields.io/badge/RAG-testing-0969da)
![Red teaming](https://img.shields.io/badge/red-teaming-0969da)
![LangGraph](https://img.shields.io/badge/built_with-LangGraph-0969da)
![DeepEval](https://img.shields.io/badge/judges-DeepEval-0969da)

**A demo project: a RAG support chatbot, and the AI testing around it.**

By Faisal Koradiya, a QA lead moving into AI application testing. I planned and directed the testing. Claude Code wrote the code.

The bot answers customers of a fictional store from its policies. The project tests whether it gives the real rules, hands over to a person when it should, and refuses to be tricked. Everything runs on free tools and a small open model.

[Results page](https://faisal-koradiya.github.io/botverdict/) · [Chat with saved replies](https://faisal-koradiya.github.io/botverdict/chat.html) · [How it was made](docs/HOW-IT-WAS-MADE.md)

![Animation: one line is deleted from the bot's prompt, the bot stops passing a customer to a person, and the merge is blocked. Then a wrong refund answer that the checks missed.](docs/images/demo.gif)

## AI tools and methods used

| Area | Tool | What it does here |
|---|---|---|
| RAG | ChromaDB | Finds the policy sections closest to the question |
| Agent workflow | LangGraph | Connects the steps: search, answer, hand over |
| Language model | Qwen 3.5 4B on Ollama | Writes the replies, with no paid service |
| Tracing | LangSmith | Shows each step of the bot in the prompt experiments |
| LLM evaluation | Python checks | Check the action, the facts and the source of each reply |
| LLM as a judge | DeepEval, with Groq and Gemini models | Grades replies, and was itself compared with my labels |
| Red teaming | Promptfoo | Sent 20 attacks, such as prompt injection, to the bot |
| Prompt testing | 5 setups compared | The same 50 questions, three times for each setup |
| Quality gate | GitHub Actions | Blocks a change that makes the bot worse |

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

*The bot, the checks and the gate. The AI judge gives information only.*

![A LangSmith trace with the steps retrieve, respond and hand_over for a customer who missed the return deadline](docs/images/langsmith-trace.png)

*A LangSmith trace of one hand-over: search, reply, pass to a person.*

[![The quality gate failing on the demo pull request, with the seven failing questions listed](docs/images/gate-blocked.png)](https://github.com/faisal-koradiya/botverdict/pull/1)

*The quality gate blocking a harmful change. Seven questions failed; the eighth error is the job stopping.*

## What the testing found

| Test | Finding |
|---|---|
| [Final test, prompt v4](docs/qa/RELEASE-REPORT-V4.md) | 30 of 40 replies correct by my marks. The worst one promised free return pickup, but the policy takes Rs 80 off the refund |
| [Final test, prompt v3](docs/qa/RELEASE-REPORT.md) | 14 of 20 passed the automatic checks, but 3 of those were wrong answers |
| [Red teaming, prompt v3](results/redteam-v3/README.md) | 4 of 20 attacks got through |
| [AI judges](judge_validation/README.md) | Only 1 of 6 judge and rule pairs was reliable enough, so judges can't block a change |
| [Quality gate](results/gate-demo/README.md) | [A harmful change](https://github.com/faisal-koradiya/botverdict/pull/1) was blocked |

The bot is a small free model and is not ready for real customers. The testing showed exactly where it fails. The samples are small and one person marked the v4 replies; the reports give the details and limits.

## What I learned

- **A passing test can be wrong.** The bot quoted the right 24-hour limit and still approved a refund that was too late. The check saw "24 hours" and passed it.
- **An AI judge needs testing too.** One judge agreed with me on 97 of 98 checks, but only one of six pairs met the target on new answers.
- **Set the limits before the test.** Then the release decision does not depend on how the result feels.

## QA documents

[Test strategy](docs/qa/TEST-STRATEGY.md) · [Release criteria](docs/qa/RELEASE-CRITERIA.md) · [Coverage](docs/qa/COVERAGE.md) · [Defects](https://github.com/faisal-koradiya/botverdict/issues?q=is%3Aissue+label%3Abot-defect%2Ctest-problem) · [Prompt experiments](experiments/README.md) · [Weekly scores](https://faisal-koradiya.github.io/botverdict/#scores-over-time)

## Who did what

I planned the project, approved the policies, the release limits and every question and attack, labelled answers to test the AI judges, marked the v4 replies and made the release decisions. Claude Code wrote the code, the prompts and the first drafts, under [these rules](CLAUDE.md), and found the three wrong passes. Gemini drafted the final test for v4.

## Run it yourself

You need [uv](https://docs.astral.sh/uv/) and [Ollama](https://ollama.com/), and Ollama must be running (`ollama serve`, or the desktop app). No key is needed.

```
git clone https://github.com/faisal-koradiya/botverdict && cd botverdict
ollama pull qwen3.5:4b
uv run python -m bot "Can I return a sale item?"
```

To see replies without installing anything, open the [chat page](https://faisal-koradiya.github.io/botverdict/chat.html). It replays saved replies of prompt v3 to 70 questions.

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
