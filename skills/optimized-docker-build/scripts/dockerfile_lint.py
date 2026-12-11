#!/usr/bin/env python3
"""Heuristic Dockerfile checks for size, cache reuse, security and shutdown.

Usage:
  dockerfile_lint.py [--json] FILE [FILE ...]
  dockerfile_lint.py --hook        (reads a Claude Code PostToolUse event on stdin)

Findings are leads, not proof. The script uses only the standard library,
never runs Docker and always exits 0 in --hook mode so it never blocks edits.
"""
import json
import os
import re
import sys

SECRET_NAME = re.compile(r"(PASSWORD|PASSWD|TOKEN|SECRET|API_?KEY|PRIVATE_?KEY|ACCESS_?KEY|CREDENTIAL)", re.I)
SDK_BASE = re.compile(r"^(golang|node|maven|gradle|rust|openjdk|eclipse-temurin|mcr\.microsoft\.com/dotnet/sdk|python)(:|@|$)", re.I)
DEP_INSTALL = re.compile(
    r"\b(npm (ci|install)|yarn( install)?\b|pnpm install|go mod download|pip install|poetry install|uv sync|"
    r"dotnet restore|mvn .*dependency|gradle .*dependencies|cargo (fetch|build)|bundle install|composer install)", re.I)
DOCKERFILE_NAME = re.compile(r"^(Dockerfile|Containerfile)(\..+)?$|.+\.(Dockerfile|dockerfile|Containerfile)$")


def is_dockerfile(path):
    return bool(DOCKERFILE_NAME.match(os.path.basename(path)))


def parse(text):
    """Return a list of (line_number, INSTRUCTION, args) with continuations joined and heredoc bodies skipped."""
    escape = "\\"
    m = re.search(r"^#\s*escape\s*=\s*(\S)", text, re.M)
    if m:
        escape = m.group(1)
    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        start, buf = i + 1, raw.rstrip()
        while buf.endswith(escape) and i + 1 < len(lines):
            i += 1
            nxt = lines[i]
            if nxt.strip().startswith("#"):
                continue
            buf = buf[:-1] + " " + nxt.strip()
        if buf.endswith(escape):
            buf = buf[:-1]
        parts = buf.strip().split(None, 1)
        instr, args = parts[0].upper(), (parts[1] if len(parts) > 1 else "")
        heredoc = re.findall(r"<<-?[\"']?([A-Za-z_][A-Za-z0-9_]*)[\"']?", args)
        for word in heredoc:  # skip heredoc body
            i += 1
            while i < len(lines) and lines[i].strip() != word:
                i += 1
        out.append((start, instr, args))
        i += 1
    return out


