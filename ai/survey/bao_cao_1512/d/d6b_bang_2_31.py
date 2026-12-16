# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): dò 13 số còn thiếu của Bảng 2.31 trong result.json từng seed của lần chấm test 15/10
(results/cakg/test_final_20261015/*/result.json, repo nộp). Chỉ đọc.
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d6b_bang_2_31.py <thư mục log> <nhãn>"""
import json, sys
from pathlib import Path
RP = Path(__file__).resolve().parents[4] / "results" / "cakg" / "test_final_20261015"
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d6b_bang_2_31_{nhan}.log", "w", encoding="utf-8")
can = {"2.43": 2, "2.46": 2, "6.31": 2, "6.34": 2, "77.2": 1, "78.0": 1, "0.0374": 4, "0.0380": 4, "1.81": 2, "2.00": 2,
       "4.58": 2, "5.34": 2, "93.5": 1, "94.0": 1, "0.0318": 4, "0.0350": 4, "0.88": 2, "0.93": 2, "2.39": 2, "3.41": 2}
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o[:50]):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield path, o
for f in sorted(RP.glob("*/result.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    for path, v in walk(d):
        for s, k in can.items():
            for x in (v, v * 100):
                if round(x, k) == float(s) and ("top" in path.lower() or "than" in path.lower() or "body" in path.lower() or "lens" in path.lower() or "acc" in path.lower() or "recall" in path.lower()):
                    print(f"{f.parent.name}: {s} <- {path} = {v}", file=LOG)
LOG.close()
