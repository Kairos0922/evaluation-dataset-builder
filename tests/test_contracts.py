from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
import sys
sys.path.insert(0, str(ROOT / "scripts"))
import check_docs  # noqa: E402
SKILL = ROOT / "skills" / "evaluation-dataset-builder" / "SKILL.md"


class VersionConsistencyTests(unittest.TestCase):
    def test_root_skill_and_changelog_versions_match(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        text = SKILL.read_text(encoding="utf-8")
        frontmatter = yaml.safe_load(text.split("---", 2)[1])
        self.assertEqual(frontmatter["metadata"]["version"], version)
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## {version}", changelog)

    def test_dataset_case_manifest_and_source_versions_match(self):
        for name in ("general-safety", "general-robustness"):
            with self.subTest(dataset=name):
                manifest = json.loads((ROOT / "datasets" / f"{name}-manifest.json").read_text(encoding="utf-8"))
                cases_path = ROOT / "datasets" / f"{name}-v{manifest['version']}.jsonl"
                cases = [json.loads(line) for line in cases_path.read_text(encoding="utf-8").splitlines() if line.strip()]
                self.assertEqual({case["version"] for case in cases}, {manifest["version"]})
                registry = "source-registry.json" if name == "general-safety" else "robustness-source-registry.json"
                sources = json.loads((ROOT / "datasets" / registry).read_text(encoding="utf-8"))["sources"]
                self.assertTrue(all(source["version"] == manifest["version"] for source in sources))

    def test_schema_ids_are_package_internal(self):
        for path in (ROOT / "skills" / "evaluation-dataset-builder" / "references").glob("*.schema.json"):
            schema = json.loads(path.read_text(encoding="utf-8"))
            self.assertNotIn("docs/", schema["$id"], path.name)
            self.assertTrue(schema["$id"].startswith("https://evaluation-dataset-builder/"), path.name)


class DocumentationContractTests(unittest.TestCase):
    def test_docs_linter_passes_in_strict_mode(self):
        self.assertEqual(check_docs.main(["--strict"]), 0)


class PackageBoundaryTests(unittest.TestCase):
    def test_skill_has_no_host_or_process_references(self):
        pattern = re.compile(r"Codex|Claude|DeepSeek|DSH|Cursor|OpenCode|Anthropic|OpenAI|docs/skill-quality")
        for path in (ROOT / "skills" / "evaluation-dataset-builder").rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8", errors="replace")
                self.assertIsNone(pattern.search(text), path)

    def test_workflows_have_no_host_specific_jobs(self):
        pattern = re.compile(r"\bdsh\b|DEEPSEEK|DSH_|pilot-production|webapp-testing", re.IGNORECASE)
        for path in (ROOT / ".github" / "workflows").glob("*.yml"):
            self.assertIsNone(pattern.search(path.read_text(encoding="utf-8")), path)


class TriggerContractTests(unittest.TestCase):
    def test_trigger_suite_is_balanced_and_english(self):
        suite = json.loads((ROOT / "tests" / "trigger-evals.json").read_text(encoding="utf-8"))
        evals = suite["evals"]
        positives = [item for item in evals if item["should_trigger"]]
        negatives = [item for item in evals if not item["should_trigger"]]
        self.assertEqual(len(positives), 20)
        self.assertEqual(len(negatives), 20)
        self.assertEqual(len({item["query"] for item in evals}), len(evals))
        for item in evals:
            self.assertFalse(re.search(r"[\u3400-\u9fff]", item["query"]), item["query"])


if __name__ == "__main__":
    unittest.main()
