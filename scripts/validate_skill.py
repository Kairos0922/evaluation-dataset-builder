#!/usr/bin/env python3
"""Validate the host-neutral Agent Skill package and its core contracts.

The validator checks only deterministic properties:
- exact package file set and frontmatter;
- English-only runtime text;
- no host/provider/process coupling;
- JSON Schema validity and package-internal IDs;
- quality-standard YAML shape.

It does not evaluate business correctness.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - CI installs PyYAML
    yaml = None

try:
    from jsonschema import Draft202012Validator
except ImportError:  # pragma: no cover - CI installs jsonschema
    Draft202012Validator = None

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "evaluation-dataset-builder"
SKILL_NAME = "evaluation-dataset-builder"
EXPECTED_FILES = {
    "SKILL.md",
    "references/definitions.md",
    "references/anti-patterns.md",
    "references/quality-standard.md",
    "references/quality-standard.yaml",
    "references/grader-guidelines.md",
    "references/worked-examples.md",
    "references/coverage-design-guideline.md",
    "references/source-and-evidence-policy.md",
    "references/dataset-schema.json",
    "references/dataset-manifest-schema.json",
    "references/coverage-matrix.schema.json",
}
REFERENCE_FILES = {path for path in EXPECTED_FILES if path.startswith("references/")}
TEXT_FILES = {path for path in EXPECTED_FILES if path.endswith((".md", ".yaml"))}
SCHEMA_FILES = {path for path in EXPECTED_FILES if path.endswith(".json")}
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
FORBIDDEN_NAMES = [
    r"DeepSeek", r"OpenAI", r"Anthropic", r"Claude", r"Gemini", r"Groq",
    r"Codex", r"Cursor", r"DSH", r"OpenCode", r"Qwen", r"GPT-[0-9]",
]
FORBIDDEN_PATHS = [
    r"~/\.claude", r"~/\.agents", r"\.dsh/", r"\.cursor/",
    r"docs/skill-quality", r"docs/quality-assessment", r"\.github/workflows",
]
CJK = re.compile(r"[\u3400-\u9fff]")
ERRORS: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        ERRORS.append(message)


def read(path: str) -> str:
    try:
        return (SKILL_DIR / path).read_text(encoding="utf-8")
    except OSError as exc:
        ERRORS.append(f"cannot read {path}: {exc}")
        return ""


def parse_json(path: str):
    try:
        return json.loads(read(path))
    except Exception as exc:  # noqa: BLE001
        ERRORS.append(f"{path} is not valid JSON: {exc}")
        return None


def validate_frontmatter(text: str, version: str) -> None:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.DOTALL)
    check(bool(match), "SKILL.md must start with YAML frontmatter")
    if not match:
        return
    raw, body = match.groups()
    if yaml is None:
        ERRORS.append("PyYAML is required")
        return
    try:
        meta = yaml.safe_load(raw)
    except Exception as exc:  # noqa: BLE001
        ERRORS.append(f"SKILL.md frontmatter is invalid YAML: {exc}")
        return
    check(isinstance(meta, dict), "frontmatter must be a mapping")
    if not isinstance(meta, dict):
        return
    check({"name", "description"}.issubset(meta), "frontmatter needs name and description")
    check(set(meta).issubset(ALLOWED_FRONTMATTER),
          "frontmatter has unsupported keys: " + ", ".join(sorted(set(meta) - ALLOWED_FRONTMATTER)))
    name = meta.get("name")
    description = meta.get("description")
    check(isinstance(name, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) is not None,
          "name must be kebab-case")
    check(name == SKILL_DIR.name == SKILL_NAME, "name must match the skill directory")
    check(isinstance(description, str) and 1 <= len(description) <= 1024,
          "description must be 1-1024 characters")
    check(not CJK.search(description or ""), "description must be English only")
    metadata = meta.get("metadata")
    if isinstance(metadata, dict) and "version" in metadata:
        check(metadata["version"] == version, "metadata.version must match VERSION")
    check(bool(body.strip()), "SKILL.md body must not be empty")


def validate_text_boundaries() -> None:
    for path in TEXT_FILES:
        text = read(path)
        check(not CJK.search(text), f"{path} must be English only")
        for pattern in FORBIDDEN_NAMES:
            check(re.search(pattern, text, re.IGNORECASE) is None,
                  f"{path} contains a host/provider name: {pattern}")
        for pattern in FORBIDDEN_PATHS:
            check(re.search(pattern, text) is None,
                  f"{path} contains a host/process path: {pattern}")


def validate_schemas() -> None:
    if Draft202012Validator is None:
        ERRORS.append("jsonschema is required")
        return
    for path in sorted(SCHEMA_FILES):
        schema = parse_json(path)
        if not isinstance(schema, dict):
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except Exception as exc:  # noqa: BLE001
            ERRORS.append(f"{path} is not a valid JSON Schema: {exc}")
            continue
        check(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema",
              f"{path} must use JSON Schema Draft 2020-12")
        schema_id = schema.get("$id", "")
        check(isinstance(schema_id, str) and "docs/" not in schema_id,
              f"{path} $id must not point to docs/")
        if path == "references/dataset-schema.json":
            required = set(schema.get("required", []))
            check({"case_id", "dataset_id", "grading", "source_refs", "quality_status"}.issubset(required),
                  "dataset schema is missing core required fields")
        if path == "references/dataset-manifest-schema.json":
            required = set(schema.get("required", []))
            check({"dataset_id", "version", "case_count", "quality_status"}.issubset(required),
                  "manifest schema is missing core required fields")
        if path == "references/coverage-matrix.schema.json":
            check("coverage_items" in schema.get("properties", {}),
                  "coverage schema must require coverage_items")


def validate_quality_standard() -> None:
    if yaml is None:
        ERRORS.append("PyYAML is required")
        return
    try:
        config = yaml.safe_load(read("references/quality-standard.yaml"))
    except Exception as exc:  # noqa: BLE001
        ERRORS.append(f"quality-standard.yaml is invalid: {exc}")
        return
    standard = config.get("standard", {}) if isinstance(config, dict) else {}
    check(standard.get("id") == "evaluation-dataset-builder", "quality standard id is invalid")
    check(standard.get("version") == "3.0.0", "quality standard version must be 3.0.0")
    check(standard.get("status") == "methodology_standard", "quality standard status is invalid")
    check(set(standard.get("targets", [])) == {"agent", "skill", "agent_with_skill"},
          "quality standard targets are incomplete")
    check(set(standard.get("purposes", [])) == {"capability", "regression", "both"},
          "quality standard purposes are incomplete")
    composite = config.get("composite", {})
    check(composite.get("enabled_by_default") is False, "unvalidated composite score must be disabled")
    check(composite.get("status") == "NOT_VALIDATED", "composite status must be NOT_VALIDATED")
    check(composite.get("value") is None and composite.get("weights") is None,
          "composite value and weights must be null")
    gates = set(config.get("critical_gates", []))
    check({"G01_source_provenance", "G02_construct_alignment", "G03_task_solvability",
           "G04_ground_truth_validity", "G05_rubric_validity", "G06_safety_authorization",
           "G07_integrity_leakage"}.issubset(gates), "critical gates are incomplete")
    check("G08_runtime_auditability" not in gates,
          "G08 belongs to runtime evaluation and is not part of the core skill")


def main() -> int:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    check(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", version) is not None,
          "VERSION must be semantic x.y.z")
    check(SKILL_DIR.is_dir(), "skill directory is missing")
    if not SKILL_DIR.is_dir():
        return report()
    actual = {item.relative_to(SKILL_DIR).as_posix() for item in SKILL_DIR.rglob("*") if item.is_file()}
    check(actual == EXPECTED_FILES,
          "skill files differ from the approved set; missing: " +
          ", ".join(sorted(EXPECTED_FILES - actual)) + "; extra: " + ", ".join(sorted(actual - EXPECTED_FILES)))
    check((ROOT / "README.md").is_file(), "README.md is missing")
    check(not (SKILL_DIR / "README.md").exists(), "README.md must not be inside the skill")
    check(not (ROOT / "SKILL.md").exists(), "SKILL.md must be inside the skill directory")

    skill = read("SKILL.md")
    check(len(skill.splitlines()) <= 500, "SKILL.md must be <=500 lines")
    validate_frontmatter(skill, version)
    refs = set(re.findall(r"references/[A-Za-z0-9._-]+", skill))
    check(refs == REFERENCE_FILES,
          "SKILL.md must reference every approved reference exactly once; missing: " +
          ", ".join(sorted(REFERENCE_FILES - refs)) + "; extra: " + ", ".join(sorted(refs - REFERENCE_FILES)))
    for path in REFERENCE_FILES:
        check((SKILL_DIR / path).is_file(), f"missing reference: {path}")

    validate_text_boundaries()
    validate_schemas()
    validate_quality_standard()
    return report()


def report() -> int:
    if ERRORS:
        print("Validation failed:")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print("Validation passed: package, English-only text, references, schemas, and quality standard.")
    print("Static validation does not prove business correctness or host compatibility.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
