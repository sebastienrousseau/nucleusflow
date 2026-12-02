# SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Developer task runner for NucleusFlow.
# `make check` is the single validation gate (AGENTS.md section 2).
# The Unix FHS install contract lives in `GNUmakefile`.

PYTHON ?= python3

.PHONY: all check lint fmt clippy complexity deps docs-lint linkcheck test fuzz \
        bench-check powerset docs doc semver sbom reproducible deny audit \
        examples templates demo install uninstall verify-versions clean help

all: check ## Run the full single validation gate

check: lint test fuzz bench-check powerset docs semver sbom reproducible deny audit ## Run every verification gate
	@echo "make check: all gates passed"

lint: fmt clippy complexity deps docs-lint ## Run format, Clippy, complexity, dependency, and doc gates

fmt: ## Verify Rust formatting
	@cargo fmt --all -- --check

clippy: ## Lint all targets and features with warnings denied
	@cargo clippy --locked --all-targets --all-features -- -D warnings

complexity: ## Verify per-function and per-file complexity ceilings
	@$(PYTHON) scripts/check-complexity.py

deps: ## Verify Cargo.lock provenance, SHA pins, and dependency baseline
	@$(PYTHON) scripts/dependency-gate.py

docs-lint: ## Validate README template, PR template, versions, MSRV, links, and REUSE
	@$(PYTHON) scripts/check-docs.py
	@if command -v reuse >/dev/null 2>&1; then reuse lint --quiet; fi

linkcheck: docs-lint ## Alias for intra-repository link and Markdown verification

test: ## Run unit, integration, property, and doctest suites
	@cargo test --locked --all-features

fuzz: ## Replay committed fuzz/corpus/ seeds and run property tests
	@cargo test --locked --test fuzz_corpus --test property_tests

bench-check: ## Verify Criterion benchmarks compile cleanly
	@cargo bench --locked --no-run

powerset: ## Check feature flag combinations (--no-default-features, individual, all)
	@cargo check --locked --no-default-features
	@cargo check --locked --no-default-features --features async
	@cargo check --locked --no-default-features --features cli
	@cargo check --locked --all-features

docs: ## Build strict rustdoc and render the HTML User Manual via NucleusFlow
	@RUSTDOCFLAGS="--cfg docsrs -D warnings" cargo doc --locked --no-deps --all-features
	@cargo build --locked --bin nucleusflow
	@$(PYTHON) scripts/build-manual.py --write-root-redirect
	@$(PYTHON) scripts/check-docs.py --site target/doc/manual

doc: docs ## Alias for docs

semver: ## Check public library symbols against the previous release tag
	@$(PYTHON) scripts/semver-check.py

sbom: ## Generate deterministic CycloneDX 1.5 JSON SBOM
	@$(PYTHON) scripts/generate-sbom.py

reproducible: ## Package crate twice into separate target directories and compare SHA-256
	@rm -rf target/repro-a target/repro-b
	@cargo package --locked --no-verify --allow-dirty -q --target-dir target/repro-a
	@cargo package --locked --no-verify --allow-dirty -q --target-dir target/repro-b
	@shasum -a 256 target/repro-a/package/*.crate | awk '{print $$1}' > target/repro-a.sha256
	@shasum -a 256 target/repro-b/package/*.crate | awk '{print $$1}' > target/repro-b.sha256
	@diff -u target/repro-a.sha256 target/repro-b.sha256
	@echo "ok: crate package archive is reproducible"

deny: ## Run cargo-deny license, ban, and advisory checks
	@if command -v cargo-deny >/dev/null 2>&1; then cargo deny check; fi

audit: ## Run cargo-audit vulnerability check against Cargo.lock
	@if command -v cargo-audit >/dev/null 2>&1; then cargo audit --no-fetch; fi

examples: ## Execute runnable library examples
	@cargo run --locked --example basic

templates: ## Synchronize .github/pull_request_template.md from PR-TEMPLATE.md
	@cp PR-TEMPLATE.md .github/pull_request_template.md

demo: ## Re-render .github/demo.gif from .github/demo.tape with VHS
	@cargo build --locked --release --bin nucleusflow
	@PATH="$(CURDIR)/target/release:$$PATH" vhs .github/demo.tape

verify-versions: ## Verify release version and MSRV synchronization
	@$(PYTHON) scripts/check-docs.py

install: ## Install binary, generated manpage, and completions via GNUmakefile
	@$(MAKE) -f GNUmakefile install

uninstall: ## Uninstall installed files via GNUmakefile
	@$(MAKE) -f GNUmakefile uninstall

clean: ## Clean build artifacts
	@cargo clean

help: ## Display available developer tasks
	@echo "Usage: make [target]..."
	@echo ""
	@echo "Targets:"
	@awk 'BEGIN {FS = ":.*?##"} /^[a-zA-Z0-9_-]+:.*?##/ {printf "  %-20s %s\n", $$1, $$2}' $(MAKEFILE_LIST)
