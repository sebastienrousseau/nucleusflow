#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Generate a deterministic CycloneDX 1.5 JSON SBOM from Cargo.toml and Cargo.lock."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build_component(pkg: dict) -> dict:
    """Build one CycloneDX component entry from a `Cargo.lock` package record."""
    name, version = pkg["name"], pkg["version"]
    purl = f"pkg:cargo/{name}@{version}"
    comp: dict = {
        "type": "library",
        "bom-ref": purl,
        "name": name,
        "version": version,
        "purl": purl,
    }
    if "checksum" in pkg:
        comp["hashes"] = [{"alg": "SHA-256", "content": pkg["checksum"]}]
    return comp


def iso_timestamp() -> str:
    """Return deterministic ISO-8601 timestamp from `SOURCE_DATE_EPOCH` or git."""
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if not epoch:
        res = subprocess.run(
            ["git", "-c", f"safe.directory={ROOT}", "log", "-1", "--format=%ct"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        epoch = res.stdout.strip() if res.returncode == 0 and res.stdout.strip() else "0"
    stamp = dt.datetime.fromtimestamp(int(epoch), tz=dt.timezone.utc)
    return stamp.strftime("%Y-%m-%dT%H:%M:%SZ")


def read_toml(rel_path: str, git_ref: str | None) -> dict:
    """Load `rel_path` as TOML from `git_ref` (if set) or the working tree."""
    if git_ref:
        raw = subprocess.check_output(
            ["git", "-c", f"safe.directory={ROOT}", "show", f"{git_ref}:{rel_path}"],
            cwd=ROOT,
            text=True,
        )
    else:
        raw = (ROOT / rel_path).read_text(encoding="utf-8")
    return tomllib.loads(raw)


def generate_bom(git_ref: str | None = None) -> dict:
    """Construct the complete CycloneDX 1.5 BOM dictionary."""
    manifest = read_toml("Cargo.toml", git_ref)
    lock = read_toml("Cargo.lock", git_ref)
    root_name = manifest["package"]["name"]
    root_ver = manifest["package"]["version"]
    root_lic = manifest["package"].get("license", "Apache-2.0 OR MIT")
    packages = sorted(
        (p for p in lock.get("package", []) if p["name"] != root_name),
        key=lambda p: (p["name"], p["version"]),
    )
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "version": 1,
        "metadata": {
            "timestamp": iso_timestamp(),
            "component": {
                "type": "application",
                "bom-ref": f"pkg:cargo/{root_name}@{root_ver}",
                "name": root_name,
                "version": root_ver,
                "licenses": [{"expression": root_lic}],
            },
        },
        "components": [build_component(p) for p in packages],
    }


def main(argv: list[str] | None = None) -> int:
    """Write CycloneDX 1.5 JSON SBOM to `--output`."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "target" / "sbom" / "nucleusflow.cdx.json",
    )
    parser.add_argument(
        "--git-ref",
        default=None,
        help="Optional git ref (tag or commit) from which to read Cargo.toml and Cargo.lock",
    )
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    bom = generate_bom(args.git_ref)
    args.output.write_text(
        json.dumps(bom, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"sbom: wrote {len(bom['components'])} components to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
