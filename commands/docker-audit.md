---
description: Read-only audit of Dockerfiles, .dockerignore and container build config (no edits)
argument-hint: "[path to repo, Dockerfile or directory]"
allowed-tools: Read, Grep, Glob, Bash(python:*), Bash(python3:*), Bash(docker image inspect:*), Bash(docker history:*), Bash(docker buildx version:*), Bash(docker version:*)
---
Use the `optimized-docker-build` skill in **audit-only mode** on: $ARGUMENTS (default: the current repository).

Rules:
1. Do not edit, create or delete any file. Do not build, push, pull or prune anything.
2. Find every Dockerfile/Containerfile, `.dockerignore`, compose `build:` section and CI build step in scope.
3. Run `python "${CLAUDE_PLUGIN_ROOT}/skills/optimized-docker-build/scripts/dockerfile_lint.py" <files>` on the Dockerfiles. Confirm each finding by reading the file; drop false positives.
4. Check the items the lint cannot see: multi-stage separation, runtime assets (CA certificates, tzdata, ICU), signal handling in the app entrypoint, secret handling in CI, and whether the base image versions are still maintained.
5. If a local image for this project already exists, you may read its size and history with `docker image inspect` and `docker history`. Redact secrets.

Report a table: severity (error/warning/info), file:line, finding, evidence, proposed fix, risk of the fix. Then list the top three changes by expected benefit. Label all size or time gains as estimates, not measurements.
