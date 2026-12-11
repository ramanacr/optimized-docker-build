# optimized-docker-build (Claude Code plugin) v3.2.0

Audit, optimize and verify Docker builds for image size, cache reuse, security and graceful shutdown.

The workflow follows the chapter topics of the Velum Theory video "Docker Image BEST Practices - From 1.1GB to 8MB" (https://www.youtube.com/watch?v=4EeDdXNdP-A). `skills/optimized-docker-build/references/video-reference.md` maps each chapter to a workflow step; the guidance and examples are this project's own. This project is not affiliated with Velum Theory or Docker, Inc.

## Contents

| Component | Path | Purpose |
|---|---|---|
| Skill | `skills/optimized-docker-build/` | 13-step workflow, measurement protocol, completion report, references |
| Command | `/optimized-docker-build:docker-audit [path]` | Read-only audit with a findings table |
| Command | `/optimized-docker-build:docker-optimize [path] [goal]` | Baseline, small reversible changes, verification, before/after report |
| Command | `/optimized-docker-build:docker-benchmark --platform ...` | Local build-time and size benchmark, optional baseline vs candidate |
| Agent | `dockerfile-auditor` | Read-only reviewer subagent |
| Hook | `hooks/hooks.json` | After Claude writes or edits a Dockerfile, runs the lint and adds findings as context. Never blocks. |
| Script | `skills/optimized-docker-build/scripts/dockerfile_lint.py` | Standard-library heuristic Dockerfile lint (`--json`, `--hook`) |
| Script | `skills/optimized-docker-build/scripts/benchmark.py` | Interleaved local benchmark; no push, prune or builder creation |
| Tests | `tests/` | Lint fixtures and a runner |
| Icon | `assets/icon.png`, `assets/icon.svg` | 1024 px plugin icon and its SVG source |
| Directory edition | `directory/` | Scripts-free edition for the Claude plugin directory: no hook, lint and benchmark as Markdown checklists |
| Publishing notes | `docs/PUBLISHING-LESSONS.md` | Lessons from publishing this plugin to GitHub, an organization library and the Claude plugin directory |

## Requirements
- Claude Code with plugin support.
- Python 3.8 or later on `PATH` as `python3` or `python` (for the hook and scripts).
- Docker with Buildx for execution-based verification and benchmarks. Without Docker, the plugin does static review only.

## Install
1. Add the marketplace from GitHub:
   ```
   /plugin marketplace add ramanacr/optimized-docker-build
   ```
   Or from a local clone: `/plugin marketplace add <path-to-clone>`.
2. Install the plugin:
   ```
   /plugin install optimized-docker-build@optimized-docker-build-marketplace
   ```
3. Restart Claude Code, then run `/optimized-docker-build:docker-audit`.

To try it without installing: `claude --plugin-dir <path-to-clone>`.

## Examples
- "Audit the Dockerfiles in this repo." (the skill triggers automatically)
- `/optimized-docker-build:docker-optimize services/api/Dockerfile size`
- `/optimized-docker-build:docker-benchmark --platform linux/amd64 --dockerfile Dockerfile.orig --candidate-dockerfile Dockerfile --runs 3`

Lint directly:
```
python skills/optimized-docker-build/scripts/dockerfile_lint.py path/to/Dockerfile
```

## Tests
```
python tests/run_tests.py
```

## Limitations
- Lint rules are heuristics. Confirm each finding.
- Benchmark "no_layer_cache" runs are not fully cold: cache mounts and pulled base images persist.
- Local image size (`docker image inspect`) is uncompressed with the classic image store but compressed with the containerd image store, and differs from registry transfer size.

## Privacy
The plugin collects and sends no data. See `PRIVACY.md`.

## License
MIT. See `LICENSE`.
