---
description: Benchmark local Docker build time and image size, optionally baseline vs candidate Dockerfile
argument-hint: "--platform linux/amd64 [--dockerfile F] [--candidate-dockerfile F2] [--context DIR] [--runs N]"
allowed-tools: Read, Glob, Bash(python:*), Bash(python3:*), Bash(docker:*)
---
Run the local build benchmark from the `optimized-docker-build` skill.

1. If $ARGUMENTS does not include `--platform`, detect the host platform with `docker version --format '{{.Server.Os}}/{{.Server.Arch}}'` and use it.
2. Run: `python "${CLAUDE_PLUGIN_ROOT}/skills/optimized-docker-build/scripts/benchmark.py" $ARGUMENTS`. Run it in the background if more than three runs or a large build are expected.
3. Never pass secrets with `--build-arg`; use `--secret id=...,src=<path outside the build context>`.
4. Present the JSON result as a table: variant, local image bytes, median seconds per mode, run count, and the delta when a candidate was given.
5. State the limitations printed by the script (not fully cold, uncompressed local size). List the retained image tags and offer the `docker image rm` command to remove them; do not remove them without permission.
