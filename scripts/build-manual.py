#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Render the docs/ User Manual into HTML using NucleusFlow itself.

Stages `docs/` Markdown files into a temporary workspace, converts intra-manual
`.md` links to `.html`, attaches frontmatter titles from H1 headings, and runs
the compiled `nucleusflow build` binary with a shared Handlebars layout that
includes the mandatory `rel="author"` copyright footer on every page.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MD_HREF_RE = re.compile(r"(\[[^\]]+\]\()(?![a-z]+://|#)([^)#\s]+?)\.md(#[^)\s]*)?(\))")
H1_RE = re.compile(r"(?m)^#\s+(.+?)\s*$")
SPDX_COMMENT_RE = re.compile(r"(?m)^<!--\s*SPDX-[^>]*-->\n?")

TEMPLATE_HBS = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{#if title}}{{title}} - NucleusFlow Manual{{else}}NucleusFlow Manual{{/if}}</title>
  <style>
    :root { color-scheme: light dark; font-family: system-ui, sans-serif; line-height: 1.6; }
    body { max-width: 54rem; margin: 0 auto; padding: 1.5rem; }
    nav { border-bottom: 1px solid #8884; padding-bottom: 0.75rem; margin-bottom: 1.5rem; }
    nav a { margin-right: 1rem; font-weight: 600; }
    pre { overflow-x: auto; padding: 0.85rem; border-radius: 6px; background: #8882; }
    table { border-collapse: collapse; width: 100%; margin: 1rem 0; }
    th, td { border: 1px solid #8884; padding: 0.45rem 0.65rem; text-align: left; }
    footer { border-top: 1px solid #8884; margin-top: 2.5rem; padding-top: 1rem; font-size: 0.9rem; }
  </style>
</head>
<body>
  <nav>
    <a href="https://doc.nucleusflow.com/manual/index.html">Manual Home</a>
    <a href="https://doc.nucleusflow.com/nucleusflow/index.html">API Reference</a>
    <a href="https://github.com/sebastienrousseau/nucleusflow">GitHub</a>
  </nav>
  <main>
    {{{content}}}
  </main>
  <footer>
    &copy; 2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>. Dual-licensed under Apache-2.0 OR MIT.
  </footer>
</body>
</html>
"""


def find_binary() -> Path:
    """Locate a compiled nucleusflow binary under target/."""
    for profile in ("release", "debug"):
        ext = ".exe" if sys.platform == "win32" else ""
        candidate = ROOT / "target" / profile / f"nucleusflow{ext}"
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(
        "compiled nucleusflow binary not found; run cargo build first"
    )


def prepare_markdown(text: str) -> str:
    """Strip leading SPDX comments, rewrite .md links, and add frontmatter."""
    cleaned = SPDX_COMMENT_RE.sub("", text).lstrip()
    rewritten = MD_HREF_RE.sub(
        lambda m: f"{m.group(1)}{m.group(2)}.html{m.group(3) or ''}{m.group(4)}",
        cleaned,
    )
    if rewritten.startswith("---\n"):
        return rewritten
    h1 = H1_RE.search(rewritten)
    title = h1.group(1).replace('"', "'") if h1 else "NucleusFlow Manual"
    return f'---\ntitle: "{title}"\n---\n\n{rewritten}'


def stage_docs(stage_root: Path) -> tuple[Path, Path]:
    """Populate staged content/ and templates/ directories."""
    content_dir = stage_root / "content"
    template_dir = stage_root / "templates"
    content_dir.mkdir(parents=True)
    template_dir.mkdir(parents=True)
    (template_dir / "default.hbs").write_text(TEMPLATE_HBS, encoding="utf-8")
    docs_root = ROOT / "docs"
    for src in sorted(docs_root.rglob("*.md")):
        rel = src.relative_to(docs_root)
        dst = content_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(
            prepare_markdown(src.read_text(encoding="utf-8")),
            encoding="utf-8",
        )
    return content_dir, template_dir


def write_root_redirect(doc_root: Path) -> None:
    """Write target/doc/index.html redirect carrying the author link."""
    index = doc_root / "index.html"
    index.write_text(
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n"
        "  <meta charset=\"utf-8\">\n"
        "  <meta http-equiv=\"refresh\" content=\"0; url=nucleusflow/index.html\">\n"
        "  <title>NucleusFlow Documentation</title>\n</head>\n<body>\n"
        "  <p><a href=\"nucleusflow/index.html\">API Reference</a> | "
        "<a href=\"manual/index.html\">User Manual</a></p>\n"
        "  <footer>&copy; 2026 "
        "<a href=\"https://sebastienrousseau.com/\" rel=\"author\">"
        "Sebastien Rousseau</a></footer>\n</body>\n</html>\n",
        encoding="utf-8",
    )


def main(argv: list[str] | None = None) -> int:
    """Build the HTML manual into `--dest` (default `target/doc/manual`)."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--dest",
        type=Path,
        default=ROOT / "target" / "doc" / "manual",
        help="destination directory for rendered HTML manual",
    )
    parser.add_argument(
        "--write-root-redirect",
        action="store_true",
        help="also write parent index.html redirect with author link",
    )
    args = parser.parse_args(argv)
    binary = find_binary()
    if args.dest.exists():
        shutil.rmtree(args.dest)
    args.dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nf-manual-") as tmp:
        content_dir, template_dir = stage_docs(Path(tmp))
        subprocess.run(
            [
                str(binary),
                "build",
                "--content-dir",
                str(content_dir),
                "--template-dir",
                str(template_dir),
                "--output-dir",
                str(args.dest),
            ],
            check=True,
        )
    if args.write_root_redirect:
        write_root_redirect(args.dest.parent)
    pages = len(list(args.dest.rglob("*.html")))
    print(f"manual: rendered {pages} HTML pages into {args.dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
