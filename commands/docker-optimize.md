---
description: Optimize a Docker build end to end - baseline, small reversible changes, verification and a before/after report
argument-hint: "[path to Dockerfile or repo] [optional goal, e.g. 'size' or 'CI build time']"
---
Use the `optimized-docker-build` skill in **optimize mode** on: $ARGUMENTS (default: the current repository).

Follow the skill workflow and its measurement protocol exactly. In particular:
1. Inspect first and state the runtime contract you must preserve (ports, entrypoint, health check, volumes, user, platforms).
2. Measure a baseline before editing. If Docker is not available, stop after a static proposal and say that nothing was measured.
3. Make one small, reversible change at a time. Rebuild and run the existing tests or a smoke test after each change.
4. For before/after timing use `python "${CLAUDE_PLUGIN_ROOT}/skills/optimized-docker-build/scripts/benchmark.py" --platform <platform> --dockerfile <baseline> --candidate-dockerfile <candidate> --context <context>`. Keep the baseline as a copy outside the build context or in a disposable worktree.
5. Never push images, write to remote caches, prune caches or change CI secrets without explicit permission.

Finish with the completion report from the skill: metrics table, changed files, PASS/FAIL/NOT RUN checks with evidence, risks and rollback steps.
