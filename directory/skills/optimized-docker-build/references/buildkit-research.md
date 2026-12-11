# Independent research — 2026-12-02
The following extends the chapter topics; it is not attributed to the video.

## Cache design
- BuildKit resolves a dependency graph and can execute independent stages concurrently. Split unrelated operations when it improves the critical path; do not split cleanup from the operation producing temporary files. Use named targets to avoid building unrelated stages. [R2]
- Prefer narrow COPY inputs and stable dependency manifests. For transient compiler inputs consider RUN bind mounts (read-only by default); write artifacts outside the mount. [R1]
- Cache package downloads and compiler work with RUN cache mounts. For apt use locked sharing; separate incompatible architectures/toolchains and private dependencies. Build correctness must not depend on the cache. Cache mounts remain local to the builder and ordinarily do not travel with exported layer caches. [R3]
- Debian and Ubuntu images ship `/etc/apt/apt.conf.d/docker-clean`, which deletes downloaded packages after each install. An apt cache mount on `/var/cache/apt` stays empty unless you remove that file first, for example:
  ```dockerfile
  RUN rm -f /etc/apt/apt.conf.d/docker-clean
  RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \n      --mount=type=cache,target=/var/lib/apt,sharing=locked \n      apt-get update && apt-get install -y --no-install-recommends ca-certificates
  ```
  With these cache mounts, `rm -rf /var/lib/apt/lists/*` is not needed because the mounted directories are not written to the layer.
- External cache can improve ephemeral runner builds. Compare registry, local, inline and gha according to driver capability, spend and trust. Inline is suitable for simple final-image caching; registry mode=max can retain intermediate results but costs storage and transfer. [R2,R4]

Example (replace placeholders; only after authorization for registry writes):
```sh
docker buildx build --cache-from type=registry,ref=REGISTRY/APP:cache-main --cache-to type=registry,ref=REGISTRY/APP:cache-branch,mode=max --tag REGISTRY/APP:VERSION --push .
```
Import branch cache as well when appropriate. Use unique cache writer refs or serialize writers; avoid exposing private intermediate layers. Test cache misses and exporter failure. Never use secrets as build args.

## Reproducibility
Pin base images and package downloads; use locked dependency resolution. For compatible toolchains, derive SOURCE_DATE_EPOCH from the source commit. BuildKit supports timestamp normalization via exporter rewrite-timestamp on supported versions; this does not fix nondeterministic compilers or mutable dependencies. Verify independent builds against the same platform manifest and filesystem contents; attestations may differ. [R5]

## Sources inspected
- R1 https://docs.docker.com/build/cache/optimize/ — context, mounts, external caches.
- R2 https://github.com/moby/buildkit — architecture, cache exporters, compression.
- R3 https://github.com/moby/buildkit/blob/master/frontend/dockerfile/docs/reference.md — cache mount semantics and sharing.
- R4 https://docs.docker.com/build/cache/backends/ — driver and backend constraints.
- R5 https://github.com/moby/buildkit/blob/master/docs/build-repro.md — reproducibility support.

## Additional engineering recommendations (not independently checked against live documentation in this revision)
- Benchmark compression alternatives only when registry and runtime support them; distinguish upload bytes, download bytes, decompression and startup time. Advanced lazy-pull formats require runtime support.
- Prefer native builders or tested cross-compilation for CPU-heavy multi-platform builds. Preserve architecture-specific native libraries and test on actual target platforms.
- Consider build checks (`docker buildx build --check` where supported), SBOM and provenance (`--sbom=true`, `--provenance=mode=min` where supported), and release signing with organizationally approved tools. Verify attestations survive the chosen exporter and registry. Do not confuse signing with vulnerability scanning.
- Set cache retention and storage budgets; never prune shared builders without approval. Measure end-to-end CI time including cache upload and image push, not just Dockerfile execution.
