<!-- SPDX-FileCopyrightText: 2026 Sebastien Rousseau -->
<!-- SPDX-License-Identifier: Apache-2.0 OR MIT -->

# Fuzzing and Regression Corpus

NucleusFlow parses untrusted Markdown, YAML frontmatter, filesystem paths, Handlebars templates, and HTML documents. Every push replays the committed seed and fixed-bug regression corpus under `fuzz/corpus/` and runs property-based fuzz exploration via `tests/fuzz_corpus.rs`.

## Targets

| Corpus Directory | Exercised Surface | Invariant |
| :--- | :--- | :--- |
| `fuzz/corpus/markdown/` | `MarkdownProcessor::process` & `validate` | Never panics on arbitrary UTF-8, frontmatter delimiters, or nested GFM constructs |
| `fuzz/corpus/sanitize_path/` | `ConfigBuilder` path validation | Rejects `..` traversal, empty paths, and root escapes; never panics |
| `fuzz/corpus/html/` | `HtmlGenerator::generate` & `validate` | Never slices mid-codepoint (v0.0.5 regression) or panics during minification |

## Running Locally

```bash
make fuzz
```
