# SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
#
# Unix FHS install contract for NucleusFlow. GNU make reads `GNUmakefile`
# first; developer verification tasks (`make check`, `make lint`, `make fuzz`)
# are inherited from `Makefile`.

include Makefile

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

.PHONY: build man completions install uninstall

build: ## Build release binary, manual page, and shell completions
	cargo build --locked --release --bin $(PACKAGE)
	$(MAKE) man completions

man: ## Generate roff manual page (.1) from CLI definition
	mkdir -p target/man
	"$(TARGET_BIN)" --manpage > "$(GEN_MAN)"

completions: ## Generate bash, zsh, fish, and powershell completions
	mkdir -p "$(GEN_COMP)"
	"$(TARGET_BIN)" --completions bash > "$(GEN_COMP)/$(PACKAGE).bash"
	"$(TARGET_BIN)" --completions zsh > "$(GEN_COMP)/_$(PACKAGE)"
	"$(TARGET_BIN)" --completions fish > "$(GEN_COMP)/$(PACKAGE).fish"
	"$(TARGET_BIN)" --completions powershell > "$(GEN_COMP)/_$(PACKAGE).ps1"

install: build ## Install binary, manual page, and completions under DESTDIR/PREFIX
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

uninstall: ## Remove installed binary, manual page, and completions under DESTDIR/PREFIX
	rm -f "$(DESTDIR)$(BINDIR)/$(PACKAGE)"
	rm -f "$(DESTDIR)$(MANDIR)/$(PACKAGE).1"
	rm -f "$(DESTDIR)$(BASHCOMPDIR)/$(PACKAGE)"
	rm -f "$(DESTDIR)$(ZSHCOMPDIR)/_$(PACKAGE)"
	rm -f "$(DESTDIR)$(FISHCOMPDIR)/$(PACKAGE).fish"
