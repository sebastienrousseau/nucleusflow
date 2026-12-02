<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# NucleusFlow Engineering Policies

This document defines the binding engineering policies for NucleusFlow covering MSRV discipline, SemVer and output stability, error handling, dependency provenance, complexity ceilings, and test coverage.

## 1. Minimum Supported Rust Version (MSRV)

- **Current Floor**: Rust **1.95.0**, declared in `Cargo.toml` (`rust-version = "1.95.0"`), checked in `build.rs`, and verified in CI (`cargo +1.95.0 check --locked --all-features`). Raised from `1.89.0` in `v0.0.13` to align with `parking_lot` `0.13.0` (`edition = "2024"`, `rust-version = "1.95"`).
- **When It May Raise**: Only when a security fix, required toolchain capability, or core portfolio alignment requires it, never casually on a patch update.
- **Version Axis & Record**: Raising MSRV is treated as a breaking change under `0.0.x` and MUST be recorded in `CHANGELOG.md` (with the exact reason) and updated in `Cargo.toml`, `build.rs`, `README.md`, and `.github/workflows/ci.yml` in the same commit.

## 2. SemVer & Output Stability

- Releases increment strictly by **`+0.0.1`** (`v0.0.12` -> `v0.0.13` ... -> `v0.0.999` -> `v0.1.0`).
- Public Rust API compatibility is checked against the previous release tag in CI (`scripts/semver-check.py`).
- **Output-Stability Rule**: Any change to path sanitisation rules, frontmatter parsing semantics, CLI flag behaviour, or generated HTML structure is a breaking change even if no Rust function signature changes.
- **Deprecation Window**: Deprecated public items remain available for at least one `+0.0.1` release with `#[deprecated]` notes pointing to their replacement.

## 3. Panic & Unsafe Policy

- `#![forbid(unsafe_code)]` is enforced across `src/lib.rs`, `src/main.rs`, `tests/`, and `benches/`, and verified in CI.
- Production library code MUST return `Result<T, ProcessingError>` rather than panicking on malformed or hostile input (`clippy::unwrap_used` and `clippy::expect_used` denied).

## 4. Complexity & Coverage Thresholds

- **Complexity Ceilings**: McCabe cyclomatic <= 10, SonarSource cognitive <= 15, Halstead difficulty <= 30, function SLOC <= 60, and file length <= 500 lines (`scripts/check-complexity.py`). Existing legacy offenders are frozen in `complexity-baseline.json`, which may only shrink.
- **Coverage Gate**: CI measures coverage and enforces an **80% line coverage** floor across the crate (`codecov.yml` and CI coverage job). An explicit, defended threshold prevents unexercised branches from landing without incentivizing brittle tests.

## 5. Supply Chain & Dependency Provenance

- Every package in `Cargo.lock` must resolve from `crates.io` with a verified SHA-256 checksum; git or unpinned URL dependencies are forbidden (`scripts/dependency-gate.py`).
- Every CI and Makefile `cargo` invocation uses `--locked` so builds never re-resolve unreviewed versions.
- No new dependency (crate, GitHub Action, container base image, or external tool) may be added without explicit maintainer approval recorded in [`docs/DEPENDENCIES.md`](DEPENDENCIES.md).
