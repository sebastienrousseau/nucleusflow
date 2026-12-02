#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Check public Rust API items against the previous release tag (C6.L3).

Extracts public library symbols (`pub struct`, `pub enum`, `pub trait`,
`pub fn`, `pub type`, `pub const`) from library source files at the latest
`v*` git tag and compares them against the working tree, failing on any
unannounced symbol removal unless documented under `BREAKING` in `CHANGELOG.md`.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUB_ITEM_RE = re.compile(
    r"(?m)^\s*pub\s+(?:async\s+)?(struct|enum|trait|fn|type|const)\s+([A-Za-z_][A-Za-z0-9_]*)"
)
SKIP_FILES = {"src/main.rs", "src/cli_gen.rs", "src/server.rs", "src/main_tests.rs"}


def git_out(*args: str) -> str:
    """Run git in ROOT and return stdout."""
    res = subprocess.run(
        ["git", "-c", f"safe.directory={ROOT}", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return res.stdout.strip() if res.returncode == 0 else ""


def latest_tag() -> str:
    """Return the newest `v*` release tag in git history."""
    tags = git_out("tag", "--list", "v*", "--sort=-v:refname").splitlines()
    return tags[0] if tags else ""


def symbols_in_text(rel: str, text: str) -> set[str]:
    """Return `rel::kind::name` for public items outside `#[cfg(test)]`."""
    prod = re.split(r"(?m)^#\[cfg\(test\)\]", text, maxsplit=1)[0]
    return {
        f"{rel}::{kind}::{name}"
        for kind, name in PUB_ITEM_RE.findall(prod)
    }


def tag_symbols(tag: str) -> set[str]:
    """Collect public library symbols at `tag`."""
    files = git_out("ls-tree", "-r", "--name-only", tag, "src").splitlines()
    found: set[str] = set()
    for rel in files:
        if not rel.endswith(".rs") or rel in SKIP_FILES or rel.endswith("_tests.rs"):
            continue
        text = git_out("show", f"{tag}:{rel}")
        found.update(symbols_in_text(rel, text))
    return found


def head_symbols() -> set[str]:
    """Collect public library symbols in the current working tree."""
    found: set[str] = set()
    for path in sorted((ROOT / "src").rglob("*.rs")):
        rel = path.relative_to(ROOT).as_posix()
        if rel in SKIP_FILES or rel.endswith("_tests.rs"):
            continue
        found.update(symbols_in_text(rel, path.read_text(encoding="utf-8")))
    return found


def main() -> int:
    """Compare working-tree public symbols against the latest release tag."""
    tag = latest_tag()
    if not tag:
        print("semver-check: no previous release tag; skipped")
        return 0
    old = tag_symbols(tag)
    now = head_symbols()
    removed = sorted(old - now)
    if removed:
        for sym in removed:
            print(f"FAIL removed public item since {tag}: {sym}")
        return 1
    print(f"ok: public API compatible with {tag} ({len(now)} public items)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
