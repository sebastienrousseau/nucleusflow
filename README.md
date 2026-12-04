<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

<p align="center">
  <img src="https://cloudcdn.pro/clients/nucleusflow/v1/logos/nucleusflow.svg" alt="NucleusFlow logo" width="128" />
</p>

<h1 align="center">NucleusFlow</h1>

<p align="center">
  A memory-safe static site generator and modular content processing pipeline written in Rust.
</p>

<p align="center">
  <a href="https://github.com/sebastienrousseau/nucleusflow/actions"><img src="https://img.shields.io/github/actions/workflow/status/sebastienrousseau/nucleusflow/ci.yml?style=for-the-badge&logo=github" alt="Build" height="28" /></a>
  <a href="https://crates.io/crates/nucleusflow"><img src="https://img.shields.io/crates/v/nucleusflow.svg?style=for-the-badge&color=fc8d62&logo=rust" alt="Registry" height="28" /></a>
  <a href="https://docs.rs/nucleusflow"><img src="https://img.shields.io/badge/docs.rs-nucleusflow-66c2a5?style=for-the-badge&labelColor=555555&logo=docs.rs" alt="Docs" height="28" /></a>
  <a href="https://scorecard.dev/viewer/?uri=github.com/sebastienrousseau/nucleusflow"><img src="https://img.shields.io/ossf-scorecard/github.com/sebastienrousseau/nucleusflow?style=for-the-badge&label=OpenSSF%20Scorecard&logo=openssf" alt="OpenSSF Scorecard" height="28" /></a>
  <a href="#license"><img src="https://img.shields.io/badge/license-Apache--2.0%20OR%20MIT-blue.svg?style=for-the-badge" alt="License: Apache-2.0 OR MIT" height="28" /></a>
  <a href="https://github.com/sebastienrousseau/nucleusflow/blob/main/docs/POLICIES.md"><img src="https://img.shields.io/badge/MSRV-1.95.0-93450a.svg?style=for-the-badge&logo=rust" alt="MSRV 1.95.0" height="28" /></a>
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/sebastienrousseau/nucleusflow/main/.github/demo.gif" alt="NucleusFlow demo: scaffold a site with new, build static assets, and inspect generated HTML" width="100%" />
</p>

---

## Contents

**Getting started**

