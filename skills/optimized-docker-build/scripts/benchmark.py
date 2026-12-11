#!/usr/bin/env python3
"""Local Docker build benchmark.

Measures repeated single-platform builds with and without layer cache, and
optionally compares a baseline Dockerfile with a candidate Dockerfile using
interleaved runs. It never pushes, prunes or creates builders. Images are kept
under unique local tags so you can inspect them.

Limitations: "no_layer_cache" runs use --no-cache. They are not fully cold,
because cache mounts and pulled base images persist in the builder.
"""
import argparse
import json
import shutil
import statistics
import subprocess
import sys
import time
import uuid


def run_quiet(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def tool_versions():
    versions = {}
    for key, cmd in (("docker", ["docker", "version", "--format", "{{.Server.Version}}"]),
                     ("buildx", ["docker", "buildx", "version"])):
        r = run_quiet(cmd)
        versions[key] = r.stdout.strip() if r.returncode == 0 else None
    r = run_quiet(["docker", "info", "--format", "{{.Driver}}"])
    driver = r.stdout.strip() if r.returncode == 0 else ""
    versions["storage_driver"] = driver or None
    # overlayfs/stargz/etc. mean the containerd image store: .Size is compressed content size.
    versions["image_store"] = "classic" if driver in ("overlay2", "btrfs", "zfs", "vfs", "devicemapper", "fuse-overlayfs") else ("containerd" if driver else None)
    return versions


def build(cmd, verbose):
    start = time.monotonic()
    r = subprocess.run(cmd, stdout=None if verbose else subprocess.DEVNULL,
                       stderr=None if verbose else subprocess.PIPE, text=True)
    elapsed = round(time.monotonic() - start, 3)
    if r.returncode != 0:
        tail = "" if verbose else "\n".join((r.stderr or "").splitlines()[-20:])
        sys.exit(f"build failed (exit {r.returncode}): {' '.join(cmd)}\n{tail}")
    return elapsed


def summarize(values):
    out = {"seconds": values, "median": statistics.median(values), "runs": len(values)}
    if len(values) > 1:
        out["stdev"] = round(statistics.stdev(values), 3)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--context", default=".", help="build context (default: .)")
    p.add_argument("--dockerfile", default="Dockerfile", help="baseline Dockerfile")
    p.add_argument("--candidate-dockerfile", help="optional candidate Dockerfile; runs are interleaved with the baseline")
    p.add_argument("--platform", required=True, help="exactly one platform, e.g. linux/amd64")
    p.add_argument("--target", help="build target stage")
    p.add_argument("--builder", help="buildx builder name")
    p.add_argument("--build-arg", action="append", default=[], metavar="KEY=VALUE",
                   help="repeatable; never pass secrets here, use --secret")
    p.add_argument("--secret", action="append", default=[], metavar="SPEC",
                   help="repeatable BuildKit secret spec, e.g. id=npmrc,src=/path/outside/context")
    p.add_argument("--runs", type=int, default=3, help="runs per mode (default: 3)")
    p.add_argument("--modes", default="no_layer_cache,warm",
                   help="comma list of no_layer_cache,warm (default: both)")
    p.add_argument("--verbose", action="store_true", help="stream build output")
    a = p.parse_args()

    if a.runs < 1:
        p.error("--runs must be positive")
    if "," in a.platform:
        p.error("exactly one platform is required (multi-platform output cannot be --load-ed reliably)")
    modes = [m.strip() for m in a.modes.split(",") if m.strip()]
    if not modes or any(m not in ("no_layer_cache", "warm") for m in modes):
        p.error("--modes accepts no_layer_cache and/or warm")
    for ba in a.build_arg:
        key = ba.split("=", 1)[0].upper()
        if any(w in key for w in ("PASSWORD", "TOKEN", "SECRET", "API_KEY", "PRIVATE_KEY", "CREDENTIAL")):
            p.error(f"build arg {key} looks like a secret; use --secret instead")

    if shutil.which("docker") is None:
        sys.exit("docker CLI not found on PATH")
    if run_quiet(["docker", "buildx", "version"]).returncode != 0:
        sys.exit("docker buildx is not available")
    if run_quiet(["docker", "info"]).returncode != 0:
        sys.exit("Docker daemon is not reachable")

    variants = {"baseline": a.dockerfile}
    if a.candidate_dockerfile:
        variants["candidate"] = a.candidate_dockerfile
    run_id = uuid.uuid4().hex[:12]
    tags = {name: f"optimized-docker-bench:{name}-{run_id}" for name in variants}

    def command(name, no_cache):
        cmd = ["docker", "buildx", "build", "--load", "--progress=plain", "--platform", a.platform,
               "-f", variants[name], "-t", tags[name]]
        if a.target:
            cmd += ["--target", a.target]
        if a.builder:
            cmd += ["--builder", a.builder]
        for ba in a.build_arg:
            cmd += ["--build-arg", ba]
        for sec in a.secret:
            cmd += ["--secret", sec]
        if no_cache:
            cmd.append("--no-cache")
        return cmd + [a.context]

    results = {name: {} for name in variants}
    for mode in modes:
        durations = {name: [] for name in variants}
        if mode == "warm":
            for name in variants:  # prime the cache once; not measured
                build(command(name, False), a.verbose)
        for i in range(a.runs):
            order = list(variants) if i % 2 == 0 else list(reversed(variants))  # interleave to reduce time bias
            for name in order:
                durations[name].append(build(command(name, mode == "no_layer_cache"), a.verbose))
        for name in variants:
            results[name][mode] = summarize(durations[name])

    report = {"platform": a.platform, "context": a.context, "versions": tool_versions(), "variants": {}}
    for name, dockerfile in variants.items():
        size = int(run_quiet(["docker", "image", "inspect", "--format", "{{.Size}}", tags[name]]).stdout.strip() or 0)
        report["variants"][name] = {"dockerfile": dockerfile, "tag": tags[name],
                                    "local_image_bytes": size, "results": results[name]}
    if "candidate" in variants:
        base = report["variants"]["baseline"]["local_image_bytes"]
        cand = report["variants"]["candidate"]["local_image_bytes"]
        delta = {"local_image_bytes": cand - base}
        if base:
            delta["size_reduction_percent"] = round((base - cand) / base * 100, 2)
        for mode in modes:
            delta[f"{mode}_median_seconds"] = round(
                results["candidate"][mode]["median"] - results["baseline"][mode]["median"], 3)
        report["delta"] = delta
    report["limitations"] = ("no_layer_cache is not truly cold: cache mounts and pulled base images persist. "
                             "local_image_bytes is uncompressed with the classic image store but compressed content size with the containerd image store "
                             "(see versions.image_store); compare only results from the same store. "
                             "Images are retained for inspection; remove them with docker image rm when done.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
