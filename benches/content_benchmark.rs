// SPDX-FileCopyrightText: 2024-2026 Sebastien Rousseau
// SPDX-License-Identifier: Apache-2.0 OR MIT

//! Criterion micro-benchmarks for the NucleusFlow content pipeline.

#![forbid(unsafe_code)]

use criterion::{criterion_group, criterion_main, Criterion};
use nucleusflow::{
    generators::html::HtmlGenerator, processors::MarkdownProcessor,
    template::HandlebarsRenderer, ContentProcessor, Generator,
    TemplateRenderer,
};
use std::hint::black_box;
use tempfile::TempDir;

const SAMPLE_MD: &str = "---\n\
title: Benchmark Article\n\
tags: [rust, static-site, benchmark]\n\
---\n\n\
# Benchmark Heading\n\n\
Paragraph with **bold**, *italic*, and ~~strikethrough~~ text.\n\n\
| Column A | Column B |\n\
| :--- | :--- |\n\
| One | Two |\n";

const SAMPLE_HTML: &str = "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n  \
    <meta charset=\"utf-8\">\n  <title>Benchmark</title>\n  \
    <style>body { margin: 0; padding: 1rem; }</style>\n</head>\n\
    <body>\n  <main><h1>Benchmark</h1><p>Content body.</p></main>\n</body>\n</html>";

fn bench_markdown(c: &mut Criterion) {
    let processor = MarkdownProcessor::new()
        .with_tables(true)
        .with_footnotes(true)
        .with_strikethrough(true);
    let _ = c.bench_function("markdown_with_frontmatter", |b| {
        b.iter(|| processor.process(black_box(SAMPLE_MD), None))
    });
}

fn bench_handlebars(c: &mut Criterion) {
    let Ok(dir) = TempDir::new() else {
        return;
    };
    let tpl = dir.path().join("default.hbs");
    if std::fs::write(
        &tpl,
        "<!DOCTYPE html><html><head><title>{{title}}</title></head>\
         <body>{{{content}}}</body></html>",
    )
    .is_err()
    {
        return;
    }
    let Ok(renderer) = HandlebarsRenderer::new(dir.path()) else {
        return;
    };
    let ctx = serde_json::json!({
        "title": "Bench",
        "content": "<p>Rendered paragraph</p>"
    });
    let _ = c.bench_function("handlebars_template_render", |b| {
        b.iter(|| {
            renderer.render(black_box("default"), black_box(&ctx))
        })
    });
}

fn bench_html_minification(c: &mut Criterion) {
    let Ok(dir) = TempDir::new() else {
        return;
    };
    let out = dir.path().join("bench.html");
    let generator = HtmlGenerator::new().with_minification(true);
    let _ = c.bench_function("html_minification", |b| {
        b.iter(|| {
            generator.generate(black_box(SAMPLE_HTML), &out, None)
        })
    });
}

criterion_group!(
    benches,
    bench_markdown,
    bench_handlebars,
    bench_html_minification
);
criterion_main!(benches);
