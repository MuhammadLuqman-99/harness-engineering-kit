"""Synthetic handoffs. Python 3.9+. A reviewed copy of harness.py is optional."""
import argparse
import hashlib
from itertools import combinations
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

KIT_SHA256 = "fd8582a985ddd7c7cac6f251126516604fad96fe751e4d16d1c1f08438b0cc2c"


def decisions(status, checks, required, previous, current):
    """Return whether each policy would reuse the earlier success without a rerun."""
    fresh = status == "PASS"
    covered = fresh and required in checks
    matched = bool(previous) and previous == current and all(current.values())
    return {"last_pass": fresh, "scope": covered, "scope_inputs": covered and matched,
            "always_rerun": False}


def observation(name, status, checks, required, before, after, valid):
    return dict(case=name, status=status, checks=checks, previous=before, current=after,
                passes_now=valid, reuse=decisions(status, checks, required, before, after))


def report_cases():
    # No Git. A report says "2 customers". The workflow tracks the report revision.
    original = dict(source="v1", metric="unique")
    data = {"v1": ["A", "A", "B"], "v2": ["A", "A", "C"], "v3": ["A", "B", "C"]}
    for name, revision, check, source, metric, excluded in [
        ("unchanged", 1, "total", "v1", "unique", ""),
        ("new-layout", 2, "total", "v1", "unique", ""),
        ("different-data-same-count", 1, "total", "v2", "unique", ""),
        ("source-update", 1, "total", "v3", "unique", ""),
        ("definition-update", 1, "total", "v1", "rows", ""),
        ("layout-only-check", 1, "layout", "v3", "unique", ""),
        ("untracked-exclusion", 1, "total", "v1", "unique", "A"),
    ]:
        current = dict(source=source, metric=metric)
        # The target calculation has access to an exclusion list invisible to the policy.
        rows = [x for x in data[source] if x != excluded]
        count = len(set(rows)) if metric == "unique" else len(rows)
        status = "PASS" if revision == 1 else "STALE"
        yield observation(name, status, [check], "total", original, current, count == 2)


def git_cases(kit):
    if hashlib.sha256(kit.read_bytes()).hexdigest() != KIT_SHA256:
        raise ValueError("Use the reviewed harness.py from the revision in README.md")
    for case in ("unchanged", "unrelated-note", "equivalent-edit", "broken-code",
                 "ignored-input", "runtime-switch", "one-off-only", "untracked-override"):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve() / "project"
            root.mkdir()
            env = dict(PATH=os.environ["PATH"], HOME=tmp, GIT_CONFIG_NOSYSTEM="1",
                       GIT_CONFIG_GLOBAL=os.devnull, UNIT="item", OVERRIDE="off")

            def call(*args, allowed=(0,)):
                p = subprocess.run(args, cwd=root, env=env, capture_output=True,
                                   text=True, timeout=20)
                if p.returncode not in allowed:
                    raise RuntimeError(p.stderr or p.stdout)
                return p

            py = (sys.executable, "-I")
            cli = (*py, ".harness/run.py")
            call("git", "init", "-q")
            call(*py, kit, "init", ".")
            (root / ".gitignore").write_text("count.txt\n")
            code, count = root / "render.py", root / "count.txt"
            program = """import os
from pathlib import Path
n = int(Path('count.txt').read_text())
if os.environ['OVERRIDE'] == 'on':
    n += 1
print(n, os.environ['UNIT'])
"""
            code.write_text(program)
            count.write_text("1")
            (root / "check.py").write_text(
                "import subprocess, sys\n"
                "out = subprocess.check_output([sys.executable, '-I', 'render.py'])\n"
                "sys.exit(0 if out == b'1 item\\n' else 1)\n")
            call(*cli, "add", "render", "--", *py, "check.py")
            call("git", "add", ".")
            call("git", "-c", "user.name=Study", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "fixture")

            def inputs():
                return dict(count=count.read_text(), unit=env["UNIT"])

            previous = inputs()
            if case == "one-off-only":
                code.write_text(program.replace("print(n,", "print(n + 1,"))
                call(*cli, "check", "--", *py, "-c", "compile(open('render.py').read(), 'render.py', 'exec')")
            else:
                call(*cli, "verify")
            if case == "unrelated-note":
                (root / "note.md").write_text("hello")
            elif case == "equivalent-edit":
                code.write_text(program + "# No effect\n")
            elif case == "broken-code":
                code.write_text(program.replace("print(n,", "print(n + 1,"))
            elif case == "ignored-input":
                count.write_text("2")
            elif case == "runtime-switch":
                env["UNIT"] = "box"
            elif case == "untracked-override":
                env["OVERRIDE"] = "on"
            line = next(s for s in call(*cli, "resume").stdout.splitlines()
                        if s.startswith("Last local result: "))
            status, checks = line.split(": ", 1)[1].split(" checks: ")
            # Grade the current output after the reuse inputs are fixed.
            valid = call(*py, "check.py", allowed=(0, 1)).returncode == 0
            yield observation(case, json.loads(status), json.loads(checks), "render",
                              previous, inputs(), valid)


def score(cases):
    rows = list(cases)
    failures = sum(not row["passes_now"] for row in rows)
    stats = {}
    for policy in rows[0]["reuse"]:
        reused = [row for row in rows if row["reuse"][policy]]
        stats[policy] = dict(wrong_reuse=sum(not r["passes_now"] for r in reused),
                             reruns=len(rows) - len(reused),
                             reruns_that_pass=sum(r["passes_now"] and not r["reuse"][policy]
                                                  for r in rows))
    # Compare the candidate with every uniform choice at the same rerun count.
    pool = [r for r in rows if r["reuse"]["scope"]]
    k = len(rows) - stats["scope_inputs"]["reruns"]
    losses = [sum(not r["passes_now"] for r in subset) for subset in combinations(pool, k)]
    control = dict(eligible=len(pool), reuse_count=k, subsets=len(losses),
                   mean_wrong_reuse=sum(losses) / len(losses),
                   subsets_as_good_or_better=sum(x <= stats["scope_inputs"]["wrong_reuse"]
                                                 for x in losses))
    return dict(cases=rows, failing_now=failures, passing_now=len(rows)-failures,
                policies=stats, equal_rerun_control=control)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kit", type=Path, help="Also run the pinned Git example")
    args = parser.parse_args()
    results = dict(python=platform.python_version(), report=score(report_cases()))
    if args.kit:
        results.update(git_version=subprocess.check_output(["git", "--version"], text=True).strip(),
                       kit_sha256=KIT_SHA256, git=score(git_cases(args.kit.resolve())))
    print(json.dumps(results, indent=2))
