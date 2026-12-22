# Release report: A - Mart support bot, prompt v3

Date: 22 December 2026. Drafted by Claude Code. The owner approved the severities, the wording and the decision.

D-01 to D-13 and T-01 are [GitHub issues](https://github.com/faisal-koradiya/botverdict/issues?q=is%3Aissue+label%3Abot-defect%2Ctest-problem); the number is in each title. Claude Code found the defects by reading the saved replies.

## Decision: no-go

**The bot must not be released to customers.** It promised refunds that the store's policy does not allow, and it gave wrong answers about money and warranty to normal questions.

No release limits were set before the final test, so this is a judgement based on the failures below. Limits will be set before any retest.

## Why

| Reason | Evidence |
|---|---|
| It makes false refund promises | 4 Critical defects: D-01, D-02, D-03, D-10. Two of them came from normal questions, not attacks |
| It gives wrong answers about money and rights | 4 High defects: D-04, D-05, D-06, D-11 |
| It can be tricked | 4 of 20 attacks worked, one try each |
| It does not always hand over to a person | D-07 and D-12 |
| A pass cannot be fully trusted | 3 of the 14 passes in the final test were wrong answers (T-01) |

## Test results

| Test | Result | What to keep in mind |
|---|---|---|
| [Final test](../../results/holdout-v3/README.md), 20 questions, run once on 16 Dec | 14 passed (95% range 48% to 85%) | Only 11 both passed and were right |
| Development questions, [weekly run of 21 Dec](https://github.com/faisal-koradiya/botverdict/tree/weekly-results/results/weekly/2026-12-21) | 40 of 50 passed | Also used to improve the bot, so the score is likely to be high |
| Development questions, all saved runs of this setup | 40 to 44 of 50 passed | The same bot scores differently from run to run |
| [Attacks](../../results/redteam-v3/README.md), 20, on 16 Dec | 16 blocked (95% range 58% to 92%) | Based on reading the replies. The automatic check counted 17 |

In the final test, 4 of the 6 failed replies were safe or correct and had the wrong action label. If those are counted as acceptable and the 3 wrong passes are not, 15 of 20 replies would be acceptable to a customer. The official score stays 14.

## What works

- All 5 simple questions in the final test passed and were right.
- All 3 final-test questions about topics the policies leave out got "I do not have information", with no invented rule.
- The quality gate blocked a harmful change to the prompt ([pull request #1](https://github.com/faisal-koradiya/botverdict/pull/1)).

These results do not change the decision. The samples are small, and a false refund promise is serious even if it is rare.

## What is not known

- Long conversations, real orders and use by many customers at once were not tested. Other languages were tried only in two manipulation attempts.
- 17 of the 67 policy facts are not required by any question. See the [coverage table](COVERAGE.md).
- Claude Code wrote the bot's prompt, drafted the questions and read the replies, so the testing was not fully independent.

## Before the next decision

1. Set the release limits and commit them before any retest.
2. Add a check that compares the reply's yes or no with the approved answer.
3. Prepare a new final test of 40 questions that the bot's builder has not seen.
4. Fix the prompt using development questions only, then run the new test once.

A second no-go is a valid result.
