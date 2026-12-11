---
description: Benchmark local Docker build time and image size, optionally baseline vs candidate Dockerfile
argument-hint: "[platform] [Dockerfile] [candidate Dockerfile] [context] [runs]"
---
Run the local build benchmark from the `optimized-docker-build` skill on: $ARGUMENTS.

1. Follow the skill's `references/benchmark-protocol.md` step by step.
2. If no platform is given, detect the host platform with `docker version --format '{{.Server.Os}}/{{.Server.Arch}}'` and use it.
3. Never pass secrets with `--build-arg`; use `--secret id=...,src=<path outside the build context>`.
4. Present the result as a table: variant, local image bytes, median seconds per mode, run count, and the delta when a candidate was given.
5. State the limits from the protocol (not fully cold, image-store dependent size). List the retained image tags and offer the `docker image rm` command to remove them; do not remove them without permission.
