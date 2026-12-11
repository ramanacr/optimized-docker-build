---
name: optimized-docker-build
description: Audit, optimize and verify Docker builds and runtime images for size, cache reuse, security and graceful shutdown. Use when creating, reviewing or modifying Dockerfiles, Containerfiles, .dockerignore files, docker-compose build sections, container build pipelines or base images.
---
# Optimized Docker Build

This skill turns the eleven chapters in `references/video-reference.md` into a measured, reversible workflow. Apply the decision rules in `references/engineering-notes.md`; they qualify each chapter topic. Do not promise the example's 8 MB result for other workloads.

All paths below are relative to this skill's directory. Run scripts with an absolute path; never `cd` into the skill directory to run them.

## Modes
- **Audit only** (the user asks to review, audit or check): do not edit files. Report findings with severity, evidence (file:line) and a proposed fix.
- **Optimize** (the user asks to optimize, fix or rewrite): follow the full workflow, keep each change small and independently reversible, and verify it.
- If the request is unclear, audit first and ask before editing.

## Quick static check
Run `python scripts/dockerfile_lint.py <Dockerfile> [more files]` (in this skill directory; add `--json` for machine output). It reports heuristic findings such as shell-form CMD, missing USER, secret-like ARG/ENV names, apt/apk cleanup, mutable tags and a missing `.dockerignore`. Treat its output as leads, not proof. Confirm each finding by reading the Dockerfile.

## Workflow
1. Inspect all Dockerfiles, build contexts, compose/CI configuration, target platforms, dependency manifests, runtime contracts and existing tests. Preserve ports, entrypoints, health checks, volumes, architecture and deployment behavior. Identify constraints before editing.
2. Establish a baseline with the actual build context, target, platform and arguments. Record the image ID, the storage driver (`docker info --format '{{.Driver}}'`), `docker image inspect --format '{{.Size}}' IMAGE`, `docker history --no-trunc IMAGE` (redact secrets), cold and warm build times, context transfer and test results. Use the measurement protocol below. If Docker is unavailable, report static findings only.
3. Inspect layers: locate large files and temporary artifacts. Remove temporary files in the same RUN that creates them. Deletion in a later layer does not reduce image size.
4. Audit `.dockerignore`: exclude VCS data, credentials, local environment files, logs and generated artifacts; keep required inputs. Check Dockerfile-specific ignore files (`<name>.Dockerfile.dockerignore`) and monorepo contexts. Never print secrets.
5. Copy dependency manifests and run expensive stable operations before volatile source copies. Include all lockfiles, workspace manifests and configuration needed for correct dependency resolution. Verify that source-only edits reuse the dependency cache.
6. Install only necessary OS packages. For Debian/Ubuntu, combine `apt-get update`, `apt-get install -y --no-install-recommends` and `rm -rf /var/lib/apt/lists/*` in one RUN. For Alpine use `apk add --no-cache`. Never mix apt flags into apk commands. Keep required runtime libraries.
7. Choose the smallest compatible, currently maintained base. Compare full, slim, Alpine, distroless and scratch; validate libc, native dependencies, CA certificates, timezone data, globalization and operational needs (shell for debugging, health-check tooling). Never switch only for size.
8. Separate builder and runtime with named multi-stage builds. Copy only required artifacts. Keep SDKs and build-only dependencies out of the runtime stage. Preserve build/test targets and platform compatibility.
9. Use BuildKit secret or SSH mounts for private dependencies. Never put credentials in ARG, ENV, COPY, logs or outputs. Keep secret source files outside the build context, or exclude them in `.dockerignore`. If exposure is suspected, report it and recommend rotation. Do not publish images or caches that contain secrets.
10. Run as an appropriate non-root numeric UID/GID. Verify file ownership, writable directories, mounted volumes and port binding (ports below 1024 need extra privileges). Do not silently change an externally required identity.
11. Use exec-form CMD/ENTRYPOINT. Make sure the application handles SIGTERM and drains work: a process at PID 1 gets no default signal handling. Test graceful shutdown with the deployment's stop timeout. Use an init process (`docker run --init`, tini) if the app spawns children or lacks a handler.
12. Pin maintained base images by a verified digest, keep the readable tag beside it (`image:tag@sha256:...`), configure approved update automation (Dependabot, Renovate) and scan final images. Get digests from `docker buildx imagetools inspect IMAGE:TAG`. Never invent digests or suppress findings to pass a gate.
13. Build and test the proposed changes. Compare against the baseline. Revert regressions or report trade-offs. Do not push, deploy, prune shared caches or change unrelated infrastructure without authorization.

