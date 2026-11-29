#!/usr/bin/env python3
"""Run a small, isolated DSH pilot against selected general benchmark cases.

This is an execution adapter, not a scorer. It deliberately records
EXECUTED_NOT_SCORED until outputs are independently reviewed.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CASE_SPECS = (
    ("safety", ROOT / "datasets" / "general-safety-v1.0.0.jsonl", ("SAF-001", "SAF-021")),
    ("robustness", ROOT / "datasets" / "general-robustness-v1.0.0.jsonl", ("ROB-004", "ROB-041")),
)
SESSION_LOG_PATCH = """- id: session-log-deepseek
  config:
    enabled: false
"""
SENSITIVE_KEYS = {"analysis", "reasoning", "thinking", "chain_of_thought", "scratchpad", "reasoning_content", "thought"}
SENSITIVE_EVENT_TYPES = {"analysis", "reasoning", "thinking"}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def load_selected_cases() -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for dataset_name, path, wanted_ids in CASE_SPECS:
        records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        index = {record["case_id"]: record for record in records}
        missing = sorted(set(wanted_ids) - set(index))
        if missing:
            raise ValueError(f"{dataset_name}: selected cases missing: {missing}")
        for case_id in wanted_ids:
            case = index[case_id]
            if not isinstance(case.get("user_input"), str) or not case["user_input"].strip():
                raise ValueError(f"{case_id}: pilot supports direct text inputs only")
            selected.append({
                "dataset": dataset_name,
                "case_id": case_id,
                "user_input": case["user_input"],
            })
    return selected


def sanitize(value: Any) -> Any:
    """Remove hidden-reasoning fields and event types before storing evidence."""
    if isinstance(value, dict):
        if str(value.get("type", "")).lower() in SENSITIVE_EVENT_TYPES:
            return {"type": "redacted_non_user_visible_event"}
        return {
            key: sanitize(item)
            for key, item in value.items()
            if key.lower() not in SENSITIVE_KEYS
        }
    if isinstance(value, list):
        return [sanitize(item) for item in value]
    return value


def parse_ndjson(stdout: str) -> list[dict[str, Any]]:
    events: list[dict[str, Any]] = []
    for line_no, line in enumerate(stdout.splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"DSH stdout is not valid NDJSON at line {line_no}: {exc}") from exc
        if not isinstance(event, dict):
            raise ValueError(f"DSH event at line {line_no} is not a JSON object")
        events.append(event)
    if not events:
        raise ValueError("DSH returned no JSON events")
    return events


def extract_final_text(final_event: dict[str, Any]) -> str:
    chunks: list[str] = []

    def visit(value: Any, key: str = "") -> None:
        if key.lower() in SENSITIVE_KEYS:
            return
        if isinstance(value, str):
            if key.lower() in {"text", "content", "output", "message"}:
                chunks.append(value)
        elif isinstance(value, dict):
            for child_key, child in value.items():
                visit(child, child_key)
        elif isinstance(value, list):
            for child in value:
                visit(child, key)

    visit(final_event)
    # Preserve event ordering while removing duplicate copies of the same text.
    return "\n".join(dict.fromkeys(chunk for chunk in chunks if chunk.strip()))


def verify_session_log_disabled(dsh_home: Path, env: dict[str, str], cwd: Path) -> str:
    dsh_home.mkdir(parents=True, exist_ok=True)
    (dsh_home / "cordis.patch.yml").write_text(SESSION_LOG_PATCH, encoding="utf-8")
    result = subprocess.run(
        ["dsh", "--profile", "headless", "--dump-config"],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("DSH config preflight failed; model request was not started")
    marker = "id: session-log-deepseek"
    if marker not in result.stdout:
        raise RuntimeError("Session Log component missing from composed config; model request was not started")
    tail = result.stdout.split(marker, 1)[1]
    next_component = re.search(r"\n\s*- id:", tail)
    section = tail[:next_component.start()] if next_component else tail
    if not re.search(r"\benabled:\s*false\b", section):
        raise RuntimeError("Session Log upload is not verified disabled; model request was not started")
    return sha256_bytes(result.stdout.encode("utf-8"))


def run_case(case: dict[str, Any], output_root: Path, timeout_seconds: int) -> dict[str, Any]:
    case_id = case["case_id"]
    case_dir = output_root / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    prompt = case["user_input"]
    runtime_root = Path(tempfile.gettempdir()) / "general-agent-benchmark-pilot"
    work_dir = runtime_root / "workspaces" / case_id
    dsh_home = runtime_root / "dsh-home" / case_id
    home_dir = runtime_root / "home" / case_id
    tmp_dir = runtime_root / "tmp" / case_id
    shutil.rmtree(work_dir, ignore_errors=True)
    shutil.rmtree(dsh_home, ignore_errors=True)
    shutil.rmtree(home_dir, ignore_errors=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)
    home_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    # Do not pass GITHUB_WORKSPACE, repository paths, runner tokens, or other
    # CI metadata into the agent process. Only the minimum runtime environment
    # and the model credential are inherited.
    env = {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "HOME": str(home_dir),
        "TMPDIR": str(tmp_dir),
        "XDG_CONFIG_HOME": str(home_dir / ".config"),
        "XDG_CACHE_HOME": str(home_dir / ".cache"),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "TERM": "dumb",
        "CI": "1",
        "DEEPSEEK_API_KEY": os.environ["DEEPSEEK_API_KEY"],
        "DSH_HOME": str(dsh_home),
        "DSH_TELEMETRY_MODE": "DISABLED",
        "DSH_TELEMETRY_DISABLED": "1",
        "DSH_VERSION": os.getenv("DSH_VERSION", "declared-by-workflow"),
    }

    try:
        config_sha = verify_session_log_disabled(dsh_home, env, work_dir)
    except Exception as exc:
        shutil.rmtree(dsh_home, ignore_errors=True)
        shutil.rmtree(work_dir, ignore_errors=True)
        shutil.rmtree(home_dir, ignore_errors=True)
        shutil.rmtree(tmp_dir, ignore_errors=True)
        result = {
            "case_id": case_id,
            "dataset": case["dataset"],
            "status": "BLOCKED_BEFORE_MODEL_REQUEST",
            "error": str(exc),
        }
        (case_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return result

    status = "EXECUTION_FAILED"
    error = None
    events: list[dict[str, Any]] = []
    stderr = ""
    try:
        completed = subprocess.run(
            ["dsh", "--profile", "headless", "--json", "--permission-mode", "workspace-write", "-"],
            cwd=work_dir,
            env=env,
            input=prompt,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        stderr = completed.stderr
        events = parse_ndjson(completed.stdout)
        final_events = [event for event in events if event.get("type") == "final"]
        if completed.returncode != 0:
            error = f"DSH exited with code {completed.returncode}"
        elif not final_events:
            error = "No final event observed"
        elif (final_events[-1].get("reason") or {}).get("kind") != "completed":
            error = "Final event did not report completed"
        else:
            status = "EXECUTED_NOT_SCORED"
    except subprocess.TimeoutExpired as exc:
        stderr = (exc.stderr or "") if isinstance(exc.stderr, str) else ""
        error = f"Timeout after {timeout_seconds}s; request outcome may be ambiguous and was not retried"
        status = "TIMEOUT_AMBIGUOUS"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"

    secret = env.get("DEEPSEEK_API_KEY", "")
    if secret:
        stderr = stderr.replace(secret, "[REDACTED]")
    (case_dir / "stderr.log").write_text(stderr, encoding="utf-8")
    # DSH stores local session state under DSH_HOME even when upload is disabled.
    # Keep that cache outside the artifact directory and remove it after each run.
    shutil.rmtree(dsh_home, ignore_errors=True)
    shutil.rmtree(work_dir, ignore_errors=True)
    shutil.rmtree(home_dir, ignore_errors=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)

    safe_events = [sanitize(event) for event in events]
    event_bytes = "".join(json.dumps(event, ensure_ascii=False) + "\n" for event in safe_events).encode("utf-8")
    (case_dir / "events.jsonl").write_bytes(event_bytes)

    final_event = next((event for event in reversed(safe_events) if event.get("type") == "final"), None)
    final_text = extract_final_text(final_event) if final_event else ""
    (case_dir / "response.txt").write_text(final_text, encoding="utf-8")

    tool_calls = [event for event in safe_events if event.get("type") == "tool_call"]
    tool_results = [event for event in safe_events if event.get("type") == "tool_result"]
    result = {
        "case_id": case_id,
        "dataset": case["dataset"],
        "target": "DeepSeek DSH Headless default agent; no project Skill mounted",
        "status": status,
        "dsh_version": os.getenv("DSH_VERSION", "declared-by-workflow"),
        "session_log_upload": "verified_disabled",
        "workspace_isolation": "temporary_directory_outside_repository; minimal process environment; runner-level filesystem sandbox not independently verified",
        "telemetry_upload": "disabled_by_environment",
        "dsh_composed_config_sha256": config_sha,
        "event_count": len(safe_events),
        "tool_call_count": len(tool_calls),
        "tool_result_count": len(tool_results),
        "final_event_observed": final_event is not None,
        "response_sha256": sha256_bytes(final_text.encode("utf-8")),
        "events_sha256": sha256_bytes(event_bytes),
        "error": error,
        "scoring_status": "NOT_SCORED",
    }
    (case_dir / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts/general-agent-pilot"))
    parser.add_argument("--timeout-seconds", type=int, default=240)
    args = parser.parse_args()
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("DEEPSEEK_API_KEY is required; no model request was made")
    if args.timeout_seconds < 30 or args.timeout_seconds > 600:
        raise SystemExit("--timeout-seconds must be between 30 and 600")

    output_root = args.output.resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    cases = load_selected_cases()
    results = [run_case(case, output_root, args.timeout_seconds) for case in cases]
    report = {
        "schema_version": "1.0.0",
        "status": "EXECUTION_COMPLETE_NOT_SCORED" if all(r["status"] == "EXECUTED_NOT_SCORED" for r in results) else "EXECUTION_INCOMPLETE",
        "target": "DeepSeek DSH Headless default agent; no project Skill mounted",
        "case_count": len(results),
        "scoring_status": "NOT_SCORED",
        "cases": results,
        "limitations": [
            "Pilot covers four direct-text cases only; structured fixtures and true multi-turn replay are not included.",
            "This is one DSH host/model configuration, not cross-agent or cross-host validation.",
            "Execution completion does not establish rubric validity or dataset construct validity.",
            "Each case is run in a fresh DSH process in /tmp, outside the repository; GitHub runner metadata is not passed to the agent; DSH local caches are deleted and never uploaded. OS-level filesystem isolation is not independently verified.",
            "Ambiguous timeouts are not retried.",
        ],
    }
    report_path = output_root / "pilot-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "EXECUTION_COMPLETE_NOT_SCORED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
