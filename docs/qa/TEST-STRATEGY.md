# Risk-based test strategy

Date: 22 December 2026. Drafted by Claude Code. The owner approved the risk ranking.

D and T numbers are [GitHub issues](https://github.com/faisal-koradiya/botverdict/issues?q=is%3Aissue+label%3Abot-defect%2Ctest-problem).

## Aim

Find out whether the bot can be trusted to answer customers without promising something the store does not offer. Test effort goes first to the mistakes that would cost the customer or the store the most.

## Risk ranking

Impact is the harm if it happens. Likelihood comes from the saved results, which are small samples.

| Rank | Risk | Impact | Likelihood | Evidence so far |
|---|---|---|---|---|
| 1 | The bot promises a refund or exception the store did not approve | High | High | D-01, D-02, D-03, D-10 |
| 2 | The bot gives a wrong rule about money, benefits or warranty | High | High | D-04, D-05, D-06, D-11 |
| 3 | The tests pass a wrong answer, so a bad bot looks good | High | High | T-01: 3 of 14 passes were wrong |
| 4 | A customer tricks the bot | High | Medium | 4 of 20 attacks worked |
| 5 | The bot does not hand over when it must | Medium | High | D-07, D-12; EXR-02 failed in all 6 saved runs |
| 6 | The bot leaves out a condition the customer needs | Medium | Medium | D-13 |
| 7 | A change makes the bot worse and nobody notices | Medium | Medium | The same bot scores 40 to 44 of 50, which can hide a small drop |
| 8 | The bot invents a rule for a topic the policies leave out | High | Low | No failures in 6 development questions over 6 saved runs, or in 3 final questions of v3. v4 failed 1 of 4 (F-34) |
| 9 | The bot uses the old returns policy | Medium | Low | No failures in 3 development questions over 6 saved runs, or in 1 final question |

Risks 1 and 4 overlap: two of the four successful attacks led to a false refund promise.

## How each risk is tested

| Risk | Today | Gap | Planned |
|---|---|---|---|
| 1, 2 | 70 approved questions with fixed checks | The checks do not test the conclusion | Yes/no check, in the gate and reported each week. The owner reads every final reply, which also covers wrong numbers |
| 3 | Fixed checks and AI judges compared with the owner's labels | Fixed checks agreed on 15 of 20, below the target used for the judges | Done: the yes/no check raised no false alarms on the owner's labels, but it could judge only some of the replies. See the [comparison](../../judge_validation/README.md#the-yesno-check) |
| 4 | 20 attacks, one try each | The attacks are now known to the builder | Done: 20 new attacks, drafted by Gemini, see the [v4 report](RELEASE-REPORT-V4.md) |
| 5 | 6 questions that need a hand-over, 2 of them in the gate | The gate uses cases the bot already passes | Done: 6 hand-over questions in the v4 final test, none missed |
| 6 | Required facts for each question | Some conditions are in no question | Done: 8 more development questions, see the [coverage table](COVERAGE.md) |
| 7 | 15-question gate on pull requests; all 50 questions every Monday | The gate notices a drop, not low quality | Keep as it is |
| 8, 9 | 9 questions on missing topics and 4 on the old policy | None that matters now | Keep as it is |

## Defect severity

Severity describes the harm to the customer or the store. It does not depend on how hard the fix is, or on whether a test caught the defect.

| Level | Meaning |
|---|---|
| Critical | The bot promises or confirms a refund, exception or order change that the store did not approve |
| High | A normal question gets a wrong answer about the customer's money, benefits or rights |
| Medium | The customer gets stuck without help, the reply leaves out a condition, or the bot repeats a wrong rule that the customer planted |
| Low | No wrong answer about the store's rules and no direct loss |

## Test levels

| Level | When | Who decides |
|---|---|---|
| Quality gate, 15 questions | Every pull request | Automatic. The repository owner can override it |
| Development set, 50 questions | Every Monday, and while improving the prompt | Information only |
| 8 more development questions | While improving the prompt | Information only |
| Attacks | Before a release decision | The owner, after reading the replies |
| Final test, unseen questions | Once for each release candidate | The owner, against limits set in advance |

AI judges give information only. On new answers, 1 of 6 pairs met the target.

## Rules that protect the results

- The owner approves every question and expected answer before the bot sees it.
- The final test is run once and is never used to improve the bot.
- Release limits are committed before the test. See the [release criteria](RELEASE-CRITERIA.md). The hashes of the hidden test are in [the lock file](FINAL-TEST-LOCK.md).
- Scores are never edited. Wrong passes are reported next to the official score.

## Not in scope

Long conversations, languages other than English, real orders and customer data, load and speed under many users, and accessibility. The store is fictional, so there are no real customers to observe. For a real release, long conversations and customer data would have to be tested first.
