<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **The API docs move to docs.nucleusflow.com**, on Cloudflare Workers
  instead of GitHub Pages, through the shared `docs.yml` with `host:
  cloudflare`. `/` and `/nucleusflow` answer with a 301 to
  `/nucleusflow/index.html`, every page gets security headers, a missing
  page gets a 404 status, and doc.nucleusflow.com answers with a 301 to
  the same path on docs.nucleusflow.com.

## [0.0.14] - 2026-12-04

### Changed

- Updated the SHA-pinned Debian Bookworm Rust container builder image in `Dockerfile` and `.devcontainer/Dockerfile` to `1.100-slim-bookworm` (#95, #96), and taught `scripts/check-docs.py` to verify that container builder versions meet or exceed `Cargo.toml` `rust-version`.
- Synchronised crate, manual, and distribution packaging versions to `0.0.14`.

### Fixed

- Removed redundant explicit intra-doc link targets in `src/core/traits.rs` and `src/processors/mod.rs` so strict nightly `rustdoc` (`-D warnings`) succeeds in the GitHub Pages `Document` workflow.
- Hardened `.github/workflows/release.yml`, `scripts/release.py`, and `scripts/generate-sbom.py`: parse `Cargo.toml` version via `tomllib`, skip Dependabot REST alert queries under `GITHUB_TOKEN` inside GitHub Actions while preserving local maintainer enforcement, support `--git-ref` SBOM generation for tag backfills, and exclude `SHA256SUMS` from self-hashing before Sigstore signing.

## [0.0.13] - 2026-12-02

### Added

- Declared L3 standard compliance in `.compliance.yml` and satisfied all 24 portfolio compliance signals (`C1.L1` through `C8.L3`).
- Added Clap-derived `--manpage` and `--completions` (`bash`, `zsh`, `fish`, `powershell`) CLI generators in `src/cli_gen.rs`, removing hand-written manual and completion copies.
- Added `fuzz/corpus/` seed and regression inputs (`markdown`, `sanitize_path`, `html`) with deterministic per-push replay in `tests/fuzz_corpus.rs`, and enabled Criterion micro-benchmarks in `benches/content_benchmark.rs`.
- Added zero-dependency Python verification and release tooling in `scripts/` (`check-docs.py`, `build-manual.py`, `check-complexity.py`, `dependency-gate.py`, `generate-sbom.py`, `semver-check.py`, `release.py`) plus `complexity-baseline.json` and `scripts/dependency-baseline.json`.
- Added `REUSE.toml`, `LICENSES/`, `PR-TEMPLATE.md`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/`, `docs/DEPENDENCIES.md`, `docs/VERIFYING.md`, and `docs/index.md` (rendered into `/manual/` on GitHub Pages by NucleusFlow itself).
- Added CycloneDX 1.5 SBOM generation, SLSA v1.0 build provenance attestations, keyless Sigstore signing, `aarch64-unknown-linux-musl` static release builds, reproducible crate checks, and devcontainer/Dockerfile CI builds.

### Changed

- **Breaking: raised MSRV from Rust 1.89.0 to Rust 1.95.0** across `Cargo.toml`, `build.rs`, `Dockerfile`, `.devcontainer/Dockerfile`, documentation, and RPM spec to align with `parking_lot` `0.13.0` (`edition = "2024"`, `rust-version = "1.95"`).
- Folded Dependabot updates (#84, #85, #86, #87, #89, #90): upgraded `noyalib` to `0.0.64`, `anyhow` to `1.0.105`, `clap` to `4.6.10`, `env_logger` to `0.11.12`, `toml` to `1.2.3`, and `pin-project-lite` to `0.2.19` (clearing the yanked `0.2.17` warning and dropping four transitive crates), plus updated SHA-pinned GitHub Actions.
- Promoted `missing_docs` to `deny` in `Cargo.toml`, extracted `src/server.rs` and `src/main_tests.rs` to bring CLI modules within complexity and file-length ceilings, and re-rendered `.github/demo.gif` via `vhs`.
- Synchronised crate, manual, and distribution packaging versions to `0.0.13`.

### Fixed

- Fixed `ConfigBuilder` string override extraction (`apply_overrides`) so `toml::Value::String` paths containing Windows backslashes (`\`) are read directly rather than serialized as single-quoted TOML literals (`'...'`), and split `apply_config_value` below the complexity ceilings.
- Passed `-c safe.directory` when reading git commit timestamps in `scripts/generate-sbom.py` so SBOM generation succeeds inside bind-mounted devcontainers.

## [0.0.12] - 2026-11-22

### Changed

- Bumped `noyalib` from 0.0.58 to 0.0.62 (#82), `clap` from 4.6.7 to
  4.6.8 (#81), `toml` from 1.1.8 to 1.2.0 (#76), and `log` from 0.4.34
  to 0.4.35 (#72).
- Bumped the GitHub Actions pins: the shared `rust-ci.yml` pipeline to
  0.0.4, `Swatinem/rust-cache` to 2.9.3, `rust-lang/crates-io-auth-action`
  and `github/codeql-action/upload-sarif` to 4.39.3 (#78, #71).
- rustix 1.1.6 in `Cargo.lock` (RUSTSEC-2026-0486, unsound).
- Removed the unused `html5ever` dependency and moved `tempfile` to
  dev-dependencies, clearing Cargo's `unused_dependencies` warnings.
- Synchronised crate and distribution packaging version to `0.0.12`.

### Fixed

- The documentation workflow now deploys `doc.nucleusflow.com` with
  the official GitHub Pages actions. Pages is served from GitHub
  Actions, so the previous push to the `gh-pages` branch was no longer
  published.

## [0.0.11] - 2026-10-30

### Fixed

- Hardened the GitHub Actions release workflow to check if a release already exists before creation, preventing HTTP 422 errors on concurrent or manual release executions.

### Changed

- Ensured release asset uploads seamlessly attach compiled multi-platform binaries to existing releases.
- Synchronised crate and distribution packaging version to `0.0.11`.

## [0.0.10] - 2026-10-30

### Added

- Embedded terminal lifecycle demo GIF in `README.md` following canonical standard.
- Comprehensive unit test suites across `src/template.rs`, `src/core/config.rs`, `src/cli.rs`, `src/core/error.rs`, `src/core/traits.rs`, `src/generators/html.rs`, and `src/processors/markdown.rs`.
- Code coverage expanded to over 92% across crate modules with zero compiler warnings.

### Changed

- Refactored CLI execution pathways to allow clean programmatic match execution and testing.
- Synchronised crate and distribution packaging version to `0.0.10`.

## [0.0.9] - 2026-10-30

### Security

- Pinned container base images in `Dockerfile` to immutable SHA256 digests for builder and runtime stages.
- Pinned GitHub Actions dependencies across `.github/workflows/` (`ci.yml`, `document.yml`, `release.yml`, `scorecard.yml`) to immutable commit SHAs with version annotations.
- Restricted `GITHUB_TOKEN` permissions in `document.yml` to top-level `read-all` with scoped job permissions.
- Enhanced `SECURITY.md` with GitHub Private Vulnerability Reporting link, disclosure milestones, and remediation SLAs.

### Changed

- Synchronised crate and distribution packaging version to `0.0.9`.

## [0.0.8] - 2026-10-30

### Fixed

- Updated OpenSSF Scorecard supply-chain security workflow action references to compatible releases (`ossf/scorecard-action@v2.4.4` and `github/codeql-action/upload-sarif@v3`).

### Changed

- Synchronised crate and distribution packaging version to `0.0.8`.

## [0.0.7] - 2026-10-30

### Added

- Added standard Unix install contract (`GNUmakefile`) supporting `PREFIX` and `DESTDIR` staging.
- Added comprehensive manual page `share/man/man1/nucleusflow.1` for system distributions.
- Added native shell completions for Bash, Zsh, Fish, and PowerShell under `completions/`.
- Added Architectural Decision Records in `docs/adr/`:
  - `0001-zero-unsafe-policy.md`: Compiler-enforced `#![forbid(unsafe_code)]` invariant.
  - `0002-deterministic-rendering-pipeline.md`: Thread-safe deterministic rendering pipeline.
  - `0003-path-traversal-rejection.md`: Strict path traversal sanitisation and containment.
- Added migration guides for static site generator users:
  - `docs/MIGRATION-HUGO.md`: Step-by-step migration from Hugo.
  - `docs/MIGRATION-ZOLA.md`: Step-by-step migration from Zola.
- Added distribution packaging recipes and maintainer guidelines:
  - `docs/packaging.md`: Packager reference for offline vendoring and toolchain policy.
  - `pkg/brew/nucleusflow.rb`: Homebrew formula template.
  - `pkg/aur/PKGBUILD`: Arch Linux AUR package build recipe.
  - `pkg/debian/`: Debian package control and rules.
  - `pkg/rpm/nucleusflow.spec`: RPM packaging specification.
  - `pkg/nix/flake.nix`: Nix flake package definition.
  - `Dockerfile`: Hardened multi-stage minimal container build based on distroless.
- Added version verification script `scripts/verify-release-versions.sh`.
- Added OpenSSF Scorecard security analysis workflow in `.github/workflows/scorecard.yml`.
- Added maintainer release signing keys in root `KEYS.asc`.
- Added development container configuration in `.devcontainer/devcontainer.json`.
- Added static `x86_64-unknown-linux-musl` target to release build matrix.

### Changed

- Synchronised crate and documentation version to `0.0.7`.
- Expanded `README.md` install documentation covering pre-built binaries, GNUmakefile, and package managers.

## [0.0.6] - 2026-10-30

### Changed

- Updated project logo asset URLs to CloudCDN (`https://cloudcdn.pro/clients/nucleusflow/v1/logos/nucleusflow.svg`) across documentation and rustdoc crate metadata.
- Upgraded `parking_lot` dependency to `0.13.0`.
- Updated GitHub Actions reusable CI pipeline workflow pinning to `83114142d0a14e9c6302a9ba9e716a0cc53e4e01`.

## [0.0.5] - 2026-10-30

### Added

- Added formal property-based test suite (`tests/property_tests.rs`) using `proptest`:
  - Verified `MarkdownProcessor::process` panic-freedom and deterministic validation across arbitrary string inputs.
  - Verified structured frontmatter extraction invariance under arbitrary text bodies.
  - Verified path traversal rejection invariance in `ConfigBuilder::sanitize_path`.
  - Verified `HtmlGenerator` minification safety on arbitrary HTML inputs.
  - Added concurrent multi-threaded template rendering test proving thread-safety without filesystem race conditions.
- Added repository standard compliance documentation:
  - Added `AGENTS.md` specifying AI agent invariants and verification gates.
  - Added `DEVELOPMENT.md` detailing developer toolchains and CI gate reproduction.
  - Added `CODE_OF_CONDUCT.md`, `GOVERNANCE.md`, `SECURITY.md`, `SUPPORT.md`, and `CITATION.cff`.
  - Added `docs/` technical reference manual: `ARCHITECTURE.md`, `POLICIES.md`, `COMPARISON.md`, and `BENCHMARKS.md`.
  - Added runnable library pipeline example in `examples/basic.rs`.

### Changed

- Enforced zero-unsafe compiler guarantees: configured `unsafe_code = "forbid"` in `Cargo.toml` and applied `#![forbid(unsafe_code)]` at crate root across `src/lib.rs` and `src/main.rs`.
- Restructured `README.md` to adhere strictly to the canonical standard from `/Users/seb/Code/README-TEMPLATE.md`.
- Updated `Makefile` with single validation gate (`all: check clippy test`) and standard tasks.

### Fixed

- Fixed UTF-8 multi-byte character boundary slicing panic in `generators::html::is_valid_html` by switching to `char_indices` and suffix pattern matching.

## [0.0.4] - 2026-10-30

### Added

- Added `codecov.yml` enforcing pull request coverage floors (80% target on patch, auto on project) with standard ignore patterns.
- Added comprehensive unit tests for `src/main.rs`:
  - `serve_stream`: verified HTTP 200 responses across MIME types (`html`, `css`, `js`, `json`, `svg`, `jpg`, `png`, `gif`, `ico`, `txt`, binary), directory index resolution, 404 Not Found, and 405 Method Not Allowed.
  - `handle_new_at`: verified project name regex validation, collision detection for existing directories, and scaffold file generation.
  - `copy_template_files`: verified graceful handling of missing template directories.
  - `handle_build`: verified minification flag and missing content error branches.
  - `handle_serve`: verified missing directory error branch.
  - `execute_command`: verified CLI command dispatch.
- Added recursive directory walk tests and configuration validation error tests in `src/lib.rs`.

### Fixed

- Added explicit least-privilege `permissions` blocks across GitHub Actions workflows (`ci.yml`, `release.yml`, and `document.yml`), resolving 6 CodeQL alert findings.

## [0.0.3] - 2026-10-30

### Changed

- **Breaking: the MSRV is now Rust 1.89.0** (was 1.56.0), one floor
  shared with the maintainer's other Rust crates. `rust-version` in
  `Cargo.toml` is the only place nucleusflow states it.
- `Profile` derives `Default` (`#[default] Development`) instead of a
  hand-written impl, as clippy asks once the floor allows it. The
  default is unchanged.
- The unused `euxis-commons` git dependency is gone. Nothing in the
  crate used it, and as a git dependency without a version it made
  `cargo package` and the crates.io publish fail.
- The trait and processor module docs link their items by full path,
  so `cargo doc` with `-D warnings` is clean.
- The unused `staticdatagen` dependency is gone. Nothing in the crate
  used it, and it brought 71 crates into the build, among them
  `bincode` 1.3.3 (RUSTSEC-2025-0141, unmaintained) through `syntect`.
- `Cargo.lock` is tracked. nucleusflow ships a binary, and the
  release builds and `cargo audit` now resolve the same, reviewed
  dependency versions instead of whatever is newest on the day. It
  builds with `--locked` on Rust 1.89.0.
- CI runs the shared pipelines audit job against the committed
  lockfile. It was switched off because the lockfile was ignored, which
  is why the Audit check showed as skipped on the release PR; the
  in-repo `cargo-audit` job that stood in for it is gone.
- The release workflow's packaging and changelog steps pass
  actionlint and shellcheck: `tar` takes its file list after `--`, so
  a file whose name starts with a dash is archived instead of read as an
  option, and the changelog is written by one grouped redirect.
- `deny.toml` allows Unicode-3.0 (ICU4X, unicode-ident,
  unicode-id-start) and Apache-2.0 WITH LLVM-exception
  (dragonbox_ecma), two permissive licences the allow list never named.
- `pulldown-cmark` requires `>= 0.13.5` (resolved to `0.13.6` in
  `Cargo.lock`), clearing RUSTSEC-2026-0414 (exponential event growth
  with `ENABLE_WIKILINKS` in `0.13.4`).
- `noyalib` is updated from `0.0.57` to `0.0.58`.
- The CLI build pipeline wires `MarkdownProcessor`, `HandlebarsRenderer`,
  and `HtmlGenerator`, executing full markdown-to-HTML generation with
  built-in default templating.
- `NucleusFlow::process` processes content directories recursively.
- `nucleusflow serve` implements an embedded HTTP static file server.
- `nucleusflow new` scaffolds starter markdown content and default
  Handlebars templates.
- Resolved an `RwLock` reentrancy deadlock during Handlebars template
  loading and fixed brace validation for raw `{{{...}}}` expressions.
- `build.rs` asserts Rust 1.89.0 MSRV and names `nucleusflow`.
- `.github/workflows/release.yml` conforms to the canonical GitHub
  release title specification `NucleusFlow ${VERSION}`.

## [0.0.2] - 2026-10-11

### Changed

- Bumped package version to 0.0.2.
- Updated dependencies: noyalib (0.0.57), staticdatagen (0.0.22), html5ever (0.40).
- Cleared upstream supply-chain advisories.

## [0.0.1] - 2024-05-01

### Added

- Initial release of NucleusFlow content processing library.

[Unreleased]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.13...HEAD
[0.0.13]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.12...v0.0.13
[0.0.12]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.11...v0.0.12
[0.0.11]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.10...v0.0.11
[0.0.10]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.9...v0.0.10
[0.0.9]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.8...v0.0.9
[0.0.8]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.7...v0.0.8
[0.0.7]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.6...v0.0.7
[0.0.6]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.5...v0.0.6
[0.0.5]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.4...v0.0.5
[0.0.4]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.3...v0.0.4
[0.0.3]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.2...v0.0.3
[0.0.2]: https://github.com/sebastienrousseau/nucleusflow/compare/v0.0.1...v0.0.2
[0.0.1]: https://github.com/sebastienrousseau/nucleusflow/releases/tag/v0.0.1
