// SPDX-FileCopyrightText: 2026 Sebastien Rousseau
// SPDX-License-Identifier: Apache-2.0 OR MIT

//! Deterministic replay of committed `fuzz/corpus/` seeds and regressions.

#![forbid(unsafe_code)]

use nucleusflow::{
    generators::html::HtmlGenerator, processors::MarkdownProcessor,
    ConfigBuilder, ContentProcessor, Generator,
};
use std::fs;
use std::path::{Path, PathBuf};
use tempfile::TempDir;

fn corpus_files(subdir: &str) -> Vec<PathBuf> {
    let dir = Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("fuzz")
        .join("corpus")
        .join(subdir);
    let mut paths: Vec<PathBuf> = fs::read_dir(&dir)
        .unwrap_or_else(|e| panic!("missing corpus {dir:?}: {e}"))
        .filter_map(|e| e.ok().map(|entry| entry.path()))
        .filter(|p| p.is_file())
        .collect();
    paths.sort();
    assert!(!paths.is_empty(), "corpus {dir:?} must not be empty");
    paths
}

#[test]
fn replay_markdown_corpus() {
    let processor = MarkdownProcessor::new()
        .with_tables(true)
        .with_footnotes(true)
        .with_strikethrough(true);
    for path in corpus_files("markdown") {
        let input = fs::read_to_string(&path)
            .expect("markdown corpus entry must be UTF-8");
        let _ = processor.validate(&input);
        let _ = processor.process(&input, None);
    }
}

#[test]
fn replay_sanitize_path_corpus() {
    for path in corpus_files("sanitize_path") {
        let text = fs::read_to_string(&path)
            .expect("path corpus entry must be UTF-8");
        for candidate in text.lines() {
            let res = ConfigBuilder::new()
                .with_override("paths.source", candidate)
                .build();
            if candidate.contains("..") {
                assert!(
                    res.is_err(),
                    "traversal path '{candidate}' must be rejected"
                );
            }
        }
    }
}

#[test]
fn replay_html_corpus() {
    let temp = TempDir::new().expect("tempdir");
    let out = temp.path().join("replayed.html");
    let plain = HtmlGenerator::new().with_minification(false);
    let minified = HtmlGenerator::new().with_minification(true);

    for path in corpus_files("html") {
        let input = fs::read_to_string(&path)
            .expect("html corpus entry must be UTF-8");
        let _ = plain.generate(&input, &out, None);
        let _ = minified.generate(&input, &out, None);
    }
}
