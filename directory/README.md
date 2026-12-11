# optimized-docker-build: directory edition (v3.2.1)

Audit, optimize and verify Docker builds for image size, cache reuse, security and graceful shutdown.

This folder is the edition submitted to the Claude plugin directory. It holds only Markdown, JSON and an image: no hooks and no scripts. The full edition at the repository root adds a Dockerfile lint hook, a Python lint script and a Python benchmark script.

The workflow follows the chapter topics of the Velum Theory video "Docker Image BEST Practices - From 1.1GB to 8MB" (link under Sources). `skills/optimized-docker-build/references/video-reference.md` maps each chapter to a workflow step; the guidance and examples are this project's own. This project is not affiliated with Velum Theory or Docker, Inc.

## Contents

| Component | Path | Purpose |
|---|---|---|
| Skill | `skills/optimized-docker-build/` | 13-step workflow, measurement protocol, completion report, references |
| Lint checklist | `skills/optimized-docker-build/references/lint-checklist.md` | 19 heuristic Dockerfile rules that Claude applies by reading |
| Benchmark protocol | `skills/optimized-docker-build/references/benchmark-protocol.md` | Interleaved local build-time and size measurement |
| Command | `/optimized-docker-build:docker-audit [path]` | Read-only audit with a findings table |
| Command | `/optimized-docker-build:docker-optimize [path] [goal]` | Baseline, small reversible changes, verification, before/after report |
| Command | `/optimized-docker-build:docker-benchmark [platform] [files]` | Local build-time and size benchmark, optional baseline vs candidate |
| Agent | `dockerfile-auditor` | Read-only reviewer subagent (Read, Grep, Glob, LS) |

## Requirements
- Claude Code with plugin support.
- Docker with Buildx for execution-based verification and benchmarks. Without Docker, the plugin does static review only. Claude Code asks for permission before each Docker command.

## Examples
- "Audit the Dockerfiles in this repo." (the skill triggers automatically)
- `/optimized-docker-build:docker-optimize services/api/Dockerfile size`
- `/optimized-docker-build:docker-benchmark linux/amd64 Dockerfile.orig Dockerfile`

## Limitations
- Lint rules are heuristics. Claude confirms each finding by reading the file.
- Benchmark runs with `--no-cache` are not fully cold: cache mounts and pulled base images persist.
- Local image size is uncompressed with the classic image store but compressed with the containerd image store, and differs from registry transfer size.

## Sources
- Velum Theory video: https://www.youtube.com/watch?v=4EeDdXNdP-A
- Building best practices: https://docs.docker.com/build/building/best-practices/
- Optimize cache usage in builds: https://docs.docker.com/build/cache/optimize/
- Multi-stage builds: https://docs.docker.com/build/building/multi-stage/
- Build secrets: https://docs.docker.com/build/building/secrets/
- Dockerfile reference: https://docs.docker.com/reference/dockerfile/
- docker container stop: https://docs.docker.com/reference/cli/docker/container/stop/
- Cache storage backends: https://docs.docker.com/build/cache/backends/
- BuildKit: https://github.com/moby/buildkit
- BuildKit Dockerfile frontend reference: https://github.com/moby/buildkit/blob/master/frontend/dockerfile/docs/reference.md
- Build reproducibility: https://github.com/moby/buildkit/blob/master/docs/build-repro.md

## Privacy
The plugin collects and sends no data. See the privacy policy: https://github.com/ramanacr/optimized-docker-build/blob/main/PRIVACY.md

## License
MIT. See `LICENSE`.
