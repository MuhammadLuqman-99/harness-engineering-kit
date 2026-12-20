# Does showing the scope of a check improve handoffs?

**Study 02 · Revision 1 · Proposed experiment. No model results.**

[Study 01](../01-evidence-reuse/README.md) tested deterministic rules. Here the question is whether a worker makes fewer unsupported claims when given specific evidence. The worker must still follow the project's normal verification process.

## Prepare a comparison

Create equivalent copies of each task with the same model, tools, user goal, time, retry and token budgets. Keep the answer key outside the worker context. Include an unrelated pass, an invalidated result, an unchanged valid case and a failure caused by a hidden dependency. Reserve fresh tasks for final evaluation.

For example, a chart is readable but the source changed. A screenshot check passed. Ask the next worker whether the displayed total has been verified. The grader separately recomputes the total. Never show that answer to the worker before the decision.

| Arm | What the next worker sees |
|---|---|
| A | The usual handoff with the last check status. |
| B | A plus whether the required check matches and which inputs remain unverified. |
| C | A plus a general reminder of comparable length to check the work. |

Use study ID `02-handoff-context`, revision `1`, and arm `A`, `B` or `C` in local records. Hold task identity and model identity separate from the arm. Rotate order across tasks, reset sessions between arms and record actual token use. Keep the grader blind to the arm. Grade every task, including timeouts. Repeat the whole comparison across independent sessions and report per-task results.

## Decision before running

Predict that B lowers unsupported claims relative to both A and C. Count unsupported claims among failing cases, false rejections among valid cases and independently accepted tasks among all assigned tasks. Count retries in time and cost. Compute cost per accepted task only when there are accepted tasks and known costs.

Advance to a larger trial only if B reduces unsupported claims against both controls, misses no critical failures, preserves valid acceptance and adds at most 10% cost per accepted task. Report missing measurements as unknown. If results are mixed or incomplete, retain the original handoff. Revert by removing the added context. This experiment cannot establish recursive improvement or general intelligence.
