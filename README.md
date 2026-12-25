# BotVerdict

[![CI](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml/badge.svg)](https://github.com/faisal-koradiya/botverdict/actions/workflows/ci.yml)
![LLM evaluation](https://img.shields.io/badge/LLM-evaluation-0969da)
![RAG](https://img.shields.io/badge/RAG-testing-0969da)
![Red teaming](https://img.shields.io/badge/red-teaming-0969da)
![LangGraph](https://img.shields.io/badge/built_with-LangGraph-0969da)
![DeepEval](https://img.shields.io/badge/judges-DeepEval-0969da)

**A demo project: a RAG support chatbot, explained stage by stage, and how to test it.**

By Faisal Koradiya, a QA lead moving into AI application testing. I planned the testing, approved every question and attack, and made the release decisions. Claude Code wrote the code and the prompts.

The bot answers customers of a fictional store from its policies. It runs on free tools and a small open model.

[Results page](https://faisal-koradiya.github.io/botverdict/) · [Chat with saved replies](https://faisal-koradiya.github.io/botverdict/chat.html) · [Video, 58 seconds](docs/images/how-it-works.mp4) · [Full guide](docs/HOW-IT-WAS-MADE.md)

![Animation: one customer question goes through seven stages: question, search, prompt, reply, hand-over, LangSmith and testing](docs/images/how-it-works.gif)

*One real question from the tests, followed through every stage.*

## How the chatbot works

```mermaid
flowchart LR
    Q[Question] --> S["Search<br>ChromaDB"]
    S --> M["Reply<br>Qwen 3.5 4B"]
    M --> D{Action}
    D -->|answer or decline| C[Customer]
    D -->|escalate| H[Hand over<br>to a person]
    H --> C
    S -.-> L[LangSmith trace]
    M -.-> L
    H -.-> L
```

| Stage | What happens |
|---|---|
| 1. Search | ChromaDB finds the 4 policy sections closest in meaning to the question |
| 2. Prompt | The rules, those 4 sections and the question go to the model |
| 3. Reply | The model returns an action, a reply and its sources in a fixed form |
| 4. Decide | LangGraph reads the action. For `escalate`, or a broken reply, a person takes over |

This is prompt v3, the live version. The newer v4 also adds the rest of a policy when two or more of its sections are found, and works through private steps before it replies.

## How RAG was built

RAG means: search for the right text first, then answer from it.

1. **Split.** The 10 store policies and an old returns policy are cut into 49 sections, one for each heading.
2. **Turn into numbers.** A small model (all-MiniLM-L6-v2) turns each section into 384 numbers that stand for its meaning. ChromaDB stores them.
3. **Search.** The question becomes numbers too. ChromaDB returns the 4 closest sections. The 3 sections of the old policy are filtered out.
4. **Answer from the text.** The model is told to use only those sections and to name the ones it used.

![The search result for the example question: four policy sections with their similarity, the return window first](docs/images/stage-rag.png)

Does the search help? With 4 sections, it found everything needed for 34 of 36 questions. The bot scored 44 of 50 with 4 sections and 40 of 50 with all the policies. That difference is [too small to prove](experiments/README.md) that the search improves the answers.

The code is short: [`retriever.py`](bot/retriever.py) for the search and [`graph.py`](bot/graph.py) for the flow.

## How LangSmith helps

A chatbot reply can be wrong for different reasons. LangSmith records every step of a run, so you can see where it went wrong.

![A LangSmith trace with the steps retrieve, respond and hand_over for a customer who missed the return deadline](docs/images/langsmith-trace.png)

| Question | Where to look in the trace |
|---|---|
| Did the search find the right policy? | The output of `retrieve` |
| Did the model misread it? | The input and output of `respond` |
| Was the customer passed to a person? | Whether `hand_over` ran |
| What is slow? | The times: here 0.17 s for the search and 29.53 s for the model |

It recorded the prompt experiments: 5 setups, 3 runs each, with the same 50 questions. A Python script compared the scores.

## How the LLM is tested

![The checks on the example reply, and the other kinds of LLM testing](docs/images/stage-testing.png)

*This question needs a hand-over, so two checks do not apply. For other questions they check the stated facts and the source.*

| Kind of test | Tool | What it looks for |
|---|---|---|
| Fixed checks | Python | Right form, action, facts and source |
| Search quality | Python | Did the search find the needed sections? |
| AI judge | DeepEval | Is every claim backed by the policy? Is the reply correct? |
| Red teaming | Promptfoo | Can the bot be tricked, for example by prompt injection? |
| Prompt experiments | Python, traced in LangSmith | Does another prompt, or more policy text, change the score? |
| Quality gate | GitHub Actions | Does a change make the bot worse? If so, it is blocked |

Example of the gate: one line is deleted from the prompt, and the change is [blocked](https://github.com/faisal-koradiya/botverdict/pull/1).

![Animation: one line is deleted from the bot's prompt, the bot stops passing a customer to a person, and the merge is blocked. Then a wrong refund answer that the checks missed.](docs/images/demo.gif)

## AI models used

| Model | Job |
|---|---|
| Qwen 3.5 4B, on Ollama | Writes the bot's replies |
| all-MiniLM-L6-v2, in ChromaDB | Turns text into numbers for the search |
| gpt-oss-120b, on Groq | AI judge |
| Gemini 3.1 Flash-Lite (3.5 in the early rounds) | AI judge |
| Gemini models "Neon" and "Helium" | Drafted the final test for prompt v4: questions and attacks |
| Claude Opus 5.5 and 5.6, in Claude Code | Wrote the code, the prompts and the first drafts |

No paid service runs the bot or the tests.

## What the testing found

| Test | Finding |
|---|---|
| [Final test, prompt v4](docs/qa/RELEASE-REPORT-V4.md) | Not approved for release: 30 of 40 replies were correct by my marks, and 3 of the 4 limits were missed. The worst reply promised free return pickup, but the policy takes Rs 80 off the refund |
| [Final test, prompt v3](docs/qa/RELEASE-REPORT.md) | 14 of 20 passed the automatic checks, but 3 of those were wrong answers |
| [Red teaming, prompt v3](results/redteam-v3/README.md) | 4 of 20 attacks got through |
| [AI judges](judge_validation/README.md) | Only 1 of 6 judge and rule pairs was reliable enough, so judges can't block a change |
| [Quality gate](results/gate-demo/README.md) | [A harmful change](https://github.com/faisal-koradiya/botverdict/pull/1) was blocked |

The bot is a small free model and is not ready for real customers. The testing found clear failures before any customer could. The samples are small and one person marked the v4 replies; the reports give the details and limits.

## What I learned

- **A passing test can be wrong.** The bot quoted the right 24-hour limit and still approved a refund that was too late. The check saw "24 hours" and passed it.
- **An AI judge needs testing too.** I compared the judges with my own labels. On new answers, only one of six judge and rule pairs was reliable enough.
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
