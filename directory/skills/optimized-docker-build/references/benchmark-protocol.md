# Local build benchmark protocol

Use this protocol to measure build time and local image size for one Dockerfile, or to compare a baseline Dockerfile with a candidate. Run each Docker command yourself and record the result. Never push, prune, create builders or delete shared caches.

## Limits to state in every report
- Runs with `--no-cache` are not fully cold. Cache mounts and pulled base images stay in the builder.
- Local image size depends on the image store. With the classic store (driver `overlay2`) `docker image inspect` gives the uncompressed size. With the containerd image store (driver `overlayfs`) it gives the compressed content size. Compare only like with like.
- Local size is not registry transfer size.

## 1. Record the environment
```
docker version --format '{{.Server.Version}}'
docker buildx version
docker info --format '{{.Driver}}'
docker version --format '{{.Server.Os}}/{{.Server.Arch}}'
```
Use the last value as the platform unless the user gives one. Record the image store: `classic` for `overlay2`, `btrfs`, `zfs`, `vfs`, `devicemapper` or `fuse-overlayfs`; `containerd` for `overlayfs` and other snapshotters.

## 2. Prepare the inputs
1. Keep the baseline Dockerfile as a copy outside the build context, or in a disposable worktree.
2. Use the same context, platform, target and build arguments for both variants.
3. Never pass a secret with `--build-arg`. Use `--secret id=NAME,src=PATH` with a source file outside the build context.
4. Pick a unique run ID, for example the current time, and use local tags `bench-baseline:RUNID` and `bench-candidate:RUNID`.

## 3. Prime the builder
Run one untimed build of each variant, so that base image pulls do not count in the first timed run:
```
docker buildx build --progress=plain --load --platform PLATFORM -f DOCKERFILE -t TAG CONTEXT
```

## 4. Timed runs
Run N rounds (default 3). In each round, build the baseline and then the candidate, so that both see the same machine state. Measure two modes:
- `no_layer_cache`: add `--no-cache`.
- `warm`: the same command without `--no-cache`, right after a build of the same variant.

Time each build with the shell:
```
start=$(date +%s.%N); docker buildx build --progress=quiet --load --platform PLATFORM -f DOCKERFILE -t TAG CONTEXT; end=$(date +%s.%N); echo "$end - $start" | bc
```
In PowerShell:
```
(Measure-Command { docker buildx build --progress=quiet --load --platform PLATFORM -f DOCKERFILE -t TAG CONTEXT }).TotalSeconds
```
Stop and report the error if a build fails. Do not retry with changed settings.

For a source-only rebuild, change one source file in a disposable copy, build, and restore the file.

## 5. Size
```
docker image inspect --format '{{.Size}}' TAG
docker history --no-trunc TAG
```
Redact secrets from the history output.

## 6. Report
Give a table with variant, local image bytes, median seconds per mode, sample count and, when there is a candidate, the delta and the percentage `(baseline - candidate) / baseline * 100` for a nonzero baseline. Add the environment from step 1 and the limits above.

List the retained tags. Offer `docker image rm TAG` to remove them, and remove them only with permission.
