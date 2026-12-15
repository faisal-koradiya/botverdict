"""Choose which answers the owner labels: 40 different dev questions, 22 answered by prompt v1 and 18 by the broken one.

The broken prompt is there so that the labels include enough bad answers. The choice is random with a fixed seed and
was made before the broken prompt was run, so nobody picked convenient answers.
"""
import random
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
cases = yaml.safe_load((HERE.parent / "evals" / "golden" / "dev.yaml").read_text())["cases"]
ids = [c["id"] for c in cases]
random.Random(2026).shuffle(ids)
(HERE / "v1_cases.txt").write_text("\n".join(ids[:22]) + "\n")
(HERE / "broken_cases.txt").write_text("\n".join(ids[22:40]) + "\n")
