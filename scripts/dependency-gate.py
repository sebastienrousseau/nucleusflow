#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce AGENTS.md section 11 dependency baseline and Cargo.lock provenance.

Checks:
1. Every third-party package in `Cargo.lock` resolves from `crates.io` with a
   64-character SHA-256 checksum.
2. Every `cargo` build/test/check/clippy/doc/run/bench/package/publish call in
   `Makefile`, `GNUmakefile`, and `.github/workflows/*.yml` uses `--locked` or
   `--frozen`.
3. Every GitHub Action in `.github/workflows/*.yml` is pinned by 40-char SHA,
   and every `FROM` container base image is pinned by `@sha256:` digest.
4. `cargo`, `actions`, `images`, and `tools` sets never exceed
   `scripts/dependency-baseline.json`, and every direct crate has a row in
   `docs/DEPENDENCIES.md`.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "scripts" / "dependency-baseline.json"
INVENTORY = ROOT / "docs" / "DEPENDENCIES.md"
CRATES_IO = "registry+https://github.com/rust-lang/crates.io-index"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
USES_PIN_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)", re.M)
SHA40_RE = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")
FROM_LINE_RE = re.compile(r"^\s*FROM\s+(?:--\S+\s+)*([^\s]+)(?:\s+AS\s+(\S+))?", re.M | re.I)
CARGO_CALL_RE = re.compile(
    r"\bcargo\s+(?:\+\S+\s+)?(?:build|test|check|clippy|doc|run|bench|package|publish)\b[^\n]*"
)
LOCKED_RE = re.compile(r"--(?:locked|frozen)\b")
HOOK_REPO_RE = re.compile(r"^\s*-\s*repo:\s*(\S+)", re.M)


def read_text(path: Path) -> str:
    """Return UTF-8 text of `path`, or empty string if missing."""
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def lock_provenance() -> tuple[set[str], list[str]]:
    """Return `(third_party_names, provenance_errors)` from `Cargo.lock`."""
    data = tomllib.loads(read_text(ROOT / "Cargo.lock"))
    names: set[str] = set()
    errors: list[str] = []
    for pkg in data.get("package", []):
        source = pkg.get("source")
        if source is None:
            continue
        name = pkg["name"]
        names.add(name)
        if source != CRATES_IO:
            errors.append(f"Cargo.lock: {name} source is not crates.io: {source}")
        checksum = pkg.get("checksum", "")
        if not SHA256_RE.match(checksum):
            errors.append(f"Cargo.lock: {name} missing SHA-256 checksum")
    return names, errors


def workflow_actions() -> tuple[set[str], list[str]]:
    """Return `(action_names, pin_errors)` across `.github/workflows/`."""
    actions: set[str] = set()
    errors: list[str] = []
    for path in sorted((ROOT / ".github" / "workflows").glob("*.y*ml")):
        rel = path.relative_to(ROOT).as_posix()
        for spec in USES_PIN_RE.findall(read_text(path)):
            if spec.startswith("./"):
                continue
            actions.add(spec.split("@", 1)[0])
            if not SHA40_RE.match(spec):
                errors.append(f"{rel}: unpinned GitHub Action '{spec}'")
    return actions, errors


def container_images() -> tuple[set[str], list[str]]:
    """Return `(base_images, digest_errors)` across Dockerfiles."""
    images: set[str] = set()
    errors: list[str] = []
    dockerfiles = [ROOT / "Dockerfile", ROOT / ".devcontainer" / "Dockerfile"]
    for path in [p for p in dockerfiles if p.is_file()]:
        rel = path.relative_to(ROOT).as_posix()
        text = read_text(path)
        matches = FROM_LINE_RE.findall(text)
        stages = {alias.lower() for _, alias in matches if alias} | {"scratch"}
        for image, _ in matches:
            base = image.split("@", 1)[0].split(":", 1)[0]
            if base.lower() in stages:
                continue
            images.add(base)
            if "@sha256:" not in image:
                errors.append(f"{rel}: container base '{image}' not digest-pinned")
    return images, errors


def unlocked_cargo_errors() -> list[str]:
    """Find `cargo` build/test/check calls missing `--locked` or `--frozen`."""
    files = [
        ROOT / "Makefile",
        ROOT / "GNUmakefile",
        *sorted((ROOT / ".github" / "workflows").glob("*.y*ml")),
    ]
    errors: list[str] = []
    for path in [p for p in files if p.is_file()]:
        rel = path.relative_to(ROOT).as_posix()
        for lineno, line in enumerate(read_text(path).splitlines(), 1):
            stripped = line.lstrip()
            if stripped.startswith(("#", "@echo", "echo ")):
                continue
            for call in CARGO_CALL_RE.findall(line):
                if not LOCKED_RE.search(call):
                    errors.append(f"{rel}:{lineno}: cargo without --locked: {call.strip()}")
    return errors


def external_tools() -> set[str]:
    """Return external hook repositories configured in pre-commit."""
    repos = HOOK_REPO_RE.findall(read_text(ROOT / ".pre-commit-config.yaml"))
    return {r for r in repos if r != "local"}


def undocumented_direct_crates() -> list[str]:
    """Check every direct crate in `Cargo.toml` is listed in `docs/DEPENDENCIES.md`."""
    manifest = tomllib.loads(read_text(ROOT / "Cargo.toml"))
    direct: set[str] = set()
    for section in ("dependencies", "dev-dependencies", "build-dependencies"):
        for key, spec in manifest.get(section, {}).items():
            pkg = spec.get("package", key) if isinstance(spec, dict) else key
            direct.add(pkg)
    documented = set(re.findall(r"^\|\s*`([^`]+)`\s*\|", read_text(INVENTORY), re.M))
    return sorted(direct - documented)


def compare_baseline(now: dict[str, set[str]], base: dict) -> list[str]:
    """Report any dependency added beyond `scripts/dependency-baseline.json`."""
    errors: list[str] = []
    for kind in sorted(now):
        added = sorted(now[kind] - set(base.get(kind, [])))
        for item in added:
            errors.append(f"new dependency not in baseline ({kind}): {item}")
    return errors


def write_dep_baseline(now: dict[str, set[str]]) -> int:
    """Serialize `now` into `scripts/dependency-baseline.json`."""
    payload = {k: sorted(v) for k, v in sorted(now.items())}
    BASELINE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    summary = ", ".join(f"{k}={len(v)}" for k, v in payload.items())
    print(f"dependency baseline written: {summary}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run dependency provenance and baseline gate, or `--update` baseline."""
    args = sys.argv[1:] if argv is None else argv
    crates, lock_errs = lock_provenance()
    actions, act_errs = workflow_actions()
    imgs, img_errs = container_images()
    now = {"cargo": crates, "actions": actions, "images": imgs, "tools": external_tools()}
    if "--update" in args:
        return write_dep_baseline(now)
    base = json.loads(read_text(BASELINE) or "{}")
    missing = [f"docs/DEPENDENCIES.md missing crate: {c}" for c in undocumented_direct_crates()]
    errors = lock_errs + act_errs + img_errs + unlocked_cargo_errors() + missing + compare_baseline(now, base)
    for err in errors:
        print(f"FAIL {err}")
    if not errors:
        summary = ", ".join(f"{k}={len(v)}" for k, v in sorted(now.items()))
        print(f"ok: dependencies locked, hashed, pinned, and within baseline ({summary})")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
