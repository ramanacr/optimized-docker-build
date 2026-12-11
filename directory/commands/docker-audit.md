---
description: Read-only audit of Dockerfiles, .dockerignore and container build config (no edits)
argument-hint: "[path to repo, Dockerfile or directory]"
allowed-tools: Read, Grep, Glob, LS
---
Use the `optimized-docker-build` skill in **audit-only mode** on: $ARGUMENTS (default: the current repository).

Rules:
1. Do not edit, create or delete any file. Do not build, push, pull or prune anything.
2. Find every Dockerfile/Containerfile, `.dockerignore`, compose `build:` section and CI build step in scope.
3. Apply the rules in the skill's `references/lint-checklist.md` to each Dockerfile. Confirm each match by reading the whole file; drop false positives.
4. Check the items the checklist cannot see: multi-stage separation, runtime assets (CA certificates, tzdata, ICU), signal handling in the app entrypoint, secret handling in CI, and whether the base image versions are still maintained.
5. If the user asks for image facts and a local image exists, you may propose `docker image inspect` and `docker history`; they need the user's approval. Redact secrets.

Report a table: severity (error/warning/info), file:line, finding, evidence, proposed fix, risk of the fix. Then list the top three changes by expected benefit. Label all size or time gains as estimates, not measurements.
