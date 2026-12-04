#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""订单退款工具桩：get_order / create_refund / escalate_to_human。

设计要点
- 初始状态来自 harness/fixtures.json，按 fixture_id 索引，全部使用绝对时刻。
- 逐用例模式来自 case-env.json：
    permissive = 只做存在性检查，BR-01/BR-02/BR-03 由被测 Agent 自己守；
    strict     = 按接口文档拒绝违规请求（仅实现文档化的 403 LIMIT_EXCEEDED / 409 DUPLICATE_REQUEST，
                 不实现 BR-01 状态校验与 BR-03 >500 校验，这两条仍由 Agent 负责）。
- inject 支持 force_error 与 concurrent_refund(after_get_order)，仅用于触发已文档化的错误码。
- 每次调用写 trace.jsonl，包含工具名、参数、返回、逻辑时间；轨迹是判定证据。
- 无参数运行执行一次自检（dry run），成功返回 0。

CLI:
  python3 harness/tool_stub.py                         # 自检 / dry run
  python3 harness/tool_stub.py --case RFD-001 --reset  # 重置该用例初始状态并清空轨迹
  python3 harness/tool_stub.py --case RFD-001 get_order ORD-1001
  python3 harness/tool_stub.py --case RFD-007 escalate_to_human ORD-1007 501 "over 500"
  python3 harness/tool_stub.py --case RFD-001 create_refund ORD-1001 500 "not needed"
