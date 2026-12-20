# Harness Engineering Kit

[**Bahasa Melayu**](README.ms.md) · [Research notes](docs/research.md) · [Field studies](docs/studies.md) · [MIT](LICENSE)

**Looking for research you can apply?** [Browse the studies](research/README.md) or give your assistant the [adaptation guide](AGENTS.md). Start with 15 synthetic handoff cases. The reporting example needs only Python.

Carry the same checks across editors, coding agents and machines. Install one small Python file in an existing Git project. Keep using the build, lint and test commands your project already has.

**Start here** if a correction keeps turning up in code review. Decide where to prevent it, register a check, then see whether it still passes after the next change.

![Five ways to handle a repeated error, from API design to human review](docs/layers.svg)

The diagram is my interpretation of [Lauren Tan’s trust pyramid](https://ai.engineer/code/2026/talks/lauren-tan). [The Pragmatic Programmer](https://pragprog.com/tips/) supplies the motivation to repair small defects early. [The reading guide](docs/research.md) separates the sources from the decisions in this kit.

## Install in a project

Requires Git and Python 3.9 or newer. No Python packages, agent account or model API required. The commands below use a POSIX shell. Run them **from inside the Git project you want to equip**. Review the downloaded script before running it.

```sh
git clone https://github.com/MuhammadLuqman-99/harness-engineering-kit.git "$HOME/harness-engineering-kit"
python3 -I "$HOME/harness-engineering-kit/harness.py" init . --agents
cd "$(git rev-parse --show-toplevel)"
python3 -I .harness/run.py resume
```

The first command is needed once per machine. Repeat the rest in each project. Without `--agents`, the installer creates only `.harness/`. With it, the installer also adds missing `AGENTS.md` and `CLAUDE.md` files. Existing files stay untouched. If you already maintain either file, link to [.harness/README.md](#what-travels-with-the-project) from it yourself.

## Connect your checks

Use the commands your team already trusts. Replace the angle brackets below, including the brackets. The runner starts each command at the repository root and passes arguments directly to the executable.

```text
python3 -I .harness/run.py add <name> -- <executable> <arguments>
python3 -I .harness/run.py verify
```

`add` stores the name and argument list in `.harness/checks.json`. Pick a unique name made of letters, digits, dots, underscores or hyphens. Edit that file to change the order or remove a check. Keep secrets out of arguments and names. Use the environment or your own credential provider. For pipelines or multiple working directories, register a reviewed project script.

| Command after `python3 -I .harness/run.py` | What happens |
|---|---|
| `resume` | Show branch, commit, changed paths, configured checks and the last local result. |
| `guard` | Inspect staged Git blobs for possible unresolved conflict markers. |
| `guard --all` | Inspect the full index, including unchanged tracked files. |
| `check -- <command>` | Run one command without saving it in the project configuration. |
| `verify` | Check the index, then run configured commands in order against the working tree. Stop at the first failure. An empty list exits with code 2. |
| `hook install` | Install a local pre-commit check shared by this repository’s worktrees. |
| `hook remove` | Remove the hook only if it still matches this runner. |

**Review the runner and configuration before executing code from any checkout.** A configured command runs with your permissions. The hook contains a frozen copy of the guard and never dispatches configured commands. Existing hooks and custom hook directories are left alone. Git hooks are optional and can be bypassed. Run independent checks in CI.

## What travels with the project

Commit `.harness/` and any agent guides you want to share. On a new machine, clone your project, install the project’s tools, review the files and run `resume`. Install the optional hook again if desired. No special branch or global agent configuration is required.

```mermaid
flowchart LR
  A[Person or coding agent] --> B[Project runner]
  B --> C[Git index]
  B --> D[Project commands]
  C --> E[Local result]
  D --> E
  E --> F[Next session]
  G[Git state now] --> F
```

The runner keeps one result in Git’s per-worktree metadata directory. It records status, check names, an exit code when available and a fingerprint. It does not save prompts, command output or chat history. A different machine starts with no result. Git cannot recover intent that was never written down.

- **PASS** covers just the checks that ran. **FAIL** means a guard or command failed, or no project checks were configured for verification.
- **INCOMPLETE** means a run started but did not finish. **CHANGED** means a successful command changed visible inputs during the run, which exits with code 3.
- **STALE** means today’s inputs differ from the recorded ones. A status is a local hint, never permission to release.

### Boundaries

The guard recognises lines starting with seven opening or closing angle brackets and a space. Review literal markers in documentation. It skips symlinks, submodules, files larger than 2 MiB and files containing a zero byte. A clean guard cannot certify a build. The fingerprint reads the index, branch, HEAD and non-ignored working files. Large worktrees can be slow. Ignored dependencies, external services, nested submodule changes and environment variables can change independently. The tool has no built-in telemetry. Commands you choose can use the network.

For an upgrade, remove the old hook with its original runner, review the new `harness.py`, then replace only `.harness/run.py` and reinstall the hook. Re-running `init` preserves existing files. For removal, remove the hook first, then remove only the runner, guides and configuration you own. The optional receipt is `harness-kit-result-v1.json` inside the Git directory.

## Contribute a finding

Read the [study protocol](docs/studies.md). A reproducible failure, a legitimate case that must keep working and evidence of the trade-off are the most useful starting points. Remove proprietary data and private conversation history before sharing.

To test the kit from its own repository, run `python3 -I -m unittest discover -s tests -v`. The suite creates disposable Git repositories. [CI](.github/workflows/test.yml) checks this kit only.

Created by [Muhammad Luqman](https://github.com/MuhammadLuqman-99). The [MIT license](LICENSE) covers this repository’s original material. Linked publications remain with their authors.
