# Engineering qualifications and extensions
These are this project's engineering qualifications for each chapter topic, not statements from the video.

| Chapter | Qualification |
|---|---|
| 0:00 | The 1.1 GB to 8 MB result is specific to a Go workload; local layer size differs from registry transfer and disk usage. |
| 0:48 | FROM selects a base or starts a stage; it does not itself necessarily create a new filesystem layer. Metadata instructions need not add filesystem content. |
| 2:06 | Context transfer depends on builder implementation; BuildKit may transfer selectively. Ignore patterns must not exclude required files. |
| 3:14 | Put stable dependency inputs before frequently changing files, not every slow operation first. BuildKit uses a dependency graph. |
| 4:11 | apt and apk options differ. Do not use apt flags with apk. |
| 5:21 | scratch is empty; certificates, timezone and other assets must be explicitly provided if needed. Alpine uses musl; check compatibility. Distroless variants differ in content and size. |
| 6:13 | CGO_ENABLED=0 is appropriate only when dependencies support it. Stripping symbols trades diagnostic capability for size. |
| 7:29 | Secret mounts do not guarantee that commands cannot leak secrets; avoid copying, logging or embedding them. A shell variable set from a secret file is not exported to subprocesses unless you export it or use `env=` on the mount. |
| 8:16 | Non-root is defense in depth, not a complete isolation boundary. |
| 8:58 | Exec form alone does not implement graceful shutdown; the app must handle signals. Stop timeout is configurable. |
| 10:00 | Digest pinning needs ongoing updates. Never use a truncated or invented digest. |

## Stack adaptation (additional guidance)
- .NET: restore using project files, NuGet configuration, lockfiles, Directory.Build.props/targets and Directory.Packages.props as applicable; publish in SDK stage and copy to compatible ASP.NET/runtime image. Validate ICU, native libraries, certificates and globalization before selecting chiseled or Alpine images. Do not assume Native AOT compatibility.
- Angular/Node: copy package manifests, lockfiles and workspace config; use the project's frozen/locked install mode. Build Angular in Node stage and copy static output into compatible web server image only for static SPA deployments. Preserve SPA fallback, base path and server-side rendering requirements. For Node services retain required production dependencies.
- Go: use the source example as a pattern, not a drop-in. Check main package path, CGO, target OS/architecture and runtime assets.
- Python: build wheels or a compatible virtual environment; preserve ABI and native shared libraries.
- Rust: separate compilation and runtime; validate target libc and dynamic linking.
- Java: separate build toolchain and runtime; consider compatible JRE or jlink only after module and integration tests.

## Optional BuildKit extensions (not in source)
Use cache mounts for package downloads when appropriate; cache mounts are performance aids, not correctness dependencies. Consider external cache import/export in CI with isolated trust boundaries and access controls. Do not export sensitive build artifacts to shared caches. Benchmark before adopting these extensions.

## Official documentation for verification
These pages are reference pointers, not a claim of live verification in this package. Links are in the plugin README, under Sources.
- Docker documentation: "Building best practices"
- Docker documentation: "Optimize cache usage in builds"
- Docker documentation: "Multi-stage builds"
- Docker documentation: "Build secrets"
- Docker documentation: "Dockerfile reference"
- Docker CLI reference: "docker container stop"
