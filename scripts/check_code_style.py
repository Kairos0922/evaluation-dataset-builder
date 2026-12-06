#!/usr/bin/env python3
from __future__ import annotations

import ast
import io
import re
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CJK = re.compile(r"[\u3400-\u9fff]")


def python_files() -> list[Path]:
    return sorted([*ROOT.glob("scripts/*.py"), *(ROOT / "tests").rglob("*.py")])


def check_python(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()
    if CJK.search(text):
        errors.append(f"{rel}: contains CJK characters")
    try:
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.COMMENT and not token.string.startswith("#!"):
                errors.append(f"{rel}:{token.start[0]}: comment is not allowed")
    except tokenize.TokenError as exc:
        errors.append(f"{rel}: tokenize failed: {exc}")
    try:
        tree = ast.parse(text)
    except SyntaxError as exc:
        errors.append(f"{rel}: parse failed: {exc}")
        return errors
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = getattr(node, "body", [])
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                if isinstance(body[0].value.value, str):
                    errors.append(f"{rel}:{body[0].lineno}: docstring is not allowed")
    return errors


def check_data() -> list[str]:
    errors: list[str] = []
    for pattern in ("*.json", "*.jsonl"):
        for path in ROOT.rglob(pattern):
            if ".git" in path.parts:
                continue
            if CJK.search(path.read_text(encoding="utf-8", errors="replace")):
                errors.append(f"{path.relative_to(ROOT).as_posix()}: contains CJK characters")
    return errors


def main() -> int:
    errors: list[str] = []
    for path in python_files():
        errors.extend(check_python(path))
    errors.extend(check_data())
    if errors:
        print("Code style check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Code style check passed: {len(python_files())} Python files, English-only code and data.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
