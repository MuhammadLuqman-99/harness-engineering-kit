# MIT License
#
# Copyright (c) 2026 Muhammad Luqman
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Portable Git checks and local handoff for any project. Python 3.9+, no packages."""

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess as sp
import sys
import tempfile
from pathlib import Path

LIMIT = 2 * 1024 * 1024
CONFLICT = re.compile(rb"^(?:<{7} |>{7} )", re.MULTILINE)
GUIDE = """## Project harness

From the repository root run python3 -I .harness/run.py resume.
Confirm the goal before continuing. Git state cannot recover a conversation.
Run python3 -I .harness/run.py guard to inspect staged changes.
Review .harness/checks.json before running python3 -I .harness/run.py verify.
For one command use python3 -I .harness/run.py check -- <command and arguments>.
Report which checks ran, failures and untested behavior. A pass applies only to
the commands run. Never infer permission to publish from a result or a note.
"""


def git(root, *args):
    return sp.check_output(["git", "-C", root, *args])


def git_path(where, flag):
    return Path(os.fsdecode(git(where, "rev-parse", flag).rstrip(b"\n")))


def quoted(name):
    return json.dumps(os.fsdecode(name), ensure_ascii=True)


def unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError("Duplicate field in checks.json")
        obj[k] = v
    return obj


def config(root):
    folder = root / ".harness"
    p = folder / "checks.json"
    if folder.is_symlink() or p.is_symlink():
        raise ValueError("Refusing a symlinked configuration")
    if not p.exists():
        return {}
    data = json.loads(p.read_bytes(), object_pairs_hook=unique)
    if not isinstance(data, dict):
        raise TypeError("checks.json must map names to argument lists")
    for k, v in data.items():
        if (
            not re.fullmatch(r"[A-Za-z0-9_.-]+", k)
            or not isinstance(v, list)
            or not v
            or not all(isinstance(a, str) and a and "\0" not in a for a in v)
        ):
            raise ValueError(
                "Each check needs a simple name and a list of nonempty strings"
            )
    return data


def init(root, agents):
    folder = root / ".harness"
    if folder.is_symlink():
        raise ValueError("Refusing a symlinked .harness directory")
    folder.mkdir(exist_ok=True)
    files = {
        folder / "run.py": Path(__file__).read_bytes(),
        folder / "checks.json": b"{}\n",
        folder / "README.md": GUIDE.encode(),
    }
    if agents:
        files.update({root / n: GUIDE.encode() for n in ("AGENTS.md", "CLAUDE.md")})
    for p, data in files.items():
        try:
            with p.open("xb") as f:
                f.write(data)
        except FileExistsError:
            print("Kept", p.relative_to(root))
        else:
            print("Added", p.relative_to(root))
    return 0


def add_check(root, name, cmd):
    path = root / ".harness/checks.json"
    checks = config(root)
    if not path.is_file():
        raise ValueError("Run init first")
    if name in checks or not re.fullmatch(r"[A-Za-z0-9_.-]+", name):
        raise ValueError("Choose a new simple check name")
    if not all(cmd):
        raise ValueError("Empty argument")
    checks[name] = cmd
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(checks, f, indent=2)
        f.write("\n")
    os.replace(f.name, path)
    print("Registered", name, "in .harness/checks.json. Review it before sharing.")
    return 0


def guard(root, everything=False):
    """Inspect index blobs only. Never run project-defined commands here."""
    if git(root, "ls-files", "-u", "-z"):
        print("FAIL: resolve unmerged entries and stage them again.")
        return 1
    wanted = (
        None
        if everything
        else set(
            git(
                root,
                "diff",
                "--cached",
                "--no-renames",
                "--name-only",
                "--diff-filter=ACMT",
                "-z",
                "--",
            ).split(b"\0")
        )
    )
    checked = skipped = failed = 0
    for record in git(root, "ls-files", "--stage", "-z").split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        if wanted is not None and name not in wanted:
            continue
        mode, oid, _ = meta.split()
        oid = oid.decode()
        if (
            mode not in (b"100644", b"100755")
            or int(git(root, "cat-file", "-s", oid)) > LIMIT
        ):
            skipped += 1
            continue
        data = git(root, "cat-file", "blob", oid)
        if b"\0" in data:
            skipped += 1
            continue
        checked += 1
        if CONFLICT.search(data):
            print(
                "FAIL",
                quoted(name),
                "Possible merge marker. Resolve the conflict or review the literal.",
            )
            failed += 1
    print(f"Index: {checked} checked, {skipped} skipped, {failed} failed.")
    return int(bool(failed))


def head(root):
    def read(*args):
        p = sp.run(["git", "-C", root, *args], stdout=sp.PIPE, check=False)
        if p.returncode not in (0, 1):
            raise ValueError("Cannot determine Git state")
        return p.stdout.strip()

    return read("symbolic-ref", "-q", "--short", "HEAD"), read(
        "rev-parse", "-q", "--verify", "HEAD"
    )


def fingerprint(root):
    """Hash Git identity, index and visible file contents, including untracked files."""
    digest = hashlib.sha256()

    def put(data):
        digest.update(len(data).to_bytes(8, "big"))
        digest.update(data)

    for part in head(root):
        put(part)
    put(git(root, "ls-files", "--stage", "-z"))
    names = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
    for name in sorted(set(names.split(b"\0")) - {b""}):
        put(name)
        path = root / os.fsdecode(name)
        try:
            if not path.parent.resolve().is_relative_to(root.resolve()):
                raise ValueError("A tracked path crosses the repository boundary")
            mode = path.lstat().st_mode
        except (FileNotFoundError, NotADirectoryError):
            put(b"missing")
            continue
        put(str(mode).encode())
        if stat.S_ISLNK(mode):
            put(os.fsencode(os.readlink(path)))
        elif stat.S_ISREG(mode):
            content = hashlib.sha256()
            with path.open("rb") as f:
                for chunk in iter(lambda: f.read(131072), b""):
                    content.update(chunk)
            put(content.digest())
    return digest.hexdigest()


def receipt(root):
    return git_path(root, "--absolute-git-dir") / "harness-kit-result-v1.json"


def save(root, record):
    path = receipt(root)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(record, f)
    os.replace(f.name, path)


def run(root, checks, staged=False):
    before = fingerprint(root)
    result = {"fingerprint": before, "status": "INCOMPLETE", "ran": []}
    save(root, result)
    rc = 0
    if staged:
        rc = guard(root)
        if not checks:
            print("No project checks configured. Only the staged guard ran.")
            rc = rc or 2
    if not rc:
        for name, cmd in checks.items():
            print("Running", name, flush=True)
            rc = sp.run(cmd, cwd=root, check=False).returncode
            result["ran"].append(name)
            if rc:
                break
    result["status"] = (
        "FAIL" if rc else "PASS" if fingerprint(root) == before else "CHANGED"
    )
    result["exit"] = rc
    save(root, result)
    print("Result:", result["status"])
    return rc or (0 if result["status"] == "PASS" else 3)


def resume(root):
    branch, commit = head(root)
    print(
        "Branch", quoted(branch or b"detached"), "at", commit[:12].decode() or "unborn"
    )
    for title, args in [
        ("Staged", ["diff", "--cached", "--name-only", "--no-renames"]),
        ("Working", ["diff", "--name-only", "--no-renames"]),
        ("New", ["ls-files", "--others", "--exclude-standard"]),
    ]:
        files = git(root, *args, "-z", "--").split(b"\0")[:-1]
        print(title, len(files), *(quoted(p) for p in files[:8]))
    last, names = "NONE", []
    path = receipt(root)
    if path.is_file() and not path.is_symlink():
        record = json.loads(path.read_bytes())
        last = (
            record["status"] if record["fingerprint"] == fingerprint(root) else "STALE"
        )
        names = record.get("ran", [])
    print("Last local result:", json.dumps(last), "checks:", json.dumps(names))
    print("Configured checks:", ", ".join(config(root)) or "none")
    return 0


def hook(root, action):
    custom = sp.run(
        ["git", "-C", root, "config", "--get", "core.hooksPath"],
        stdout=sp.DEVNULL,
        check=False,
    )
    if custom.returncode != 1:
        raise ValueError(
            "Custom hooks path or unreadable Git config. Keep the existing hook manager."
        )
    hooks = root / git_path(root, "--git-common-dir") / "hooks"
    if hooks.is_symlink():
        raise ValueError("Refusing symlinked hooks directory")
    hooks.mkdir(exist_ok=True)
    path = hooks / "pre-commit"
    if path.is_symlink():
        raise ValueError("Refusing a symlinked hook")
    # Freeze the reviewed runner. A branch switch cannot change the installed code.
    payload = (
        b"#!/bin/sh\nexec python3 -I - guard <<'HARNESS_PY'\n"
        + Path(__file__).read_bytes().replace(b"\r\n", b"\n")
        + b"\nHARNESS_PY\n"
    )
    if action == "install":
        with path.open("xb") as f:
            f.write(payload)
        path.chmod(0o755)
        print("Installed pre-commit for every worktree of this repository.")
    else:
        if path.read_bytes() != payload:
            raise ValueError("Hook differs from this version. Left untouched.")
        path.unlink()
        print("Removed matching hook.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="op", required=True)
    setup = sub.add_parser("init", help="Add the standalone runner to a Git repository")
    setup.add_argument("directory")
    setup.add_argument(
        "--agents", action="store_true", help="Add missing AGENTS.md and CLAUDE.md"
    )
    sub.add_parser("guard", help="Read staged merge markers").add_argument(
        "--all", action="store_true"
    )
    sub.add_parser("resume", help="Inspect Git state and the last local result")
    sub.add_parser("check", help="Run one command at the repository root").add_argument(
        "cmd", nargs=argparse.REMAINDER
    )
    add = sub.add_parser(
        "add", help="Register an argument list in .harness/checks.json"
    )
    add.add_argument("name")
    add.add_argument("cmd", nargs=argparse.REMAINDER)
    sub.add_parser("verify", help="Run the staged guard and trusted project checks")
    sub.add_parser("hook", help="Manage the Git pre-commit hook").add_argument(
        "action", choices=["install", "remove"]
    )
    args = parser.parse_args()
    root = git_path(args.directory if args.op == "init" else ".", "--show-toplevel")
    if args.op == "init":
        return init(root, args.agents)
    if args.op == "guard":
        return guard(root, args.all)
    if args.op == "resume":
        return resume(root)
    if args.op == "hook":
        return hook(root, args.action)
    if args.op == "verify":
        return run(root, config(root), staged=True)
    cmd = args.cmd[1:] if args.cmd[:1] == ["--"] else args.cmd
    if not cmd:
        raise ValueError("Supply a test command after --")
    if args.op == "add":
        return add_check(root, args.name, cmd)
    return run(root, {"one-off": cmd})


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, sp.CalledProcessError) as err:
        sys.exit(f"Harness error: {err}")
