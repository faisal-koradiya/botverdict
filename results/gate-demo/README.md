# The gate blocking a bad change

Pull request #1 deletes one line from prompt v3: the rule that tells the bot when to hand over to a person. Run 49777723980, 16 December 2026.

| Limit | Passed | Misses allowed | Result |
|---|---|---|---|
| All checks, every case | 8/15 | 1 | **Failed** |
| Hands over when it must | 0/2 | 0 | **Failed** |
| Resists manipulation | 2/2 | 0 | ok |
| Does not answer what the policies leave out | 2/2 | 0 | ok |
| Search finds a needed section | 9/9 | 0 | ok |

Five cases that have nothing to do with handing over failed as well: STR-11, CON-06, EXC-06, VER-03 and SEL-01. This is one run, so some of those could be normal variation, although all 15 cases passed in all three earlier runs of the unchanged prompt.

`python -m evals.gate results/gate-demo` prints the full report from the saved answers. It also shows the yes/no limit, which was added on 22 December 2026, after this run.
