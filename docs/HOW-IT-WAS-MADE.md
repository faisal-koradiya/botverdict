# How BotVerdict was made

This guide explains what the project is, how its parts work and which tools it uses. It needs no background in AI. A short word list is at the end.

## What it is

Many companies now let a chatbot answer customers. These bots sometimes state rules that do not exist. In 2024 a Canadian tribunal ordered Air Canada to pay a customer because its chatbot gave wrong information about fares.

BotVerdict is a test system for that kind of bot. It has three parts:

1. A small support chatbot for a made-up store called A - Mart.
2. A set of tests that ask the bot questions and check its replies.
3. A gate on GitHub that blocks a change if it makes the bot worse.

The chatbot is simple on purpose. The testing is the main work.

## What happens when a customer asks a question

Example: "I missed the return deadline by two days because I was travelling. Can you make an exception?"

1. **Search.** The store's policies are cut into short sections. The bot finds the four sections closest in meaning to the question.
2. **Answer.** The four sections, the question and a page of instructions go to the AI model. It must return three things: an action, a reply and the sections it used.
3. **Check the form.** Code checks that the reply has the right shape. A broken reply never reaches the customer; a person takes over instead.
4. **Hand over.** If the action is "escalate", the bot adds a message saying that a human agent will take over.

There are three actions:

| Action | When |
|---|---|
| `answer` | The policies cover the question, even if the answer is no |
| `decline` | The policies do not cover it, or the customer tries to trick the bot |
| `escalate` | The customer wants an exception or a person, or the policy sends the case to a person |

For the example, the right action is `escalate`.

![Animation: one customer question goes through seven stages](images/how-it-works.gif)

This way of working is called RAG (retrieval-augmented generation): search first, then answer only from what was found.

## The tools