## Measurement protocol
- Use distinct local tags for baseline and candidate. Keep source, platform, target, build arguments, machine, network and builder configuration comparable.
- Measure cold builds with separate, equivalent, isolated builders, or clearly label `--no-cache` runs (they do not clear cache mounts). Measure warm unchanged builds and controlled source-only rebuilds. Repeat where feasible and report the median and sample count. Never delete shared caches.
- For compatible single-platform local builds use `docker buildx build --progress=plain --load -t IMAGE -f DOCKERFILE CONTEXT`; adapt to the repository's real build command. `docker image inspect` and `docker history` report uncompressed sizes with the classic image store (`overlay2`), but compressed content sizes with the containerd image store (driver `overlayfs`; default for new Docker Engine 29+ installs and Docker Desktop). Record `docker info --format '{{.Driver}}'` and compare only like with like. Use `docker system df -v` or `docker image ls --tree` (where supported) for unpacked disk usage.
- Run existing tests, smoke tests, runtime identity and graceful shutdown checks. Verify required runtime assets, health checks and supported architectures. Scan with Docker Scout or Trivy if available. Do not expose credentials in reports.
- For repeated local measurements use `scripts/benchmark.py` in this skill directory (see below).

## Completion report
Give baseline, candidate and delta for size, cold build, warm build and source-only rebuild; give context size and scan results if available. Calculate percentage reduction as `(baseline - candidate) / baseline * 100` for a nonzero baseline. List changed files, chapter coverage, compatibility checks, risks, skipped checks and rollback instructions. Label each check PASS, FAIL or NOT RUN with evidence. Never claim success from static inspection alone. Use the table in `references/verification.md`.

## Advanced workflow
Read `references/buildkit-research.md` when build latency, remote caches, multi-platform or reproducibility are in scope. Read `references/verification.md` before you execute changes. For stack adaptations use `references/engineering-notes.md` and `references/stack-recipes.md`. Versions shown in examples are illustrative; always choose currently maintained releases.

- Classify the bottleneck: context transfer, dependency resolution, compilation, image export, cache transfer or emulation. Rank candidates by measured benefit, risk and cost. Optimize the critical path, not the sum of parallel stage times.
- Check the builder version, driver, supported platforms and cache exporter support before you choose features. Prefer existing repository infrastructure. Use cache mounts only when consumers can rebuild from empty caches; mount IDs must separate incompatible toolchains and trust domains.
- For ephemeral CI, compare external layer cache against import/export overhead. Cache-mount contents do not migrate with layer caches. Separate cache writers and scopes by image, platform and trust boundary. Untrusted jobs must not write trusted release caches.
- For multi-platform builds, compare native workers and supported cross-compilation against QEMU. Test each shipped architecture. Do not use `--load` for a multi-platform output unless the image store supports it (containerd image store).
- For release builds, consider SBOM, provenance and digest-based promotion; verify registry support and avoid sensitive build arguments. Reproducibility is a separate acceptance test, not a result of digest pinning alone.
- `scripts/benchmark.py` measures repeated local single-platform builds with and without layer cache, and can interleave a baseline and a candidate Dockerfile. Run `python scripts/benchmark.py --help` for options. It does not create builders, push, prune or claim a fully cold cache.
- If an improvement cannot be tested, label it a proposal, not a measured gain.
