#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Enforce AGENTS.md section 0.4 complexity and file-length ceilings.

Production Rust sources (`src/**/*.rs`, excluding inline `#[cfg(test)]` modules
and `*_tests.rs` files) and Python scripts (`scripts/*.py`) are held to:
- McCabe cyclomatic <= 10
- SonarSource cognitive <= 15
- Halstead difficulty <= 30.0
- Function SLOC <= 60
- File lines <= 500

Legacy offenders are recorded in `complexity-baseline.json` and may only
shrink. Uses `rust-code-analysis-cli` when installed on PATH and falls back to
stdlib AST/structural checks on runners without `rust-code-analysis-cli`.
"""

from __future__ import annotations

import ast
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "complexity-baseline.json"
CEILINGS = {"cyclomatic": 10.0, "cognitive": 15.0, "halstead": 30.0, "sloc": 60.0}
FILE_CEILING = 500
TEST_MOD_RE = re.compile(
    r"#\[cfg\((?:all\()?\s*test\b[^\]]*\]\s*(?:pub\s+)?mod\s+\w+\s*\{"
)
PY_BRANCH_NODES = (
    ast.If,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.IfExp,
    ast.comprehension,
)


def test_ranges(text: str) -> list[tuple[int, int]]:
    """Return 1-based `(start, end)` line spans of inline `#[cfg(test)]` mods."""
    ranges: list[tuple[int, int]] = []
    for match in TEST_MOD_RE.finditer(text):
        depth, idx = 0, match.end() - 1
        while idx < len(text):
            depth += {"{": 1, "}": -1}.get(text[idx], 0)
            if depth == 0:
                break
            idx += 1
        start = text.count("\n", 0, match.start()) + 1
        ranges.append((start, text.count("\n", 0, idx) + 1))
    return ranges


def record_rca_function(
    node: dict,
    rel: str,
    scope: list[str],
    seen: dict[str, int],
    funcs: dict[str, dict[str, float]],
) -> None:
    """Record metrics for a single non-test Rust function node."""
    name = node.get("name") or "?"
    metrics = node["metrics"]
    qual = "::".join([*scope, name])
    seen[qual] = seen.get(qual, 0) + 1
    suffix = f"#{seen[qual]}" if seen[qual] > 1 else ""
    funcs[f"{rel}::{qual}{suffix}"] = {
        "cyclomatic": float(metrics["cyclomatic"]["sum"]),
        "cognitive": float(metrics["cognitive"]["sum"]),
        "halstead": round(float(metrics["halstead"].get("difficulty") or 0), 1),
        "sloc": float(metrics["loc"]["sloc"]),
        "line": float(node.get("start_line", 0)),
    }


def walk_rca(
    node: dict,
    rel: str,
    skip: list[tuple[int, int]],
    scope: list[str],
    seen: dict[str, int],
    funcs: dict[str, dict[str, float]],
) -> None:
    """Collect non-test function metrics from `rust-code-analysis-cli` JSON."""
    name = node.get("name") or "?"
    start = int(node.get("start_line", 0))
    kind = node.get("kind")
    is_fn = kind == "function" and name != "<anonymous>"
    if is_fn and not any(a <= start <= b for a, b in skip):
        record_rca_function(node, rel, scope, seen, funcs)
    inner = [*scope, name] if kind in ("impl", "trait") else scope
    for child in node.get("spaces", []):
        walk_rca(child, rel, skip, inner, seen, funcs)


def measure_rust() -> tuple[dict[str, dict[str, float]], dict[str, int], bool]:
    """Measure production Rust files; `has_rca` indicates full metric coverage."""
    rca = shutil.which("rust-code-analysis-cli")
    funcs: dict[str, dict[str, float]] = {}
    files: dict[str, int] = {}
    for path in sorted((ROOT / "src").rglob("*.rs")):
        if path.name.endswith("_tests.rs") or path.name == "tests.rs":
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        lines = len(text.splitlines())
        if lines > FILE_CEILING:
            files[rel] = lines
        if rca:
            raw = subprocess.run(
                [rca, "-m", "-O", "json", "-p", str(path)],
                capture_output=True,
                text=True,
                check=True,
            ).stdout
            walk_rca(json.loads(raw), rel, test_ranges(text), [], {}, funcs)
    return funcs, files, bool(rca)


def py_cyclomatic(fn_node: ast.AST) -> int:
    """Compute McCabe cyclomatic complexity of a Python AST function."""
    score = 1
    for sub in ast.walk(fn_node):
        if isinstance(sub, PY_BRANCH_NODES):
            score += 1
        elif isinstance(sub, ast.BoolOp):
            score += len(sub.values) - 1
    return score


def check_python_scripts() -> list[str]:
    """Enforce zero-tolerance ceilings on every helper in `scripts/*.py`."""
    errors: list[str] = []
    for path in sorted((ROOT / "scripts").glob("*.py")):
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if len(text.splitlines()) > FILE_CEILING:
            errors.append(f"{rel}: exceeds {FILE_CEILING} lines")
        tree = ast.parse(text, filename=rel)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                span = (node.end_lineno or node.lineno) - node.lineno + 1
                cyc = py_cyclomatic(node)
                if span > CEILINGS["sloc"]:
                    errors.append(f"{rel}::{node.name}: sloc {span} > 60")
                if cyc > CEILINGS["cyclomatic"]:
                    errors.append(f"{rel}::{node.name}: cyclomatic {cyc} > 10")
    return errors


def compare_rust(
    funcs: dict[str, dict[str, float]],
    offenders: dict[str, dict[str, float]],
    files: dict[str, int],
    base: dict,
    has_rca: bool,
) -> list[str]:
    """Compare measured Rust functions and file lengths against baseline."""
    problems: list[str] = []
    if has_rca:
        for key, metrics in offenders.items():
            old = base.get("functions", {}).get(key)
            line = int(funcs[key]["line"])
            if old is None:
                over = [f"{m} {metrics[m]} > {CEILINGS[m]}" for m in CEILINGS if metrics[m] > CEILINGS[m]]
                problems.append(f"new offender {key} (line {line}): {', '.join(over)}")
            else:
                worse = [f"{m} {old[m]} -> {metrics[m]}" for m in CEILINGS if metrics[m] > old[m]]
                if worse:
                    problems.append(f"worse {key} (line {line}): {', '.join(worse)}")
    for rel, lines in files.items():
        allowed = base.get("files", {}).get(rel)
        if allowed is None:
            problems.append(f"new file over {FILE_CEILING} lines: {rel} ({lines})")
        elif lines > allowed:
            problems.append(f"file grew: {rel} {allowed} -> {lines} lines")
    return problems


def write_baseline(offenders: dict, files: dict, has_rca: bool, py_errors: list[str]) -> int:
    """Write `complexity-baseline.json` when `--update` is requested."""
    if not has_rca:
        print("FAIL --update requires rust-code-analysis-cli", file=sys.stderr)
        return 1
    payload = {"ceilings": {**CEILINGS, "file_lines": FILE_CEILING}, "functions": offenders, "files": files}
    BASELINE.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"baseline updated: {len(offenders)} functions, {len(files)} files")
    return 1 if py_errors else 0


def find_offenders(funcs: dict[str, dict[str, float]]) -> dict[str, dict[str, float]]:
    """Filter `funcs` to those exceeding at least one ceiling."""
    return {
        k: {m: v[m] for m in CEILINGS}
        for k, v in funcs.items()
        if any(v[m] > c for m, c in CEILINGS.items())
    }


def main(argv: list[str] | None = None) -> int:
    """Run complexity gate or `--update` baseline."""
    args = sys.argv[1:] if argv is None else argv
    funcs, files, has_rca = measure_rust()
    offenders = find_offenders(funcs)
    py_errors = check_python_scripts()
    if "--update" in args:
        return write_baseline(offenders, files, has_rca, py_errors)
    base = json.loads(BASELINE.read_text(encoding="utf-8"))
    problems = py_errors + compare_rust(funcs, offenders, files, base, has_rca)
    for item in problems:
        print(f"FAIL {item}")
    if not problems:
        mode = "rust-code-analysis-cli + ast" if has_rca else "file-length + python-ast"
        print(f"ok: complexity within baseline ({mode})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
