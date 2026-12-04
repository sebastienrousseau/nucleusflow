#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Release preflight and canonical release-notes composer (AGENTS.md section 3).

`preflight TAG [--remote]` verifies that `TAG` is annotated, signed by a key in
`KEYS.asc`, carries subject `NucleusFlow vX.Y.Z`, sits on `origin/main`, matches
every version carrier, and (with `--remote`) has zero open Dependabot alerts
and zero open issues.

`notes TAG --sums FILE` prints the canonical release body: Highlights from
`.github/releases/TAG.md`, What's Changed, optional New Contributors, Checksums
(`SHA-256 of every asset attached to this release:`), and Full Changelog.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = "NucleusFlow"
REPO = "sebastienrousseau/nucleusflow"
TAG_RE = re.compile(r"^v(\d+\.\d+\.\d+)$")


class PreflightError(Exception):
    """A release-blocking validation error."""


def run(*argv: str) -> str:
    """Run a git or gh command in ROOT and return stdout or raise."""
    exe = shutil.which(argv[0]) or argv[0]
    res = subprocess.run(
        [exe, *argv[1:]], cwd=ROOT, capture_output=True, text=True, check=False
    )
    if res.returncode != 0:
        raise PreflightError(f"{' '.join(argv)}: {res.stderr.strip() or res.stdout.strip()}")
    return res.stdout


def version_of(tag: str) -> str:
    """Extract `X.Y.Z` from `vX.Y.Z`."""
    match = TAG_RE.match(tag)
    if not match:
        raise PreflightError(f"{tag}: release tag must match v<major>.<minor>.<patch>")
    return match.group(1)


def check_tag(tag: str) -> None:
    """Verify signed annotated tag, `NucleusFlow vX.Y.Z` subject, and `main` ancestry."""
    if run("git", "cat-file", "-t", tag).strip() != "tag":
        raise PreflightError(f"{tag} is lightweight; release tags must be annotated")
    run("git", "-c", f"gpg.ssh.allowedSignersFile={ROOT / 'KEYS.asc'}", "tag", "-v", tag)
    subject = run("git", "tag", "-l", "--format=%(contents:subject)", tag).strip()
    expected = f"{PROJECT} {tag}"
    if subject != expected:
        raise PreflightError(f"{tag} subject is {subject!r}; expected {expected!r}")
    run("git", "merge-base", "--is-ancestor", f"{tag}^{{commit}}", "origin/main")


def check_versions(tag: str) -> None:
    """Verify every version carrier at `tag` names `X.Y.Z`."""
    ver = re.escape(version_of(tag))
    carriers = {
        "Cargo.toml": rf'(?m)^version = "{ver}"',
        "CITATION.cff": rf"(?m)^version:\s*{ver}$",
        "CHANGELOG.md": rf"(?m)^## \[{ver}\] - \d{{4}}-\d{{2}}-\d{{2}}$",
        "README.md": rf'(?m)^nucleusflow = "{ver}"$',
        f".github/releases/{tag}.md": r"(?m)^\* \*\*",
    }
    for path, pat in carriers.items():
        text = run("git", "show", f"{tag}:{path}")
        if not re.search(pat, text):
            raise PreflightError(f"{path} at {tag} does not match {pat}")


def check_remote() -> None:
    """Require zero open Dependabot alerts (outside Actions) and zero open issues."""
    if os.environ.get("GITHUB_ACTIONS") != "true":
        alerts = json.loads(
            run("gh", "api", f"repos/{REPO}/dependabot/alerts?state=open&per_page=100")
        )
        if alerts:
            raise PreflightError(f"{len(alerts)} open Dependabot alert(s)")
    issues = json.loads(
        run("gh", "issue", "list", "--repo", REPO, "--state", "open", "--json", "number")
    )
    if issues:
        raise PreflightError(f"{len(issues)} open issue(s)")


def previous_tag(tag: str) -> str | None:
    """Return the tag immediately preceding `tag`, if any."""
    tags = run("git", "tag", "--list", "v*", "--sort=-v:refname").split()
    older = tags[tags.index(tag) + 1 :] if tag in tags else tags
    return older[0] if older else None


def collect_changes(tag: str, prev: str | None) -> list[dict[str, str]]:
    """Collect PRs (or commits) in `prev..tag` via GitHub API."""
    span = f"{prev}..{tag}" if prev else tag
    seen: dict[str, dict[str, str]] = {}
    for sha in run("git", "rev-list", "--reverse", "--first-parent", span).split():
        pulls = json.loads(run("gh", "api", f"repos/{REPO}/commits/{sha}/pulls"))
        if pulls:
            pr = pulls[0]
            seen.setdefault(
                pr["html_url"],
                {"title": pr["title"], "author": pr["user"]["login"], "url": pr["html_url"]},
            )
        else:
            commit = json.loads(run("gh", "api", f"repos/{REPO}/commits/{sha}"))
            login = (commit.get("author") or {}).get("login", "sebastienrousseau")
            subj = commit["commit"]["message"].splitlines()[0]
            seen[sha] = {"title": subj, "author": login, "url": commit["html_url"]}
    return list(seen.values())


def compose_notes(tag: str, highlights: str, entries: list[dict[str, str]], sums: str) -> str:
    """Render canonical release notes body with zero em dashes."""
    prev = previous_tag(tag)
    lines = ["## Highlights ⭐️", "", highlights.strip(), "", "## What's Changed", ""]
    lines.extend(f"* {e['title']} by @{e['author']} in {e['url']}" for e in entries)
    lines.extend([
        "",
        "## Checksums",
        "",
        "SHA-256 of every asset attached to this release:",
        "",
        "```text",
        sums.strip(),
        "```",
        "",
    ])
    compare = f"compare/{prev}...{tag}" if prev else f"commits/{tag}"
    lines.append(f"**Full Changelog**: https://github.com/{REPO}/{compare}")
    body = "\n".join(lines) + "\n"
    if "\u2014" in body:
        raise PreflightError("release notes contain a prohibited em dash")
    return body


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for `preflight` and `notes`."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    pre = sub.add_parser("preflight")
    pre.add_argument("tag")
    pre.add_argument("--remote", action="store_true")
    notes = sub.add_parser("notes")
    notes.add_argument("tag")
    notes.add_argument("--sums", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "preflight":
            check_tag(args.tag)
            check_versions(args.tag)
            if args.remote:
                check_remote()
            print(f"preflight: {args.tag} verified")
        else:
            raw_hi = run("git", "show", f"{args.tag}:.github/releases/{args.tag}.md")
            bullets = "\n".join(ln for ln in raw_hi.splitlines() if ln.startswith("* "))
            entries = collect_changes(args.tag, previous_tag(args.tag))
            sums = args.sums.read_text(encoding="utf-8")
            print(compose_notes(args.tag, bullets, entries, sums), end="")
    except PreflightError as err:
        print(f"release: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
