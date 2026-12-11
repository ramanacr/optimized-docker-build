#!/usr/bin/env python3
"""Tests for dockerfile_lint.py. Run: python tests/run_tests.py"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LINT = os.path.join(HERE, "..", "skills", "optimized-docker-build", "scripts", "dockerfile_lint.py")
BAD = os.path.join(HERE, "fixtures", "bad", "Dockerfile")
GOOD = os.path.join(HERE, "fixtures", "good", "Dockerfile")

EXPECTED_BAD = {
    "secret-in-build-arg", "apk-apt-flag", "mutable-tag", "no-user", "no-dockerignore",
    "apt-update-alone", "apt-recommends", "apt-cleanup", "apk-cache", "cache-order",
    "shell-form-entry", "single-stage-sdk", "late-delete", "add-remote",
}


def run(args, stdin=None):
    return subprocess.run([sys.executable, LINT] + args, input=stdin, capture_output=True, text=True)


def main():
    failures = []

    r = run(["--json", BAD])
    rules = {f["rule"] for f in json.loads(r.stdout)}
    missing = EXPECTED_BAD - rules
    if missing:
        failures.append(f"bad fixture: missing rules {sorted(missing)}")
    if r.returncode != 1:
        failures.append(f"bad fixture: expected exit 1, got {r.returncode}")

    r = run(["--json", GOOD])
    non_info = [f for f in json.loads(r.stdout) if f["severity"] != "info"]
    if non_info or r.returncode != 0:
        failures.append(f"good fixture: unexpected findings {non_info} exit {r.returncode}")

    event = json.dumps({"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": BAD}})
    r = run(["--hook"], stdin=event)
    try:
        ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        if "shell-form-entry" not in ctx or r.returncode != 0:
            failures.append("hook: context incomplete or non-zero exit")
    except (ValueError, KeyError) as exc:
        failures.append(f"hook: bad output {exc}: {r.stdout!r}")

    event = json.dumps({"tool_input": {"file_path": os.path.join(HERE, "run_tests.py")}})
    r = run(["--hook"], stdin=event)
    if r.stdout.strip() or r.returncode != 0:
        failures.append("hook: should be silent for non-Dockerfiles")

    r = run(["--hook"], stdin="not json")
    if r.returncode != 0:
        failures.append("hook: must exit 0 on invalid input")

    for f in failures:
        print("FAIL:", f)
    print("PASS" if not failures else f"{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
