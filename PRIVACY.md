# Privacy policy: optimized-docker-build

Effective date: 2026-12-11

This policy covers the optimized-docker-build Claude Code plugin, in both editions: the full edition at the repository root and the directory edition in `directory/`.

## Summary
The plugin collects no personal data, has no server and sends nothing to the author or to any third party.

## What the plugin contains
- The directory edition contains only instructions for Claude (a skill, slash commands, an agent and reference documents) and an icon. It contains no code that runs.
- The full edition also contains a lint hook and two Python scripts. They run only on your computer, read the files you point them at, and print results to Claude Code. They open no network connections themselves. The benchmark script starts Docker builds, which Docker may run with network access, as described below.

## What data the plugin handles
- When you use the plugin, Claude reads your Dockerfiles, `.dockerignore` files and build configuration in your project. That reading happens inside your Claude Code session, under your Claude Code permission settings.
- If you approve Docker commands, Docker runs on your computer and may pull base images from the registries named in your Dockerfiles. That traffic is between Docker and those registries, under their own terms.
- The instructions tell Claude to redact secrets from any output and never to put credentials in build arguments, logs or reports.

## What the author receives
Nothing. The plugin has no analytics, telemetry, accounts or backend service. The author does not receive, store or retain any data from your use of the plugin.

## Claude and Anthropic
Your conversations with Claude, including file contents that Claude reads, are processed by Anthropic under Anthropic's own terms and privacy policy, not under this policy.

## Children
The plugin is a developer tool and is not directed at children under 18.

## Changes
Changes to this policy are recorded in this file's history on GitHub.

## Contact
Open an issue at https://github.com/ramanacr/optimized-docker-build/issues.
