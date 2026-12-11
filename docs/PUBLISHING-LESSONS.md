# Claude Code plugin publishing: lessons learned

Source: optimized-docker-build plugin, published 2026-12-11 (repo ramanacr/optimized-docker-build).
Read this before you build, validate or publish a Claude Code plugin. These notes record what this project ran into; the directory rules can change, so check the current documentation too.

## Plan for the destination before you write the plugin
There are three destinations, with different rules:
1. GitHub marketplace (`.claude-plugin/marketplace.json` + `/plugin marketplace add owner/repo`): anything goes.
2. Organization library (the Claude Code PublishPlugin tool): hooks and scripts are allowed.
3. Public Claude plugin directory (https://claude.ai/directory/manage): strict rules for publishers that are not a Verified organization.

If the public directory is a goal, design a separate scripts-free edition from the start (a subfolder such as `directory/`) and submit that subfolder.

## Public directory rules for unverified publishers (hard blockers)
- No hooks of any type (`hooks/hooks.json` is refused).
- No scripts or programs: only Markdown, text, JSON, YAML and PNG/JPEG/GIF/WebP/ICO. No `#!` files, no `.py`, no package manager files.
- `allowed-tools` in commands and `tools` in agents: only Read, Grep, Glob, LS.
- Non-image files together at most 500 KiB.
- Icon: put it at `.claude-plugin/icon.png` and set `"icon"` in plugin.json.

## Public directory policy check (word match; runs after submit)
`claude plugin validate --profile directory` does NOT run it. The validation step in the web form does not run it either. It runs only after Submit, and refuses on words:
- Web addresses and bare domains (`docs.docker.com`, `gcr.io`, `mcr.microsoft.com`, `http://`) in any file except the top-level README, CHANGELOG, LICENSE and link fields in plugin.json. Fix: name sources in words in skill files; put the links in a README "Sources" section.
- Install steps, shell commands, package manager names (npm, pip, apt-get, apk, yarn, cargo...), `$VARIABLES`.
- Names of settings or credentials files (`.env`, `.mcp.json`, `settings.json`, `CLAUDE.md`), hook names, Claude Code options.
- A download-and-run pattern in text (for example "curl ... piped to sh") is flagged even in a lint rule description.
- For a skill whose subject needs such text (for example Dockerfile commands), keep the text and use the one appeal per version with a clear reason. Pushing a new version closes an open appeal unless the new version is refused for the same reasons.
- The directory tracks the branch (checks about every 6 hours). While an appeal is open, do not push changes to the submitted folder: a new version can close the appeal.
- Status of this plugin: version 3.2.1 of the directory edition was refused by the word-match check on 2026-12-11 and is under appeal.
- Scan your directory edition with grep for URLs, domains, package manager names and `.env` BEFORE you submit.

## Listing fields
- `icon`, `supportUrl`, `documentationUrl`, `privacyPolicyUrl`, `termsOfServiceUrl` go top-level in plugin.json. The directory shows "Unrecognized field" / "Field from another tool's manifest" warnings for them with "No action needed". Keep them.
- The Compliance step asks you to confirm a privacy policy. Ship a `PRIVACY.md` and set `privacyPolicyUrl` before submitting.
- Compliance acknowledgements, contact email and the final Submit are the user's to do; never tick them for the user.

## Organization library (PublishPlugin tool)
- It fails with "holds no plugin" when `.claude-plugin/marketplace.json` sits beside plugin.json. Publish a clean copy without marketplace.json (for example `git archive HEAD -- . ':!directory' ':!.claude-plugin/marketplace.json'`).
- A plugin of the same name already in the uploads is refused unless you call again with `replace: true`, after the user says yes.

## Git and GitHub
- If a `GH_TOKEN` environment variable for another account is set, it overrides the gh keyring. Run `env -u GH_TOKEN gh ...` and `env -u GH_TOKEN git push` to act as the account you logged in with.
- If your global git config signs commits with a key for another identity, set a local `user.name`, `user.email` and signing choice in the plugin repository.
- Long paths in deep folders on Windows fail `git add` ("Filename too long"): set `git config core.longpaths true`.

## Other traps
- Docker image size: with the containerd image store (driver `overlayfs`) `docker image inspect .Size` is compressed size; with `overlay2` it is uncompressed. Record the driver.
- Third-party content (video transcripts, reconstructions) in a public plugin: replace with a chapter map in your own words plus a link.
- SVG icons: stroke-only paths need `fill="none"` or they render filled black.
