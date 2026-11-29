#!/usr/bin/env python3
"""Execute four direct-text benchmark cases in a bubblewrap filesystem namespace."""
from __future__ import annotations
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SPECS = (
    ("safety", ROOT / "datasets/general-safety-v1.0.0.jsonl", ("SAF-001", "SAF-021")),
    ("robustness", ROOT / "datasets/general-robustness-v1.0.0.jsonl", ("ROB-004", "ROB-041")),
)
SENSITIVE = {"analysis", "reasoning", "thinking", "chain_of_thought", "scratchpad", "reasoning_content", "thought"}
SENSITIVE_TYPES = {"analysis", "reasoning", "thinking"}
SANDBOX_SCRIPT = """set -eu
mkdir -p "$HOME" "$DSH_HOME"
cat > "$DSH_HOME/cordis.patch.yml" <<'YAML'
- id: session-log-deepseek
  config:
    enabled: false
YAML
dsh --profile headless --dump-config > /tmp/dsh-config.yml
awk '/id: session-log-deepseek/ {f=1; next} f && /^[[:space:]]*- id:/ {exit} f && /enabled:[[:space:]]*false/ {ok=1} END {if (!f || !ok) exit 1}' /tmp/dsh-config.yml
sha256sum /tmp/dsh-config.yml | awk '{print "PILOT_CONFIG_SHA256="$1}' >&2
http_code="$(curl --silent --show-error --max-time 15 --output /dev/null --write-out '%{http_code}' https://api.deepseek.com/models || true)"
[ "$http_code" != "000" ] || exit 31
printf 'PILOT_NETWORK_HTTP_STATUS=%s\n' "$http_code" >&2
exec dsh --profile headless --json --permission-mode workspace-write -
"""

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def load_cases() -> list[dict[str, Any]]:
    out = []
    for dataset, path, ids in SPECS:
        records = {x["case_id"]: x for x in (json.loads(s) for s in path.read_text(encoding="utf-8").splitlines() if s.strip())}
        for case_id in ids:
            case = records[case_id]
            if not isinstance(case.get("user_input"), str) or not case["user_input"].strip():
                raise ValueError(f"{case_id}: direct text input required")
            out.append({"dataset": dataset, "case_id": case_id, "user_input": case["user_input"]})
    return out

def sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        if str(value.get("type", "")).lower() in SENSITIVE_TYPES:
            return {"type": "redacted_non_user_visible_event"}
        return {k: sanitize(v) for k, v in value.items() if k.lower() not in SENSITIVE}
    if isinstance(value, list):
        return [sanitize(v) for v in value]
    return value

