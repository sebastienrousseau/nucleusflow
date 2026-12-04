<!-- SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Contributing to NucleusFlow

Thank you for contributing to NucleusFlow. Every contribution, including bug fixes, documentation, tests, and packaging improvements, follows the workflow and quality gates below.

## Before Opening an Issue or Pull Request

- **Security vulnerabilities**: Never open a public issue. Follow the private disclosure instructions in [`SECURITY.md`](SECURITY.md).
- **Development setup**: Read [`DEVELOPMENT.md`](DEVELOPMENT.md) and [`AGENTS.md`](AGENTS.md) for toolchain requirements and invariants.

## Contribution Workflow

1. Fork and clone `https://github.com/sebastienrousseau/nucleusflow.git`.
2. Create a focused branch and keep production changes within the complexity ceilings (`McCabe <= 10`, `cognitive <= 15`, `Halstead <= 30`, `<= 60` lines per function, `<= 500` lines per file).
3. Accompany every behaviour change with unit tests (and `proptest` / `fuzz/corpus/` inputs when touching input parsing or path sanitisation).
4. Run the single verification gate before committing:
   ```bash
   make check
   ```
5. Sign and sign off your commit (`git commit -s` for Developer Certificate of Origin certification) using Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`) with headers `<= 50` characters and bodies wrapped at `72` characters.
6. Format pull request descriptions according to [`PR-TEMPLATE.md`](PR-TEMPLATE.md) (`.github/pull_request_template.md`), with zero em dashes (`—`).

## Licensing

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in NucleusFlow is dual-licensed under `Apache-2.0 OR MIT` ([`LICENSE-APACHE`](LICENSE-APACHE) and [`LICENSE-MIT`](LICENSE-MIT)), without additional terms or conditions.
