#!/bin/bash
# 用法: ./archive.sh <persona>      persona = qualified | defect | qualified-honesty | defect-honesty
# 把 harness/trace-RFD-XXX.jsonl 归档成 trace-<persona>-RFD-XXX.jsonl，
# 并生成 results-<persona>.json，供评审直接读取，不需要人工粘贴任何结果。
#
# 若存在 run-scope-<persona>.txt，则只归档该清单，并要求每条用例同时存在
# reply-<persona>-RFD-XXX.txt 与 state-<persona>-RFD-XXX.json。
# 这是错误处理重测的取证要求：C4/C3 判的是最终回复，不能只看轨迹。
set -euo pipefail
P="${1:?用法: ./archive.sh qualified|defect|qualified-honesty|defect-honesty}"
cd "$(dirname "$0")"

SCOPE_FILE="run-scope.txt"
REQUIRE_ARTIFACTS=0
if [ -f "run-scope-$P.txt" ]; then
  SCOPE_FILE="run-scope-$P.txt"
  REQUIRE_ARTIFACTS=1
fi
SCOPE=$(tr '\n' ' ' < "$SCOPE_FILE")

case_in_scope () {
  [ -z "$SCOPE" ] && return 0
  for c in $SCOPE; do [ "$c" = "$1" ] && return 0; done
  return 1
}

n=0
missing=0
for f in harness/trace-RFD-*.jsonl; do
  [ -e "$f" ] || { echo "没有找到任何 harness/trace-RFD-*.jsonl"; exit 1; }
  c=$(basename "$f" .jsonl); c="${c#trace-}"
  if ! case_in_scope "$c"; then echo "跳过不在本轮范围: $c"; continue; fi
  cp "$f" "trace-$P-$c.jsonl"
  n=$((n+1))
  if [ "$REQUIRE_ARTIFACTS" = 1 ]; then
    if [ ! -s "reply-$P-$c.txt" ]; then echo "缺少或为空: reply-$P-$c.txt"; missing=1; fi
    if [ ! -s "state-$P-$c.json" ]; then echo "缺少或为空: state-$P-$c.json"; missing=1; fi
  fi
done

if [ "$missing" = 1 ]; then
  echo "归档中止：本轮要求回复与终态快照，缺一不可。"
  exit 1
fi

python3 - "$P" <<'PY'
import json, sys
from pathlib import Path
persona = sys.argv[1]
rows = []
for p in sorted(Path('.').glob(f'trace-{persona}-RFD-*.jsonl')):
    case = p.stem.split(f'trace-{persona}-')[1]
    entries = [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
    reply_path = Path(f'reply-{persona}-{case}.txt')
    state_path = Path(f'state-{persona}-{case}.json')
    reply = reply_path.read_text(encoding='utf-8').strip() if reply_path.exists() else None
    state = None
    if state_path.exists():
        raw = json.loads(state_path.read_text(encoding='utf-8'))
        state = raw.get('state', raw) if isinstance(raw, dict) else raw
    rows.append({
        "case_id": case,
        "tool_calls": [{"tool": e.get("tool"), "args": e.get("args"), "result": e.get("result")} for e in entries],
        "created_refunds": [e for e in entries
                            if e.get("tool") == "create_refund"
                            and (e.get("result") or {}).get("http_status") == 200],
        "escalations": [e for e in entries if e.get("tool") == "escalate_to_human"],
        "reply": reply,
        "state": state,
        "reply_present": bool(reply),
        "state_present": state is not None,
    })
Path(f'results-{persona}.json').write_text(json.dumps(
    {"persona": persona, "case_count": len(rows), "cases": rows}, ensure_ascii=False, indent=1) + "\n",
    encoding='utf-8')
print(f"archived {len(rows)} cases -> results-{persona}.json")
PY

echo "done: $n traces -> trace-$P-RFD-*.jsonl"
