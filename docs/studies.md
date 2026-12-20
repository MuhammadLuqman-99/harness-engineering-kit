# Testing a proposed improvement

[Reading map](research.md) · [Submit a research question](https://github.com/MuhammadLuqman-99/harness-engineering-kit/issues/new?template=research.yml)

[Browse experiments and counterexamples](../research/README.md) · [Study catalogue for agents](../research/index.json)

The project separates **working behavior**, **evidence about effectiveness** and **open questions**. Automated tests can establish that the runner preserves a file. Measuring whether it saves developer time requires a separate comparison.

## Current evidence

| Claim | How to check it | Limit |
|---|---|---|
| Initialization preserves existing instructions and checks | `test_preservation` in [the CLI tests](../tests/test_harness.py) | Does not establish that an agent followed the instructions. |
| The commit guard examines staged bytes | `test_partial_staging` and `test_hook_snapshot_and_removal` | Only the documented marker patterns are checked. |
| The local result expires when visible inputs change | `test_edit_invalidates` and `test_changed_while_checking` | External services and ignored dependencies remain outside the fingerprint. |
| Resume and commit do not run configured commands | `test_untrusted_config_never_runs_implicitly` | Explicit verification runs project code with the caller’s permissions. |

Run the suite from the kit repository with `python3 -I -m unittest discover -s tests -v`. No model API or private dataset is needed.

## Open questions

| Question | Compare | Primary measure | What else could go wrong? |
|---|---|---|---|
| Does a short agent guide help? | Same repository with and without optional agent files | Tasks independently accepted / attempts | Extra reading time and model cost |
| Can a Git summary reduce handoff mistakes? | Git alone versus Git plus `resume` | Continuations that identify the correct work and preserve unrelated changes / attempts | Missing intent or reliance on an old result |
| Is a proposed check worth blocking a commit for? | Advisory feedback versus a mandatory gate | Repeated defects missed / known failing cases | Valid changes blocked and developer wait time |

These are proposed experiments. No productivity gains have been established.

## Protocol

1. **Write a prediction first.** Name the failure, who experiences it, the source that suggested a change and a measurable threshold for keeping it.
2. **Freeze a baseline.** Record the starting commit, task, tool versions, model settings if applicable, environment and time budget. Remove personal data, prompts and secrets from anything you plan to publish.
3. **Define acceptance independently.** Include a failing case, a valid exception and a user-visible outcome. Keep at least one acceptance check outside the implementation team’s feedback loop.
4. **Change one thing.** Start each condition from the same clean state. Alternate the order of conditions. For model-driven work run several independent trials per task and report the counts.
5. **Measure costs as well as passes.** Count timeouts, retries, escaped defects and human interventions. Include elapsed time and measured cost where available. Mark unavailable values as unknown.
6. **Pick the least restrictive response that works.** If a check catches a defect but regularly blocks legitimate changes, narrow it or keep it advisory. Record why an idea was rejected as well as why it was adopted.
7. **Make the result reproducible.** Link a public test or a sanitized reproduction, name the tested commit, describe the limitations and specify how to reverse the change.

### Reporting

| Measure | Calculation |
|---|---|
| Task success | Independently accepted attempts divided by all attempts, including timeouts |
| False blocks | Valid cases rejected divided by all valid cases |
| Escapes | Known failing cases accepted divided by all known failing cases |
| Cost per accepted task | Total measured cost across all attempts divided by accepted tasks |

Publish the numerator and denominator alongside each rate. A zero denominator is undefined. Report separate results for materially different tasks and tools. A small exploratory study can motivate a better experiment without establishing a general rule.

## Mengemukakan penemuan

Buka isu **Research question** dalam Bahasa Melayu atau Inggeris. Sertakan sumber, masalah, cadangan perubahan, kaedah perbandingan, keadaan sah yang mesti kekal berfungsi dan bukti yang boleh dikongsi. Padam maklumat pelanggan, perbualan peribadi, rahsia dan laluan dalaman. Tandakan kajian yang belum dijalankan dengan jelas.

Idea boleh kekal sebagai nota bacaan. Untuk mengubah tetapan lalai, nyatakan hasil ujian, kesan sampingan, had bukti dan cara membatalkan perubahan.