def lint(path, text=None):
    if text is None:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    instrs = parse(text)
    findings = []

    def add(line, sev, rule, msg):
        findings.append({"file": path, "line": line, "severity": sev, "rule": rule, "message": msg})

    stages = []  # dicts: name, base, line, user, cmd_seen, copy_all_line, dep_after_copy
    stage_names = set()
    global_args = set()
    for line, instr, args in instrs:
        if instr == "FROM":
            toks = [t for t in args.split() if not t.startswith("--")]
            base = toks[0] if toks else ""
            name = toks[2] if len(toks) >= 3 and toks[1].lower() == "as" else None
            stages.append({"name": name, "base": base, "line": line, "user": None,
                           "copy_all_line": None, "has_dep_install": False, "entry": None})
            if name:
                stage_names.add(name.lower())
            b = base.lower()
            if b == "scratch" or b in stage_names or "$" in b:
                continue
            if "@sha256:" not in b:
                ref = b.split("/")[-1]
                if ":" not in ref or ref.endswith(":latest"):
                    add(line, "warning", "mutable-tag", f"Base image '{base}' uses no tag or ':latest'. Pin a version tag and a verified digest.")
                else:
                    add(line, "info", "no-digest", f"Base image '{base}' is not pinned by digest. Consider image:tag@sha256:<digest> with update automation.")
            continue
        if not stages:
            if instr == "ARG":
                global_args.add(args.split("=")[0].strip())
            continue
        st = stages[-1]
        if instr in ("ARG", "ENV"):
            if "=" in args:
                names = re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z0-9_]*)=", args)
            else:
                names = args.split()[:1]  # legacy "ENV KEY value" or "ARG NAME"
            for n in names:
                if SECRET_NAME.search(n):
                    add(line, "error", "secret-in-build-arg", f"{instr} '{n}' looks like a credential. ARG/ENV values persist in image metadata or history. Use RUN --mount=type=secret.")
        elif instr == "USER":
            st["user"] = (args.split()[0] if args.split() else "")
        elif instr in ("CMD", "ENTRYPOINT"):
            st["entry"] = (line, instr, args)
            if not args.strip().startswith("["):
                add(line, "warning", "shell-form-entry", f"{instr} uses shell form; /bin/sh becomes PID 1 and may not forward SIGTERM. Use exec form: {instr} [\"/app\", \"arg\"].")
        elif instr == "ADD":
            if re.search(r"https?://", args) and "--checksum" not in args:
                add(line, "info", "add-remote", "ADD fetches a remote URL without --checksum. Add --checksum=sha256:... or download and verify in RUN.")
            elif not re.search(r"https?://|\.tar|\.tgz|\.gz|\.bz2|\.xz|git@|\.git\b", args):
                add(line, "info", "add-vs-copy", "ADD is used for a plain local copy. Prefer COPY unless you need archive extraction.")
        elif instr == "COPY":
            toks = [t for t in args.split() if not t.startswith("--")]
            if "--from" not in args and toks and toks[0] in (".", "./") and st["copy_all_line"] is None:
                st["copy_all_line"] = line
        elif instr == "RUN":
            low = args.lower()
            cache_mount = "type=cache" in low
            if DEP_INSTALL.search(args):
                st["has_dep_install"] = True
                if st["copy_all_line"] is not None:
                    add(line, "warning", "cache-order", f"Dependency install runs after 'COPY .' (line {st['copy_all_line']}). Copy manifests and lockfiles first, install, then copy source.")
            if re.search(r"\bapt-get\s+update\b", low) and not re.search(r"\bapt-get\s+(-\S+\s+)*install\b", low):
                add(line, "warning", "apt-update-alone", "apt-get update runs without install in the same RUN. A cached update layer leads to stale package lists.")
            if re.search(r"\bapt(-get)?\s+(-\S+\s+)*install\b", low):
                if "--no-install-recommends" not in low:
                    add(line, "warning", "apt-recommends", "apt install without --no-install-recommends pulls extra packages.")
                if not cache_mount and "/var/lib/apt/lists" not in low:
                    add(line, "warning", "apt-cleanup", "apt install without 'rm -rf /var/lib/apt/lists/*' in the same RUN keeps package lists in the layer.")
            if re.search(r"\bapk\s+(-\S+\s+)*add\b", low):
                if "--no-install-recommends" in low:
                    add(line, "error", "apk-apt-flag", "--no-install-recommends is an apt option; apk rejects it.")
                if "--no-cache" not in low and not cache_mount:
                    add(line, "warning", "apk-cache", "apk add without --no-cache keeps the index in the layer.")
            if re.search(r"\b(curl|wget)\b[^|;&]*\|\s*(ba)?sh\b", low):
                add(line, "warning", "pipe-to-shell", "Downloaded script is piped to a shell without verification.")
            if re.match(r"\s*rm\s", low):
                add(line, "info", "late-delete", "RUN starts with rm. Deleting files in a later layer does not shrink earlier layers; delete in the RUN that created them.")

    if not stages:
        add(1, "error", "no-from", "No FROM instruction found.")
        return findings
    final = stages[-1]
    if final["user"] is None:
        add(final["line"], "warning", "no-user", "Final stage sets no USER, so the container runs as root (unless the base image sets one, for example distroless ':nonroot'). Add USER <uid>:<gid>.")
    elif final["user"].split(":")[0] in ("root", "0"):
        add(final["line"], "warning", "root-user", "Final stage runs as root. Use a non-root numeric UID/GID.")
    if len(stages) == 1 and SDK_BASE.match(final["base"]) and "slim" not in final["base"] and "alpine" not in final["base"]:
        add(final["line"], "info", "single-stage-sdk", f"Single stage on SDK image '{final['base']}'. Consider a multi-stage build with a minimal runtime stage.")

    d = os.path.dirname(os.path.abspath(path))
    specific = os.path.abspath(path) + ".dockerignore"
    if not os.path.exists(os.path.join(d, ".dockerignore")) and not os.path.exists(specific):
        add(1, "warning", "no-dockerignore", "No .dockerignore next to this Dockerfile. If this directory is the build context, .git, .env files and local artifacts are sent to the builder.")
    return findings


def format_text(findings):
    order = {"error": 0, "warning": 1, "info": 2}
    lines = [f"{f['file']}:{f['line']}: {f['severity']} [{f['rule']}] {f['message']}"
             for f in sorted(findings, key=lambda f: (f["file"], order[f["severity"]], f["line"]))]
    return "\n".join(lines)


def hook_mode():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0
    tool_input = event.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    if not path or not is_dockerfile(path) or not os.path.isfile(path):
        return 0
    findings = [f for f in lint(path) if f["severity"] != "info"]
    if not findings:
        return 0
    context = ("optimized-docker-build lint found possible issues in the Dockerfile just edited. "
               "Verify each one before changing anything; these are heuristics:\n" + format_text(findings))
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": context}}))
    return 0


def main(argv):
    if "--hook" in argv:
        try:
            return hook_mode()
        except Exception:  # never break the user's edit flow
            return 0
    as_json = "--json" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__)
        return 2
    findings = []
    for f in files:
        if not os.path.isfile(f):
            print(f"not a file: {f}", file=sys.stderr)
            continue
        findings += lint(f)
    if as_json:
        print(json.dumps(findings, indent=2))
    else:
        print(format_text(findings) or "No findings.")
    return 1 if any(f["severity"] == "error" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
