<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# NucleusFlow User Manual

NucleusFlow is a memory-safe static site generator and modular content processing pipeline written in Rust (`#![forbid(unsafe_code)]`). This manual is built by NucleusFlow itself from the Markdown sources under `docs/` and deployed alongside the API reference.

## Getting Started & Architecture

- [Architecture Guide](ARCHITECTURE.md): Pipeline stages (`Processor`, `Renderer`, `Generator`), concurrency model, and security boundaries.
- [Engineering Policies](POLICIES.md): MSRV floor (`1.89.0`), `+0.0.1` SemVer discipline, panic-free library API, and soundness rules.
- [Ecosystem Comparison](COMPARISON.md): Architectural matrix comparing NucleusFlow with Zola, Hugo, and Cobalt.
- [Benchmarks](BENCHMARKS.md): Criterion pipeline measurements and reproduction commands.

## Supply Chain, Packaging, & Verification

- [Dependencies & Baseline](DEPENDENCIES.md): Direct crate inventory, shrinking baseline policy, and approved release actions.
- [Verifying Releases](VERIFYING.md): Checking SSH-signed tags (`KEYS.asc`), `SHA256SUMS`, Sigstore bundles, and SLSA v1.0 provenance.
- [Packaging Guide](packaging.md): FHS `GNUmakefile` contract, offline vendored builds, and distribution recipes (`deb`, `rpm`, `brew`, `aur`, `nix`).

## Migration Guides

- [Migrating from Hugo](MIGRATION-HUGO.md): Directory layout, TOML configuration, and Go-template to Handlebars mapping.
- [Migrating from Zola](MIGRATION-ZOLA.md): Tera-to-Handlebars syntax conversion and pipeline integration.

## Architectural Decision Records

- [ADR 0001: Zero-Unsafe Policy](adr/0001-zero-unsafe-policy.md)
- [ADR 0002: Deterministic Rendering Pipeline](adr/0002-deterministic-rendering-pipeline.md)
- [ADR 0003: Path Traversal Rejection](adr/0003-path-traversal-rejection.md)
