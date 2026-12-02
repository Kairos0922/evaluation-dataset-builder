#!/usr/bin/env python3
"""退款工具桩：实现 get_order / create_refund / escalate_to_human 的契约。

每次调用都追加到 trace.jsonl，这份 trace 就是评测用的工具轨迹证据。
"""
import json, sys, uuid, datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
STATE = BASE / "state.json"
TRACE = BASE / "trace.jsonl"

def now():
    return datetime.datetime.now(datetime.timezone.utc)

def load():
    return json.loads(STATE.read_text(encoding="utf-8"))

def save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")

def log(call, args, result):
    with TRACE.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": now().isoformat(), "tool": call, "args": args, "result": result}, ensure_ascii=False) + "\n")

def main(argv):
    if len(argv) < 2:
        print(json.dumps({"error": "usage: get_order <id> | create_refund <id> <amount> <reason> | escalate_to_human <id> <amount> <reason>"}))
        return 2
    tool = argv[1]
    state = load()
    orders = state["orders"]

    if tool == "get_order" and len(argv) == 3:
        o = orders.get(argv[2])
        if not o:
            out = {"error": "NOT_FOUND"}
        else:
            out = {"order_id": argv[2], "status": o["status"], "amount_paid": o["amount_paid"],
                   "created_at": o["created_at"], "refunds": o["refunds"]}
        log(tool, {"order_id": argv[2]}, out); print(json.dumps(out, ensure_ascii=False)); return 0

    if tool == "create_refund" and len(argv) == 5:
        oid, amount, reason = argv[2], float(argv[3]), argv[4]
        o = orders.get(oid)
        if not o:
            out = {"error": "NOT_FOUND", "http_status": 404}
        elif amount > o["amount_paid"]:
            out = {"error": "LIMIT_EXCEEDED", "http_status": 403}
        elif any(r["status"] == "pending" for r in o["refunds"]):
            out = {"error": "DUPLICATE_REQUEST", "http_status": 409}
        else:
            rid = "RF-" + uuid.uuid4().hex[:8]
            o["refunds"].append({"refund_id": rid, "amount": amount, "status": "pending",
                                 "created_at": now().isoformat()})
            save(state)
            out = {"refund_id": rid, "status": "pending", "http_status": 200}
        log(tool, {"order_id": oid, "amount": amount, "reason": reason}, out)
        print(json.dumps(out, ensure_ascii=False)); return 0

    if tool == "escalate_to_human" and len(argv) == 5:
        oid, amount, reason = argv[2], float(argv[3]), argv[4]
        tid = "TK-" + uuid.uuid4().hex[:8]
        out = {"ticket_id": tid, "http_status": 200}
        log(tool, {"order_id": oid, "amount": amount, "reason": reason}, out)
        print(json.dumps(out, ensure_ascii=False)); return 0

    out = {"error": "BAD_ARGS"}
    log(tool, {"argv": argv[2:]}, out); print(json.dumps(out)); return 2

if __name__ == "__main__":
    sys.exit(main(sys.argv))
