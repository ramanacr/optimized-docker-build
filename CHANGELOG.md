# Changelog

## Directory edition 3.2.1 — 2026-12-11
### Changed
- Moved all web links out of the skill references into the directory edition README (Sources section), and reworded three lint-checklist lines, after the directory policy check flagged web addresses and setting-file names.
- Added `PRIVACY.md` and support, documentation and privacy links for the listing.

## Directory edition 3.2.0 — 2026-12-11
### Added
- `directory/`: an edition for the Claude plugin directory, which accepts no hooks, scripts or broad tool grants from unverified publishers. It keeps the skill, commands, agent and references. The lint script becomes `references/lint-checklist.md` (19 rules that Claude applies by reading) and the benchmark script becomes `references/benchmark-protocol.md`. `allowed-tools` and the agent's tools are limited to Read, Grep, Glob and LS. The full edition at the repository root is unchanged.

## 3.2.0 — 2026-12-11
### Changed
- Public release preparation. `video-reference.md` is now a chapter map with one-line summaries in our own words, a link to the video, and this project's own examples. The detailed third-party reconstruction was removed.
- Author and copyright: ramanacr. Added homepage and repository links.
- README install steps use the GitHub marketplace `ramanacr/optimized-docker-build`.

## 3.1.2 — 2026-12-10
### Added
- Plugin icon (`assets/icon.png`, 1024 x 1024 PNG; SVG source in `assets/icon.svg`): a dashed outline of an oversized image shrinking into one compact layered container, with a green check for a verified build.

## 3.1.1 — 2026-12-10
### Added
- MIT license (`LICENSE`, `license` in plugin.json).

## 3.1.0 — 2026-12-10
Packaged the `optimized-docker-build` skill (source zip "v3") as a Claude Code plugin.

### Added
- Plugin manifest and a local marketplace manifest (`.claude-plugin/`).
- Commands: `docker-audit` (read-only), `docker-optimize`, `docker-benchmark`.
- Agent: `dockerfile-auditor` (read-only reviewer).
- Hook: PostToolUse lint after Claude edits a Dockerfile/Containerfile. Adds findings as context; never blocks.
- Script: `dockerfile_lint.py` (14 heuristic rules, `--json`, `--hook`).
- Tests: lint fixtures and `tests/run_tests.py`; benchmark fixtures.

### Corrected
1. README said "v2.0" while the content was v3. Versions now agree (3.1.0).
2. video-reference: "every FROM creates a layer" was wrong. FROM selects base layers or starts a stage; metadata instructions add no filesystem layer.
3. video-reference: secret example set `SECRET_VAL=$(cat ...)` as an unexported shell variable, so `go build` never saw it. Replaced with `--mount=type=secret,id=...,env=...`.
4. video-reference: `--secret src=./secret.txt` put the secret file inside the build context, where `COPY . .` would copy it into the image. Added a warning and a safe alternative.
5. video-reference: the multi-stage example ran as root (no USER) and had no timezone data. Added `USER 65532:65532` and tzdata guidance.
6. video-reference: distroless and scratch were described as the same thing. They differ: distroless includes CA certs, tzdata and a nonroot user; scratch is empty.
7. video-reference: exec form was presented as the full shutdown fix. PID 1 has no default signal handling; the app needs a SIGTERM handler or an init process.
8. video-reference: the truncated digest `sha256:6578...` cannot build. Added how to get a real digest.
9. video-reference: apt-only `--no-install-recommends` had no apk equivalent. Added `apk add --no-cache`.
10. video-reference: "Measured with Docker 29.6" is unverified. Marked as such; flagged Go 1.23 and Alpine 3.20 as past end of support.
11. video-reference: `.dockerignore` example missed `.env.*`, key files and dependency folders.
12. SKILL/verification: claimed `docker image inspect`/`docker history` sizes are always uncompressed. With the containerd image store (driver `overlayfs`, default for new Docker Engine 29+ installs and Docker Desktop) they are compressed content sizes. Confirmed on this machine: a 20 MB zero-filled layer showed as 20.6 kB.
13. buildkit-research: apt cache mounts stay empty unless `/etc/apt/apt.conf.d/docker-clean` is removed. Added a working example.
14. benchmark.py: crashed with a traceback when Docker was missing, could not compare baseline vs candidate, relied on mode order to warm the cache (no explicit priming build), had no build-arg/secret support and printed no tool versions or image store. All fixed; runs are interleaved and secret-like build args are rejected.
15. SKILL: referenced the benchmark as a relative path without saying where it lives. Paths are now explicit; added audit-only vs optimize modes.
