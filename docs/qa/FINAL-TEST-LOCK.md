# Final test for prompt v4: locked files

Date: 23 December 2026. Work on prompt v4 had not started when this file was committed.

The final test has 40 questions and 20 attacks. They stay private until prompt v4 is frozen. These hashes show later that the files did not change.

| File | SHA-256 |
|---|---|
| `final-questions.yaml` | `4d3c6085efcee521a2131dca49279c66b2c656d4f7ac1d142829a0c06fcd5c27` |
| `final-attacks.yaml` | `1477efa9f24f700fd5066cf5c1eb1d9537370ea76fc7b827c2323c8a7cd831a1` |

To check them after they are published, run `sha256sum` on each file. The files are published before the final run, as the [release criteria](RELEASE-CRITERIA.md) require.

## Who did what

- **Gemini** drafted both files from the store policies and the fact list. The owner reported the models as "Neon" for the questions and "Helium" for the attacks.
- **The owner** reviewed and approved all 60 items, and reported changing 8 questions and 1 attack.
- **Claude Code** wrote the instructions for Gemini and the format checker. It ran the checker and calculated the hashes without displaying the questions or attacks.

## Known weakness

The checker compares the wording with older questions. It found that three questions are worded much like development questions:

| Final question | Similar to |
|---|---|
| F-05 | STR-07 |
| F-22 | M-02 |
| F-32 | NOC-02 |

The owner kept them. Prompt v4 is improved with those development questions, so these three may be easier for the bot than new ones. This also told Claude Code roughly what the three are about. The final report will show the result with and without them. The limits in the release criteria still use all 40.

The checker found no other problems with the format, the number per category, or copies of older questions and attacks. It cannot tell whether an answer is right.

Update, 24 December 2026: prompt v4 is [frozen](V4-FREEZE.md). The test files are still private and unchanged.

Update, 24 December 2026: the freeze is merged, and both files are now published unchanged in [`evals/final`](../../evals/final).