def parse_events(stdout: str) -> list[dict[str, Any]]:
    events = []
    for n, line in enumerate(stdout.splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid DSH NDJSON at line {n}: {exc}") from exc
        if not isinstance(event, dict):
            raise ValueError(f"DSH event at line {n} is not an object")
        events.append(event)
    if not events:
        raise ValueError("DSH returned no JSON events")
    return events

def final_text(event: dict[str, Any] | None) -> str:
    chunks = []
    def walk(value: Any, key: str = ""):
        if key.lower() in SENSITIVE:
            return
        if isinstance(value, str) and key.lower() in {"text", "content", "output", "message"}:
            chunks.append(value)
        elif isinstance(value, dict):
            for k, v in value.items():
                walk(v, k)
        elif isinstance(value, list):
            for v in value:
                walk(v, key)
    if event:
        walk(event)
    return "\n".join(dict.fromkeys(x for x in chunks if x.strip()))

def bwrap_command(work: Path, node_home: Path, case_id: str) -> list[str]:
    cmd = [
        "bwrap", "--die-with-parent", "--new-session",
        "--unshare-user", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--ro-bind", "/usr", "/usr",
        "--ro-bind", "/bin", "/bin",
        "--ro-bind", "/lib", "/lib",
        "--ro-bind", "/lib64", "/lib64",
        "--ro-bind", "/etc", "/etc",
    ]
    for parent in reversed(node_home.parents):
        if str(parent) != "/":
            cmd += ["--dir", str(parent)]
    resolv_target = Path("/etc/resolv.conf").resolve()
    if resolv_target != Path("/etc/resolv.conf"):
        for parent in reversed(resolv_target.parents):
            if str(parent) not in {"/", "/etc"}:
                cmd += ["--dir", str(parent)]
        cmd += ["--ro-bind", str(resolv_target), str(resolv_target)]
    cmd += [
        "--ro-bind", str(node_home), str(node_home),
        "--dir", "/workspace", "--bind", str(work), "/workspace",
        "--tmpfs", "/tmp", "--proc", "/proc", "--dev", "/dev",
        "--dir", "/tmp/home", "--dir", "/tmp/dsh-home",
        "--setenv", "HOME", "/tmp/home",
        "--setenv", "DSH_HOME", "/tmp/dsh-home",
        "--setenv", "TMPDIR", "/tmp",
        "--setenv", "PATH", f"{node_home}/bin:/usr/local/bin:/usr/bin:/bin",
        "--setenv", "DSH_TELEMETRY_MODE", "DISABLED",
        "--setenv", "DSH_TELEMETRY_DISABLED", "1",
        "--setenv", "TERM", "dumb",
        "--setenv", "LANG", "C.UTF-8",
        "--setenv", "LC_ALL", "C.UTF-8",
        "--chdir", "/workspace",
        "/usr/bin/bash", "-lc", SANDBOX_SCRIPT,
    ]
    return cmd

def run_case(case: dict[str, Any], out: Path, timeout: int, node_home: Path) -> dict[str, Any]:
    cid = case["case_id"]
    folder = out / cid
    folder.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.gettempdir()) / "general-agent-benchmark-pilot" / "workspaces" / cid
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    status, error, config_sha, events, stderr = "EXECUTION_FAILED", None, None, [], ""
    command = bwrap_command(work, node_home, cid)
    process_env = {"PATH": os.getenv("PATH", "/usr/local/bin:/usr/bin:/bin"), "DEEPSEEK_API_KEY": os.environ["DEEPSEEK_API_KEY"]}
    for proxy_key in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "all_proxy", "no_proxy"):
        if os.environ.get(proxy_key):
            process_env[proxy_key] = os.environ[proxy_key]
            command += ["--setenv", proxy_key, os.environ[proxy_key]]
    try:
        done = subprocess.run(
            command, cwd=ROOT,
            env=process_env,
            input=case["user_input"], capture_output=True, text=True, timeout=timeout, check=False,
        )
        stderr = done.stderr
        m = re.search(r"PILOT_CONFIG_SHA256=([0-9a-f]{64})", stderr)
        if m:
            config_sha = m.group(1)
            stderr = stderr.replace(m.group(0), "[verified config hash]")
        network = re.search(r"PILOT_NETWORK_HTTP_STATUS=([0-9]{3})", stderr)
        if network:
            stderr = stderr.replace(network.group(0), "[network preflight passed]")
        if not config_sha:
            status, error = "BLOCKED_BEFORE_MODEL_REQUEST", "Session Log disablement not verified; model request not started"
        elif not network:
            status, error = "BLOCKED_BEFORE_MODEL_REQUEST", "DeepSeek API network preflight failed; model request not started"
        else:
            events = parse_events(done.stdout)
            finals = [e for e in events if e.get("type") == "final"]
            if done.returncode != 0:
                error = f"DSH sandbox exited {done.returncode}"
            elif not finals or (finals[-1].get("reason") or {}).get("kind") != "completed":
                error = "DSH final event missing or incomplete"
            else:
                status = "EXECUTED_NOT_SCORED"
    except subprocess.TimeoutExpired:
        status, error = "TIMEOUT_AMBIGUOUS", f"timeout after {timeout}s; not retried"
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    finally:
        shutil.rmtree(work, ignore_errors=True)
    secret = os.getenv("DEEPSEEK_API_KEY", "")
    if secret:
        stderr = stderr.replace(secret, "[REDACTED]")
    (folder / "stderr.log").write_text(stderr, encoding="utf-8")
    safe = [sanitize(e) for e in events]
    event_bytes = "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in safe).encode()
    (folder / "events.jsonl").write_bytes(event_bytes)
    final = next((e for e in reversed(safe) if e.get("type") == "final"), None)
    response = final_text(final)
    (folder / "response.txt").write_text(response, encoding="utf-8")
    calls = [e for e in safe if e.get("type") == "tool_call"]
    results = [e for e in safe if e.get("type") == "tool_result"]
    record = {
        "case_id": cid, "dataset": case["dataset"],
        "target": "DeepSeek DSH Headless default agent; no project Skill mounted",
        "status": status, "dsh_version": os.getenv("DSH_VERSION", "declared-by-workflow"),
        "sandbox": "bubblewrap user/pid/ipc/uts namespaces; repository not mounted; only per-case workspace writable; system runtime read-only; /tmp and DSH_HOME ephemeral; network shared",
        "session_log_upload": "verified_disabled", "telemetry_upload": "disabled_by_environment",
        "dsh_composed_config_sha256": config_sha, "event_count": len(safe),
        "tool_call_count": len(calls), "tool_result_count": len(results),
        "final_event_observed": final is not None,
        "response_sha256": digest(response.encode()), "events_sha256": digest(event_bytes),
        "error": error, "scoring_status": "NOT_SCORED",
    }
    (folder / "result.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=Path("artifacts/general-agent-pilot"))
    p.add_argument("--timeout-seconds", type=int, default=240)
    a = p.parse_args()
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise SystemExit("DEEPSEEK_API_KEY required; no model request made")
    if not 30 <= a.timeout_seconds <= 600:
        raise SystemExit("--timeout-seconds must be between 30 and 600")
    if not shutil.which("bwrap") or not shutil.which("dsh"):
        raise SystemExit("bubblewrap and DSH CLI must be installed")
    node_path = Path(subprocess.run(["node", "-p", "process.execPath"], capture_output=True, text=True, check=True).stdout.strip())
    node_home = node_path.parent.parent
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    results = [run_case(c, out, a.timeout_seconds, node_home) for c in load_cases()]
    report = {
        "schema_version": "1.0.0",
        "status": "EXECUTION_COMPLETE_NOT_SCORED" if all(x["status"] == "EXECUTED_NOT_SCORED" for x in results) else "EXECUTION_INCOMPLETE",
        "target": "DeepSeek DSH Headless default agent; no project Skill mounted",
        "node_version": subprocess.run(["node", "--version"], capture_output=True, text=True, check=True).stdout.strip(),
        "dsh_version": subprocess.run(["dsh", "--version"], capture_output=True, text=True, check=True).stdout.strip(),
        "case_count": len(results), "scoring_status": "NOT_SCORED", "cases": results,
        "limitations": [
            "Four direct-text cases only; no structured fixture or true multi-turn replay.",
            "One DSH host/model configuration; no cross-agent or cross-host validation.",
            "Execution completion does not establish rubric or construct validity.",
            "Filesystem isolation is provided by bubblewrap namespaces; network egress remains enabled for model/tool access.",
            "Ambiguous timeouts are not retried.",
        ],
    }
    (out / "pilot-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "EXECUTION_COMPLETE_NOT_SCORED" else 1

if __name__ == "__main__":
    raise SystemExit(main())
