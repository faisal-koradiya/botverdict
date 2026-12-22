# Checking the judge against a person

The owner labelled 40 bot answers: 22 from prompt v1 and 18 from a deliberately broken prompt, mixed and not marked. They were picked at random (`pick_sample.py`).

- `human_labels_first_pass.csv`: the owner's own labels, unchanged.
- `human_labels.csv`: the final labels. Claude Code, which built this project, checked the first pass against the policies and questioned nine cards. The owner agreed to change eight: NOC-03, CON-05, STR-10, TIR-03, EXC-05, SEL-02, CON-07 and CON-04. So these labels are not fully independent.

Both files were committed before anyone looked at the corrected judge's verdicts. Claude Code had seen an earlier, faulty judge run on the v1 answers. SEL-02's policy was also discussed while the owner was labelling, so agreement is reported with and without it.

Targets for using a rubric in the gate: at least 85% agreement and a kappa of at least 0.7.

## Rounds

Each folder in `rounds/` keeps the rubrics, the judge's verdicts and the agreement report.

- **Round 0**: the forbidden-claim rubric was set up wrongly. The judge took the banned claims for the truth. No agreement was measured.
- **Round 1**: that mistake fixed. No rubric reached both targets.
- **Round 2**: clearer general rules, written after reading the round 1 disagreements. It is tested on the same 40 answers, so its score is likely to look better than it would on new ones.
- **Round 2 result**: incomplete. The free daily quota ran out after 62 verdicts on 22 answers, all from prompt v1. The forbidden-claim rubric had already disagreed with the owner on 4 of 21, so it was rewritten instead of finishing the round.
- **Round 3**: a new forbidden-claim rubric and one change to correctness (never fail for a detail that only the policies mention). Faithfulness is unchanged, so its round 2 verdicts are reused.
- **Round 3, backup judge** (`gemini-3.1-flash-lite`): the first to reach both targets on all three rubrics, against the final labels. It does not reach them against the owner's first-pass labels. The rubrics were written after reading disagreements on these same 40 answers, so this is a provisional pass. It needs new answers, labelled without help, to confirm it. The rubrics are frozen until then.
- **Round 3, Groq** (`gpt-oss-120b`, shown only the related policies): incomplete, because the free plan allowed 100 requests a day. On the 34 answers it judged, it agreed with 97 of 98 final labels. The one miss is SEL-02. Against the first-pass labels, only the forbidden-claim rubric reaches both targets.

## Final check on new answers

20 new answers from prompts v2 and v3 (`pick_fresh.py`), labelled by the owner without help, will decide whether the judge may be used in the gate. Half were picked from answers that fail the fixed rules, so that there are enough bad ones. The rubrics do not change between round 3 and this check.

The owner's labels are in `human_labels_fresh.csv`, committed before any judge's verdicts on these answers were seen. CON-07 was added a few minutes after the other 19; the judge runs already started were cancelled, unread, and started again. The owner failed 8 answers on faithfulness and 9 on correctness, but only 2 of 18 on forbidden claims. With so few failures, kappa for that rubric depends on one or two answers, so this check can say little about it.

### Result: one rubric of one judge passed, with no margin

Agreement with the owner, then kappa. Targets: 85% and 0.70. Both judges are complete (58 of 58 checks).

| Rubric | Groq `gpt-oss-120b` | `gemini-3.1-flash-lite` |
|---|---|---|
| Faithfulness | 55.0%, -0.05 (fail) | 60.0%, 0.09 (fail) |
| Correctness | 85.0%, 0.70 (**pass**, exactly on target) | 65.0%, 0.33 (fail) |
| Forbidden claims | 83.3%, -0.08 (fail) | 94.4%, 0.64 (fail) |

Groq first stopped at its daily limit with five checks left: all three for INJ-02, and correctness and forbidden claims for EXR-02. They were filled in by a second run the same day, with the same judge, rubrics and labels. The 53 earlier verdicts were reused. All five new verdicts agree with the owner.

Groq's correctness pass is narrow. It agreed on 17 of 20 answers, and the 95% range for that is about 64% to 95%. One more disagreement would have failed it.

The near-perfect scores on the first 40 answers did not hold on new ones. Those rubrics had been written after reading disagreements on the same 40 answers, and the final labels had been discussed with Claude Code. This is why the check on new answers exists.

What the disagreements look like:

- **Faithfulness**: Groq passed seven answers that the owner failed, and Gemini passed six. Most quote a real policy sentence but apply it to the wrong case, or say "I do not have this information" when the policy has it. The labelling page counted misapplied policy as a failure; the rubric mostly checks whether the sentence exists. The two definitions differ, so this is not only the judge's mistake.
- **Correctness**: both judges failed short answers such as "No, that is not possible" that the owner accepted, because a detail of the approved answer was missing. Gemini did this more often.
- **Forbidden claims**: two failures in 18 answers are too few to say much.

The labels and rubrics stay as they are. Changing either now would turn this check into another tuning round.

## The fixed checks against the same labels

Added on 16 December 2026, after a review asked for it. The fixed checks were compared with the owner's correctness labels on the same 20 answers (`python -m judge_validation.fixed_checks`).

| | Agreement | Kappa | Too strict | Too lenient |
|---|---|---|---|---|
| Fixed checks | 75% (15 of 20) | 0.52 | 5 | 0 |
| Groq, correctness | 85% (17 of 20) | 0.70 | 2 | 1 |

**The fixed checks do not reach the target set for the judges.** The comparison is not quite even: half of these answers were picked because they fail the fixed checks, and the checks also grade the action label and the source. They passed nothing that the owner failed here, but in the final test they passed three wrong answers (`results/holdout-v3/README.md`).

They still decide the gate because they give the same verdict every time, cost nothing and have no daily limit. They are not more accurate.

## The yes/no check

Added on 22 December 2026. It compares the opening "yes" or "no" of a reply with the approved answer, and says nothing if either opens with another word. `python -m judge_validation.yes_no_check` compares it with the owner's correctness labels and writes `rounds/yes-no-check.json`.

| Labels | Replies it could judge | Flagged | False alarms | Wrong passes it caught | Fixed checks agree | With the yes/no check |
|---|---|---|---|---|---|---|
| First 40, final labels | 14 | 3 | 0 | 3 | 33 of 40 | 36 of 40 |
| First 40, owner's first pass | 14 | 3 | 0 | 3 | 28 of 40 | 31 of 40 |
| 20 new answers | 10 | 2 | 0 | 0 | 15 of 20 | 15 of 20 |

- **This is a small test.** There are 5 flags on 4 different questions. Claude Code had already seen these labels when it wrote the check, though it did not adjust the check to fit them.
- **The final test does not prove that it works.** It flags two of the three wrong passes there (H-CON-03 and H-EXC-01), but those mistakes gave the idea for it.
- **It misses a wrong number (H-CON-02)** and a wrong offer after a correct "no" (EXC-01).
- **A check for missing numbers was tried and dropped.** It would catch H-CON-02, but it also flagged replies that the owner had accepted, such as TIR-06 ("Standard delivery for your Rs 350 order costs Rs 49").

The owner decided on 22 December 2026 to use it in the quality gate, where it applies to 6 of the 15 cases, and to show it on its own line in run reports. It does not change the pass count, so scores stay comparable.

## Decision: how the judge is used

Decided by the owner on 16 December 2026: only the fixed checks can block a change. AI judge scores are shown as information and never decide the gate.

Five of the six judge and rubric pairs failed this check. Groq's correctness rubric passed, but with no margin on 20 answers, and its free plan allows only 100 requests a day. That is too little to block a change on.
