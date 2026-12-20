# When can the next agent trust a previous check?

**Study 01 · Exploratory demonstration · No model calls**

A formatter passes. A new agent sees a green status and says the report total is correct. The formatter never counted a single row.

This study asks which evidence a second worker needs before reusing a result. It compares decision rules, using a real Git CLI and a second example that only needs Python. You can adapt the question without installing either workflow.

## Try it

Read [replay.py](replay.py) before running it. With Python 3.9+ the first command replays seven report scenarios. The optional second command adds eight temporary Git projects. It expects the exact [reviewed harness.py](https://github.com/MuhammadLuqman-99/harness-engineering-kit/blob/b0e0eff47fd40655f280e0752852341e615aca52/harness.py) and a POSIX environment with Git. It checks the file digest before executing that file. No package installation, account or external service is needed.

```sh
python3 -I replay.py
python3 -I replay.py --kit /path/to/harness-engineering-kit/harness.py
```

The [reference results](results.json) contain the inputs, decisions, outcomes and tool versions. The Git example actually runs the kit and reads its `resume` output. The report example simulates a workflow tracking the layout revision and recalculates the number of customers from synthetic rows. The same Python function makes all reuse decisions. Both examples were built to reveal specific failure modes. Neither was held out.

## Observations

For each case we grade the current output regardless of the decision. **Wrong reuse** means the rule would skip a check that now fails. The denominator is all currently failing cases. **Reruns** counts what the policy would request across all cases. These counts describe the fixtures. They do not estimate real-world error rates.

| Decision rule | Git wrong reuse | Git reruns | Report wrong reuse | Report reruns |
|---|---:|---:|---:|---:|
| Rely on the last visible PASS | 4/5 | 3/8 | 4/4 | 1/7 |
| Also require the intended check | 3/5 | 4/8 | 3/4 | 2/7 |
| Also match the declared inputs | 1/5 | 6/8 | 1/4 | 5/7 |
| Always rerun | 0/5 | 8/8 | 0/4 | 7/7 |

The first row models a reader who ignores check names. The kit [already warns about scope and external inputs](https://github.com/MuhammadLuqman-99/harness-engineering-kit/blob/b0e0eff47fd40655f280e0752852341e615aca52/README.md#boundaries). It does not make these reuse decisions.

**The trade-off matters.** The third rule saves two reruns in each example. One of the two skipped checks in each example would fail. An undeclared runtime override changes the rendered quantity. An undeclared exclusion list changes the customer count. In both examples two reruns requested by that rule would still pass. A passing rerun can still be worthwhile.

**Would any extra checking help?** Hold the number of reruns fixed at the third rule's level. Enumerate every way to reuse two results allowed by the second rule. In Git, 3 of 6 choices do at least as well as the third rule. In reporting, 7 of 10 do. This exploratory comparison controls the number of checks, leaving their runtime and cost unmeasured. There is little basis here for preferring this particular selection rule. No policy was trained, no agents were compared and no autonomous improvement was measured.

## Adaptation guide for a person or an AI assistant

1. Pick one claim a downstream user relies on. Name the independent check that could disprove it. For a report that might be recomputing the total under the approved definition.
2. Map your existing workflow to five fields. Use a task or artifact revision, the check identifier and version, its outcome, the input versions at check time and the input versions now. Use opaque public fixture IDs. Keep credentials, raw environment values and customer data out of the record.
3. Write four cases before changing your workflow. Include an unchanged valid result, an unrelated passing check, a changed dependency that breaks the result and a harmless change. Have a second evaluator add a hidden counterexample.
4. Run in observation mode. Keep the existing checks running. Predict which ones could be reused before revealing actual outcomes. Missing evidence means rerun or report uncertainty. If your workflow has no stable artifact identity, record that limitation.
5. Report wrong reuse, total reruns, elapsed time and cost against your current practice and a simple alternative with the same budget. List a case where the rule failed. Leave the existing gate in place if any critical failure escapes.

**Return format for a replication**

```json
{
  "claim": "The displayed total equals the distinct customer count",
  "workflow": "synthetic report",
  "required_check": "total-v1",
  "declared_inputs": ["source_revision", "metric_revision"],
  "unknown_inputs": ["exclusion_list_revision"],
  "wrong_reuse": 1,
  "failing_cases": 4,
  "reruns": 5,
  "cases": 7,
  "cost": null,
  "decision": "keep existing checks"
}
```

This example describes the third policy in the report scenario. A replication should identify its own baseline, revision and trial counts. The fixed test code here lets a check name stand for one version. In a changing project the version also needs to be checked.
