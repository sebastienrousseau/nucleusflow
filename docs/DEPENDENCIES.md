<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Dependencies

NucleusFlow keeps its third-party dependencies to the strict minimum (`AGENTS.md` section 11). Every dependency is code shipped without having been written here, so each must justify its presence and the total set may only shrink.

`scripts/dependency-gate.py` enforces this in `make check` and CI across four categories recorded in `scripts/dependency-baseline.json`:

| Kind | Counted from |
| :--- | :--- |
| Crates | Third-party packages in `Cargo.lock` (transitive included, verified from `crates.io` with SHA-256 checksums) |
| Actions | `uses:` references in `.github/workflows/` (pinned by 40-char commit SHA) |
| Container images | `FROM` base images in `Dockerfile` and `.devcontainer/Dockerfile` (pinned by SHA-256 digest) |
| Tools | External tools installed in `Makefile`, `GNUmakefile`, workflows, or `.pre-commit-config.yaml` |

Removing a dependency always passes; run `python3 scripts/dependency-gate.py --update` to record a smaller baseline. Adding any new dependency requires the maintainer's explicit approval of that named dependency and a row below before updating the baseline.

## Approved Additions

| Dependency | Kind | Approved | Why |
| :--- | :--- | :--- | :--- |
| `actions/attest-build-provenance` (v4.2.2) | GitHub Action (`release.yml`) | 2026-12-02 | Mints OIDC-backed SLSA v1.0 in-toto provenance bundles for release archives (`C4.L3`, `C7.L3`); cryptographic OIDC transparency attestations cannot be written in-house |
| `sigstore/cosign-installer` (v4.1.4) | GitHub Action (`release.yml`) | 2026-12-02 | Installs Sigstore `cosign` for keyless OIDC signing of `SHA256SUMS` and CycloneDX SBOMs (`C4.L3`, `REPO-STANDARD.md` section 4) |

## Direct Crates

| Crate | Scope | Why | Shrink |
| :--- | :--- | :--- | :--- |
| `anyhow` | binary (`src/main.rs`) | Ergonomic CLI error context in `main` | Candidate: replace with `ProcessingError` |
| `assert_cmd` | dev | CLI binary integration assertions | |
| `clap` | library & binary | Command-line parser; also drives in-house `--manpage` and `--completions` generation | |
| `criterion` | dev (`benches/`) | Statistical micro-benchmarks for Markdown, template, and HTML stages | |
| `env_logger` | binary | Structured stderr log filtering for CLI verbosity flags | Candidate: lightweight `log::Log` impl |
| `handlebars` | library | Handlebars layout and partial template engine | |
| `log` | library & binary | Standard logging facade | |
| `minify-html` | library | Spec-compliant HTML and embedded CSS minification | |
| `noyalib` | library | Memory-safe YAML 1.2 frontmatter parser (portfolio sibling crate) | |
| `parking_lot` | library | Compact `RwLock` for concurrent template registry access | Candidate: `std::sync::RwLock` |
| `predicates` | dev | Output predicate matchers paired with `assert_cmd` | |
| `proptest` | dev (`tests/`) | Property-based and fuzz-corpus testing across untrusted inputs | |
| `pulldown-cmark` | library | CommonMark and GFM table/footnote/strikethrough parser | |
| `serde` | library | Typed serialization and deserialization for configs and metadata | |
| `serde_json` | library | JSON context representation for template rendering | |
| `tempfile` | dev (`tests/`) | Isolated temporary directories in unit and integration tests | |
| `thiserror` | library | `std::error::Error` and `Display` implementations on `ProcessingError` | Candidate: manual `Display`/`Error` impls |
| `toml` | library | TOML configuration file parsing (`ConfigBuilder::with_file`) | |
| `version_check` | build (`build.rs`) | Compiler version verification against MSRV 1.95.0 | Candidate: parse `RUSTC` `--version` in `build.rs` |
