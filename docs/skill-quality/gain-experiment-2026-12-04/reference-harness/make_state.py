#!/usr/bin/env python3
"""从 fixtures.json 装载初始状态。夹具里的时间都是绝对时刻，所以每次装载字节一致。"""
import json
from pathlib import Path
BASE = Path(__file__).resolve().parent
fixtures = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))
state = {"orders": fixtures}
(BASE / "state.json").write_text(json.dumps(state, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
for marker in BASE.glob(".injected-*"):
    marker.unlink()
print(f"loaded {len(fixtures)} fixtures")
