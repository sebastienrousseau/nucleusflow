<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Working on NucleusFlow with an AI agent

Invariants and rules for AI-assisted development on NucleusFlow. `DEVELOPMENT.md` covers the developer workflow; this document defines the rules that an agent must respect alongside the global portfolio standard (`~/Code/AGENTS.md`).

## What NucleusFlow is

NucleusFlow is a memory-safe static site generator and modular content processing pipeline written in Rust. It exists to provide an embeddable, zero-`unsafe` (`#![forbid(unsafe_code)]`) pipeline for Markdown frontmatter parsing, Handlebars layout templating, and minified HTML generation with strict path traversal rejection.

## Hygiene and dependencies

- Clear Dependabot alerts, open Dependabot PRs, advisories, and CI failures before starting feature work (`~/Code/AGENTS.md` section 0).
- Add no third-party dependency of any kind (crate, GitHub Action, base image, or external tool) without explicit maintainer approval recorded in `docs/DEPENDENCIES.md` (`scripts/dependency-gate.py`).
- Hold every touched function and file to the complexity ceilings: McCabe <= 10, cognitive <= 15, Halstead difficulty <= 30, <= 60 lines per function, and <= 500 lines per file (`scripts/check-complexity.py` and `complexity-baseline.json`).

## Versioning and branches

- Releases increment strictly by **+0.0.1**. Never propose a 0.1.0 or 1.0 jump without progressing through 0.0.999.
- Work lands on a `feat/v<next-version>` branch named for the release it targets, sequenced by atomic commits.
- There is at most ONE active pull request targeting the default branch (`main`). All topic work and dependency updates funnel into this release branch.
- Commit or stash everything before any branch switch, and never run blind bulk additions without checking `git status` first.

## Single validation gate

Run `make check` as the single source of truth before pushing; it executes formatting, Clippy (`-D warnings`), strict rustdoc (`--cfg docsrs -D warnings`), unit/integration/property tests, `fuzz/corpus/` replay, feature powerset checks, complexity ratchet, dependency/lockfile provenance, README/PR-template/link/REUSE checks, SBOM generation, and reproducible crate packaging:

```bash
make check
```

Every behaviour change lands with tests in the same commit. Input parsing and path sanitisation changes must include `proptest` coverage and `fuzz/corpus/` regression cases. A change to path sanitisation, frontmatter parsing, CLI flags, or HTML generation that alters output format is a breaking change.

## Style, Git, and release invariants

- Conventional commits (`feat:`, `fix:`, `docs:`, `test:`, `build:`, `ci:`, `chore:`), header <= 50 characters, body wrapped strictly at 72 characters explaining WHAT and WHY.
- Zero em dashes anywhere in commit messages, pull requests, release notes, or documentation; use commas, colons, parentheses, or spaced hyphens.
- Commits and tags are SSH-signed (`KEYS.asc`); every commit carries the human developer sign-off (`Signed-off-by:` via `git commit -s`) and agent attribution trailer (`Assisted-by:`).
- Annotated git tags (`v<VERSION>`) use subject `NucleusFlow v<VERSION>`, while GitHub release titles use `NucleusFlow <VERSION>` (without leading `v`).
- Pull request descriptions strictly follow `PR-TEMPLATE.md` (`.github/pull_request_template.md`) with no tool attribution footers.

## Handover policy

- Handover commands left for human execution must be written to a self-contained executable script at `/tmp/nucleusflow/<script-name>.sh`.
- Provide the single execution command: `zsh /tmp/nucleusflow/<script-name>.sh`.

## Off-limits without explicit maintainer direction

- Merging any pull request into `main` or protected branches.
- Force pushes, tag deletion, or re-tagging.
- Publishing to crates.io or any external registry.
- Adding third-party dependencies, changing MSRV, or weakening security boundaries.
