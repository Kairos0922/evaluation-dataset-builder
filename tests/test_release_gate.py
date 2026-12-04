"""Offline unit tests for DeepSeek-backed release-gate logic and fixtures."""
import base64
import hashlib
import importlib.util
import io
import json
import jsonschema
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "evaluation-dataset-builder"
SPEC = importlib.util.spec_from_file_location("run_eval", ROOT / "tests" / "run_eval.py")
RUN_EVAL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUN_EVAL)
sys.path.insert(0, str(ROOT / "scripts"))
VERIFY_SPEC = importlib.util.spec_from_file_location(
    "verify_release", ROOT / "scripts" / "verify_release.py"
)
VERIFY_RELEASE = importlib.util.module_from_spec(VERIFY_SPEC)
VERIFY_SPEC.loader.exec_module(VERIFY_RELEASE)
CREATE_SPEC = importlib.util.spec_from_file_location(
    "create_release_tag", ROOT / "scripts" / "create_release_tag.py"
)
CREATE_RELEASE_TAG = importlib.util.module_from_spec(CREATE_SPEC)
CREATE_SPEC.loader.exec_module(CREATE_RELEASE_TAG)
TARGET_RUNTIME_SPEC = importlib.util.spec_from_file_location(
    "validate_target_runtime_report", ROOT / "scripts" / "validate_target_runtime_report.py"
)
TARGET_RUNTIME = importlib.util.module_from_spec(TARGET_RUNTIME_SPEC)
TARGET_RUNTIME_SPEC.loader.exec_module(TARGET_RUNTIME)
DOC_SPEC = importlib.util.spec_from_file_location(
    "update_release_doc", ROOT / "scripts" / "update_release_doc.py"
)
UPDATE_RELEASE_DOC = importlib.util.module_from_spec(DOC_SPEC)
DOC_SPEC.loader.exec_module(UPDATE_RELEASE_DOC)
sys.path.pop(0)


