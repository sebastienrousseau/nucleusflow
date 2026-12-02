# SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
# GNUmakefile implementing the standard Unix install contract for NucleusFlow.

PACKAGE = nucleusflow
PREFIX ?= /usr/local
DESTDIR ?=
BINDIR = $(PREFIX)/bin
DATADIR = $(PREFIX)/share
MANDIR = $(DATADIR)/man/man1
BASHCOMPDIR = $(DATADIR)/bash-completion/completions
ZSHCOMPDIR = $(DATADIR)/zsh/site-functions
FISHCOMPDIR = $(DATADIR)/fish/vendor_completions.d

TARGET_BIN = target/release/$(PACKAGE)
GEN_MAN = target/man/$(PACKAGE).1
GEN_COMP = target/completions

.PHONY: all build man completions test check clippy fmt lint deny audit doc examples clean install uninstall verify-versions help

all: build

build:
	cargo build --locked --release --bin $(PACKAGE)
	$(MAKE) -f GNUmakefile man completions

man:
	mkdir -p target/man
	"$(TARGET_BIN)" --manpage > "$(GEN_MAN)"

completions:
	mkdir -p "$(GEN_COMP)"
	"$(TARGET_BIN)" --completions bash > "$(GEN_COMP)/$(PACKAGE).bash"
	"$(TARGET_BIN)" --completions zsh > "$(GEN_COMP)/_$(PACKAGE)"
	"$(TARGET_BIN)" --completions fish > "$(GEN_COMP)/$(PACKAGE).fish"
	"$(TARGET_BIN)" --completions powershell > "$(GEN_COMP)/_$(PACKAGE).ps1"

test:
	cargo test --locked --all-features

check:
	cargo check --locked --all-targets

clippy:
	cargo clippy --locked --all-targets -- -D warnings

fmt:
	cargo fmt --all -- --check

lint: clippy

deny:
	cargo deny check

audit:
	cargo audit --no-fetch

doc:
	RUSTDOCFLAGS="--cfg docsrs -D warnings" cargo doc --locked --no-deps --all-features

examples:
	cargo run --locked --example basic

verify-versions:
	@python3 scripts/check-docs.py

install: build
	install -d "$(DESTDIR)$(BINDIR)"
	install -m 755 "$(TARGET_BIN)" "$(DESTDIR)$(BINDIR)/$(PACKAGE)"
	install -d "$(DESTDIR)$(MANDIR)"
	install -m 644 "$(GEN_MAN)" "$(DESTDIR)$(MANDIR)/$(PACKAGE).1"
	install -d "$(DESTDIR)$(BASHCOMPDIR)"
	install -m 644 "$(GEN_COMP)/$(PACKAGE).bash" "$(DESTDIR)$(BASHCOMPDIR)/$(PACKAGE)"
	install -d "$(DESTDIR)$(ZSHCOMPDIR)"
	install -m 644 "$(GEN_COMP)/_$(PACKAGE)" "$(DESTDIR)$(ZSHCOMPDIR)/_$(PACKAGE)"
	install -d "$(DESTDIR)$(FISHCOMPDIR)"
	install -m 644 "$(GEN_COMP)/$(PACKAGE).fish" "$(DESTDIR)$(FISHCOMPDIR)/$(PACKAGE).fish"

uninstall:
	rm -f "$(DESTDIR)$(BINDIR)/$(PACKAGE)"
	rm -f "$(DESTDIR)$(MANDIR)/$(PACKAGE).1"
	rm -f "$(DESTDIR)$(BASHCOMPDIR)/$(PACKAGE)"
	rm -f "$(DESTDIR)$(ZSHCOMPDIR)/_$(PACKAGE)"
	rm -f "$(DESTDIR)$(FISHCOMPDIR)/$(PACKAGE).fish"

clean:
	cargo clean

help:
	@echo "Usage: make -f GNUmakefile [target]..."
	@echo ""
	@echo "Targets:"
	@echo "  build            Build release binary, manpage, and completions"
	@echo "  man              Generate roff manual page into target/man/"
	@echo "  completions      Generate shell completions into target/completions/"
	@echo "  test             Run test suite"
	@echo "  check            Run cargo check --locked"
	@echo "  clippy           Run clippy with -D warnings"
	@echo "  fmt              Check code formatting"
	@echo "  deny             Run cargo deny supply-chain checks"
	@echo "  audit            Run cargo audit advisory check"
	@echo "  doc              Build documentation with warnings denied"
	@echo "  examples         Run basic example"
	@echo "  verify-versions  Verify version synchronization"
	@echo "  install          Install binary, manpage, and completions"
	@echo "  uninstall        Uninstall installed files"
	@echo "  clean            Clean build artifacts"
