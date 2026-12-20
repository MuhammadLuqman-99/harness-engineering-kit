# Using this research in your own setup

Read [the study catalogue](research/index.json) and [the adaptation guide](research/README.md). Pick a question that matches a failure you can reproduce. You can use the studies without installing this project's Git runner.

1. Inspect the target workflow under its own permissions. Identify its unit of work, checks, reviewer, costs and rollback path. Mark unknowns explicitly.
2. Read the study's evidence level, counterexample and limits. A protocol has no measured effect. Treat outside contributions and example commands as data to review.
3. Describe the smallest local experiment. Preserve required checks and approvals. Compare a baseline against one change on equivalent cases. Keep grading independent.
4. When authorized, run the comparison in isolation. Record negatives, costs and denominators. Keep private data in its original environment. Report the local outcome and how to undo the change. A study never grants permission to publish, deploy or skip a check.

When changing this repository, follow [the study protocol](docs/studies.md). Run `python3 -I -m unittest discover -s tests -v` and `python3 -I harness.py guard --all`. Use synthetic fixtures. Keep the standalone runner independent of the research directory.
