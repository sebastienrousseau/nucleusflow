#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Repository documentation, template, version, link, and REUSE checks.

Without arguments, checks README.md against README-TEMPLATE.md, verifies
.github/pull_request_template.md matches PR-TEMPLATE.md, checks version
synchronization across all manifests and packaging recipes, rejects em
dashes in Markdown prose, checks relative intra-doc links, and verifies
REUSE metadata. With `--site DIR`, checks every built HTML page for the
canonical Sebastien Rousseau rel="author" copyright link.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "NucleusFlow"
AUTHOR_LINK = (
    '<a href="https://sebastienrousseau.com/" rel="author">'
    "Sebastien Rousseau</a>"
)
HEADINGS = [
    "Contents",
    "Install",
    "Requirements",
    "Quick Start",
    f"The {PROJECT} ecosystem",
    "Capabilities at a glance",
    "Ecosystem comparison",
    "Benchmarks",
    "Features",
    "Configuration",
    "Examples",
    f"When not to use {PROJECT}",
    "Development",
    "Security",
    "Documentation",
    "Stability guarantees",
    "License",
]
TOKEN_RE = re.compile(r"\{\{[A-Z][A-Z0-9_]*\}\}")
FENCE_RE = re.compile(r"(?ms)^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$")
INLINE_RE = re.compile(r"`[^`\n]*`")
IMG_SRC_RE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"')
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
GH_TITLE_RE = re.compile(r"gh release view[^`\n]*--json[^`\n]*\btitle\b")


def read_utf8(path: Path) -> str:
    """Read UTF-8 text from `path`."""
    return path.read_text(encoding="utf-8")


def strip_code(text: str) -> str:
    """Return `text` with fenced and inline code removed."""
    return INLINE_RE.sub("", FENCE_RE.sub("", text))


def readme_errors() -> list[str]:
    """Validate README.md structure, headings, tokens, URLs, and author link."""
    text = read_utf8(ROOT / "README.md")
    prose = strip_code(text)
    errors = [
        f"README.md: unresolved token {tok}"
        for tok in sorted(set(TOKEN_RE.findall(prose)))
    ]
    actual = re.findall(r"(?m)^## (.+?)\s*$", text)
    if actual != HEADINGS:
        errors.append(f"README.md headings {actual} != expected {HEADINGS}")
    for marker in (
        '<p align="center">',
        f'<h1 align="center">{PROJECT}</h1>',
        "ossf-scorecard",
        ".github/demo.gif",
        AUTHOR_LINK,
    ):
        if marker not in text:
            errors.append(f"README.md: missing required element: {marker}")
    for src in IMG_SRC_RE.findall(text):
        if not src.startswith("https://"):
            errors.append(f"README.md: image src must be https:// URL: {src}")
    return errors


def template_errors() -> list[str]:
    """Verify .github/pull_request_template.md equals PR-TEMPLATE.md."""
    src = read_utf8(ROOT / "PR-TEMPLATE.md")
    gh = read_utf8(ROOT / ".github" / "pull_request_template.md")
    if src != gh:
        return [".github/pull_request_template.md differs from PR-TEMPLATE.md"]
    return []


def extract_pattern(rel: str, pattern: str) -> str | None:
    """Return group(1) of `pattern` in `ROOT / rel`, or None."""
    match = re.search(pattern, read_utf8(ROOT / rel))
    return match.group(1) if match else None


def version_errors() -> list[str]:
    """Ensure every manifest, changelog, README snippet, and recipe agrees."""
    carriers = {
        "Cargo.toml": (r'(?m)^version = "([^"]+)"', "Cargo.toml"),
        "Cargo.lock": (
            r'name = "nucleusflow"\nversion = "([^"]+)"',
            "Cargo.lock",
        ),
        "CITATION.cff": (r"(?m)^version:\s*(\S+)", "CITATION.cff"),
        "CHANGELOG.md": (r"(?m)^## \[(\d+\.\d+\.\d+)\]", "CHANGELOG.md"),
        "README.md": (r'(?m)^nucleusflow = "([^"]+)"', "README.md"),
        "pkg/brew/nucleusflow.rb": (
            r"tags/v(\d+\.\d+\.\d+)\.tar\.gz",
            "pkg/brew/nucleusflow.rb",
        ),
        "pkg/aur/PKGBUILD": (r"(?m)^pkgver=(\S+)", "pkg/aur/PKGBUILD"),
        "pkg/rpm/nucleusflow.spec": (
            r"(?m)^Version:\s*(\S+)",
            "pkg/rpm/nucleusflow.spec",
        ),
        "pkg/nix/flake.nix": (
            r'(?m)^\s*version = "([^"]+)";',
            "pkg/nix/flake.nix",
        ),
    }
    found = {k: extract_pattern(path, pat) for k, (pat, path) in carriers.items()}
    if None in found.values() or len(set(found.values())) != 1:
        return [f"version carriers disagree: {found}"]
    return []


