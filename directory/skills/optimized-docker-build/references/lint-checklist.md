# Dockerfile lint checklist

Apply these rules when you read a Dockerfile or Containerfile. They are heuristics. Each match is a lead, not proof: confirm it against the whole file, the build context and the runtime contract before you report it.

Report each confirmed finding as `file:line: severity [rule-id] message`, then give the proposed fix.

## How to read the file
1. Join lines that end with the escape character (default `\`, or the value of a `# escape=` parser directive). Report the line where the instruction starts.
2. Skip comment lines and heredoc bodies (`RUN <<EOF ... EOF`).
3. Track stages. Each `FROM` starts a stage; `FROM image AS name` names it. A later `FROM name` refers to a stage, not to a registry image.
4. The final stage is the last `FROM` in the file, unless the build uses `--target`.

## Rules

| Rule ID | Severity | Match | Message and fix |
|---|---|---|---|
| `no-from` | error | The file has no `FROM` instruction. | Not a valid Dockerfile. |
| `mutable-tag` | warning | A registry base image has no tag, or uses `:latest`. Ignore `scratch`, stage names and `${ARG}` values. | Pin a maintained version tag and a verified digest. |
| `no-digest` | info | A registry base image has a tag but no `@sha256:` digest. | Consider `image:tag@sha256:<digest>` with update automation (Dependabot, Renovate). Never invent a digest. |
| `secret-in-build-arg` | error | An `ARG` or `ENV` name contains PASSWORD, PASSWD, TOKEN, SECRET, API_KEY, APIKEY, PRIVATE_KEY, ACCESS_KEY or CREDENTIAL (case-insensitive). | ARG and ENV values persist in image metadata or history. Use `RUN --mount=type=secret`. If a value was already built into an image, recommend rotation. |
| `shell-form-entry` | warning | `CMD` or `ENTRYPOINT` does not start with `[` (shell form). | `/bin/sh` becomes PID 1 and may not forward SIGTERM. Use exec form: `CMD ["/app", "arg"]`. |
| `add-remote` | info | `ADD` with an `http://` or `https://` source and no `--checksum`. | Add `--checksum=sha256:...`, or download and verify in `RUN`. |
| `add-vs-copy` | info | `ADD` copies a plain local file or folder (not a URL, not an archive to extract, not a Git source). | Prefer `COPY`. |
| `cache-order` | warning | A dependency install (`npm ci`, `npm install`, `yarn`, `pnpm install`, `go mod download`, `pip install`, `poetry install`, `uv sync`, `dotnet restore`, `mvn ... dependency`, `gradle ... dependencies`, `cargo fetch`, `cargo build`, `bundle install`, `composer install`) runs after `COPY . ...` in the same stage. | Copy manifests and lockfiles first, install, then copy the source. |
| `apt-update-alone` | warning | `apt-get update` (or `apt update`) without an install in the same `RUN`. | A cached update layer leads to stale package lists. Combine update and install in one `RUN`. |
| `apt-recommends` | warning | `apt-get install` or `apt install` without `--no-install-recommends`. | Add `--no-install-recommends`. |
| `apt-cleanup` | warning | `apt-get install` without `rm -rf /var/lib/apt/lists/*` in the same `RUN`, and no apt cache mount. | Remove the lists in the same `RUN`. With a cache mount, delete `/etc/apt/apt.conf.d/docker-clean` first. |
| `apk-apt-flag` | error | `apk add` with `--no-install-recommends`. | That is an apt option; apk rejects it. Remove it. |
| `apk-cache` | warning | `apk add` without `--no-cache` and no apk cache mount. | Add `--no-cache`. |
| `pipe-to-shell` | warning | A `RUN` sends the output of a download tool straight into a shell interpreter. | Save the file, verify a checksum or signature, then execute it. |
| `late-delete` | info | A `RUN` that starts with `rm`. | Deleting files in a later layer does not shrink earlier layers. Delete in the `RUN` that created them. |
| `no-user` | warning | The final stage sets no `USER`. | The container runs as root unless the base image sets a user (for example distroless `:nonroot`). Add `USER <uid>:<gid>`. |
| `root-user` | warning | The last `USER` in the final stage is `root` or `0`. | Use a non-root numeric UID/GID. |
| `single-stage-sdk` | info | Only one stage, and its base is an SDK or toolchain image (`golang`, `node`, `maven`, `gradle`, `rust`, `openjdk`, `eclipse-temurin`, `mcr.microsoft.com/dotnet/sdk`, `python`). | Consider a multi-stage build with a minimal runtime stage. |
| `no-dockerignore` | warning | No `.dockerignore` (or `<name>.dockerignore` for a named Dockerfile) in the build context. | `.git`, `.env` files and local artifacts are sent to the builder. Add a `.dockerignore`. |

## What these rules cannot see
Check these by reading the project, not the Dockerfile alone:
- All workspace manifests, lockfiles and config files that the install needs are copied before the install.
- Builder and runtime are separate; only required artifacts reach the runtime stage.
- Runtime assets exist on minimal bases: CA certificates, tzdata, ICU or globalization, native libraries, libc compatibility (musl or glibc).
- Secret source files are outside the build context or excluded in `.dockerignore`; CI logs do not print credentials.
- Writable paths belong to the runtime user; ports are above 1024 unless capabilities are granted.
- The application handles SIGTERM, or an init process (`docker run --init`, tini) runs at PID 1.
- Base image versions are still maintained.