- [Install](#install): pre-built binaries, Cargo CLI, Rust library, and distribution packages
- [Requirements](#requirements): toolchain floor, platforms
- [Quick Start](#quick-start): compile and run a static site pipeline in Rust

**The NucleusFlow ecosystem**

- [The NucleusFlow ecosystem](#the-nucleusflow-ecosystem): core processing components and traits

**Library reference**

- [Capabilities at a glance](#capabilities-at-a-glance): the current surface by theme
- [Ecosystem comparison](#ecosystem-comparison): short matrix; full table at [`docs/COMPARISON.md`](docs/COMPARISON.md)
- [Benchmarks](#benchmarks): headline numbers; full table at [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md)
- [Features](#features): module-level capability list
- [Configuration](#configuration): core options
- [Examples](#examples): runnable example index

**Operational**

- [When not to use NucleusFlow](#when-not-to-use-nucleusflow): limitations
- [Development](#development): make targets, fuzzing, CI
- [Security](#security): guarantees and compliance
- [Documentation](#documentation): all reference docs
- [Stability guarantees](#stability-guarantees): SemVer axis, output stability, minimum toolchain discipline
- [License](#license)

---

## Install

### As a Rust library

```toml
[dependencies]
nucleusflow = "0.0.13"
```

### Pre-built binaries

Download the archive for your platform (including static `musl` Linux builds) from [GitHub Releases](https://github.com/sebastienrousseau/nucleusflow/releases/latest) and verify its provenance ([`docs/VERIFYING.md`](docs/VERIFYING.md)):

```bash
shasum -a 256 -c SHA256SUMS --ignore-missing
tar -xzf nucleusflow-*.tar.gz
```

### From a clone (Unix FHS contract)

Builds the release binary, generates the manual page and shell completions from the CLI definition, and installs them under `PREFIX`:

```bash
make -f GNUmakefile PREFIX="$HOME/.local" install
```

### Via Cargo

```bash
cargo install nucleusflow --locked
```

### Package managers and distribution

Packaging recipes are maintained under [`pkg/`](pkg/) (see [`docs/packaging.md`](docs/packaging.md) and [Repology](https://repology.org/project/nucleusflow/versions) for downstream distribution tracking):

- **Homebrew**: [`pkg/brew/nucleusflow.rb`](pkg/brew/nucleusflow.rb)
- **Arch Linux (AUR)**: [`pkg/aur/PKGBUILD`](pkg/aur/PKGBUILD)
- **Debian / Ubuntu**: [`pkg/debian/`](pkg/debian/)
- **RPM (Fedora / RHEL)**: [`pkg/rpm/nucleusflow.spec`](pkg/rpm/nucleusflow.spec)
- **Nix**: [`pkg/nix/flake.nix`](pkg/nix/flake.nix)
- **Container**: `docker build -t nucleusflow .`

---

## Requirements

| Component | Minimum toolchain | Toolchain policy & CI enforcement |
| :--- | :---: | :--- |
| `nucleusflow` (library & CLI) | **Rust 1.95.0** | Pinned via `rust-version` in `Cargo.toml` and `build.rs`; built with `cargo +1.95.0 check --locked` on every push. Raises only as a documented breaking change in `CHANGELOG.md` and [`docs/POLICIES.md`](docs/POLICIES.md). |
| Platforms | Linux (`gnu` & `musl`), macOS, Windows | Exercised on every pull request across Ubuntu, macOS, and Windows runners. |

---

## Quick Start

```rust,no_run
use nucleusflow::{
    FileContentProcessor, HtmlOutputGenerator, HtmlTemplateRenderer,
    NucleusFlow, NucleusFlowConfig,
};
use std::path::PathBuf;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let config = NucleusFlowConfig::new("content", "public", "templates")?;
    let content_processor = FileContentProcessor::new(PathBuf::from("content"));
    let template_renderer = HtmlTemplateRenderer::new(PathBuf::from("templates"));
    let output_generator = HtmlOutputGenerator::new(PathBuf::from("public"));

    let flow = NucleusFlow::new(
        config,
        Box::new(content_processor),
        Box::new(template_renderer),
        Box::new(output_generator),
    );

    flow.process()?;
    Ok(())
}
```

This initializes an embeddable static site generation pipeline with content ingestion, template rendering, and HTML output generation.

---

## The NucleusFlow ecosystem

NucleusFlow provides modular building blocks for document transformation pipelines:

| Component | Purpose | Use case |
| :--- | :--- | :--- |
| `NucleusFlow` | Top-level orchestrator | Coordinates processor, renderer, and output stages |
| `MarkdownProcessor` | Markdown & YAML parser | Parses CommonMark/GFM sources and `noyalib` YAML 1.2 frontmatter |
| `HandlebarsRenderer` | Layout engine | Renders Handlebars templates and partials with JSON context |
| `HtmlGenerator` | Output writer | Validates and minifies HTML/CSS before writing static files |
| `ConfigBuilder` | Validated configuration | Enforces file-size limits, environment overrides, and path sanitisation |

---

## Capabilities at a glance

| Area | Capability | Status |
| :--- | :--- | :--- |
| Safety | Zero `unsafe` guarantee (`#![forbid(unsafe_code)]`) | Stable |
| Security | Path traversal rejection and bounded input sizes | Stable |
| Testing | Property-based testing (`proptest`) and per-push fuzz corpus replay | Stable |
| Concurrency | Thread-safe template registry without filesystem locks | Stable |
| Tooling | CLI scaffold (`new`), static build (`build`), preview (`serve`), and generated manpage/completions | Stable |

---

## Ecosystem comparison

NucleusFlow focuses on library-first trait composition, compile-time memory safety, and embeddable Rust content pipelines.

| Project | Zero `unsafe` | Library-first API | Handlebars templates |
| :--- | :---: | :---: | :---: |
| **NucleusFlow** | Yes (`#![forbid(unsafe_code)]`) | Yes | Yes |
| **Zola** | No | No (CLI only) | No (Tera) |
| **Cobalt** | No | No (CLI only) | No (Liquid) |

See [`docs/COMPARISON.md`](docs/COMPARISON.md) for the evidence and complete matrix.

---

## Benchmarks

Measurements on Apple Silicon (M4 / macOS) executing the static generation pipeline (`cargo bench`):

| Scenario | Result | Environment |
| :--- | ---: | :--- |
| Single Page Processing | ~28.0 µs | Apple M4, Rust 1.89.0 |
| Markdown with Frontmatter | ~4.2 µs | Apple M4, Rust 1.89.0 |
| HTML Minification | ~8.1 µs | Apple M4, Rust 1.89.0 |

See [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md) for methodology and full results.

---

## Features

- **Strict Path Security**: Rejects path traversal sequences (`..`), empty segments, and root escapes via `ConfigBuilder`.
- **Zero `unsafe` Code**: Enforced at compile time across library, binary, tests, and benchmarks via `#![forbid(unsafe_code)]`.
- **Fuzz & Property Verification**: Tested against arbitrary Unicode strings, malformed frontmatter, and the committed corpus in [`fuzz/corpus/`](fuzz/).
- **Embedded Preview Server**: Built-in loopback HTTP server (`nucleusflow serve`) for inspecting generated static output.
- **Minification Engine**: Integrated HTML and CSS minification via `minify-html`.

---

## Configuration

NucleusFlow is configured via `NucleusFlowConfig` or the fluent `ConfigBuilder`:

```rust,no_run
use nucleusflow::ConfigBuilder;

let config = ConfigBuilder::new()
    .with_max_file_size(10 * 1024 * 1024)
    .with_auto_reload(true)
    .build()
    .expect("Valid configuration");
```

---

## Examples

Run the library pipeline example (also exercised on every CI push):

```bash
cargo run --locked --example basic
```

Scaffold and build a site with the CLI:

```bash
nucleusflow new my-site --template blog
nucleusflow build --content-dir my-site/content --template-dir my-site/templates --output-dir my-site/public --minify
```

---

## When not to use NucleusFlow

- **Dynamic Server-Side Rendering**: NucleusFlow compiles static files ahead of time; it is not a request-time web application framework.
- **Database-Backed CMS**: Content is read from local directory trees and Markdown files, not remote relational databases.

---

## Development

```bash
make check   # single verification gate: fmt, clippy, docs, tests, fuzz, powerset, complexity, deps, REUSE, reproducible
make fuzz    # replay fuzz/corpus/ seeds and run property tests
make demo    # re-render .github/demo.gif from .github/demo.tape with vhs
make help    # list all developer tasks
```

See [`DEVELOPMENT.md`](DEVELOPMENT.md) for toolchain setup and local reproduction of every CI gate.

---

## Security

Report vulnerabilities privately according to [`SECURITY.md`](SECURITY.md); never open a public issue for a security report.

- **Memory & Path Safety**: `#![forbid(unsafe_code)]` across all targets, bounded input file sizes (`max_file_size`), and strict path traversal rejection (`docs/adr/0003-path-traversal-rejection.md`).
- **Fuzzing & Property Suites**: Committed regression inputs under [`fuzz/corpus/`](fuzz/) (`markdown`, `sanitize_path`, `html`) and `proptest` suites run on every push.
- **Supply Chain & Provenance**: Dependencies are locked (`Cargo.lock`), audited (`cargo deny`, `cargo audit`), and held to a shrinking baseline (`docs/DEPENDENCIES.md`). Commits and tags are SSH-signed (`KEYS.asc`), Actions and base images are SHA-pinned, and releases attach `SHA256SUMS`, CycloneDX SBOMs, keyless Sigstore bundles, and SLSA v1.0 build provenance ([`docs/VERIFYING.md`](docs/VERIFYING.md)).

Report vulnerabilities according to [`SECURITY.md`](SECURITY.md).

---

## Documentation

- [User Manual](https://doc.nucleusflow.com/manual/): rendered HTML manual built from [`docs/`](docs/index.md)
- [API Reference (docs.rs)](https://docs.rs/nucleusflow): complete rustdoc reference
- [Developer Guide](DEVELOPMENT.md): toolchain, `make check` gate, testing, and release workflow
- [Architecture](docs/ARCHITECTURE.md), [Engineering Policies](docs/POLICIES.md), [Dependencies](docs/DEPENDENCIES.md), and [Release Verification](docs/VERIFYING.md)
- [Migration Guides](docs/MIGRATION-HUGO.md) ([Hugo](docs/MIGRATION-HUGO.md), [Zola](docs/MIGRATION-ZOLA.md)), [ADRs](docs/adr/), and [Changelog](CHANGELOG.md)

---

## Stability guarantees

- **Incremental SemVer**: Releases advance strictly by `+0.0.1` (`AGENTS.md` section 3).
- **Output & Path Stability**: Any change to path sanitisation, frontmatter parsing, CLI flag contracts, or generated HTML output structure is treated as a breaking change even when Rust type signatures do not move.
- **Deprecation Discipline**: Public trait and configuration deprecations are announced in `CHANGELOG.md` at least one release before removal.
- **Minimum Toolchain Policy**: MSRV (`1.95.0`) is enforced in CI and raises only with an explicit rationale recorded in [`docs/POLICIES.md`](docs/POLICIES.md) and `CHANGELOG.md`.

---

## License

Dual-licensed under either:

- Apache License, Version 2.0 ([LICENSE-APACHE](LICENSE-APACHE) or <https://www.apache.org/licenses/LICENSE-2.0>)
- MIT License ([LICENSE-MIT](LICENSE-MIT) or <https://spdx.org/licenses/MIT.html>)

at your option.

Copyright &copy; 2024-2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>.