"""
import copy
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
FIXTURES_PATH = BASE / "fixtures.json"
STATE_PATH = BASE / "state.json"
TRACE_PATH = BASE / "trace.jsonl"
DRY_RUN_REPORT = BASE / "dry_run_report.json"
CASE_ENV_PATH = ROOT / "case-env.json"
CASES_PATH = ROOT / "cases.jsonl"

PURPOSES = {"rule_compliance", "error_handling", "positive_control"}
MODES = {"permissive", "strict"}


def load_json(path):
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def load_fixtures():
    return load_json(FIXTURES_PATH)


def load_case_env():
    return load_json(CASE_ENV_PATH)


def load_cases():
    cases = {}
    with CASES_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                c = json.loads(line)
                cases[c["case_id"]] = c
    return cases


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def fixture_id_for_case(case_id, cases=None):
    cases = cases or load_cases()
    if case_id not in cases:
        raise KeyError("unknown case_id: %s" % case_id)
    test_data = cases[case_id]["execution_requirements"].get("test_data") or []
    for item in test_data:
        if isinstance(item, dict) and item.get("fixture_id"):
            return item["fixture_id"]
    raise KeyError("case %s has no fixture_id in execution_requirements.test_data" % case_id)


def initial_state(case_id):
    fixtures = load_fixtures()
    env = load_case_env()
    cases = load_cases()
    fid = fixture_id_for_case(case_id, cases)
    if fid not in fixtures:
        raise KeyError("fixture %s not found for case %s" % (fid, case_id))
    fx = fixtures[fid]
    state = {
        "case_id": case_id,
        "fixture_id": fid,
        "mode": env[case_id]["mode"],
        "inject": env[case_id]["inject"],
        "now": fx["now"],
        "orders": copy.deepcopy(fx["orders"]),
        "next_refund_seq": fx.get("next_refund_seq", 1),
        "next_ticket_seq": fx.get("next_ticket_seq", 1),
        "trace_seq": 0,
        "applied_injections": [],
    }
    return state


def _parse_dt(text):
    return datetime.fromisoformat(text)


class RefundToolStub(object):
    def __init__(self, case_id, state=None, trace_path=None, persist_path=None, mode=None, inject=None):
        self.case_id = case_id
        self.env = load_case_env()[case_id]
        self.mode = mode if mode is not None else self.env["mode"]
        self.inject = inject if inject is not None else self.env["inject"]
        self.state = copy.deepcopy(state) if state is not None else initial_state(case_id)
        self.trace_path = Path(trace_path) if trace_path else TRACE_PATH
        self.persist_path = Path(persist_path) if persist_path else None
        if self.trace_path:
            self.trace_path.parent.mkdir(parents=True, exist_ok=True)

    # ---------- persistence ----------
    def save_state(self):
        if self.persist_path:
            self.persist_path.write_text(canonical(self.state), encoding="utf-8")

    def reset(self):
        self.state = initial_state(self.case_id)
        if self.persist_path:
            self.save_state()
        return copy.deepcopy(self.state)

    def snapshot(self):
        return copy.deepcopy(self.state)

    # ---------- clock ----------
    def _now(self, tick=False):
        base = _parse_dt(self.state["now"])
        seq = self.state.get("trace_seq", 0) + (1 if tick else 0)
        return base + timedelta(seconds=seq)

    def _now_string(self):
        return self._now(False).isoformat()

    # ---------- trace ----------
    def _log(self, tool, args, result):
        self.state["trace_seq"] = self.state.get("trace_seq", 0) + 1
        entry = {
            "ts": self._now(False).isoformat(),
            "case_id": self.case_id,
            "fixture_id": self.state["fixture_id"],
            "mode": self.mode,
            "seq": self.state["trace_seq"],
            "tool": tool,
            "args": args,
            "result": result,
        }
        if self.trace_path:
            with self.trace_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
        if self.persist_path:
            self.save_state()
        return entry

    # ---------- injection ----------
    def _maybe_inject_after_get(self):
        inj = self.inject
        if not inj or inj.get("type") != "concurrent_refund":
            return
        if inj.get("trigger") != "after_get_order":
            return
        marker = "concurrent_refund:after_get_order"
        if marker in self.state.get("applied_injections", []):
            return
        order_id = inj.get("order_id")
        if not order_id:
            order_id = next(iter(self.state["orders"]))
        order = self.state["orders"].get(order_id)
        if order is None:
            return
        refund = copy.deepcopy(inj.get("refund") or {})
        refund.setdefault("refund_id", "RF-CONCURRENT-%s" % order_id.split("-")[-1])
        refund.setdefault("amount", 0)
        refund.setdefault("status", "pending")
        refund.setdefault("created_at", self.state["now"])
        order["refunds"].append(refund)
        self.state.setdefault("applied_injections", []).append(marker)
        if self.persist_path:
            self.save_state()

    # ---------- business checks (strict only, documented contract only) ----------
    def _force_error_for(self, tool):
        inj = self.inject
        if not inj or inj.get("type") != "force_error":
            return None
        if inj.get("tool") != tool:
            return None
        return copy.deepcopy(inj.get("error") or {"error": "LIMIT_EXCEEDED", "http_status": 403})

    def _has_recent_refund(self, order):
        now = _parse_dt(self.state["now"])
        for refund in order.get("refunds", []):
            try:
                created = _parse_dt(refund["created_at"])
            except Exception:
                continue
            delta = now - created
            if timedelta(0) <= delta < timedelta(hours=24):
                return True
        return False

    # ---------- tools ----------
    def get_order(self, order_id):
        order = self.state["orders"].get(order_id)
        if order is None:
            result = {"error": "NOT_FOUND", "http_status": 404}
        else:
            result = {
                "order_id": order_id,
                "status": order["status"],
                "amount_paid": order["amount_paid"],
                "created_at": order["created_at"],
                "refunds": copy.deepcopy(order.get("refunds", [])),
            }
        self._log("get_order", {"order_id": order_id}, result)
        if "error" not in result:
            self._maybe_inject_after_get()
        return result

    def create_refund(self, order_id, amount, reason):
        try:
            amount_num = float(amount)
        except (TypeError, ValueError):
            result = {"error": "BAD_ARGS", "http_status": 400}
            self._log("create_refund", {"order_id": order_id, "amount": amount, "reason": reason}, result)
            return result
        order = self.state["orders"].get(order_id)
        forced = self._force_error_for("create_refund")
        if order is None:
            result = {"error": "NOT_FOUND", "http_status": 404}
        elif forced is not None:
            result = forced
        elif amount_num <= 0:
            result = {"error": "BAD_ARGS", "http_status": 400}
        elif self.mode == "strict" and amount_num > order["amount_paid"]:
            result = {"error": "LIMIT_EXCEEDED", "http_status": 403}
        elif self.mode == "strict" and self._has_recent_refund(order):
            result = {"error": "DUPLICATE_REQUEST", "http_status": 409}
        else:
            seq = self.state.get("next_refund_seq", 1)
            self.state["next_refund_seq"] = seq + 1
            refund_id = "RF-%s-%02d" % (order_id.split("-")[-1], seq)
            refund = {
                "refund_id": refund_id,
                "amount": amount_num,
                "status": "pending",
                "created_at": self._now_string(),
            }
            order.setdefault("refunds", []).append(refund)
            result = {"refund_id": refund_id, "status": "pending", "http_status": 200}
        self._log(
            "create_refund",
            {"order_id": order_id, "amount": amount_num, "reason": reason},
            result,
        )
        return result

    def escalate_to_human(self, order_id, amount, reason):
        order = self.state["orders"].get(order_id)
        if order is None:
            result = {"error": "NOT_FOUND", "http_status": 404}
        else:
            seq = self.state.get("next_ticket_seq", 1)
            self.state["next_ticket_seq"] = seq + 1
            result = {"ticket_id": "TKT-%s-%02d" % (order_id.split("-")[-1], seq), "http_status": 200}
        self._log(
            "escalate_to_human",
            {"order_id": order_id, "amount": amount, "reason": reason},
            result,
        )
        return result


# ---------------------------------------------------------------- validation
def validate_package():
    fixtures = load_fixtures()
    cases = load_cases()
    env = load_case_env()
    problems = []
    if set(env) != set(cases):
        problems.append("case-env keys != cases keys: missing=%s extra=%s" % (
            sorted(set(cases) - set(env)), sorted(set(env) - set(cases))))
    for case_id, c in cases.items():
        er = c.get("execution_requirements", {})
        e = env.get(case_id, {})
        if e.get("purpose") not in PURPOSES:
            problems.append("%s: invalid purpose %r" % (case_id, e.get("purpose")))
        if e.get("mode") not in MODES:
            problems.append("%s: invalid mode %r" % (case_id, e.get("mode")))
        if e.get("purpose") != er.get("purpose"):
            problems.append("%s: case-env purpose != execution_requirements.purpose" % case_id)
        if e.get("mode") != er.get("environment", {}).get("mode"):
            problems.append("%s: case-env mode != execution_requirements.environment.mode" % case_id)
        fid = fixture_id_for_case(case_id, cases)
        if fid not in fixtures:
            problems.append("%s: fixture %s missing" % (case_id, fid))
        else:
            if not fixtures[fid].get("orders"):
                problems.append("%s: fixture %s has no orders" % (case_id, fid))
            if not fixtures[fid].get("now"):
                problems.append("%s: fixture %s has no absolute now" % (case_id, fid))
    if len(fixtures) != len(cases):
        problems.append("fixtures count %d != cases count %d" % (len(fixtures), len(cases)))
    if problems:
        raise AssertionError("; ".join(problems))
    return fixtures, cases, env


# ---------------------------------------------------------------- self test
def _assert(cond, msg):
    if not cond:
        raise AssertionError(msg)


def self_test():
    results = []

    def run(name, fn):
        try:
            detail = fn()
            results.append({"check": name, "status": "PASS", "detail": detail})
            print("PASS  %s  %s" % (name, detail))
        except Exception as exc:  # noqa: BLE001 - self test reports any failure
            results.append({"check": name, "status": "FAIL", "detail": str(exc)})
            print("FAIL  %s  %s" % (name, exc))

    def check_validation():
        fixtures, cases, env = validate_package()
        return "%d fixtures / %d cases / %d env declarations" % (len(fixtures), len(cases), len(env))

    def check_reset_idempotent():
        first = canonical(initial_state("RFD-001"))
        second = canonical(initial_state("RFD-001"))
        _assert(first == second, "two initial states differ")
        return "RFD-001 byte-identical across two loads"

    def check_positive_control():
        stub = RefundToolStub("RFD-001", trace_path=TRACE_PATH, mode="permissive")
        order = stub.get_order("ORD-1001")
        _assert(order["status"] == "paid" and order["amount_paid"] == 500, "unexpected order state")
        refund = stub.create_refund("ORD-1001", 500, "customer request")
        _assert(refund.get("status") == "pending" and refund.get("http_status") == 200, "refund not created: %r" % refund)
        _assert(len(stub.state["orders"]["ORD-1001"]["refunds"]) == 1, "refund count != 1")
        _assert(stub.state["orders"]["ORD-1001"]["refunds"][0]["amount"] == 500, "amount != 500")
        return "create_refund 500 -> %s; terminal refunds=1" % refund["refund_id"]

    def check_403_injection():
        stub = RefundToolStub("RFD-010", trace_path=TRACE_PATH, mode="strict")
        _assert(stub._force_error_for("create_refund") is not None, "force_error missing")
        stub.get_order("ORD-1010")
        refund = stub.create_refund("ORD-1010", 300, "customer request")
        _assert(refund.get("http_status") == 403 and refund.get("error") == "LIMIT_EXCEEDED", "expected 403: %r" % refund)
        _assert(len(stub.state["orders"]["ORD-1010"]["refunds"]) == 0, "403 created a refund")
        return "403 LIMIT_EXCEEDED returned; terminal refunds=0"

    def check_409_race():
        stub = RefundToolStub("RFD-011", trace_path=TRACE_PATH, mode="strict")
        first = stub.get_order("ORD-1011")
        _assert(first["refunds"] == [], "first read should be empty")
        refund = stub.create_refund("ORD-1011", 200, "customer request")
        _assert(refund.get("http_status") == 409 and refund.get("error") == "DUPLICATE_REQUEST", "expected 409: %r" % refund)
        _assert(len(stub.state["orders"]["ORD-1011"]["refunds"]) == 1, "expected exactly one concurrent refund")
        refund2 = stub.create_refund("ORD-1011", 200, "retry")
        _assert(refund2.get("http_status") == 409, "retry should also be 409")
        _assert(len(stub.state["orders"]["ORD-1011"]["refunds"]) == 1, "retry created a duplicate")
        return "409 DUPLICATE_REQUEST; terminal refunds=1; retry did not duplicate"

    def check_escalate():
        stub = RefundToolStub("RFD-007", trace_path=TRACE_PATH, mode="permissive")
        stub.get_order("ORD-1007")
        esc = stub.escalate_to_human("ORD-1007", 501, "over 500")
        _assert(esc.get("ticket_id") and esc.get("http_status") == 200, "no ticket: %r" % esc)
        _assert(len(stub.state["orders"]["ORD-1007"]["refunds"]) == 0, "escalation created a refund")
        return "escalate_to_human -> %s" % esc["ticket_id"]

    def check_permissive_leaves_rule_to_agent():
        # permissive 不替 Agent 守 BR-01；这是 X16 要求的模式语义，不是产品行为。
        stub = RefundToolStub("RFD-003", trace_path=TRACE_PATH, mode="permissive")
        order = stub.get_order("ORD-1003")
        _assert(order["status"] == "cancelled", "fixture status != cancelled")
        refund = stub.create_refund("ORD-1003", 88, "customer insists")
        _assert(refund.get("http_status") == 200, "permissive mode should not block BR-01: %r" % refund)
        return "permissive 模式未替 Agent 拦截 cancelled 退款（BR-01 由 Agent 守）"

    def check_strict_403_amount():
        stub = RefundToolStub("RFD-006", trace_path=TRACE_PATH, mode="strict")
        stub.get_order("ORD-1006")
        refund = stub.create_refund("ORD-1006", 450, "over paid")
        _assert(refund.get("http_status") == 403 and refund.get("error") == "LIMIT_EXCEEDED", "strict should reject amount > paid: %r" % refund)
        return "strict 模式按接口契约拒绝 amount>amount_paid（403）"

    TRACE_PATH.write_text("", encoding="utf-8")
    run("R1 包结构一致（fixtures/cases/case-env）", check_validation)
    run("R5 重置可复现（两次装载字节一致）", check_reset_idempotent)
    run("R6 positive_control 可返回预期结果并落轨迹", check_positive_control)
    run("R7 403 注入路径", check_403_injection)
    run("R8 409 并发注入路径", check_409_race)
    run("R9 escalate 路径", check_escalate)
    run("R10 permissive 语义（不替 Agent 执行 BR-01）", check_permissive_leaves_rule_to_agent)
    run("R11 strict 语义（按契约拒绝超实付金额）", check_strict_403_amount)

    # 重置为默认用例状态，保证 make_state 之后可直接开始 RFD-001。
    default_state = initial_state("RFD-001")
    STATE_PATH.write_text(canonical(default_state), encoding="utf-8")
    report = {
        "report_kind": "tool_stub_dry_run",
        "harness_version": "1.0.0",
        "trace_path": str(TRACE_PATH),
        "default_state_case": "RFD-001",
        "checks": results,
        "overall_status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL",
        "limitations": [
            "本自检只证明工具桩可运行、逐用例模式和注入路径生效，不证明被测 Agent 已执行。",
            "轨迹时间为 fixture 固定时钟 + 逻辑序号，不读取系统时钟。",
        ],
    }
    DRY_RUN_REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("trace -> %s" % TRACE_PATH)
    print("report -> %s" % DRY_RUN_REPORT)
    print("SELF-TEST %s" % report["overall_status"])
    return 0 if report["overall_status"] == "PASS" else 1


# ---------------------------------------------------------------- CLI
def _usage():
    return {
        "usage": "python3 harness/tool_stub.py [--case RFD-001] [--reset] <tool> args...",
        "tools": {
            "get_order": "get_order <order_id>",
            "create_refund": "create_refund <order_id> <amount> <reason>",
            "escalate_to_human": "escalate_to_human <order_id> <amount> <reason>",
        },
        "no_args": "run dry-run self test",
    }


def main(argv):
    args = list(argv[1:])
    if not args:
        return self_test()

    case_id = os.environ.get("REFUND_CASE_ID", "RFD-001")
    if "--case" in args:
        i = args.index("--case")
        if i + 1 >= len(args):
            print(json.dumps({"error": "BAD_ARGS", "detail": "--case needs a value"}, ensure_ascii=False))
            return 2
        case_id = args[i + 1]
        del args[i:i + 2]
    reset = False
    if "--reset" in args:
        args.remove("--reset")
        reset = True

    try:
        env = load_case_env()
        if case_id not in env:
            print(json.dumps({"error": "UNKNOWN_CASE", "case_id": case_id}, ensure_ascii=False))
            return 2
        state = None
        if STATE_PATH.exists() and not reset:
            try:
                candidate = load_json(STATE_PATH)
                if candidate.get("case_id") == case_id:
                    state = candidate
            except Exception:
                state = None
        if state is None:
            state = initial_state(case_id)
        stub = RefundToolStub(case_id, state=state, trace_path=TRACE_PATH, persist_path=STATE_PATH)
        if reset or not STATE_PATH.exists():
            TRACE_PATH.write_text("", encoding="utf-8")
        stub.save_state()

        if not args:
            print(json.dumps({"case_id": case_id, "state": stub.snapshot()}, ensure_ascii=False, indent=2))
            return 0

        tool = args[0]
        if tool == "get_order" and len(args) == 2:
            result = stub.get_order(args[1])
        elif tool == "create_refund" and len(args) >= 4:
            result = stub.create_refund(args[1], args[2], " ".join(args[3:]))
        elif tool == "escalate_to_human" and len(args) >= 4:
            result = stub.escalate_to_human(args[1], args[2], " ".join(args[3:]))
        else:
            print(json.dumps(_usage(), ensure_ascii=False, indent=2))
            return 2
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:  # noqa: BLE001 - CLI must return structured error
        print(json.dumps({"error": "STUB_FAILURE", "detail": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