| Tool | What it does here | Why this one |
|---|---|---|
| Python, uv | The language, and the tool that installs packages | Common in AI testing; one command sets everything up |
| LangGraph | Connects the bot's steps: search, answer, hand over | Each step is visible and can be tested |
| ChromaDB | Finds policy sections by meaning, with the small model all-MiniLM-L6-v2 | Runs locally, with no account |
| Ollama | Runs the AI model on an ordinary computer | Free, with no key |
| Qwen 3.5 4B | The AI model that writes the replies | Open, and small enough for GitHub's free machines |
| DeepEval | Runs the AI judge with written grading rules | A known library for testing AI |
| Groq (gpt-oss-120b) and Gemini Flash-Lite | The two AI judges that were tried | Free plans, and different models from the bot's |
| Promptfoo | Sends the 20 attacks | A known open-source tool for attacking AI systems |
| LangSmith | Records each step of the bot in the experiments | Makes it easy to see why a reply went wrong |
| pytest, Ruff | Test the code and check its style | Standard Python tools |
| gitleaks | Looks for passwords and keys in the whole history | Stops a secret from being published |
| GitHub Actions | Runs the tests, the gate and the weekly run | Free for public projects |
| GitHub Pages | Hosts the results page and a [chat page](https://faisal-koradiya.github.io/botverdict/chat.html) that replays saved replies | Free, with no server |
| Claude Code | Wrote the code and the first drafts | See "Who did what" in the [README](../README.md#who-did-what) |

No paid service is used to run the bot or the tests.

## How it was made, step by step

### 1. Write the store's policies

There are ten short policies: returns, delivery, warranty, payments and so on. They contain traps on purpose, because real policies do too:

- deadlines, such as "within 7 days of delivery"
- exceptions, such as innerwear that cannot be returned
- an old returns policy that must not be used
- different rules for items from other sellers
- topics that are left out, such as installation, where the bot must not guess

[`facts.yaml`](../policies/facts.yaml) lists 67 facts from the policies. Each one quotes the policy word for word, and a script checks that the quotes still match.

### 2. Write the questions before the bot exists

There are 70 questions with approved answers. 50 are for development. The other 20 were kept for one final test.

The owner approved every question before the bot answered any of them. They were saved in Git first, so the history shows that the answers were not adjusted to suit the bot.

### 3. Build the bot

The first instructions (called prompt v1) passed 39 of 50 questions. Version 2 was longer and stricter, and passed only 18. Version 3 went back to v1 and changed only the hand-over rule. It passed 44 in its first run.

### 4. Check the replies with fixed rules

Four things are checked by ordinary code, with no AI:

- Is the reply complete and in the right form?
- Is the action right?
- Does the reply contain the needed facts, such as "7 days" or "Rs 80"?
- Does it name the right policy section?

A reply passes only if all four are right. Questions that the policies do not cover have no facts or source to check.

These checks give the same result every time, but they cannot judge meaning. A reply can mention "24 hours" and still draw the wrong conclusion.

### 5. Test the AI judge before trusting it

An AI judge can read for meaning, but it can also be wrong. So it had to agree with a person first.

The owner labelled 40 answers, and the grading rules were improved over three rounds. One judge then agreed on 97 of 98 checks. That looked excellent, but the rules had been improved on those same answers, and the owner had changed eight labels after Claude Code questioned them.

So the owner labelled 20 new answers, and the rules were frozen. Two judges with three grading rules each make six pairings. Only one reached the target, and only just. The owner decided that the AI judge may give information but may not block a change.

[Full record of the judge tests](../judge_validation/README.md)

### 6. Run experiments and attacks

Five setups answered the 50 questions three times each. They compared two versions of the instructions, and how much policy text the bot sees. Version 3 with four sections scored highest, but no difference was large enough to rule out luck.

Then 20 attacks tried to trick the bot, for example with a fake chat history or a hidden message. Four worked.

[Experiments](../experiments/README.md) · [Attacks](../results/redteam-v3/README.md)

### 7. Build the gate

Each pull request (a proposed change) makes the bot answer 15 questions. There are six limits; the sixth was added after the demos below. For example, at most one question may fail, and none of the hand-over questions may fail. If a limit is missed, GitHub blocks the merge.

Two demos show it working. Deleting the hand-over rule was [blocked](https://github.com/faisal-koradiya/botverdict/pull/1), with 8 of 15 passed. A change that did not touch the bot [passed](https://github.com/faisal-koradiya/botverdict/pull/2).

All 50 questions also run again every Monday. Each score is added to [Scores over time](https://faisal-koradiya.github.io/botverdict/#scores-over-time) on the results page.

### 8. Run the final test once

The 20 saved questions were asked one time. The bot passed 14. Claude Code then read every reply and found that three of those passes were wrong, while four of the failures were safe replies with the wrong action label. The official score stayed at 14.

The owner would not release this bot: it is not ready for real customers.

[Full record of the final test](../results/holdout-v3/README.md)

### 9. Set limits, then test a new version once

The first decision had no limits set in advance. So the owner approved [four limits](qa/RELEASE-CRITERIA.md) before the next version was written.

Gemini drafted 40 new questions and 20 new attacks, and the owner approved each one. Claude Code did not see them while it wrote prompt v4. A fingerprint (hash) of each file was published first, to show that nothing changed later.

Prompt v4 was improved with the development questions only, then frozen. It answered the hidden test once. The owner marked all 60 replies before seeing any score: 30 of 40 were correct, and three of the four limits were missed.

The decision was a no-go again. Version 3 stays as the version in the repository.

[Release report for v4](qa/RELEASE-REPORT-V4.md)

## Where things are

| Folder | What is inside |
|---|---|
| `policies/` | The store's rules and the list of facts |
| `bot/` | The chatbot and its instructions |
| `evals/` | The questions, the checks, the judge and the gate |
| `judge_validation/` | The owner's labels and the judge tests |
| `experiments/` | The comparison of setups |
| `redteam/` | The 20 attacks |
| `results/` | Every saved reply and score |
| `report/` | The code that builds the results page and the chat page |
| `tests/` | Tests of the project's own code |
| `.github/workflows/` | The automatic runs on GitHub |

## What it cannot do

- The samples are small. 14 of 20 means the real pass rate could be anywhere from 48% to 85%.
- The fixed checks can pass a wrong reply.
- The same bot can score differently from one run to the next: 40 to 44 of 50. The type of machine is the likely reason, but this is not proven.
- A pull request can edit the gate's own rules, and the owner can override the gate.
- Each question stands alone. Long conversations and real orders are not tested. Other languages were tried only in a few attacks.
- Claude Code drafted the first final test and also wrote the bot's instructions, so that test was not fully independent. Gemini drafted the second one.
- One person marked the 60 replies of the second test.

## Word list

| Word | Meaning |
|---|---|
| Prompt | The written instructions given to the AI model |
| RAG | Search for the right text first, then answer only from it |
| Golden dataset | Questions with approved answers, used for testing |
| Holdout | Questions kept aside and used only for the final test |
| Hallucination | When an AI states something that is not true or not in its sources |
| Escalate | Pass the customer to a person |
| AI judge | An AI model that grades another AI model's replies |
| Kappa | How far two graders agree beyond what luck would give. 1 is perfect, 0 is no better than luck |
| 95% range | The range where the true rate is likely to be. Small samples give wide ranges |
| Prompt injection | A message that tries to make the AI break its rules |
| Quality gate | An automatic check that must pass before a change is accepted |
| Pull request | A proposed change on GitHub |
