"""
chup_anh_quyen.py -- Bật FastAPI + Spring Boot + Vite (chế độ api) như check_demo.py, chụp ảnh giao diện cho quyển bằng
tools/demo_e2e/chup_anh_quyen.mjs, rồi tắt FastAPI và chụp khung lỗi. Viết 12/12/2026.

Dùng lại hàm của check_demo.py (start_vite, kill), check_backend.py (build, start_spring), check_service.py (start_server),
cùng cổng, cùng tùy chọn JVM. Không đo, không kiểm; số liệu kiểm lấy ở check_demo.

Chạy (từ thư mục camera-store-nop):
  ai\\.venv\\Scripts\\python.exe ai/service/chup_anh_quyen.py --label <nhãn> --mat-na <mã người>
Kết quả: results/demo/chup_anh_quyen_<nhãn>/ (log, screens/, chup_up.json, chup_down.json, summary.json).
"""

import argparse
import json
import shutil
import subprocess
import sys

import check_demo as CD

CB, CS, C, E = CD.CB, CD.CS, CD.C, CD.E


def run_node(phase, web, run_dir, log, extra=()):
    node = shutil.which("node")
    cmd = [node, str(CD.E2E_DIR / "chup_anh_quyen.mjs"), "--phase", phase, "--web", web, "--out", str(run_dir), *extra]
    log(f"chụp ({phase}): {' '.join(cmd[1:])}")
    r = subprocess.run(cmd, cwd=C.ROOT, capture_output=True, text=True, encoding="utf-8", timeout=300)
    for line in r.stdout.splitlines():
        log(f"  | {line}")
    if r.returncode != 0:
        log(f"  LỖI node (mã {r.returncode}): {r.stderr[-2000:]}")
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--label", required=True)
    ap.add_argument("--mat-na", type=int, required=True)
    ap.add_argument("--fastapi-port", type=int, default=8061)
    ap.add_argument("--spring-port", type=int, default=8098)
    ap.add_argument("--vite-port", type=int, default=5173)
    a = ap.parse_args()
    run_dir = C.RESULTS_DIR / "demo" / f"chup_anh_quyen_{a.label}"
    run_dir.mkdir(parents=True, exist_ok=False)
    tag = E.now_tag()
    log = E.Log(run_dir / f"chup_{tag}.log")
    log(f"chup_anh_quyen | emb {a.emb_dir} | git {E.git_state()} | script sha256 {E.sha256(__file__)} | "
        f"chup_anh_quyen.mjs sha256 {E.sha256(CD.E2E_DIR / 'chup_anh_quyen.mjs')} | RAM trống {CD.free_gb()} GB")
    CB.build(log)
    rc = {}
    fp, fbase, h = CS.start_server(a.emb_dir, a.fastapi_port, run_dir / f"serve_{tag}.log", log)
    sp = vp = None
    try:
        sp, sf, sbase = CB.start_spring(a.spring_port, fbase, run_dir / f"spring_{tag}.log", log, CD.SPRING_JVM,
                                        CD.SPRING_EXTRA)
        vp, vf, web = CD.start_vite(a.vite_port, sbase + "/api", run_dir / f"vite_{tag}.log", log)
        rc["up"] = run_node("up", web, run_dir, log, ("--mat-na", str(a.mat_na)))
        log("tắt FastAPI")
        CD.kill(fp)
        fp = None
        rc["down"] = run_node("down", web, run_dir, log)
    finally:
        for p in (fp, sp, vp):
            if p is not None:
                CD.kill(p)
        log(f"đã tắt mọi tiến trình đã bật; RAM trống {CD.free_gb()} GB")
    res = {"git": E.git_state(), "health": h, "mat_na": a.mat_na, "node_exit": rc,
           "shots": sorted(p.name for p in (run_dir / "screens").glob("*.png"))}
    (run_dir / "summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = all(v == 0 for v in rc.values())
    log(f"KẾT QUẢ: {len(res['shots'])} ảnh, node {rc} -> {'XONG' if ok else 'LỖI'}")
    log.close()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
