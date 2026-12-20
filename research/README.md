# Reproduce a study in your own workflow

[Machine-readable catalogue](index.json) · [Protocol](../docs/studies.md) · [Report a replication or disagreement](https://github.com/MuhammadLuqman-99/harness-engineering-kit/issues/new?template=replication.yml)

| Start with your question | Evidence today | Next action |
|---|---|---|
| [01 · Can a previous pass be reused?](01-evidence-reuse/README.md) | 15 designed cases across Git and reporting. A hidden input defeats the proposed rule in each. | Replay, then supply a counterexample from a different workflow. |
| [02 · Does showing scope help the next agent?](02-handoff-context/README.md) | Proposed experiment. No model results. | Compare three handoff formats with the same checks and budget. |

## Give this to an assistant

> Read AGENTS.md and research/index.json. Choose one study relevant to my workflow. Explain what has actually been measured. Map it to my current tools, identify missing evidence and propose a reversible trial. Keep my checks enabled and do not upload anything. State what result would make you abandon the idea.

## Translate the idea before changing code

| Concept | Coding agent | Report writer | Coordinated workers |
|---|---|---|---|
| Work being checked | File snapshot | Report revision | Task and output revision |
| Claim | Feature works | Total is correct | Acceptance criteria met |
| Evidence | Behaviour test | Recalculation from source | Independent review |
| Hidden change | Runtime flag | Exclusion list | Tool version or data source |
| Reversal | Restore previous guidance | Restore review template | Restore handoff format |

Keep a local mapping beside your workflow. Use existing commands and reviewers. If a concept has no reliable equivalent, record that gap. A successful replay demonstrates the example. The effect in your setting needs a separate comparison.

## Add a study

Create a directory named after a stable ID and add its entry to the catalogue. Paths are relative to this directory. Keep the ID and increment the revision when the protocol changes. Cite the exact revision and Git commit when reporting a result.

- **protocol** describes a prediction and a way to disprove it. Set replay and results to null.
- **synthetic** includes a reviewed replay and results for constructed cases.
- **replicated** also requires a linked independent replication with its setting, counts and limitations. Conflicting outcomes belong in the record.

Follow the [study protocol](../docs/studies.md). Publish only original, shareable material. Recreate the mechanism with made-up inputs. Exclude internal identifiers, logs, prompts, source code from private projects and customer information. Submit a counterexample even if you have no proposed fix.
