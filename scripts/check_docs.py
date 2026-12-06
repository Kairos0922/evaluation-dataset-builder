#!/usr/bin/env python3
"""Check product documentation for structural and language contracts.

This is a deterministic linter. It does not prove good writing.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRODUCT_FILES = [
    ROOT / "README.md",
    ROOT / "CONTRIBUTING.md",
    ROOT / "CHANGELOG.md",
    ROOT / "SECURITY.md",
    *sorted((ROOT / "docs").glob("*.md")),
    *sorted((ROOT / "datasets").glob("*.md")),
    *sorted((ROOT / "tests").glob("*.md")),
    *sorted((ROOT / "tests" / "benchmark").glob("*.md")),
    *sorted((ROOT / "examples").rglob("*.md")),
    *sorted((ROOT / "skills" / "evaluation-dataset-builder").rglob("*.md")),
]
SKILL_FILES = sorted((ROOT / "skills" / "evaluation-dataset-builder").rglob("*.md"))
CJK = re.compile(r"[\u3400-\u9fff]")
HOST_NAMES = re.compile(
    r"\b(?:Codex|Claude|DeepSeek|DSH|Cursor|OpenCode|Anthropic|OpenAI|Gemini|Groq|Qwen)\b",
    re.IGNORECASE,
)
PROCESS_PATHS = re.compile(r"(docs/skill-quality|docs/quality-assessment|artifacts/|__pycache__|\.pytest_cache)")
DATE = re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")
RUN_ID = re.compile(r"\b(?:Run #|PR #)\d+")
SHA = re.compile(r"\b[0-9a-f]{40}\b")
FENCE = re.compile(r"^```([A-Za-z0-9_+-]*)\s*$")
LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
BANNED = re.compile(r"\b(seamless|world-class|best-in-class|leverage|utilize|obviously|clearly)\b", re.IGNORECASE)
NOMINAL = re.compile(r"\b(perform|conduct|carry out)\s+\w+(?:tion|ment|ance|ence)\b", re.IGNORECASE)
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been|being)\s+[a-z]+(?:ed|en)\b", re.IGNORECASE)
WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'_-]*")


def strip_code(text: str) -> str:
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def prose_sentences(text: str) -> list[str]:
    body = strip_code(text)
    sentences: list[str] = []
    for line in body.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", "|", "-", "*", ">", "```")):
            continue
        if re.match(r"^\d+[.)]\s", stripped):
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", stripped):
            sentence = sentence.strip()
            if sentence:
                sentences.append(sentence)
    return sentences


def check_file(path: Path, errors: list[str], strict: bool) -> None:
    text = path.read_text(encoding="utf-8")
    body = re.sub(r"^---.*?---\s*", "", text, flags=re.DOTALL)
    rel = path.relative_to(ROOT).as_posix()
    if CJK.search(text):
        errors.append(f"{rel}: contains non-English CJK text")
    if path not in SKILL_FILES:
        for pattern in (PROCESS_PATHS, DATE, RUN_ID, SHA):
            if pattern.search(text):
                if path.name == "CHANGELOG.md" and pattern is DATE:
                    continue
                errors.append(f"{rel}: contains process metadata: {pattern.pattern}")
        if HOST_NAMES.search(text):
            errors.append(f"{rel}: contains a host/provider name")
    if body.count("\n# ") + (1 if body.startswith("# ") else 0) > 1:
        errors.append(f"{rel}: must have exactly one H1")
    if not body.startswith("# "):
        errors.append(f"{rel}: must start with an H1")
    fences = [m.group(1) for m in FENCE.finditer(text)]
    if len(fences) % 2 != 0:
        errors.append(f"{rel}: unbalanced code fence")
    if any(not lang for lang in fences):
        errors.append(f"{rel}: code fence without a language tag")
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        clean = target.split("#", 1)[0]
        if not clean:
            continue
        if not (path.parent / clean).exists():
            errors.append(f"{rel}: broken link: {target}")
    for sentence in prose_sentences(text):
        words = WORD.findall(sentence)
        if len(words) > 25:
            errors.append(f"{rel}: sentence has {len(words)} words (>25): {sentence[:70]}")
        if BANNED.search(sentence):
            errors.append(f"{rel}: banned vague or marketing word: {BANNED.search(sentence).group(0)}")
        if NOMINAL.search(sentence):
            errors.append(f"{rel}: nominalization: {NOMINAL.search(sentence).group(0)}")
        if strict and PASSIVE.search(sentence):
            errors.append(f"{rel}: possible passive voice: {PASSIVE.search(sentence).group(0)}")


def check_budgets(errors: list[str]) -> None:
    if (ROOT / "README.md").stat().st_size > 8 * 1024:
        errors.append("README.md: exceeds 8 KB")
    skill = ROOT / "skills" / "evaluation-dataset-builder" / "SKILL.md"
    if skill.stat().st_size > 12 * 1024:
        errors.append("SKILL.md: exceeds 12 KB")
    for path in (ROOT / "skills" / "evaluation-dataset-builder" / "references").iterdir():
        if path.is_file() and path.suffix == ".md" and path.stat().st_size > 6 * 1024:
            errors.append(f"{path.relative_to(ROOT)}: exceeds 6 KB")
    docs_total = sum(p.stat().st_size for p in (ROOT / "docs").glob("*.md"))
    if docs_total > 100 * 1024:
        errors.append(f"docs/: {docs_total} bytes exceeds 100 KB")


def check_duplicates(errors: list[str]) -> None:
    seen: dict[str, list[str]] = defaultdict(list)
    for path in PRODUCT_FILES:
        text = strip_code(path.read_text(encoding="utf-8"))
        for paragraph in re.split(r"\n\s*\n", text):
            normalized = " ".join(paragraph.split())
            if len(normalized) >= 80:
                seen[normalized].append(path.relative_to(ROOT).as_posix())
    for paragraph, paths in seen.items():
        if len(set(paths)) > 1:
            errors.append(f"duplicate paragraph in {sorted(set(paths))}: {paragraph[:60]}")


def check_host_neutrality(errors: list[str]) -> None:
    for path in (ROOT / ".github" / "workflows").glob("*.yml"):
        text = path.read_text(encoding="utf-8")
        if HOST_NAMES.search(text) or re.search(r"\bdsh\b", text, re.IGNORECASE):
            errors.append(f"{path.relative_to(ROOT)}: host-specific workflow content")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="also fail on passive voice")
    args = parser.parse_args(argv)
    errors: list[str] = []
    for path in PRODUCT_FILES:
        if path.is_file():
            check_file(path, errors, args.strict)
    check_budgets(errors)
    check_duplicates(errors)
    check_host_neutrality(errors)
    if errors:
        print("Documentation check failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Documentation check passed: {len(PRODUCT_FILES)} files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
