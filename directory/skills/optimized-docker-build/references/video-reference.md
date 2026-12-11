# Chapter map: "Docker Image BEST Practices - From 1.1GB to 8MB"

Source video: Velum Theory, "Docker Image BEST Practices - From 1.1GB to 8MB" (10:54). The link is in the plugin README. Watch the video for the original explanation and demonstrations.

This file is not a transcript or a reconstruction of the video. It lists the chapter topics with a one-line summary in our own words, and our own guidance and examples for each topic. The workflow in `SKILL.md` maps one step to each chapter. Qualifications per chapter are in `engineering-notes.md`.

| Time | Chapter topic | Summary | SKILL.md step |
|---|---|---|---|
| 0:00 | Oversized image for a small program | A naive single-stage build ships the whole SDK with a tiny binary. | 2 (baseline) |
| 0:48 | Layers | Images are stacked layers; files deleted in a later layer still take space. | 3 |
| 2:06 | `.dockerignore` | Keep VCS data, secrets and local artifacts out of the build context. | 4 |
| 3:14 | Cache order | Copy dependency manifests and install before copying volatile source. | 5 |
| 4:11 | Install less, clean up in the same step | Minimal OS packages; remove caches in the RUN that created them. | 6 |
| 5:21 | Base image choice | Full, slim, Alpine, distroless and scratch trade size against compatibility. | 7 |
| 6:13 | Multi-stage builds | Build in an SDK stage, ship only artifacts in a minimal runtime stage. | 8 |
| 7:29 | Secrets | Use BuildKit secret mounts, never ARG or ENV. | 9 |
| 8:16 | Non-root | Run as an unprivileged numeric UID/GID. | 10 |
| 8:58 | Clean shutdown | Exec-form entrypoint plus a SIGTERM handler in the app. | 11 |
| 10:00 | Keep it fresh | Pin by digest, automate updates, scan images. | 12 |

The video's headline numbers (1.1 GB to about 8 MB) apply to its Go example only. Do not promise them for other workloads.

## Our guidance and examples

### Layers (0:48)
`RUN`, `COPY` and `ADD` add filesystem layers. `FROM` selects base layers or starts a stage; metadata instructions (`ENV`, `LABEL`, `CMD`, `USER`, `EXPOSE`) change only configuration. Delete temporary files in the same `RUN` that creates them.

Measured with this plugin's benchmark fixtures (`tests/fixtures/bench`): writing 20 MB in one `RUN` and deleting it in the next gave a 23.2 MB image; doing both in one `RUN` gave 2.2 MB.

### `.dockerignore` (2:06)
```text
.git
.env
.env.*
*.pem
*.key
*.log
node_modules/
dist/
tmp/
```
Never exclude a file that a `COPY` or build step needs.

### Package installs (4:11)
```dockerfile
# Debian/Ubuntu
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates \
 && rm -rf /var/lib/apt/lists/*

# Alpine (apk has no --no-install-recommends)
RUN apk add --no-cache ca-certificates
```

### Base images (5:21)
- Slim and Alpine images keep a shell and package manager; Alpine uses musl libc.
- Distroless static includes CA certificates, tzdata and a `nonroot` user, but no shell.
- `scratch` is empty: copy in CA certificates, timezone data and user entries yourself.
- Use currently maintained releases; check end-of-support dates before choosing a tag.

### Multi-stage Go example (6:13, 8:16, 8:58)
```dockerfile
# syntax=docker/dockerfile:1
FROM golang:1.25-bookworm AS builder
WORKDIR /src
COPY go.mod go.sum ./
RUN --mount=type=cache,target=/go/pkg/mod go mod download
COPY . .
RUN --mount=type=cache,target=/go/pkg/mod \
    --mount=type=cache,target=/root/.cache/go-build \
    CGO_ENABLED=0 go build -ldflags="-s -w" -o /out/server ./cmd/server

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=builder /out/server /server
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/server"]
```
Replace `./cmd/server` with your main package. Use `CGO_ENABLED=0` only when dependencies allow it. Stripping symbols (`-s -w`) trades debuggability for size.

### Secrets (7:29)
```dockerfile
# syntax=docker/dockerfile:1
RUN --mount=type=secret,id=npm_token,env=NPM_TOKEN \
    npm ci
```
```bash
docker buildx build --secret id=npm_token,src="$HOME/.secrets/npm_token" .
```
Keep secret source files outside the build context, or list them in `.dockerignore`. A plain shell variable (`X=$(cat /run/secrets/...)`) is not exported to child processes; use `env=` or `export`.

### Clean shutdown (8:58)
Exec form makes the app PID 1, and the kernel applies no default signal action to PID 1. The app must handle SIGTERM and drain work (in Go: `signal.NotifyContext` plus `http.Server.Shutdown`), or run under an init process (`docker run --init`, tini). The stop timeout is configurable (`docker stop -t`, Compose `stop_grace_period`).

### Keep it fresh (10:00)
```dockerfile
FROM gcr.io/distroless/static-debian12:nonroot@sha256:<64 hex characters>
```
Get the real digest with `docker buildx imagetools inspect IMAGE:TAG`; never invent one. Automate updates (Dependabot, Renovate) and scan images (`docker scout cves IMAGE`, `trivy image IMAGE`).