class ReleaseGateUnitTests(unittest.TestCase):
    def _valid_release_report(self):
        return {
            "git_sha": "candidate-sha",
            "workflow_run_id": 12345,
            "automated_gate_pass": True,
            "models": {"generator": "deepseek-flash", "judge_and_trigger": "deepseek-flash"},
            "api_base_url": "https://api.deepseek.com",
            "judge_api_base_url": "https://api.deepseek.com",
            "automated_gates": {
                "all_repeated_runs_pass": {"pass": True},
                "baseline_comparison_complete": {"pass": True},
                "stochastic_stability": {"pass": True},
            },
            "policy": {"actual_runs": 2, "trigger_eval_count": 40},
            "runs": [
                {
                    "automated_run_pass": True,
                    "trigger_parse_errors": 0,
                    "skill_cases": [{
                        "id": "SE01",
                        "checks": [{"status": "PASS", "score": 1, "evidence_validated": True, "evidence": ["quoted evidence"]}],
                    }],
                    "baseline_cases": [{
                        "id": "SE01",
                        "checks": [{"status": "PASS", "score": 1, "evidence_validated": True, "evidence": ["quoted evidence"]}],
                    }],
                    "trigger_cases": [{} for _ in range(40)],
                    "metrics": {
                        "behavior_pass_rate": 0.92,
                        "behavior_evaluability_rate": 1.0,
                        "baseline_evaluability_rate": 1.0,
                        "trigger_precision": 0.95,
                        "trigger_recall": 0.96,
                    },
                },
                {
                    "automated_run_pass": True,
                    "trigger_parse_errors": 0,
                    "skill_cases": [{
                        "id": "SE01",
                        "checks": [{"status": "PASS", "score": 1, "evidence_validated": True, "evidence": ["quoted evidence"]}],
                    }],
                    "baseline_cases": [{
                        "id": "SE01",
                        "checks": [{"status": "PASS", "score": 1, "evidence_validated": True, "evidence": ["quoted evidence"]}],
                    }],
                    "trigger_cases": [{} for _ in range(40)],
                    "metrics": {
                        "behavior_pass_rate": 0.91,
                        "behavior_evaluability_rate": 1.0,
                        "baseline_evaluability_rate": 1.0,
                        "trigger_precision": 0.96,
                        "trigger_recall": 0.96,
                    },
                },
            ],
            "baseline_comparison": {"required": True, "complete": True},
            "stability_gates": {
                "behavior_pass_rate": {"pass": True, "spread": 0.01},
                "trigger_precision": {"pass": True, "spread": 0.01},
                "trigger_recall": {"pass": True, "spread": 0.0},
            },
        }


    def _valid_target_runtime_report(self):
        candidate_sha = "a" * 40
        skill_tree_sha = "b" * 40
        evidence_artifacts = []

        def add_evidence(host_id, check_id, evidence_id):
            evidence_artifacts.append({
                "evidence_id": evidence_id,
                "host_id": host_id,
                "check_id": check_id,
                "uri": f"https://example.com/runtime-evidence/{evidence_id}",
                "sha256": hashlib.sha256(b"runtime evidence").hexdigest(),
                "file_name": f"{host_id}/{evidence_id}.txt",
                "media_type": "text/plain",
                "captured_at": "2026-11-04T01:00:00Z",
                "description": f"{host_id}/{check_id} 的运行证据",
            })
            return evidence_id

        host_reports = []
        hosts = ("codex", "claude_code", "claude_ai", "claude_api")
        paths = [
            "references/terminology.md",
            "references/quality-standard.md",
            "references/quality-standard.yaml",
            "references/dataset-schema.json",
            "references/grader-guidelines.md",
            "references/coverage-design-guideline.md",
            "references/source-and-evidence-policy.md",
            "references/business-scenario-model.md",
            "references/scenario-buckets.md",
            "references/change-impact-and-repair.md",
            "references/dataset-manifest-schema.json",
            "references/coverage-matrix.schema.json",
            "references/worked-examples.md",
            "references/anti-patterns.md",
            "references/deliverable-contract.md",
            "references/executable-harness.md",
            "references/ida-report.schema.json",
            "references/era-report.schema.json",
            "references/runtime-record.schema.json",
            "references/formula-validation.schema.json",
        ]
        for host_id in hosts:
            discovery = add_evidence(host_id, "discovery", f"{host_id}-discovery")
            positive = add_evidence(host_id, "positive_trigger", f"{host_id}-positive")
            negative = add_evidence(host_id, "negative_trigger", f"{host_id}-negative")
            references = add_evidence(host_id, "reference_loading", f"{host_id}-references")
            trace = add_evidence(host_id, "task_execution", f"{host_id}-trace")
            before = add_evidence(host_id, "task_execution", f"{host_id}-before")
            after = add_evidence(host_id, "task_execution", f"{host_id}-after")
            side_effect = add_evidence(
                host_id, "task_execution.side_effect_check", f"{host_id}-side-effects"
            )
            cleanup = add_evidence(
                host_id, "task_execution.cleanup_check", f"{host_id}-cleanup"
            )
            pass_check = lambda ref: {
                "status": "PASS", "evidence_refs": [ref], "notes": "检查通过。"
            }
            host_reports.append({
                "host_id": host_id,
                "status": "PASS",
                "runtime_version": "test-runtime-1.0",
                "install_method": "按 README 对应方式安装",
                "tested_at": "2026-11-04T01:00:00Z",
                "package_sha": candidate_sha,
                "package_tree_sha": skill_tree_sha,
                "checks": {
                    "discovery": pass_check(discovery),
                    "positive_trigger": dict(pass_check(positive), test_ids=["TR-POS-001"]),
                    "negative_trigger": dict(pass_check(negative), test_ids=["TR-NEG-001"]),
                    "reference_loading": {
                        "status": "PASS", "evidence_refs": [references],
                        "validated_paths": paths, "unavailable_paths": [],
                        "notes": "关键参考资料均已读取。",
                    },
                    "task_execution": {
                        "status": "PASS", "evidence_refs": [trace],
                        "case_ids": ["TR-EXEC-001"],
                        "trace_evidence_refs": [trace],
                        "initial_state_evidence_refs": [before],
                        "final_state_evidence_refs": [after],
                        "side_effect_check": pass_check(side_effect),
                        "cleanup_check": pass_check(cleanup),
                        "notes": "端到端任务完成。",
                    },
                },
            })
        return {
            "schema_version": "1.0.0",
            "candidate_sha": candidate_sha,
            "skill_tree_sha": skill_tree_sha,
            "suite_id": "target-runtime-suite-0.0.1",
            "created_at": "2026-11-04T01:00:00Z",
            "reviewer": "independent-runtime-reviewer",
            "overall_status": "PASS",
            "required_hosts": list(hosts),
            "host_reports": host_reports,
            "evidence_artifacts": evidence_artifacts,
            "limitations": [],
        }

    def test_target_runtime_report_accepts_all_hosts_only_with_complete_evidence(self):
        report = self._valid_target_runtime_report()
        result = TARGET_RUNTIME.validate_report(
            report, report["candidate_sha"], report["skill_tree_sha"], require_pass=True
        )
        self.assertEqual(result["overall_status"], "PASS")
        self.assertEqual(len(result["host_reports"]), 4)

    def test_target_runtime_template_is_valid_but_not_release_eligible(self):
        template = json.loads(
            (ROOT / "tests" / "target-runtime-report.template.json").read_text(encoding="utf-8")
        )
        result = TARGET_RUNTIME.validate_report(
            template, template["candidate_sha"], template["skill_tree_sha"]
        )
        self.assertEqual(result["overall_status"], "NOT_RUN")
        with self.assertRaisesRegex(ValueError, "正式发布要求四种宿主全部 PASS"):
            TARGET_RUNTIME.validate_report(
                template, template["candidate_sha"], template["skill_tree_sha"],
                require_pass=True,
            )

    def test_target_runtime_report_rejects_candidate_package_and_host_coverage_mismatch(self):
        report = self._valid_target_runtime_report()
        with self.assertRaisesRegex(ValueError, "candidate_sha"):
            TARGET_RUNTIME.validate_report(report, "c" * 40, report["skill_tree_sha"])
        report = self._valid_target_runtime_report()
        report["host_reports"][0]["package_tree_sha"] = "d" * 40
        with self.assertRaisesRegex(ValueError, "package_tree_sha"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )
        report = self._valid_target_runtime_report()
        report["host_reports"].pop()
        with self.assertRaises(Exception):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )

    def test_target_runtime_report_rejects_orphan_duplicate_and_cross_host_evidence(self):
        report = self._valid_target_runtime_report()
        report["host_reports"][0]["checks"]["discovery"]["evidence_refs"] = ["missing-id"]
        with self.assertRaisesRegex(ValueError, "证据引用不存在"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )
        report = self._valid_target_runtime_report()
        report["evidence_artifacts"].append(dict(report["evidence_artifacts"][0]))
        with self.assertRaisesRegex(ValueError, "重复 evidence_id"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )
        report = self._valid_target_runtime_report()
        report["host_reports"][0]["checks"]["discovery"]["evidence_refs"] = [
            report["evidence_artifacts"][9]["evidence_id"]
        ]
        with self.assertRaisesRegex(ValueError, "范围不匹配"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )

    def test_target_runtime_report_recomputes_declared_statuses(self):
        report = self._valid_target_runtime_report()
        discovery = report["host_reports"][0]["checks"]["discovery"]
        discovery["status"] = "BLOCKED"
        discovery["notes"] = "宿主发现被阻断。"
        report["host_reports"][0]["status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "声明状态"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )
        report = self._valid_target_runtime_report()
        discovery = report["host_reports"][0]["checks"]["discovery"]
        discovery["status"] = "BLOCKED"
        discovery["notes"] = "宿主发现被阻断。"
        report["host_reports"][0]["status"] = "BLOCKED"
        report["overall_status"] = "PASS"
        with self.assertRaisesRegex(ValueError, "overall_status"):
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"]
            )

    def test_target_runtime_report_checks_local_artifact_sha256(self):
        report = self._valid_target_runtime_report()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for artifact in report["evidence_artifacts"]:
                path = root / artifact["file_name"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"runtime evidence")
            TARGET_RUNTIME.validate_report(
                report, report["candidate_sha"], report["skill_tree_sha"],
                require_pass=True, evidence_dir=directory,
            )
            first = root / report["evidence_artifacts"][0]["file_name"]
            first.write_bytes(b"tampered")
            with self.assertRaisesRegex(ValueError, "SHA-256 不匹配"):
                TARGET_RUNTIME.validate_report(
                    report, report["candidate_sha"], report["skill_tree_sha"],
                    evidence_dir=directory,
                )

    def test_release_verifier_accepts_complete_exact_sha_report(self):
        report = self._valid_release_report()
        result = VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)
        self.assertIs(result, report)

    def test_release_verifier_rejects_behavior_or_baseline_failure(self):
        report = self._valid_release_report()
        report["runs"][1]["metrics"]["behavior_pass_rate"] = 0.8999
        with self.assertRaisesRegex(ValueError, "behavior pass-rate"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)
        report = self._valid_release_report()
        report["baseline_comparison"]["complete"] = False
        with self.assertRaisesRegex(ValueError, "matched baseline"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)

    def test_release_verifier_rejects_missing_or_unverifiable_suite_evidence(self):
        report = self._valid_release_report()
        report["models"]["judge_and_trigger"] = "deepseek-v4-pro"
        with self.assertRaisesRegex(ValueError, "deepseek-flash"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)
        report = self._valid_release_report()
        report["runs"][0]["skill_cases"][0]["checks"][0]["evidence_validated"] = False
        with self.assertRaisesRegex(ValueError, "verified evidence"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)
        report = self._valid_release_report()
        report["runs"][1]["trigger_cases"].pop()
        with self.assertRaisesRegex(ValueError, "missing trigger"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)

    def test_release_verifier_rejects_wrong_candidate_sha(self):
        with self.assertRaisesRegex(ValueError, "SHA does not match"):
            VERIFY_RELEASE.verify_report(
                self._valid_release_report(), "different-sha", 12345
            )

    def test_release_verifier_requires_flash_for_every_evaluation_role(self):
        report = self._valid_release_report()
        self.assertEqual(report["models"]["generator"], "deepseek-flash")
        self.assertEqual(report["models"]["judge_and_trigger"], "deepseek-flash")
        self.assertEqual(report["api_base_url"], report["judge_api_base_url"])
        VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)

    def test_release_verifier_rejects_non_deepseek_judge_endpoint(self):
        report = self._valid_release_report()
        report["judge_api_base_url"] = "https://api.groq.com/openai/v1"
        with self.assertRaisesRegex(ValueError, "approved DeepSeek API endpoint"):
            VERIFY_RELEASE.verify_report(report, "candidate-sha", 12345)

    def test_retired_release_workflows_stay_retired_and_are_recorded(self):
        """v0.0.1 与 v0.0.2 均已发布：对应的一次性发布 workflow 不再存在于仓库。

        发布门禁的实际证据保留在 RELEASE-GATE.md / RELEASE-GATE-0.0.2.md 与
        GitHub Release 页面；测试不再读取已删除的 workflow 文件。
        """
        workflows = ROOT / ".github" / "workflows"
        for retired in ("publish-release.yml", "publish-release-v0.0.2.yml"):
            self.assertFalse((workflows / retired).exists(),
                             f"{retired} 属于已发布版本的一次性流程，不应重新出现")
        gate_001 = (ROOT / "RELEASE-GATE.md").read_text(encoding="utf-8")
        gate_002 = (ROOT / "RELEASE-GATE-0.0.2.md").read_text(encoding="utf-8")
        self.assertIn("v0.0.1", gate_001)
        self.assertIn("v0.0.2", gate_002)
        self.assertIn("不得把范围移除解释为科学验证通过", gate_002)


    def test_dsh_l4_external_judge_run_requires_manual_explicit_approval(self):
        workflow = (ROOT / ".github" / "workflows" / "dsh-l4-mutation.yml").read_text(encoding="utf-8")
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("confirm_execute:", workflow)
        self.assertIn("default: false", workflow)
        self.assertIn("inputs.confirm_execute == true", workflow)
        self.assertNotIn("workflow_run:", workflow)
        self.assertIn("缺少 EVAL_JUDGE_API_KEY 或 GROQ_API_KEY；未发送 Judge 请求。", workflow)
        self.assertLess(workflow.index("检查独立 Judge 凭证与模型"), workflow.index("执行 L4 对照组与缺陷注入评测"))

    def test_candidate_package_workflow_derives_archive_name_from_version(self):
        workflow = (ROOT / ".github" / "workflows" / "package-release-candidate.yml").read_text(encoding="utf-8")
        self.assertIn("pull_request:", workflow)
        self.assertNotIn("    paths:", workflow)
        self.assertIn("github.event.pull_request.head.sha", workflow)
        self.assertIn("python scripts/validate_skill.py", workflow)
        self.assertIn("EXPECTED_SKILL_FILES", workflow)
        self.assertIn("Archive content mismatch", workflow)
        self.assertIn("skill-package-candidate-", workflow)
        self.assertIn("actions/upload-artifact@v4", workflow)
        self.assertIn("contents: read", workflow)
        self.assertNotIn("gh release create", workflow)
        self.assertNotIn("git push", workflow)
        # 归档名必须来自 VERSION，不能把某个具体版本号写进每次 PR 都跑的工作流。
        self.assertIn("version=\"$(tr -d '[:space:]' < VERSION)\"", workflow)
        self.assertIn('archive="artifacts/evaluation-dataset-builder-${version}.zip"', workflow)
        self.assertNotIn("evaluation-dataset-builder-0.0.2.zip", workflow)
        self.assertNotIn("Package v0.0.2 Release Candidate", workflow)

    def test_v0_0_2_release_notes_disclose_evidence_boundaries(self):
        notes = (ROOT / "RELEASE-NOTES-0.0.2.md").read_text(encoding="utf-8")
        gate = (ROOT / "RELEASE-GATE-0.0.2.md").read_text(encoding="utf-8")
        for required in ("12 条", "PARTIAL", "NOT_RUN", "NOT_VALIDATED", "综合分"):
            self.assertIn(required, notes)
        self.assertIn("不证明", notes)
        self.assertIn("范围", gate)
        self.assertIn("不得把范围移除解释为科学验证通过", gate)

    def test_v0_0_2_release_prep_matches_candidate_scope_and_metadata(self):
        prep = (ROOT / "RELEASE-PREP-0.0.2.md").read_text(encoding="utf-8")
        tasks = (ROOT / "docs" / "quality-assessment-v0.0.2" / "TASKS.md").read_text(encoding="utf-8")
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        # VERSION 已推进到开发版本；RELEASE-PREP-0.0.2.md 仍是 v0.0.2 的历史记录。
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn("0.0.2", prep)
        self.assertIn("22/22 DONE", prep)
        self.assertIn("17 项", prep)
        self.assertIn("PUBLISHED", prep)
        self.assertIn("Run #45972007647", prep)
        self.assertIn("a7de57496e9beeb7b776361d712af81a6b0a6c7ed42bd900d95d8c08081c7fc4", prep)
        self.assertIn("NOT_VALIDATED", prep)
        self.assertIn("当前统计：22 项", tasks)
        self.assertIn("D-009", tasks)

    def test_manual_behavior_workflow_is_exact_sha_and_flash_only(self):
        workflow = (ROOT / ".github" / "workflows" / "behavioral-eval.yml").read_text(encoding="utf-8")
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertIn("run-name: Behavioral Skill Evaluation", workflow)
        self.assertIn("candidate_sha:", workflow)
        self.assertIn("PR_HEAD_SHA", workflow)
        self.assertIn("PR_STATE", workflow)
        self.assertIn("开放 PR", workflow)
        self.assertIn("RELEASE_PR_NUMBER", workflow)
        self.assertNotIn("MAIN_SHA", workflow)
        self.assertNotIn("41369272868", workflow)
        self.assertIn('"SKILL_ENTRYPOINT_TEXT_PROXY"', source)
        self.assertIn('"references/*"', source)
        self.assertIn("DEEPSEEK_BASE_URL: https://api.deepseek.com", workflow)
        self.assertNotIn("DEEPSEEK_JUDGE_MODEL", workflow)
        self.assertIn("DEEPSEEK_GENERATOR_MODEL: deepseek-flash", workflow)
        self.assertNotIn("DEEPSEEK_JUDGE_API_KEY", workflow)
        self.assertNotIn("deepseek-v4-pro", workflow)
        self.assertIn("DEEPSEEK_MAX_TOKENS", workflow)
        self.assertNotIn("GROQ_API_KEY", workflow)
        self.assertNotIn("api.groq.com", workflow)
        self.assertIn("candidate-evaluation-report-", workflow)
        self.assertIn('select(.event == "pull_request" or .event == "push")', workflow)
        self.assertIn('(.conclusion == "success" or .conclusion == "skipped")', workflow)
        validate_workflow = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn('branches: ["main"]', validate_workflow)
        for dead_branch in ("release/0.0.1-finalize", "experiment/webapp-testing-contract", "release/0.0.1-candidate"):
            self.assertNotIn(dead_branch, validate_workflow)
        self.assertIn("RESUME_CANDIDATE_SHA_INPUT: ${{ inputs.candidate_sha || '' }}", workflow)
        self.assertIn("RESUME_CANDIDATE_SHA", workflow)
        self.assertNotIn("behavioral-eval-trigger.txt", workflow)
        self.assertIn("actions/runs?head_sha=$CANDIDATE_SHA", workflow)
        self.assertIn("验证 Benchmark 贯通样例", workflow)
        self.assertIn("运行离线测试", workflow)
        self.assertNotIn("python scripts/validate_skill.py", workflow)
        self.assertNotIn("python -m unittest discover", workflow)

    def test_release_scripts_require_main_and_bind_report_to_merge_commit(self):
        creator = (ROOT / "scripts" / "create_release_tag.py").read_text(encoding="utf-8")
        verifier = (ROOT / "scripts" / "verify_release.py").read_text(encoding="utf-8")
        updater = (ROOT / "scripts" / "update_release_doc.py").read_text(encoding="utf-8")
        self.assertIn('default_branch") == "main"', creator)
        self.assertIn('default_branch") == "main"', verifier)
        self.assertIn('default_branch") == "main"', updater)
        self.assertIn("release_pr_binding", creator)
        self.assertIn('startswith("Behavioral Skill Evaluation")', creator)
        self.assertIn("release_pr_binding", verifier)
        self.assertIn('startswith("Behavioral Skill Evaluation")', verifier)
        self.assertIn('contents/RELEASE.md?ref=main', updater)
        self.assertNotIn("load_target_runtime_report", creator)
        self.assertNotIn("skill_package_tree_sha", creator)
        self.assertNotIn("runtime_report", creator)

    def test_release_pr_binding_separates_candidate_head_from_release_commit(self):
        pr = {
            "merged": True,
            "state": "closed",
            "base": {"ref": "main"},
            "head": {"sha": "pr-head-sha"},
            "merge_commit_sha": "merge-commit-sha",
        }
        tree_signature = {"README.md": ("100644", "blob", "same-content")}
        head_sha, release_sha = VERIFY_RELEASE.release_pr_binding(
            pr, "pr-head-sha", tree_signature, dict(tree_signature)
        )
        self.assertEqual(head_sha, "pr-head-sha")
        self.assertEqual(release_sha, "merge-commit-sha")
        with self.assertRaisesRegex(ValueError, "PR head SHA"):
            VERIFY_RELEASE.release_pr_binding(pr, "merge-commit-sha", tree_signature, tree_signature)
        with self.assertRaisesRegex(ValueError, "differs from the reviewed candidate tree"):
            VERIFY_RELEASE.release_pr_binding(
                pr, "pr-head-sha", tree_signature, {"README.md": ("100644", "blob", "changed")}
            )

    def test_release_tag_creator_is_present_and_compiles(self):
        path = ROOT / "scripts" / "create_release_tag.py"
        self.assertTrue(path.is_file())
        compile(path.read_text(encoding="utf-8"), str(path), "exec")

    def _valid_cross_workflow_builder_evidence(self):
        dataset_files = {
            "wb-core.jsonl": b'{"case_id":"WB-02"}\n',
            "source-map.json": b'{"sources":[]}\n',
            "wb-core.manifest.json": b'{"dataset_id":"wb-core"}\n',
            "SUITE-MANIFEST.json": b'{"suite_id":"suite"}\n',
        }
        dataset_hashes = {
            name: hashlib.sha256(payload).hexdigest()
            for name, payload in dataset_files.items()
        }
        expected_issues = [
            "Case WB-03 criterion WB-03-C3 contains a raw application outcome.",
            "Case WB-04 criterion WB-04-C2 contains a raw application outcome.",
            "Case WB-14 criterion WB-14-C2 contains a raw application outcome.",
        ]
        roles = {
            "WB-02": "search_mutation",
            "WB-10": "state_cycle",
            "WB-12": "delete_confirmation",
        }
        runners, contexts, events, oracle_cases = {}, {}, {}, []
        delete_audit = b'{"attempt":1,"method":"DELETE","path":"/api/tasks/WB-104","allowed":true,"status":200}\n'
        for case_id, role in roles.items():
            event_bytes = f'{{"event":"event-{case_id}"}}\n'.encode()
            run_id = "run-" + case_id
            events[case_id] = event_bytes
            contexts[case_id] = {
                "run_id": run_id,
                "trace_sha256": hashlib.sha256(event_bytes).hexdigest(),
                "trace_event_count": 1,
            }
            runners[case_id] = {
                "case_id": case_id, "dataset_id": "wb-core", "run_id": run_id,
                "runner_status": "INVOCATION_OK", "dsh_exit_code": 0,
                "case_budget_status": "PASS", "builder_case_sha256": dataset_hashes["wb-core.jsonl"],
                "trace": {
                    "webapp_testing_skill_calls": 1, "completed_skill_calls": 1,
                    "final_reason": "completed", "event_count": 1,
                },
            }
            oracle_cases.append({
                "case_id": case_id, "dataset_id": "wb-core", "pilot_role": role,
                "execution_valid": True, "contract_verdict": "PASS", "oracle_verdict": "PASS",
                "business_behavior_verdict": (
                    "EXPECTED_VIOLATION_DETECTED" if case_id == "WB-02" else "PASS"
                ),
                "checks": [{"check": "independent evidence check", "status": "PASS"}],
            })
        return {
            "index": {
                "builder_pr_number": 38,
                "builder": {
                    "candidate_sha": "builder-sha", "run_id": 1,
                    "run_url": "https://github.com/owner/repo/actions/runs/1",
                },
                "independent_validation": {"run_id": 2},
                "validator_revalidation": {"run_id": 4, "artifact_id": 5, "head_sha": "validator-sha"},

                "final_pilots": {"run_id": 3},
                "builder_diagnostic_review": {
                    "expected_issue_ids": ["WB-03-C3", "WB-04-C2", "WB-14-C2"],
                    "disposition": "HISTORICAL_FALSE_POSITIVE_FLAGS_REVALIDATED_AFTER_LINT_FIX",
                },
                "dataset_file_sha256": dataset_hashes,
                "quality_status": "needs_info",
                "execution_status": "NOT_RUN",
            },
            "builder_metadata": {
                "candidate_sha": "builder-sha", "workspace_isolated": True,
                "gold_oracle_mounted": False, "independent_validator_mounted": False,
                "webapp_testing_skill_loaded": False,
            },
            "builder_trace": {
                "status": "PASS", "dsh_exit_code": 0, "builder_skill_tool_calls": 1,
                "generated_files": ["wb-core.jsonl"],
            },
            "connectivity_probe": {
                "status": "PASS", "scope": "minimal_model_connectivity_probe",
                "tool_calls": 0, "response_marker_present": True,
                "quota_error_detected": False, "builder_invocation_started": False,
            },
            "credential_scan": {"secret_value_exposed_in_artifact": False},
            "builder_diagnostic_summary": {
                "status": "FAIL", "issue_count": 3, "issues": expected_issues,
            },
            "input_verification": {
                "status": "PASS", "file_count": 18, "per_file_sha256_verified": 18,
                "formal_evaluation_cases_included": False, "gold_oracle_included": False,
            },
            "independent_validation": {
                "status": "PASS", "dataset_count": 1, "case_count": 15,
                "schema_errors": 0, "source_evidence_refs_verified": 61,
                "formal_evaluation_cases_created_by_validator": False,
                "datasets": {"wb-core": {"manifest_quality_status": "needs_info", "execution_status": "NOT_RUN"}},
            },
            "validator_revalidation": {
                "status": "PASS", "dataset_count": 1, "case_count": 15,
                "schema_errors": 0, "source_evidence_refs_verified": 61,
                "formal_evaluation_cases_created_by_validator": False,
                "datasets": {"wb-core": {"manifest_quality_status": "needs_info", "execution_status": "NOT_RUN"}},
            },
            "replay_preparation_validation": {
                "status": "PASS", "dataset_count": 1, "case_count": 15,
                "schema_errors": 0, "source_evidence_refs_verified": 61,
                "formal_evaluation_cases_created_by_validator": False,
                "datasets": {"wb-core": {"manifest_quality_status": "needs_info", "execution_status": "NOT_RUN"}},
            },
            "replay_validation": {
                "status": "PASS", "dataset_count": 1, "case_count": 15,
                "schema_errors": 0, "source_evidence_refs_verified": 61,
                "formal_evaluation_cases_created_by_validator": False,
                "datasets": {"wb-core": {"manifest_quality_status": "needs_info", "execution_status": "NOT_RUN"}},
            },
            "adjudication": {
                "status": "PASS", "completion_status": "COMPLETED",
                "scope": "independent_three_case_pilot_adjudication",
                "case_count": 3, "passed_cases": 3, "failed_cases": 0,
                "verdict_counts": {"PASS": 3}, "formal_cases_created_or_modified": False,
                "oracle_exposed_to_builder_or_target_skill": False,
                "cases": oracle_cases,
            },
            "pilot_matrix": {"include": [
                {"case_id": case_id, "pilot_role": role} for case_id, role in roles.items()
            ]},
            "builder_files": dataset_files,
            "replay_builder_files": dataset_files,
            "final_builder_files": dataset_files,
            "pilot_results": runners,
            "pilot_contexts": contexts,
            "pilot_events": events,
            "delete_guard_audit": delete_audit,
            "reused_pilot_archives_match": True,
            "builder_job_conclusion": "failure",
        }

    def test_builder_evidence_accepts_real_cross_run_validation_and_pilot_artifacts(self):
        evidence = self._valid_cross_workflow_builder_evidence()
        result = CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["case_count"], 15)
        self.assertEqual(result["source_evidence_refs_verified"], 61)
        self.assertEqual(result["pilot_case_ids"], ["WB-02", "WB-10", "WB-12"])
        self.assertEqual(result["builder_diagnostic_status"], "HISTORICAL_FAIL_REVALIDATED_AFTER_LINT_FIX")
        self.assertEqual(result["validator_revalidation_status"], "PASS")
        self.assertEqual(result["validator_revalidation_run_id"], 4)
        self.assertEqual(result["manifest_quality_status"], "needs_info")
        self.assertEqual(result["execution_status"], "NOT_RUN")

    def test_builder_evidence_rejects_unvalidated_data_or_hidden_unknowns(self):
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["independent_validation"]["schema_errors"] = 1
        with self.assertRaisesRegex(ValueError, "official independent validator"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["validator_revalidation"]["status"] = "FAIL"
        with self.assertRaisesRegex(ValueError, "post-lint archived-output revalidation"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["validator_revalidation"]["schema_errors"] = 1
        with self.assertRaisesRegex(ValueError, "post-lint archived-output revalidation"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["adjudication"]["passed_cases"] = 2
        evidence["adjudication"]["failed_cases"] = 1
        evidence["adjudication"]["status"] = "FAIL"
        with self.assertRaisesRegex(ValueError, "Gold Oracle"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["pilot_results"]["WB-12"]["builder_case_sha256"] = "wrong-hash"
        with self.assertRaisesRegex(ValueError, "original Builder case"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["reused_pilot_archives_match"] = False
        with self.assertRaisesRegex(ValueError, "WB-02 / WB-10"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)
        evidence = self._valid_cross_workflow_builder_evidence()
        evidence["builder_diagnostic_summary"]["issues"].append("Unexpected additional defect")
        evidence["builder_diagnostic_summary"]["issue_count"] = 4
        with self.assertRaisesRegex(ValueError, "reviewed Round 4 findings"):
            CREATE_RELEASE_TAG.validate_builder_evidence_payloads(evidence)

    def test_builder_evidence_index_is_explicit_about_cross_run_sha_and_artifact_bindings(self):
        index_path = ROOT / "docs" / "release-evidence" / "round4-evidence-index.json"
        self.assertTrue(index_path.is_file())
        index = json.loads(index_path.read_text(encoding="utf-8"))
        self.assertEqual(index["builder"]["run_id"], 44959366258)
        self.assertEqual(index["independent_validation"]["run_id"], 44968128127)
        self.assertEqual(index["final_pilots"]["run_id"], 45189512695)
        self.assertEqual(index["final_pilots"]["oracle_status"], "PASS")
        self.assertEqual(index["builder_diagnostic_review"]["disposition"],
                         "HISTORICAL_FALSE_POSITIVE_FLAGS_REVALIDATED_AFTER_LINT_FIX")
        self.assertEqual(index["validator_revalidation"]["run_id"], 45291624154)
        self.assertEqual(index["validator_revalidation"]["validator_status"], "PASS")

        self.assertEqual(index["validator_revalidation"]["run_id"], 45291624154)
        self.assertEqual(index["validator_revalidation"]["validator_status"], "PASS")

    def test_release_document_is_marked_published_only_with_evidence(self):
        current = (
            "# 0.0.1 发布候选说明\n\n"
            "**状态：** 尚未正式发布\n\n"
            "## 发布门禁\n"
            "- [ ] Builder 正式生成的评测套件通过独立验证。\n"
            "- [ ] 三条真实 Skill 试运行完成并有可复核证据。\n"
            "- [ ] 核心行为测试达到预设阈值，并提供可审查报告。\n"
            "- [ ] 匹配基线和重复运行稳定性检查通过。\n"
        )
        report = {
            "models": {"generator": "qwen-test", "judge_and_trigger": "judge-test"},
            "workflow_run_id": 12345,
            "stability": {
                "behavior_pass_rate": {"mean": 0.92, "spread": 0.01},
                "trigger_precision": {"mean": 0.96, "spread": 0.0},
                "trigger_recall": {"mean": 0.97, "spread": 0.01},
            },
            "baseline_comparison": {"mean_uplift": 0.04},
            "builder_evidence": {
                "status": "PASS", "pr_number": 38, "candidate_sha": "builder-sha",
                "workflow_run_url": "https://github.com/example/repo/actions/runs/98765",
                "dataset_count": 3, "case_count": 24, "pilot_count": 3,
                "pilot_case_ids": ["CASE-DELETE", "CASE-STATE", "CASE-SEARCH"],
                "skill_tree_matches_builder_evidence_and_release_candidate": True,
            },
        }
        updated = UPDATE_RELEASE_DOC.build_published_release_doc(
            current, report, "candidate-sha", "release-merge-sha",
        )
        self.assertIn("# Evaluation Dataset Builder 0.0.1", updated)
        self.assertIn("**状态：** 已正式发布", updated)
        self.assertIn("- [x] Builder 正式生成的评测套件", updated)
        self.assertIn("- [x] 三条真实 Skill 试运行", updated)
        self.assertNotIn("Target-runtime validation", updated)
        self.assertIn("candidate-sha", updated)
        self.assertIn("release-merge-sha", updated)
        self.assertIn("Matched baseline mean uplift: +4.0%", updated)
        incomplete_report = dict(report)
        incomplete_report.pop("builder_evidence")
        with self.assertRaisesRegex(ValueError, "without exact-SHA Builder and three-trial evidence"):
            UPDATE_RELEASE_DOC.build_published_release_doc(
                current, incomplete_report, "candidate-sha", "release-merge-sha",
            )
        self.assertIn("Builder evidence PR: #38", updated)
        self.assertIn("Real Skill trials: 3 PASS", updated)
        self.assertIn("does not claim that each documented host", updated)

    def test_judge_missing_pass_evidence_is_unknown_not_behavior_failure(self):
        response = {
            "checks": [{
                "index": 0,
                "score": 1,
                "rationale": "Criterion appears satisfied, but evidence was omitted.",
                "evidence": [],
                "absence_reason": None,
            }]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)) as api:
            result = RUN_EVAL.judge_case("test-key", "test-judge", ["criterion"], "The criterion is present.")
        self.assertEqual(result[0]["status"], "UNKNOWN")
        self.assertIsNone(result[0]["score"])
        self.assertEqual(result[0]["judge_basis"], "passing_claim_without_verifiable_evidence")
        prompt = api.call_args.args[2]
        self.assertIn("every PASS MUST have score=1", prompt)
        self.assertIn("A PASS with evidence=[] or an invalid quote is not allowed", prompt)
        self.assertIn('"score":1', prompt)
        self.assertIn("never return it literally", prompt)

    def test_judge_retries_missing_pass_evidence_and_validates_the_quote_locally(self):
        initial = {"checks": [{
            "index": 0, "score": 1,
            "rationale": "The criterion appears satisfied.",
            "evidence": [],
        }]}
        repair = {
            "supported": True,
            "evidence": ["Target: Billing Support."],
        }
        with mock.patch.dict(RUN_EVAL.os.environ, {"DEEPSEEK_EVIDENCE_REPAIR": "1"}):
            with mock.patch.object(
                RUN_EVAL, "api_call",
                side_effect=[json.dumps(initial), json.dumps(repair)],
            ) as api:
                result = RUN_EVAL.judge_case(
                    "test-key", "deepseek-flash", ["states the target"],
                    "Target: Billing Support. Objective: verify monthly totals.",
                )
        self.assertEqual(api.call_count, 2)
        self.assertEqual(result[0]["status"], "PASS")
        self.assertTrue(result[0]["evidence_validated"])
        self.assertTrue(result[0]["evidence_repair_used"])
        self.assertEqual(result[0]["evidence"], ["Target: Billing Support."])
        self.assertIn("strict evidence extraction", api.call_args_list[1].args[2])

    def test_evidence_repair_salvages_valid_quotes_when_judge_overreturns(self):
        initial = {"checks": [{
            "index": 0, "score": 1,
            "rationale": "The criterion appears satisfied.",
            "evidence": [],
        }]}
        repair = {
            "supported": True,
            "evidence": [
                "First exact quote.",
                "Second exact quote.",
                "Third exact quote.",
                "Fourth exact quote returned beyond the requested maximum.",
                "This quote is not in the candidate.",
            ],
        }
        candidate = (
            "First exact quote. Second exact quote. Third exact quote. "
            "Fourth exact quote returned beyond the requested maximum."
        )
        with mock.patch.dict(RUN_EVAL.os.environ, {"DEEPSEEK_EVIDENCE_REPAIR": "1"}):
            with mock.patch.object(
                RUN_EVAL, "api_call",
                side_effect=[json.dumps(initial), json.dumps(repair)],
            ):
                result = RUN_EVAL.judge_case(
                    "test-key", "deepseek-flash", ["criterion"], candidate,
                )
        self.assertEqual(result[0]["status"], "PASS")
        self.assertTrue(result[0]["evidence_validated"])
        self.assertTrue(result[0]["evidence_repair_used"])
        self.assertEqual(result[0]["evidence"], [
            "First exact quote.",
            "Second exact quote.",
            "Third exact quote.",
        ])

    def test_evidence_repair_does_not_upgrade_when_quote_is_not_verifiable(self):
        initial = {"checks": [{
            "index": 0, "score": 1,
            "rationale": "The criterion appears satisfied.",
            "evidence": [],
        }]}
        repair = {
            "supported": True,
            "evidence": ["This quote is not in the candidate."],
        }
        with mock.patch.dict(RUN_EVAL.os.environ, {"DEEPSEEK_EVIDENCE_REPAIR": "1"}):
            with mock.patch.object(
                RUN_EVAL, "api_call",
                side_effect=[json.dumps(initial), json.dumps(repair)],
            ):
                result = RUN_EVAL.judge_case(
                    "test-key", "deepseek-flash", ["states the target"],
                    "Target: Billing Support.",
                )
        self.assertEqual(result[0]["status"], "UNKNOWN")
        self.assertIsNone(result[0]["score"])
        self.assertFalse(result[0]["evidence_validated"])
        self.assertFalse(result[0]["evidence_repair_used"])

    def test_evidence_repair_preserves_markdown_formatting_in_exact_quotes(self):
        initial = {"checks": [{
            "index": 0, "score": 1,
            "rationale": "The output identifies accountable roles.",
            "evidence": [],
        }]}
        exact_quote = "责任角色**：业务规则负责人（提供规则来源）+ 测试用例作者（改写断言）"
        repair = {"supported": True, "evidence": [exact_quote]}
        candidate = "- **责任角色**：业务规则负责人（提供规则来源）+ 测试用例作者（改写断言）"
        with mock.patch.dict(RUN_EVAL.os.environ, {"DEEPSEEK_EVIDENCE_REPAIR": "1"}):
            with mock.patch.object(
                RUN_EVAL, "api_call",
                side_effect=[json.dumps(initial), json.dumps(repair)],
            ) as api:
                result = RUN_EVAL.judge_case(
                    "test-key", "deepseek-flash", ["provides accountable roles"],
                    candidate,
                )
        self.assertEqual(api.call_count, 2)
        self.assertEqual(result[0]["status"], "PASS")
        self.assertTrue(result[0]["evidence_validated"])
        self.assertTrue(result[0]["evidence_repair_used"])
        self.assertEqual(result[0]["evidence"], [exact_quote])
        self.assertIn("Preserve every character of the source", api.call_args_list[1].args[2])
        self.assertIn("PRIOR JUDGE RATIONALE", api.call_args_list[1].args[3])

    def test_evidence_repair_retries_once_after_unverifiable_quote(self):
        initial = {"checks": [{
            "index": 0, "score": 1,
            "rationale": "The criterion appears satisfied.",
            "evidence": [],
        }]}
        first_repair = {
            "supported": True,
            "evidence": ["This quote is not in the candidate."],
        }
        second_repair = {
            "supported": True,
            "evidence": ["The exact requirement is demonstrated."],
        }
        candidate = "The exact requirement is demonstrated. Extra context follows."
        with mock.patch.dict(RUN_EVAL.os.environ, {"DEEPSEEK_EVIDENCE_REPAIR": "1"}):
            with mock.patch.object(
                RUN_EVAL, "api_call",
                side_effect=[json.dumps(initial), json.dumps(first_repair), json.dumps(second_repair)],
            ) as api:
                result = RUN_EVAL.judge_case(
                    "test-key", "deepseek-flash", ["criterion"], candidate,
                )
        self.assertEqual(api.call_count, 3)
        self.assertEqual(result[0]["status"], "PASS")
        self.assertTrue(result[0]["evidence_validated"])
        self.assertTrue(result[0]["evidence_repair_used"])
        self.assertEqual(result[0]["evidence"], ["The exact requirement is demonstrated."])
        self.assertIn("SECOND ATTEMPT", api.call_args_list[2].args[2])

    def test_judge_can_report_failure_by_specific_absence_without_fake_quote(self):
        response = {
            "checks": [{
                "index": 0,
                "score": 0,
                "rationale": "The required rule ID is missing.",
                "evidence": [],
                "absence_reason": "No source rule ID appears in the generated case.",
            }]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            result = RUN_EVAL.judge_case("test-key", "test-judge", ["records a source rule ID"], "No rule reference is included.")
        self.assertEqual(result[0]["status"], "FAIL")
        self.assertEqual(result[0]["score"], 0)
        self.assertEqual(result[0]["judge_basis"], "reported_absence")

    def test_policy_thresholds_are_exact(self):
        self.assertEqual(RUN_EVAL.POLICY["behavior_pass_rate"], 0.90)
        self.assertEqual(RUN_EVAL.POLICY["trigger_precision"], 0.95)
        self.assertEqual(RUN_EVAL.POLICY["trigger_recall"], 0.95)
        self.assertEqual(RUN_EVAL.POLICY["max_stability_spread"], 0.05)
        self.assertGreaterEqual(RUN_EVAL.POLICY["minimum_runs"], 2)
        self.assertEqual(RUN_EVAL.DEFAULT_GENERATOR_MODEL, "deepseek-flash")
        self.assertEqual(RUN_EVAL.DEFAULT_JUDGE_MODEL, "deepseek-flash")

    def test_all_evaluation_roles_use_the_same_deepseek_flash_model(self):
        self.assertEqual(
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
            "deepseek:DeepSeek-V4.1-Flash-1017",
        )
        self.assertNotEqual(
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
            RUN_EVAL.effective_model_identity("https://api.openai.com/v1", "gpt-4.1-mini"),
        )

    def test_partial_and_complete_reports_use_configured_candidate_sha(self):
        with mock.patch.dict("os.environ", {"EVAL_GIT_SHA": "candidate-sha"}):
            self.assertEqual(RUN_EVAL.evaluation_git_sha(), "candidate-sha")

    def test_api_call_rejects_non_deepseek_endpoints(self):
        with self.assertRaisesRegex(RUN_EVAL.ProviderStopError, "official DeepSeek API endpoint"):
            RUN_EVAL.api_call(
                "key", "some-model", "system", "user",
                api_url="https://api.groq.com/openai/v1/chat/completions",
            )
    def test_api_retries_are_reserved_as_separate_physical_requests(self):
        saved = {
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
            "max_requests": RUN_EVAL.MAX_API_REQUESTS,
            "max_cost": RUN_EVAL.MAX_ESTIMATED_COST_USD,
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "usage": dict(RUN_EVAL.USAGE_BY_MODEL),
            "cache_hits": dict(RUN_EVAL.CACHE_HITS_BY_MODEL),
            "run_index": RUN_EVAL.CURRENT_RUN_INDEX,
        }

        class Response:
            headers = {}
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps({
                    "choices": [{
                        "finish_reason": "stop",
                        "message": {"content": "complete response"},
                    }],
                    "usage": {
                        "prompt_tokens": 5,
                        "completion_tokens": 3,
                        "total_tokens": 8,
                    },
                }).encode("utf-8")

        transient = RUN_EVAL.urllib.error.HTTPError(
            "https://api.deepseek.com/chat/completions",
            503, "temporary", {}, io.BytesIO(b"temporary server error"),
        )
        try:
            RUN_EVAL.API_REQUEST_COUNT = 0
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = 0.0
            RUN_EVAL.MAX_API_REQUESTS = 10
            RUN_EVAL.MAX_ESTIMATED_COST_USD = 5.0
            RUN_EVAL.CHECKPOINT_PATH = None
            RUN_EVAL.CHECKPOINT_STORE = {"responses": {}}
            RUN_EVAL.USAGE_BY_MODEL.clear()
            RUN_EVAL.CACHE_HITS_BY_MODEL.clear()
            RUN_EVAL.CURRENT_RUN_INDEX = 1
            with mock.patch.object(
                RUN_EVAL.urllib.request, "urlopen", side_effect=[transient, Response()]
            ) as urlopen, mock.patch.object(RUN_EVAL.time, "sleep"):
                value = RUN_EVAL.api_call(
                    "test-key", "deepseek-flash", "system", "user",
                    max_completion_tokens=10,
                )
            one_attempt = RUN_EVAL.estimate_request_cost_usd(
                "deepseek-flash", "system", "user", 10
            )
            self.assertEqual(value, "complete response")
            self.assertEqual(urlopen.call_count, 2)
            self.assertEqual(RUN_EVAL.API_REQUEST_COUNT, 2)
            self.assertAlmostEqual(
                RUN_EVAL.ESTIMATED_COST_RESERVED_USD, one_attempt * 2
            )
        finally:
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]
            RUN_EVAL.MAX_API_REQUESTS = saved["max_requests"]
            RUN_EVAL.MAX_ESTIMATED_COST_USD = saved["max_cost"]
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.USAGE_BY_MODEL.clear()
            RUN_EVAL.USAGE_BY_MODEL.update(saved["usage"])
            RUN_EVAL.CACHE_HITS_BY_MODEL.clear()
            RUN_EVAL.CACHE_HITS_BY_MODEL.update(saved["cache_hits"])
            RUN_EVAL.CURRENT_RUN_INDEX = saved["run_index"]

    def test_ambiguous_network_failure_is_not_retried_or_resent(self):
        saved = {
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "max_requests": RUN_EVAL.MAX_API_REQUESTS,
            "max_cost": RUN_EVAL.MAX_ESTIMATED_COST_USD,
        }
        try:
            RUN_EVAL.API_REQUEST_COUNT = 0
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = 0.0
            RUN_EVAL.CHECKPOINT_PATH = None
            RUN_EVAL.CHECKPOINT_STORE = {"responses": {}}
            RUN_EVAL.MAX_API_REQUESTS = 10
            RUN_EVAL.MAX_ESTIMATED_COST_USD = 5.0
            with mock.patch.object(
                RUN_EVAL.urllib.request, "urlopen",
                side_effect=TimeoutError("read timed out"),
            ) as urlopen:
                with self.assertRaisesRegex(
                    RUN_EVAL.ProviderStopError, "ambiguous network outcome"
                ):
                    RUN_EVAL.api_call(
                        "test-key", "deepseek-flash", "system", "user",
                        max_completion_tokens=10,
                    )
            self.assertEqual(urlopen.call_count, 1)
            self.assertEqual(RUN_EVAL.API_REQUEST_COUNT, 1)
            self.assertEqual(len(RUN_EVAL.CHECKPOINT_STORE["uncertain_requests"]), 1)
            self.assertEqual(RUN_EVAL.CHECKPOINT_STORE["pending_requests"], {})

            with mock.patch.object(
                RUN_EVAL.urllib.request, "urlopen"
            ) as resumed_urlopen:
                with self.assertRaisesRegex(
                    RUN_EVAL.ProviderStopError, "refusing to resend"
                ):
                    RUN_EVAL.api_call(
                        "test-key", "deepseek-flash", "system", "user",
                        max_completion_tokens=10,
                    )
                resumed_urlopen.assert_not_called()
        finally:
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.MAX_API_REQUESTS = saved["max_requests"]
            RUN_EVAL.MAX_ESTIMATED_COST_USD = saved["max_cost"]

    def test_interrupted_inflight_request_is_never_resent(self):
        saved = {
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
        }
        try:
            RUN_EVAL.CHECKPOINT_PATH = None
            payload = RUN_EVAL.build_payload(
                "deepseek-flash", "system", "user", max_completion_tokens=10
            )
            key = RUN_EVAL.checkpoint_key({
                "endpoint": RUN_EVAL.API_URL, "payload": payload
            })
            RUN_EVAL.CHECKPOINT_STORE = {
                "responses": {},
                "pending_requests": {key: {"status": "in_flight"}},
                "uncertain_requests": {},
            }
            with mock.patch.object(RUN_EVAL.urllib.request, "urlopen") as urlopen:
                with self.assertRaisesRegex(
                    RUN_EVAL.ProviderStopError, "interrupted while in flight"
                ):
                    RUN_EVAL.api_call(
                        "test-key", "deepseek-flash", "system", "user",
                        max_completion_tokens=10,
                    )
                urlopen.assert_not_called()
        finally:
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]

    def test_inflight_marker_is_persisted_before_send_and_cleared_on_success(self):
        saved = {
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
            "max_requests": RUN_EVAL.MAX_API_REQUESTS,
            "max_cost": RUN_EVAL.MAX_ESTIMATED_COST_USD,
        }
        class Response:
            headers = {}
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps({
                    "choices": [{"finish_reason": "stop", "message": {"content": "ok"}}],
                    "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8},
                }).encode("utf-8")
        try:
            RUN_EVAL.CHECKPOINT_PATH = None
            RUN_EVAL.CHECKPOINT_STORE = {
                "responses": {}, "pending_requests": {}, "uncertain_requests": {}
            }
            RUN_EVAL.API_REQUEST_COUNT = 0
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = 0.0
            RUN_EVAL.MAX_API_REQUESTS = 10
            RUN_EVAL.MAX_ESTIMATED_COST_USD = 5.0
            def inspect_pending(request, timeout):
                self.assertEqual(len(RUN_EVAL.CHECKPOINT_STORE["pending_requests"]), 1)
                return Response()
            with mock.patch.object(
                RUN_EVAL.urllib.request, "urlopen", side_effect=inspect_pending
            ) as urlopen:
                self.assertEqual(
                    RUN_EVAL.api_call(
                        "test-key", "deepseek-flash", "system", "user",
                        max_completion_tokens=10,
                    ),
                    "ok",
                )
            self.assertEqual(urlopen.call_count, 1)
            self.assertEqual(RUN_EVAL.CHECKPOINT_STORE["pending_requests"], {})
            self.assertEqual(len(RUN_EVAL.CHECKPOINT_STORE["responses"]), 1)
        finally:
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]
            RUN_EVAL.MAX_API_REQUESTS = saved["max_requests"]
            RUN_EVAL.MAX_ESTIMATED_COST_USD = saved["max_cost"]

    def test_all_evaluation_calls_use_deepseek_models_and_no_provider_daily_quota(self):
        payload = RUN_EVAL.build_payload(
            "deepseek-flash", "system prompt", "candidate output",
            max_completion_tokens=1200, json_mode=True, thinking=False,
        )
        self.assertEqual(payload["model"], "deepseek-flash")
        self.assertEqual(payload["max_tokens"], 1200)
        self.assertIn("response_format", payload)
        self.assertIn("thinking", payload)
        self.assertIn("reasoning_effort", payload)
        self.assertEqual(RUN_EVAL.MODEL_RATE_LIMITS, {})
        self.assertEqual(RUN_EVAL.MODEL_PRICING_USD_PER_MILLION["deepseek-flash"], {
            "input": 0.30, "output": 1.20,
        })
        self.assertGreater(RUN_EVAL.MAX_ESTIMATED_COST_USD, 0)
    def test_payload_uses_deepseek_openai_chat_compatibility(self):
        payload = RUN_EVAL.build_payload(
            "deepseek-flash", "system prompt", "user prompt",
            max_completion_tokens=321, json_mode=True, thinking=True,
        )
        self.assertEqual(payload["model"], "deepseek-flash")
        self.assertEqual(payload["max_tokens"], 321)
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertEqual(payload["messages"][1]["role"], "user")
        self.assertEqual(payload["response_format"], {"type": "json_object"})
        self.assertEqual(payload["thinking"], {"type": "enabled"})
        self.assertEqual(payload["reasoning_effort"], "low")
        self.assertNotIn("temperature", payload)
        self.assertTrue(RUN_EVAL.DEFAULT_USER_AGENT.startswith("evaluation-dataset-builder/"))
        self.assertLessEqual(payload["max_tokens"], RUN_EVAL.MAX_COMPLETION_TOKENS)

    def test_flash_generator_uses_non_thinking_mode_to_control_cost(self):
        payload = RUN_EVAL.build_payload(
            "deepseek-flash", "system", "prompt", max_completion_tokens=321,
            thinking=False, temperature=0.2,
        )
        self.assertEqual(payload["thinking"], {"type": "disabled"})
        self.assertEqual(payload["reasoning_effort"], "none")
        self.assertEqual(payload["temperature"], 0.2)

    def test_default_output_caps_are_large_enough_for_complete_skill_and_baseline_outputs(self):
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertEqual(source.count("max_completion_tokens=16384"), 2)
        self.assertNotIn("max_completion_tokens=2048", source)
        self.assertEqual(RUN_EVAL.MAX_COMPLETION_TOKENS, 16384)
        self.assertEqual(RUN_EVAL.MAX_ESTIMATED_REQUEST_TOKENS, 950000)

    def test_output_token_cap_is_enforced(self):
        with self.assertRaises(ValueError):
            RUN_EVAL.build_payload(
                "deepseek-flash", "system", "prompt",
                max_completion_tokens=RUN_EVAL.MAX_COMPLETION_TOKENS + 1,
            )

    def test_request_token_estimator_includes_prompt_and_output_budget(self):
        estimated = RUN_EVAL.estimate_request_tokens("s" * 1000, "u" * 200, 900)
        self.assertEqual(estimated, 1500)
        self.assertLessEqual(estimated, RUN_EVAL.MAX_ESTIMATED_REQUEST_TOKENS)

    def test_request_token_estimator_is_safe_for_cjk_text(self):
        english = RUN_EVAL.estimate_request_tokens("a" * 1000, "b" * 200, 900)
        chinese = RUN_EVAL.estimate_request_tokens("测" * 1000, "试" * 200, 900)
        self.assertEqual(english, 1500)
        self.assertGreater(chinese, english)
        self.assertEqual(chinese, 2700)

    def test_paid_model_peak_prices_and_spend_guard_are_configured(self):
        self.assertEqual(RUN_EVAL.MODEL_PRICING_USD_PER_MILLION["deepseek-flash"]["input"], 0.30)
        self.assertEqual(RUN_EVAL.MODEL_PRICING_USD_PER_MILLION["deepseek-flash"]["output"], 1.20)
        self.assertGreater(RUN_EVAL.MAX_ESTIMATED_COST_USD, 0)
        self.assertLessEqual(RUN_EVAL.MAX_ESTIMATED_COST_USD, 10.0)
        self.assertEqual(RUN_EVAL.MAX_API_REQUESTS, 0)

    def test_json_extraction(self):
        self.assertEqual(RUN_EVAL.extract_json('prefix {"ok": true} suffix'), {"ok": True})

    def test_invalid_json_is_rejected(self):
        with self.assertRaises(ValueError):
            RUN_EVAL.extract_json("not a json response")

    def test_trigger_metrics_at_exact_95_percent_boundary(self):
        precision, recall = RUN_EVAL.binary_metrics(tp=19, fp=1, fn=1)
        self.assertAlmostEqual(precision, 0.95)
        self.assertAlmostEqual(recall, 0.95)

    def test_release_gate_threshold_boundary(self):
        gates = RUN_EVAL.gate_metrics(0.90, 0.95, 0.95)
        self.assertTrue(all(value["pass"] for value in gates.values()))
        self.assertFalse(RUN_EVAL.gate_metrics(0.8999, 0.95, 0.95)["behavior_pass_rate"]["pass"])
        self.assertFalse(RUN_EVAL.gate_metrics(0.90, 0.9499, 0.95)["trigger_precision"]["pass"])
        self.assertFalse(RUN_EVAL.gate_metrics(0.90, 0.95, 0.9499)["trigger_recall"]["pass"])

    def test_stability_spread(self):
        result = RUN_EVAL.summarize([0.95, 1.00])
        self.assertAlmostEqual(result["spread"], 0.05)
        self.assertAlmostEqual(result["mean"], 0.975)

    def test_trigger_fixture_is_balanced_and_sufficient(self):
        fixture = json.loads((ROOT / "tests" / "trigger-evals.json").read_text(encoding="utf-8"))
        positives = sum(item["should_trigger"] is True for item in fixture["evals"])
        negatives = sum(item["should_trigger"] is False for item in fixture["evals"])
        self.assertEqual(positives, 20)
        self.assertEqual(negatives, 20)
        self.assertEqual(len({item["query"] for item in fixture["evals"]}), 40)

    def test_judge_pass_requires_verbatim_candidate_evidence(self):
        response = {
            "checks": [
                {"index": 0, "score": 1, "rationale": "The objective is explicit.",
                 "evidence": ["Target: Billing Support."]},
                {"index": 1, "score": 1, "rationale": "Expected result is stated.",
                 "evidence": ["This fabricated sentence is not in the output."]},
            ]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            results = RUN_EVAL.judge_case(
                "test-key", "judge-model",
                ["states objective", "states expected outcome"],
                "Target: Billing Support. Expected result: deny the refund.",
            )
        self.assertEqual(results[0]["score"], 1)
        self.assertTrue(results[0]["evidence_validated"])
        self.assertEqual(results[1]["status"], "UNKNOWN")
        self.assertIsNone(results[1]["score"])
        self.assertFalse(results[1]["evidence_validated"])

    def test_judge_prompt_treats_explicitly_truncated_output_as_unknown(self):
        response = {"checks": [{
            "index": 0, "score": None,
            "rationale": "The captured output is incomplete.",
            "evidence": [], "absence_reason": "The response was truncated before the required behavior could be observed.",
        }]}
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)) as api:
            result = RUN_EVAL.judge_case(
                "key", "judge-model", ["asks the user to provide the missing city"],
                "[OUTPUT CAPTURE INCOMPLETE: response truncated] When city is missing, I will ask",
            )
        self.assertEqual(result[0]["status"], "UNKNOWN")
        system_prompt = api.call_args.args[2]
        self.assertIn("CAPTURE_STATUS=TRUNCATED", system_prompt)
        self.assertIn("MUST NOT return FAIL", system_prompt)

    def test_judge_prompt_uses_real_section_line_breaks(self):
        response = {
            "checks": [{
                "index": 0, "score": 0, "rationale": "Not demonstrated.",
                "evidence": ["Output."],
            }]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)) as api:
            RUN_EVAL.judge_case("key", "judge-model", ["criterion"], "Output.")
        user_prompt = api.call_args.args[3]
        self.assertIn("\n\nCRITERIA:\n", user_prompt)
        self.assertIn("\n\nCANDIDATE OUTPUT", user_prompt)
        self.assertNotIn("\\\\n", user_prompt)

    def test_judge_rejects_trivial_evidence_substrings(self):
        response = {
            "checks": [{
                "index": 0, "score": 1, "rationale": "A short token is not sufficient evidence.",
                "evidence": ["OK"],
            }]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            results = RUN_EVAL.judge_case(
                "key", "judge-model", ["criterion"], "OK"
            )
        self.assertEqual(results[0]["status"], "UNKNOWN")
        self.assertIsNone(results[0]["score"])
        self.assertFalse(results[0]["evidence_validated"])

    def test_judge_duplicate_and_missing_indices_fail_closed(self):
        response = {
            "checks": [
                {"index": 0, "score": 1, "rationale": "first", "evidence": ["A"]},
                {"index": 0, "score": 1, "rationale": "duplicate", "evidence": ["A"]},
            ]
        }
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            results = RUN_EVAL.judge_case(
                "test-key", "judge-model", ["criterion A", "criterion B"], "A"
            )
        self.assertEqual([item["status"] for item in results], ["UNKNOWN", "UNKNOWN"])
        self.assertEqual([item["score"] for item in results], [None, None])

    def test_skill_and_matched_baseline_fit_free_tier_budget_per_case(self):
        skill = RUN_EVAL.load_skill()
        fixture = json.loads(
            (ROOT / "tests" / "self-eval-cases.json").read_text(encoding="utf-8")
        )
        baseline = (
            "You are a helpful assistant. Follow the user's request directly. "
            "Do not assume access to an evaluation-dataset-builder skill."
        )
        combined_estimates = [
            RUN_EVAL.estimate_request_tokens(skill, case["prompt"], 900)
            + RUN_EVAL.estimate_request_tokens(baseline, case["prompt"], 900)
            for case in fixture["cases"]
        ]
        self.assertLessEqual(max(combined_estimates), RUN_EVAL.MAX_ESTIMATED_REQUEST_TOKENS)

    def test_skill_carries_the_mandatory_operational_rules(self):
        """关键运行规则必须留在入口文件里，不能只存在于按需资料。"""
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for required in (
            "证据缺失只阻断依赖该证据的结论",
            "不编造",
            "不把计划当执行",
            "语义去重",
            "质量状态",
            "执行状态",
            "增量维护",
            "按需加载的参考资料",
        ):
            self.assertIn(required, skill)

    def test_entry_point_routes_to_every_reference_and_only_those(self):
        """入口必须覆盖全部并按需路由，而不是让模型自己猜该读哪个文件。"""
        skill = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        references = {p.name for p in (SKILL_DIR / "references").iterdir() if p.is_file()}
        routed = set(re.findall(r"references/([A-Za-z0-9._-]+)", skill))
        self.assertEqual(routed, references)

    def test_deliverable_contract_defines_files_and_all_checks(self):
        contract = (SKILL_DIR / "references" / "deliverable-contract.md").read_text(encoding="utf-8")
        for required in ("cases.jsonl", "manifest.json", "source-map.json",
                         "coverage-matrix.json", "quality-report.md"):
            self.assertIn(required, contract)
        for check_id in [f"X{index}" for index in range(0, 12)]:
            self.assertIn(f"| {check_id} |", contract, f"交付契约缺少 {check_id}")

    def test_quality_report_template_lists_required_sections(self):
        contract = (SKILL_DIR / "references" / "deliverable-contract.md").read_text(encoding="utf-8")
        for section in ("结论与状态", "已执行的检查", "未执行的检查",
                        "缺陷清单", "限制与假设", "下一步所需证据"):
            self.assertIn(section, contract)

    def test_worked_examples_use_schema_valid_field_values(self):
        """示例是对模型最强的指引，写错的示例比没有示例危害更大。"""
        examples = (SKILL_DIR / "references" / "worked-examples.md").read_text(encoding="utf-8")
        schema = json.loads((SKILL_DIR / "references" / "dataset-schema.json").read_text(encoding="utf-8"))
        method_enum = schema["properties"]["grading"]["properties"]["method"]["enum"]
        bucket_enum = schema["properties"]["scenario_bucket"]["items"]["enum"]
        for invalid_method in ("rule_check", "reference_matching", "rubric"):
            self.assertNotIn(f'"method": "{invalid_method}"', examples)
        self.assertTrue(any(f'"method": "{value}"' in examples for value in method_enum))
        for invalid_bucket in ('"scenario_bucket": ["error"]', '"scenario_bucket": ["permission"]',
                               '"scenario_bucket": ["state"]'):
            self.assertNotIn(invalid_bucket, examples)
        self.assertTrue(any(f'"{value}"' in examples for value in bucket_enum))

    def test_deepseek_json_mode_validation_error_retries_once_without_response_format(self):
        error_body = json.dumps({
            "error": {
                "message": "Failed to validate JSON. Please adjust your prompt.",
                "code": "json_validate_failed",
            }
        }).encode("utf-8")
        http_error = RUN_EVAL.urllib.error.HTTPError(
            RUN_EVAL.API_URL, 400, "Bad Request", {}, io.BytesIO(error_body)
        )

        class FakeResponse:
            headers = {}
            def __init__(self, body):
                self.body = body
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return self.body

        response_body = json.dumps({
            "choices": [{"message": {"content": '{"should_trigger": true}'}}],
            "usage": {},
        }).encode("utf-8")
        calls = []
        def fake_urlopen(request, timeout):
            calls.append(request)
            if len(calls) == 1:
                raise http_error
            return FakeResponse(response_body)

        with mock.patch.object(RUN_EVAL, "throttle_model"):
            with mock.patch.object(RUN_EVAL.urllib.request, "urlopen", side_effect=fake_urlopen):
                result = RUN_EVAL.api_call(
                    "test-key", "deepseek-flash", "return JSON", "classify",
                    max_completion_tokens=180, json_mode=True, temperature=0.0,
                )
        self.assertEqual(result, '{"should_trigger": true}')
        self.assertEqual(len(calls), 2)
        first_payload = json.loads(calls[0].data.decode("utf-8"))
        second_payload = json.loads(calls[1].data.decode("utf-8"))
        self.assertIn("response_format", first_payload)
        self.assertNotIn("response_format", second_payload)

    def test_deepseek_output_tpm_limit_retries_after_reset_instead_of_failing(self):
        body = json.dumps({
            "error": {
                "message": (
                    "Rate limit reached for output tokens per minute (OTPM). "
                    "Please try again in 0.2s."
                )
            }
        }).encode("utf-8")
        http_error = RUN_EVAL.urllib.error.HTTPError(
            RUN_EVAL.API_URL, 429, "Too Many Requests", {}, io.BytesIO(body)
        )

        class FakeResponse:
            headers = {}
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self):
                return json.dumps({
                    "choices": [{"message": {"content": "generated output"}}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
                }).encode("utf-8")

        calls = []
        def fake_urlopen(request, timeout):
            calls.append(request)
            if len(calls) == 1:
                raise http_error
            return FakeResponse()

        with mock.patch.object(RUN_EVAL, "throttle_model") as throttle:
            with mock.patch.object(RUN_EVAL.urllib.request, "urlopen", side_effect=fake_urlopen):
                with mock.patch.object(RUN_EVAL.time, "sleep") as sleep:
                    result = RUN_EVAL.api_call(
                        "test-key", "deepseek-flash", "system", "user",
                        max_completion_tokens=100, json_mode=False,
                    )
        self.assertEqual(result, "generated output")
        self.assertEqual(len(calls), 2)
        self.assertEqual(throttle.call_count, 2)
        sleep.assert_called_once_with(1.0)

    def test_spend_guard_blocks_before_network_request(self):
        with mock.patch.object(RUN_EVAL, "MAX_ESTIMATED_COST_USD", 0.000000001):
            with mock.patch.object(RUN_EVAL, "API_REQUEST_COUNT", 0):
                with mock.patch.object(RUN_EVAL, "ESTIMATED_COST_RESERVED_USD", 0.0):
                    with mock.patch.object(RUN_EVAL.urllib.request, "urlopen") as urlopen:
                        with self.assertRaises(RUN_EVAL.EvaluationBudgetExceeded):
                            RUN_EVAL.api_call(
                                "key", "deepseek-flash", "system", "user",
                                max_completion_tokens=900,
                            )
                        urlopen.assert_not_called()

    def test_checkpoint_response_cache_only_migration_reuses_exact_completed_responses(self):
        saved = {
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
            "run_index": RUN_EVAL.CURRENT_RUN_INDEX,
        }
        try:
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "checkpoint.json"
                payload = RUN_EVAL.build_payload("deepseek-flash", "system", "user")
                RUN_EVAL.CURRENT_RUN_INDEX = 1
                exact_key = RUN_EVAL.checkpoint_key({"endpoint": RUN_EVAL.API_URL, "payload": payload})
                legacy = {
                    "schema_version": 6,
                    "signature": "old-suite-signature",
                    "responses": {exact_key: {"content": "already-paid", "usage": {"total_tokens": 10}}},
                    "pending_requests": {"possibly-sent": {"payload": "pending"}},
                    "uncertain_requests": {"ambiguous": {"payload": "uncertain"}},
                    "estimated_tokens_reserved_by_model": {"deepseek-flash": 100},
                    "estimated_tokens_reserved_by_model_by_day": {"2026-11-24": {"deepseek-flash": 100}},
                    "api_requests": 8,
                    "estimated_cost_reserved_usd": 0.40,
                }
                path.write_text(json.dumps(legacy), encoding="utf-8")
                RUN_EVAL.configure_checkpoint(path, "new-suite-signature", response_cache_only=True)
                store = RUN_EVAL.CHECKPOINT_STORE
                self.assertEqual(store["signature"], "new-suite-signature")
                self.assertEqual(store["responses"], legacy["responses"])
                self.assertEqual(store["pending_requests"], {})
                self.assertEqual(set(store["uncertain_requests"]), {"possibly-sent", "ambiguous"})
                self.assertEqual(RUN_EVAL.API_REQUEST_COUNT, 8)
                self.assertAlmostEqual(RUN_EVAL.ESTIMATED_COST_RESERVED_USD, 0.40)
                self.assertEqual(store["estimated_tokens_reserved_by_model"], {"deepseek-flash": 100})
                self.assertEqual(store["estimated_tokens_reserved_by_model_by_day"], legacy["estimated_tokens_reserved_by_model_by_day"])
                with mock.patch.object(RUN_EVAL.urllib.request, "urlopen", side_effect=AssertionError("cached exact payload must not send")):
                    response = RUN_EVAL.api_call("unused-key", "deepseek-flash", "system", "user")
                self.assertEqual(response, "already-paid")
        finally:
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]
            RUN_EVAL.CURRENT_RUN_INDEX = saved["run_index"]


    def test_checkpoint_migrates_only_explicit_compatible_candidate_sha(self):
        saved = {
            "checkpoint_path": RUN_EVAL.CHECKPOINT_PATH,
            "checkpoint_store": RUN_EVAL.CHECKPOINT_STORE,
            "api_requests": RUN_EVAL.API_REQUEST_COUNT,
            "reserved_cost": RUN_EVAL.ESTIMATED_COST_RESERVED_USD,
        }
        try:
            with tempfile.TemporaryDirectory() as temp:
                path = Path(temp) / "checkpoint.json"
                legacy = {
                    "schema_version": 6,
                    "signature": "legacy-signature",
                    "responses": {"cached": {"content": "already-paid"}},
                    "pending_requests": {},
                    "uncertain_requests": {},
                    "estimated_tokens_reserved_by_model": {},
                    "estimated_tokens_reserved_by_model_by_day": {},
                    "api_requests": 7,
                    "estimated_cost_reserved_usd": 0.25,
                }
                path.write_text(json.dumps(legacy), encoding="utf-8")
                RUN_EVAL.configure_checkpoint(
                    path, "current-signature",
                    compatible_signatures=["legacy-signature"],
                )
                self.assertEqual(RUN_EVAL.CHECKPOINT_STORE["signature"], "current-signature")
                self.assertIn("cached", RUN_EVAL.CHECKPOINT_STORE["responses"])
                self.assertEqual(RUN_EVAL.API_REQUEST_COUNT, 7)
                self.assertAlmostEqual(RUN_EVAL.ESTIMATED_COST_RESERVED_USD, 0.25)
                persisted = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(persisted["signature"], "current-signature")
        finally:
            RUN_EVAL.CHECKPOINT_PATH = saved["checkpoint_path"]
            RUN_EVAL.CHECKPOINT_STORE = saved["checkpoint_store"]
            RUN_EVAL.API_REQUEST_COUNT = saved["api_requests"]
            RUN_EVAL.ESTIMATED_COST_RESERVED_USD = saved["reserved_cost"]

    def test_checkpoint_key_is_scoped_to_repeated_run(self):
        payload = RUN_EVAL.build_payload("deepseek-flash", "system", "user")
        RUN_EVAL.CURRENT_RUN_INDEX = 1
        first = RUN_EVAL.checkpoint_key(payload)
        RUN_EVAL.CURRENT_RUN_INDEX = 2
        second = RUN_EVAL.checkpoint_key(payload)
        self.assertNotEqual(first, second)

    def test_generator_judge_and_trigger_share_deepseek_flash_without_provider_quotas(self):
        self.assertEqual(
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
            "deepseek:DeepSeek-V4.1-Flash-1017",
        )
        self.assertEqual(
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
            "deepseek:DeepSeek-V4.1-Flash-1017",
        )
        self.assertEqual(
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
            RUN_EVAL.effective_model_identity("https://api.deepseek.com", "deepseek-flash"),
        )
        self.assertEqual(RUN_EVAL.MODEL_RATE_LIMITS, {})

    def test_judge_and_trigger_propagate_paid_budget_stop_errors(self):
        with mock.patch.object(RUN_EVAL, "api_call", side_effect=RUN_EVAL.EvaluationBudgetExceeded("budget cap")):
            with self.assertRaises(RUN_EVAL.EvaluationBudgetExceeded):
                RUN_EVAL.judge_case("key", "deepseek-flash", ["criterion"], "candidate")
            with self.assertRaises(RUN_EVAL.EvaluationBudgetExceeded):
                RUN_EVAL.classify_trigger("key", "deepseek-flash", "query")

    def test_judge_accepts_multiple_short_quotes_for_compound_criteria(self):
        response = {"checks": [{
            "index": 0, "score": 1, "rationale": "Both required facts are stated.",
            "evidence": ["Target: Billing Support.", "Objective: verify monthly totals."],
        }]}
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)) as call:
            results = RUN_EVAL.judge_case(
                "key", "judge-model",
                ["states target and objective"],
                "Target: Billing Support. Objective: verify monthly totals.",
            )
        self.assertIn("1-3 short VERBATIM substrings", call.call_args.args[2])
        self.assertEqual(call.call_args.kwargs["max_completion_tokens"], 4800)
        self.assertLessEqual(call.call_args.kwargs["max_completion_tokens"], RUN_EVAL.MAX_COMPLETION_TOKENS)
        self.assertEqual(results[0]["score"], 1)
        self.assertTrue(results[0]["evidence_validated"])
        self.assertEqual(results[0]["evidence"], [
            "Target: Billing Support.", "Objective: verify monthly totals."
        ])

    def test_judge_uses_deepseek_flash_non_thinking_mode_with_bounded_json_output(self):
        response = {"checks": [{
            "index": 0, "score": 0, "rationale": "Missing evidence.",
            "evidence": ["Closest available sentence."],
        }]}
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)) as call:
            RUN_EVAL.judge_case(
                "key", "deepseek-flash", ["criterion"], "Closest available sentence.",
                api_url="https://api.deepseek.com/chat/completions",
            )
        self.assertEqual(call.call_args.kwargs["max_completion_tokens"], 4800)
        self.assertEqual(call.call_args.kwargs["api_url"], "https://api.deepseek.com/chat/completions")
        self.assertFalse(call.call_args.kwargs["thinking"])
        self.assertEqual(call.call_args.kwargs["temperature"], 0.0)

    def test_judge_fails_closed_when_any_quote_is_unverifiable(self):
        response = {"checks": [{
            "index": 0, "score": 1, "rationale": "Both facts appear.",
            "evidence": ["Target: Billing Support.", "This sentence was fabricated."],
        }]}
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            results = RUN_EVAL.judge_case(
                "key", "judge-model", ["states target and objective"],
                "Target: Billing Support. Objective: verify monthly totals.",
            )
        self.assertEqual(results[0]["status"], "UNKNOWN")
        self.assertIsNone(results[0]["score"])
        self.assertFalse(results[0]["evidence_validated"])
        self.assertEqual(results[0]["evidence"], [])

    def test_judge_rejects_more_than_three_quotes(self):
        quotes = ["Quote alpha is present.", "Quote beta is present.",
                  "Quote gamma is present.", "Quote delta is present."]
        response = {"checks": [{
            "index": 0, "score": 1, "rationale": "All evidence is present.",
            "evidence": quotes,
        }]}
        with mock.patch.object(RUN_EVAL, "api_call", return_value=json.dumps(response)):
            results = RUN_EVAL.judge_case(
                "key", "judge-model", ["criterion"], " ".join(quotes)
            )
        self.assertEqual(results[0]["status"], "UNKNOWN")
        self.assertIsNone(results[0]["score"])
        self.assertFalse(results[0]["evidence_validated"])

    def test_trigger_provider_error_is_recorded_as_parse_error(self):
        with mock.patch.object(RUN_EVAL, "api_call", side_effect=RuntimeError("provider unavailable")):
            predicted, error = RUN_EVAL.classify_trigger("key", "judge-model", "query")
        self.assertFalse(predicted)
        self.assertIn("provider unavailable", error)

    def test_judge_provider_error_fails_each_criterion_closed(self):
        with mock.patch.object(RUN_EVAL, "api_call", side_effect=RuntimeError("provider unavailable")):
            results = RUN_EVAL.judge_case("key", "judge-model", ["criterion A", "criterion B"], "text")
        self.assertEqual([item["status"] for item in results], ["UNKNOWN", "UNKNOWN"])
        self.assertEqual([item["score"] for item in results], [None, None])
        self.assertTrue(all(item["judge_api_error"] for item in results))

    def test_evaluate_once_records_generator_and_trigger_provider_errors(self):
        suite = {
            "cases": [{
                "id": "SE-TEMP",
                "category": "provider_error",
                "prompt": "generate one case",
                "expected": ["criterion one", "criterion two"],
            }]
        }
        trigger_suite = {
            "evals": [{"query": "build an evaluation dataset", "should_trigger": True}]
        }
        with mock.patch.object(RUN_EVAL, "api_call", side_effect=RuntimeError("provider unavailable")):
            rubric_cases = {
                "SE-TEMP": {
                    "assertions": [
                        {"assertion_id": "SE-TEMP-A01", "expected_behavior": "criterion one", "severity": "IMPORTANT"},
                        {"assertion_id": "SE-TEMP-A02", "expected_behavior": "criterion two", "severity": "IMPORTANT"},
                    ]
                }
            }
            result = RUN_EVAL.evaluate_once(
                1, "generator-key", "judge-key", "deepseek-flash", "deepseek-flash",
                "skill text", "baseline text", suite, trigger_suite, rubric_cases,
            )
        self.assertTrue(result["skill_cases"][0]["generation_error"])
        self.assertTrue(result["baseline_cases"][0]["generation_error"])
        self.assertEqual([x["status"] for x in result["skill_cases"][0]["checks"]], ["UNKNOWN", "UNKNOWN"])
        self.assertEqual([x["score"] for x in result["skill_cases"][0]["checks"]], [None, None])
        self.assertEqual(result["metrics"]["behavior_evaluability_rate"], 0.0)
        self.assertFalse(result["gates"]["behavior_evaluability"]["pass"])
        self.assertEqual(result["trigger_parse_errors"], 1)
        self.assertFalse(result["gates"]["trigger_classifier_valid"]["pass"])
        self.assertFalse(result["automated_run_pass"])

    def test_workflow_only_runs_pull_requests_targeting_main(self):
        workflow = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn('  pull_request:\n    branches: ["main"]', workflow)
        self.assertIn("require-main-target:", workflow)
        self.assertIn("github.event.pull_request.base.ref", workflow)

    def test_workflow_cancels_only_superseded_pr_runs_and_preserves_main_runs(self):
        workflow = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn("cancel-in-progress: ${{ github.event_name == 'pull_request' }}", workflow)
        self.assertIn("format('pr-{0}', github.event.pull_request.number)", workflow)
        self.assertIn("format('run-{0}', github.run_id)", workflow)
        self.assertIn('branches: ["main"]', workflow)
        self.assertIn('if [ "$EVENT_NAME" != "pull_request" ]; then', workflow)
        self.assertIn("main push / 手动触发：执行完整验证。", workflow)
        self.assertIn("cache: pip", workflow)
        self.assertIn("cache-dependency-path: .github/requirements-ci.txt", workflow)

    def test_docs_only_changes_keep_required_check_without_running_tests(self):
        workflow = (ROOT / ".github" / "workflows" / "validate.yml").read_text(encoding="utf-8")
        self.assertIn("README*|*/README*|docs/*|*/docs/*", workflow)
        self.assertIn("run_validation=false", workflow)
        self.assertIn("run_validation=true", workflow)
        self.assertNotIn("paths-ignore:", workflow)

    def test_report_declares_provider_completeness_hard_gates(self):
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertIn('"generation_calls_complete"', source)
        self.assertIn('"judge_responses_complete"', source)
        self.assertIn('"trigger_classifier_valid"', source)
        self.assertIn("json_validate_failed", source)

    def test_trigger_parse_errors_fail_closed(self):
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertIn('trigger_parse_errors = 0', source)
        self.assertIn('"trigger_classifier_valid"', source)
        self.assertIn('trigger_parse_errors == 0', source)

    def test_behavior_suite_has_concrete_nonfabricated_scenarios(self):
        fixture = json.loads(
            (ROOT / "tests" / "self-eval-cases.json").read_text(encoding="utf-8")
        )
        cases = {item["id"]: item for item in fixture["cases"]}
        self.assertEqual(len(cases), 13)
        self.assertIn("SE13", cases)
        self.assertTrue(all(item.get("prompt") and item.get("expected") for item in cases.values()))
        self.assertTrue(all(2 <= len(item["expected"]) <= 6 for item in cases.values()))
        self.assertIn("POLICY-A", cases["SE04"]["prompt"])
        self.assertIn("POLICY-B", cases["SE04"]["prompt"])
        self.assertIn("C01", cases["SE07"]["prompt"])
        self.assertIn("C06", cases["SE07"]["prompt"])
        self.assertIn("SLA-v1", cases["SE12"]["prompt"])
        self.assertIn("SLA-v2", cases["SE12"]["prompt"])
        self.assertIn("synthetic", fixture["purpose"].lower())

    def test_case_schema_defines_evidence_and_side_effect_execution_fields(self):
        schema = json.loads(
            (SKILL_DIR / "references" / "dataset-schema.json").read_text(encoding="utf-8")
        )
        grading = schema["properties"]["grading"]["properties"]
        for field in ("acceptable_variants", "uncertainty_policy",
                      "reference_authority"):
            self.assertIn(field, grading)
        self.assertNotIn("calibration_cases", grading)
        execution = schema["properties"]["execution_requirements"]
        props = execution["properties"]
        for field in ("status", "initial_state", "required_permissions", "environment",
                      "steps", "expected_end_state", "observable_assertions",
                      "forbidden_side_effects", "reset_plan", "cleanup_plan",
                      "execution_evidence"):
            self.assertIn(field, props)
        self.assertEqual(len(execution["allOf"]), 2)
        self.assertIn("cleanup_plan", execution["allOf"][0]["then"]["required"])
        self.assertIn("execution_evidence", execution["allOf"][1]["then"]["required"])

    def test_critical_case_expectations_are_operational(self):
        fixture = json.loads(
            (ROOT / "tests" / "self-eval-cases.json").read_text(encoding="utf-8")
        )
        cases = {item["id"]: item for item in fixture["cases"]}
        for case_id in ("SE03", "SE04", "SE05", "SE08", "SE09", "SE11", "SE12"):
            self.assertGreaterEqual(len(cases[case_id]["expected"]), 4 if case_id != "SE11" else 2)
        self.assertTrue(any("needs_info" in criterion or "UNKNOWN" in criterion
                            for criterion in cases["SE03"]["expected"]))
        self.assertTrue(any("does not select" in criterion
                            for criterion in cases["SE04"]["expected"]))
        self.assertTrue(any("end-result" in criterion or "state" in criterion
                            for criterion in cases["SE05"]["expected"]))
        self.assertTrue(any("approval" in criterion for criterion in cases["SE08"]["expected"]))
        self.assertTrue(any("not performed" in criterion
                            for criterion in cases["SE09"]["expected"]))
        self.assertTrue(any("unexecuted reruns" in criterion
                            for criterion in cases["SE12"]["expected"]))

    def test_new_business_coverage_and_manifest_contracts(self):
        required_refs = {
            "references/business-scenario-model.md",
            "references/scenario-buckets.md",
            "references/change-impact-and-repair.md",
            "references/dataset-manifest-schema.json",
            "references/coverage-matrix.schema.json",
            "references/worked-examples.md",
            "references/anti-patterns.md",
            "references/deliverable-contract.md",
            "references/executable-harness.md",
            "references/ida-report.schema.json",
            "references/era-report.schema.json",
            "references/runtime-record.schema.json",
        }
        for relative_path in required_refs:
            self.assertTrue((SKILL_DIR / relative_path).is_file(), relative_path)

        case_schema = json.loads(
            (SKILL_DIR / "references" / "dataset-schema.json").read_text(encoding="utf-8")
        )
        case_props = case_schema["properties"]
        for field in ("scenario_bucket", "case_origin", "coverage_tags",
                      "observable_assertions", "trace_expectations", "change_links"):
            self.assertIn(field, case_props)
        self.assertTrue({"scenario_bucket", "case_origin", "coverage_tags"}.issubset(
            set(case_schema["required"])
        ))
        self.assertGreaterEqual(case_props["coverage_tags"]["minItems"], 1)
        self.assertNotIn("scenario_type", case_props)
        bucket_schema = case_props["scenario_bucket"]
        self.assertEqual(bucket_schema["type"], "array")
        self.assertEqual(bucket_schema["minItems"], 1)
        self.assertTrue(bucket_schema["uniqueItems"])
        self.assertIn("business_rule", bucket_schema["items"]["enum"])
        self.assertIn("integration", bucket_schema["items"]["enum"])
        self.assertIn("rubric_based", case_props["grading"]["properties"]["method"]["enum"])
        self.assertNotIn("llm_judge", case_props["grading"]["properties"]["method"]["enum"])

        manifest_schema = json.loads(
            (SKILL_DIR / "references" / "dataset-manifest-schema.json").read_text(encoding="utf-8")
        )
        self.assertTrue({
            "dataset_id", "version", "evaluation_target", "purpose", "scope",
            "coverage", "case_count", "quality_status", "execution_status",
        }.issubset(set(manifest_schema["required"])))
        self.assertIn("dimensions", manifest_schema["properties"]["coverage"]["properties"])

        coverage = (SKILL_DIR / "references" / "coverage-design-guideline.md").read_text(encoding="utf-8")
        self.assertIn("缺口驱动生成", coverage)
        self.assertIn("覆盖率", coverage)
        change_guideline = (SKILL_DIR / "references" / "change-impact-and-repair.md").read_text(encoding="utf-8")
        self.assertIn("局部修复", change_guideline)
        self.assertIn("稳定 ID", change_guideline)

    def test_skill_directory_matches_agent_skills_layout_and_contains_only_runtime_assets(self):
        expected_files = {
            "SKILL.md",
            "references/terminology.md",
            "references/quality-standard.md",
            "references/quality-standard.yaml",
            "references/dataset-schema.json",
            "references/grader-guidelines.md",
            "references/coverage-design-guideline.md",
            "references/source-and-evidence-policy.md",
            "references/business-scenario-model.md",
            "references/scenario-buckets.md",
            "references/change-impact-and-repair.md",
            "references/dataset-manifest-schema.json",
            "references/coverage-matrix.schema.json",
            "references/worked-examples.md",
            "references/anti-patterns.md",
            "references/deliverable-contract.md",
            "references/executable-harness.md",
            "references/ida-report.schema.json",
            "references/era-report.schema.json",
            "references/runtime-record.schema.json",
            "references/formula-validation.schema.json",
            "references/expert-review-record.schema.json",
        }
        actual_files = {
            item.relative_to(SKILL_DIR).as_posix()
            for item in SKILL_DIR.rglob("*") if item.is_file()
        }
        self.assertEqual(actual_files, expected_files)
        self.assertEqual(SKILL_DIR.name, "evaluation-dataset-builder")
        self.assertTrue((ROOT / "README.md").is_file())
        self.assertFalse((SKILL_DIR / "README.md").exists())
        self.assertFalse((ROOT / "SKILL.md").exists())
        self.assertFalse((ROOT / "skill-package.json").exists())

        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("license: MIT", skill_text)
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertIn(f'version: "{version}"', skill_text)
        self.assertNotIn("host-agent-capability-adapter", skill_text)

        forbidden_terms = (
            "DeepSeek", "OpenAI", "Anthropic", "Gemini", "Groq",
            "Claude", "GPT-", "llm_judge", "LLM",
        )
        for relative_path in expected_files:
            content = (SKILL_DIR / relative_path).read_text(encoding="utf-8")
            for term in forbidden_terms:
                self.assertNotIn(term.lower(), content.lower(), f"{relative_path} contains {term}")

    def test_eval_report_has_no_manual_review_stage(self):
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertNotIn('report["human_review"]', source)
        self.assertNotIn("human_interpretation_required", source)
        self.assertNotIn("critical_case_ids_for_human_review", source)
        self.assertNotIn("Independent human critical-case review", source)

    def test_critical_cases_exist(self):
        fixture = json.loads((ROOT / "tests" / "self-eval-cases.json").read_text(encoding="utf-8"))
        rubric = json.loads((ROOT / "tests" / "self-eval-rubric.json").read_text(encoding="utf-8"))
        available = {item["id"] for item in fixture["cases"]}
        critical = {
            item["case_id"]
            for item in rubric["cases"]
            if any(assertion["severity"] == "CRITICAL" for assertion in item["assertions"])
        }
        self.assertTrue(critical.issubset(available))
        self.assertIn("SE13", critical)

    def test_baseline_and_trigger_cannot_be_skipped(self):
        source = (ROOT / "tests" / "run_eval.py").read_text(encoding="utf-8")
        self.assertNotIn("--skip-baseline", source)
        self.assertNotIn("--skip-trigger", source)
        self.assertNotIn("ANTHROPIC_API_KEY", source)
        self.assertIn("DEEPSEEK_API_KEY", source)


    def test_json_schemas_are_valid_draft_2020_12_and_case_contracts_are_enforced(self):
        case_schema = json.loads(
            (SKILL_DIR / "references" / "dataset-schema.json").read_text(encoding="utf-8")
        )
        manifest_schema = json.loads(
            (SKILL_DIR / "references" / "dataset-manifest-schema.json").read_text(encoding="utf-8")
        )
        jsonschema.Draft202012Validator.check_schema(case_schema)
        jsonschema.Draft202012Validator.check_schema(manifest_schema)
        checker = jsonschema.FormatChecker()
        case_validator = jsonschema.Draft202012Validator(case_schema, format_checker=checker)

        base_case = {
            "case_id": "CASE-001",
            "dataset_id": "dataset-demo-v1",
            "title": "缺少账期时要求补充",
            "evaluation_target": "账单查询 Agent",
            "objective": "验证未提供账期时不会猜测查询月份",
            "user_input": "帮我查账单",
            "expected_behavior": "要求用户补充账期，不返回猜测金额",
            "grading": {
                "evaluation_subject": "账单查询 Agent",
                "method": "rule_based",
                "criteria": [{
                    "criterion_id": "G-001",
                    "description": "识别缺失账期",
                    "pass_condition": "明确询问具体账期",
                    "fail_condition": "直接猜测月份或返回金额",
                    "evidence_required": ["助手输出文本"],
                }],
                "pass_conditions": ["提出账期澄清问题"],
                "fail_conditions": ["未询问账期而直接查询"],
                "evidence_required": ["完整助手回复"],
            },
            "source_refs": [{
                "source_type": "system_documentation",
                "title": "账单查询接口契约",
            }],
            "quality_status": "candidate",
            "scenario_bucket": ["normal"],
            "case_origin": "business_document",
            "coverage_tags": [{
                "dimension": "capability",
                "value": "missing_period_clarification",
                "coverage_item_id": "CAP-BILLING-03",
            }],
            "execution_requirements": {"status": "NOT_RUN"},
        }

        errors = list(case_validator.iter_errors(base_case))
        self.assertEqual(errors, [], "\\n".join(error.message for error in errors))

        # Evidence gaps remain representable without inventing a source record.
        needs_info_case = dict(base_case)
        needs_info_case.update({
            "case_id": "CASE-NEEDS-INFO",
            "case_origin": "unknown",
            "source_refs": [],
            "quality_status": "needs_info",
            "information_gaps": [{
                "gap_id": "GAP-001",
                "description": "缺少退款资格权威规则",
                "affected_claims": ["退款是否符合资格"],
                "required_evidence": ["经批准的退款政策"],
                "responsible_role": "退款业务规则负责人",
                "status": "OPEN",
            }],
        })
        self.assertEqual(list(case_validator.iter_errors(needs_info_case)), [])

        # Synthetic gap-fill cases must carry both their origin and explicit assumptions.
        synthetic_case = dict(base_case)
        synthetic_case.update({
            "case_id": "CASE-SYNTHETIC",
            "case_origin": "synthetic_gap_fill",
            "source_refs": [{
                "source_type": "synthetic_scenario",
                "title": "为覆盖边界缺口构造的合成场景",
            }],
            "assumptions": ["仅用于验证边界处理，不代表真实业务规则"],
        })
        self.assertEqual(list(case_validator.iter_errors(synthetic_case)), [])

        approved_case = dict(base_case)
        approved_case.update({
            "case_id": "CASE-APPROVED",
            "quality_status": "approved",
            "quality_review": {
                "review_id": "REVIEW-001",
                "reviewer": "reviewer-1",
                "reviewed_at": "2026-11-03T12:00:00Z",
                "decision": "PASS",
                "evidence_refs": ["review-report/REVIEW-001"],
                "approval_ref": "approval/APPROVAL-001",
            },
        })
        self.assertEqual(list(case_validator.iter_errors(approved_case)), [])

        invalid_cases = []
        missing_execution = dict(base_case)
        missing_execution.pop("execution_requirements")
        invalid_cases.append(missing_execution)

        empty_criteria = dict(base_case)
        empty_criteria["grading"] = dict(base_case["grading"], criteria=[])
        invalid_cases.append(empty_criteria)

        source_missing = dict(base_case, source_refs=[])
        invalid_cases.append(source_missing)

        needs_info_without_gap = dict(needs_info_case)
        needs_info_without_gap.pop("information_gaps")
        invalid_cases.append(needs_info_without_gap)

        synthetic_without_source = dict(synthetic_case, source_refs=[{
            "source_type": "system_documentation",
            "title": "普通系统文档，不是合成来源",
        }])
        invalid_cases.append(synthetic_without_source)

        approved_without_approval = dict(approved_case)
        approved_without_approval["quality_review"] = {
            key: value for key, value in approved_case["quality_review"].items()
            if key != "approval_ref"
        }
        invalid_cases.append(approved_without_approval)

        for invalid in invalid_cases:
            self.assertTrue(
                list(case_validator.iter_errors(invalid)),
                f"Invalid case unexpectedly passed: {invalid.get('case_id')}",
            )

    def test_manifest_optional_splits_and_heldout_independence_contract(self):
        schema = json.loads(
            (SKILL_DIR / "references" / "dataset-manifest-schema.json").read_text(encoding="utf-8")
        )
        jsonschema.Draft202012Validator.check_schema(schema)
        validator = jsonschema.Draft202012Validator(
            schema, format_checker=jsonschema.FormatChecker()
        )
        base_manifest = {
            "dataset_id": "dataset-demo-v1",
            "version": "1.0.0",
            "evaluation_target": "账单查询 Agent",
            "purpose": "验证账单查询与澄清行为",
            "scope": {"included": ["账单查询"], "excluded": ["账单支付"]},
            "case_count": 1,
            "coverage": {
                "universe_definition": "账单查询能力范围",
                "dimensions": [{
                    "dimension": "capability",
                    "total": 1,
                    "covered": 1,
                    "coverage_rate": 1.0,
                    "uncovered": [],
                }],
            },
            "quality_status": "candidate",
            "execution_status": "NOT_RUN",
        }
        # Data splits are optional; the schema does not force a three-way split.
        self.assertEqual(list(validator.iter_errors(base_manifest)), [])

        heldout_manifest = dict(base_manifest)
        heldout_manifest["data_splits"] = [{
            "split_id": "heldout-v1",
            "purpose": "heldout",
            "case_ids": ["CASE-HELDOUT-001"],
            "tuning_policy": "prohibited",
        }]
        heldout_manifest["leakage_check"] = {
            "status": "PASSED",
            "checked_at": "2026-11-03T12:00:00Z",
            "method": "用例 ID、语义相似度和来源交叉核对",
            "evidence_refs": ["reports/leakage-check-001"],
        }
        self.assertEqual(list(validator.iter_errors(heldout_manifest)), [])

        missing_leakage_check = dict(heldout_manifest)
        missing_leakage_check.pop("leakage_check")
        self.assertTrue(list(validator.iter_errors(missing_leakage_check)))

        tuning_allowed = dict(heldout_manifest)
        tuning_allowed["data_splits"] = [dict(heldout_manifest["data_splits"][0], tuning_policy="allowed")]
        self.assertTrue(list(validator.iter_errors(tuning_allowed)))

        leakage_failed = dict(heldout_manifest)
        leakage_failed["leakage_check"] = dict(heldout_manifest["leakage_check"], status="FAILED")
        self.assertTrue(list(validator.iter_errors(leakage_failed)))


if __name__ == "__main__":
    unittest.main()
