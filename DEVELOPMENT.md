<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Developing NucleusFlow

The single entry point for developers and contributors working on NucleusFlow. User-facing documentation lives in [`README.md`](README.md) and [`docs/`](docs/index.md); contribution rules live in [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md).

## Toolchain

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| Rust stable | `1.89.0` or later | MSRV, enforced by `rust-version` in `Cargo.toml`, `build.rs`, and CI |
| Python 3 | `3.11` or later | Standard-library verification scripts in `scripts/` |
| `clippy` / `rustfmt` | rustup component | Static analysis (`-D warnings`) and formatting (`max_width = 72`) |
| `cargo-deny` / `cargo-audit` | latest | License, ban, and RustSec advisory checks |
| `rust-code-analysis-cli` | `0.0.25` (optional locally) | Per-function McCabe, cognitive, Halstead, and SLOC metrics |

```bash
git clone https://github.com/sebastienrousseau/nucleusflow.git
cd nucleusflow
make check
```

## Task Map

| Task | Command | Description |
| :--- | :--- | :--- |
| Single validation gate | `make check` | Runs fmt, clippy, strict rustdoc, tests, fuzz corpus, powerset, complexity, dependency/lockfile, docs/links/REUSE, SBOM, and reproducible package checks |
| Lint & static checks | `make lint` | Runs `rustfmt`, `clippy`, complexity ratchet, dependency gate, and `check-docs.py` |
| Test suite | `make test` | Runs unit, integration, property, and doctest suites (`--locked --all-features`) |
| Fuzz corpus replay | `make fuzz` | Replays `fuzz/corpus/` seeds and `proptest` suites |
| Feature powerset | `make powerset` | Checks `--no-default-features`, individual features, and `--all-features` |
| Rendered manual & API docs | `make docs` | Builds strict `rustdoc` and renders `docs/` via NucleusFlow into `target/doc/manual/` |
| CycloneDX SBOM | `make sbom` | Generates deterministic `target/sbom/nucleusflow.cdx.json` |
| Reproducible crate check | `make reproducible` | Packages crate twice in isolated checkouts and compares SHA-256 digests |
| Unix install contract | `make -f GNUmakefile DESTDIR=/tmp/stage install` | Stages release binary, generated `.1` manpage, and completions |

## Test Layout

- `src/**` `#[cfg(test)]` & `src/main_tests.rs`: Unit tests co-located with library and CLI modules.
- `tests/property_tests.rs`: Property-based state exploration and multi-threaded concurrency tests (`proptest`).
- `tests/fuzz_corpus.rs` & `fuzz/corpus/`: Deterministic seed and regression corpus replay per push.
- `benches/content_benchmark.rs`: Criterion micro-benchmarks kept compiling on every push (`cargo bench --no-run`).
- `examples/basic.rs`: End-to-end library pipeline example executed in CI.

## Release Model

Releases increment strictly by `+0.0.1` on a `feat/v<next-version>` branch (`AGENTS.md` section 3):

1. Confirm zero open Dependabot alerts and zero open issues (`python3 scripts/release.py preflight v<VERSION> --remote`).
2. Update version carriers (`Cargo.toml`, `Cargo.lock`, `CITATION.cff`, `README.md`, `CHANGELOG.md`, `pkg/*`, and `.github/releases/v<VERSION>.md`) and pass `make check`.
3. Create a signed annotated tag on `main`: `git tag -s v<VERSION> -m "NucleusFlow v<VERSION>"`.
4. Push the tag to trigger `.github/workflows/release.yml`, which builds static `musl`, macOS, and Windows archives, generates the CycloneDX SBOM, signs `SHA256SUMS` with Sigstore, attests SLSA v1.0 provenance, publishes the GitHub release titled `NucleusFlow <VERSION>`, and publishes to `crates.io` via OIDC trusted publishing.
