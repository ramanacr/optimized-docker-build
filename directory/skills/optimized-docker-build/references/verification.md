# Verification protocol
1. Record commit, dirty state, Docker/Buildx versions, driver, platform, command, target, dependency locks, machine resources and registry/cache configuration. Redact sensitive inputs.
2. Use equivalent isolated builders for genuinely cold comparisons (including empty mount caches); no-cache bypasses layer cache only. Record pull policy. Repeat at least three times where feasible, interleave baseline and candidate to reduce time bias. Keep outputs and logs outside build context.
3. Measure unchanged warm builds, source-only edits in disposable worktrees, lockfile changes and fresh CI runners. Use equivalent edits and restore original inputs. Measure cache import/export, context bytes, compile time and total wall time. Do not sum concurrent stages as elapsed time.
4. Record the image store: with the containerd image store (`docker info` driver `overlayfs`), `docker image inspect` Size and `docker history` show compressed content sizes; with the classic store (`overlay2`) they show uncompressed sizes. Never compare numbers across stores. Compressible test data (for example zero-filled files) hides size differences on the containerd store; use realistic artifacts. Compare local image size separately from registry compressed bytes for the same platform, and separately from shared disk usage. Use medians and sample counts; report variability, not false precision.
5. Verify build checks, existing tests, service startup, readiness, representative requests, shutdown/drain, exit codes, non-root write permissions, TLS, timezone/globalization, native dependencies and all required platforms. Test without cached dependencies. A smaller image that fails functional or security checks cannot pass.
6. Run approved image vulnerability and secret scanning; use synthetic canary secrets only in isolated tests. Verify final and exported intermediate artifacts as appropriate. Never dump sensitive history into reports. Report scanner database date and policy findings.
7. Compare independently rebuilt artifacts if reproducibility is a requirement. Keep build configuration constant and distinguish image index, platform manifest, config and attestations.
8. Report each check PASS/FAIL/NOT RUN with evidence. Record before/after metrics, cost trade-offs, regressions, remaining risks, changed files and rollback. Do not deploy or push without permission.

| Metric | Baseline | Candidate | Delta | Evidence |
|---|---|---|---|---|
| Cold wall time | | | | |
| Warm wall time | | | | |
| Source-edit wall time | | | | |
| Context bytes | | | | |
| Local image bytes | | | | |
| Registry bytes | | | | |
| End-to-end CI time | | | | |
