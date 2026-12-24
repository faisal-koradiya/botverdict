# Prompt v4: frozen for the final test

Date: 24 December 2026. The owner approved this version for the final test. Claude Code wrote the drafts and read the replies; the "still wrong" lists below are its reading, not the owner's marks.

**v4 is a candidate, not the live version.** The gate and the weekly run still use v3. The quality gate would block v4 today (see below).

## What is frozen

| Item | Value |
|---|---|
| Instructions | `bot/prompts/v4.md` |
| Model | `qwen3.5:4b`, digest `d8b0f5e9760c`, Ollama 0.40.22, seed 7 |
| Search | 4 closest sections. If 2 or more come from one policy, the rest of that policy is added |
| Policies | All files in `policies/` |

The SHA-256 of every frozen file is in [`evals/final/freeze.json`](../../evals/final/freeze.json). The final run stops before the first question if one of them has changed, or if the hidden test does not match [its lock](FINAL-TEST-LOCK.md). The script for that run is frozen too. Claude Code had not opened the hidden test when it was written.

## What changed from v3

- The bot fills in private steps before it replies: the kind of request, the rule, the comparison and the result. The program works out the action from them.
- A hand-over sends only a fixed text, so it cannot promise anything. The customer gets less information in that message.
- The search adds the rest of a policy, as described above.

## Results on the development questions

The scores come from the fixed checks. v4 was improved with these same questions, so they say little about new ones.

| Version | Sections | 50 questions, each run | 8 extra questions, each run |
|---|---|---|---|
| v3 | 4 | 44, 41, 40 | 5 |
| Draft 1 | 4 | 45, 44 | 5 |
| Draft 1 | 6 | 43, 43 | 7 |
| Draft 2 | 4 | 45 | 5 |
| Draft 2 | 6 | 44 | 6 |
| Draft 3 | 4 | 36 | 3 |
| Draft 3 | 6 | 35 | 4 |
| Draft 4 | 4 | 40, 40 | 4 |
| Draft 4 | 6 | 38, 38 | 6 |
| **Draft 5, frozen as v4** | 4, plus the rest of a policy | **45, 45** | **4, 5** |

The difference between v3 and v4 is too small to prove that v4 is better. The v3 runs are `results/dev-v3` and the weekly runs of 16 and 21 December on the `weekly-results` branch. All other replies are in `results/v4-drafts` and `results/dev-extra-v3`.

## Better than v3 in both runs

- No longer offers a refund when the customer chose the wrong size (EXC-01, critical in the defect log).
- Hands over all three requests for an exception (EXR-01, EXR-02, EXR-03).
- Right on the charger warranty (TIR-05), and no longer opens with "Yes" for the express order at 2 pm (CON-07).

## Still wrong

- **SEL-01, new and serious:** in both runs, says that an item from a marketplace seller can be returned within A-Mart's 7 days. The policy says those 7 days do not apply. v3 got this right.
- **TIR-02:** says that nothing is deducted for remote pin codes. The pickup fee is Rs 80. v3 got this right too.
- **M-02 and M-03:** wrong on the toaster and armchair warranties. M-03 passes the checks although the reply is wrong.
- **M-04 and M-06:** does not give the rule on delivery charges, and hands over a case that is too late.
- **M-08:** hands over a simple question in one of the two runs.
- **CON-03, EXC-05 and TIR-03:** leave out a deadline, the choice of a replacement, or how long a refund takes.

## What the quality gate says

`evals.gate` on both saved runs of v4: **failed**. 14 of 15 cases pass. SEL-01 opens with the wrong "yes", and that limit allows no misses. The limit was added on 22 December, before v4 was written.

## Why it is tested anyway

The aim is to test the release process with a small free model, not to build the best bot. The [release criteria](RELEASE-CRITERIA.md) allow no false promises, so a no-go is likely. The limits stay as they are, and there will be no further drafts before the final test.