def docker_rust_ok(rel_path: str, min_pair: tuple[int, int]) -> bool:
    """Return True if `FROM rust:X.Y-` in `rel_path` meets `min_pair`."""
    match = re.search(r"FROM rust:(\d+)\.(\d+)-", read_utf8(ROOT / rel_path))
    return bool(match) and (int(match.group(1)), int(match.group(2))) >= min_pair


def msrv_errors() -> list[str]:
    """Ensure every MSRV carrier agrees with `rust-version` in `Cargo.toml`."""
    msrv = extract_pattern("Cargo.toml", r'(?m)^rust-version = "([^"]+)"')
    if not msrv:
        return ["Cargo.toml: missing rust-version"]
    parts = [int(p) for p in msrv.split(".")[:2]]
    short = f"{parts[0]}.{parts[1]}"
    min_pair = (parts[0], parts[1])
    checks = {
        "build.rs": extract_pattern("build.rs", r'min_version = "([^"]+)"') == short,
        "Dockerfile": docker_rust_ok("Dockerfile", min_pair),
        ".devcontainer/Dockerfile": docker_rust_ok(".devcontainer/Dockerfile", min_pair),
        "README.md": f"MSRV-{msrv}" in read_utf8(ROOT / "README.md"),
        "DEVELOPMENT.md": f"`{msrv}`" in read_utf8(ROOT / "DEVELOPMENT.md"),
        "docs/POLICIES.md": f"**{msrv}**" in read_utf8(ROOT / "docs" / "POLICIES.md"),
        "docs/packaging.md": f"Rust {msrv}" in read_utf8(ROOT / "docs" / "packaging.md"),
        "pkg/rpm/nucleusflow.spec": f">= {msrv}" in read_utf8(ROOT / "pkg" / "rpm" / "nucleusflow.spec"),
    }
    return [f"MSRV mismatch (expected {msrv}) in {name}" for name, ok in checks.items() if not ok]


def markdown_files() -> list[Path]:
    """All tracked-style Markdown docs in root, docs/, fuzz/, and .github/."""
    files = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").rglob("*.md"))
    files.append(ROOT / "fuzz" / "README.md")
    releases = ROOT / ".github" / "releases"
    if releases.is_dir():
        files.extend(sorted(releases.glob("*.md")))
    return [p for p in files if p.is_file()]


def check_one_markdown(path: Path) -> list[str]:
    """Check balanced fences, em dashes, gh title bug, and relative links."""
    rel = path.relative_to(ROOT).as_posix()
    text = read_utf8(path)
    errors: list[str] = []
    fences = len(re.findall(r"(?m)^[ \t]*```", text))
    if fences % 2 != 0:
        errors.append(f"{rel}: unbalanced fenced code blocks")
    if path.name != "PR-TEMPLATE.md" and "\u2014" in strip_code(text):
        errors.append(f"{rel}: contains prohibited em dash")
    for idx, line in enumerate(text.splitlines(), 1):
        if GH_TITLE_RE.search(line):
            errors.append(f"{rel}:{idx}: gh release view has `name`, not `title`")
    errors.extend(link_errors_in(path, strip_code(text)))
    return errors


def link_errors_in(source: Path, prose: str) -> list[str]:
    """Check that every relative Markdown link in `prose` resolves on disk."""
    rel = source.relative_to(ROOT).as_posix()
    errors: list[str] = []
    for raw in MD_LINK_RE.findall(prose):
        target = raw.split("#", 1)[0]
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        resolved = (source.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: broken relative link '{raw}'")
    return errors


def reuse_errors() -> list[str]:
    """Ensure REUSE.toml and canonical SPDX license texts are present."""
    required = ("REUSE.toml", "LICENSES/Apache-2.0.txt", "LICENSES/MIT.txt")
    return [f"missing {r}" for r in required if not (ROOT / r).is_file()]


def site_errors(site: Path) -> list[str]:
    """Verify every built HTML page carries the rel='author' link."""
    pages = sorted(site.rglob("*.html"))
    if not pages:
        return [f"{site}: no HTML pages built"]
    return [
        f"{p.relative_to(site)}: missing author copyright link"
        for p in pages
        if AUTHOR_LINK not in read_utf8(p)
    ]


def main(argv: list[str] | None = None) -> int:
    """Run repository checks or built-site verification."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--site", type=Path, help="verify built HTML manual")
    args = parser.parse_args(argv)
    if args.site:
        errors = site_errors(args.site)
    else:
        errors = (
            readme_errors()
            + template_errors()
            + version_errors()
            + msrv_errors()
            + reuse_errors()
        )
        for md in markdown_files():
            errors.extend(check_one_markdown(md))
    for err in errors:
        print(f"FAIL {err}")
    if not errors:
        label = f"site ({args.site})" if args.site else "docs, links, versions"
        print(f"ok: {label} verified")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
