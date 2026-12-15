"""
chup_anh_quyen.py -- Bật FastAPI + Spring Boot (CSDL H2) + Vite như check_demo.py, chụp ảnh giao diện cho quyển bằng
tools/demo_e2e/chup_anh_quyen.mjs, rồi tắt FastAPI và chụp hộp báo lỗi. Viết 12/12/2026; sửa 15/12/2026: chụp đủ 10 lớp
giao diện GD… (quyết định điều phối 15/12 mục 4.3) ở 200%, mỗi ảnh kiểm tiêu đề và thành phần của lớp; chép ảnh sang
docs/anh_quyen_1612/ kèm README (kích thước, sha256).

Dùng lại hàm của check_demo.py (start_vite, kill), check_backend.py (build, start_spring), check_service.py (start_server),
cùng cổng, cùng tùy chọn JVM. Không đo hiệu năng; số liệu kiểm lấy ở check_demo, kiểm thử hộp đen.

Chạy (từ thư mục gốc repo):
  ai\\.venv\\Scripts\\python.exe ai/service/chup_anh_quyen.py --label <nhãn> [--docs docs/anh_quyen_1612]
Kết quả: results/demo/chup_anh_quyen_<nhãn>/ (log, screens/, chup_up.json, chup_down.json, summary.json); với --docs:
thư mục đó (mới, không ghi đè) gồm ảnh và README.md.
"""

import argparse
import json
import shutil
import struct
import subprocess
import sys

import check_demo as CD

CB, CS, C, E = CD.CB, CD.CS, CD.C, CD.E


def run_node(phase, web, api, run_dir, log):
    node = shutil.which("node")
    cmd = [node, str(CD.E2E_DIR / "chup_anh_quyen.mjs"), "--phase", phase, "--web", web, "--api", api,
           "--out", str(run_dir)]
    log(f"chụp ({phase}): {' '.join(cmd[1:])}")
    r = subprocess.run(cmd, cwd=C.ROOT, capture_output=True, text=True, encoding="utf-8", timeout=300)
    for line in r.stdout.splitlines():
        log(f"  | {line}")
    if r.returncode != 0:
        log(f"  LỖI node (mã {r.returncode}): {r.stderr[-2000:]}")
    return r.returncode


def kich_thuoc_png(p):
    with open(p, "rb") as f:
        dau = f.read(24)
    assert dau[:8] == b"\x89PNG\r\n\x1a\n" and dau[12:16] == b"IHDR", p
    return struct.unpack(">II", dau[16:24])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--emb-dir", default="results/service/emb_v3_s1_goi")
    ap.add_argument("--label", required=True)
    ap.add_argument("--docs", default=None, help="thư mục tài liệu để chép ảnh (mới, không ghi đè)")
    ap.add_argument("--fastapi-port", type=int, default=8061)
    ap.add_argument("--spring-port", type=int, default=8098)
    ap.add_argument("--vite-port", type=int, default=5173)
    a = ap.parse_args()
    docs = C.ROOT / a.docs if a.docs else None
    if docs is not None and docs.exists():
        sys.exit(f"DỪNG: {docs} đã có (không ghi đè)")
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
        rc["up"] = run_node("up", web, sbase + "/api", run_dir, log)
        log("tắt FastAPI")
        CD.kill(fp)
        fp = None
        rc["down"] = run_node("down", web, sbase + "/api", run_dir, log)
    finally:
        for p in (fp, sp, vp):
            if p is not None:
                CD.kill(p)
        log(f"đã tắt mọi tiến trình đã bật; RAM trống {CD.free_gb()} GB")

    chup = [json.loads((run_dir / f"chup_{ph}.json").read_text(encoding="utf-8")) for ph in ("up", "down")
            if (run_dir / f"chup_{ph}.json").exists()]
    muc = [m for c in chup for m in c["shots"]]
    anh = []
    for m in muc:
        for f in [m["file"]] + ([m["phan_dau"]] if m.get("phan_dau") else []):
            w, hh = kich_thuoc_png(run_dir / "screens" / f)
            anh.append({"file": f, "lop": m["lop"], "rong": w, "cao": hh, "sha256": E.sha256(run_dir / "screens" / f),
                        "h1": m["h1"], "bao_loi": m["bao_loi"], "dung": m["dung"]})
    lop_da_chup = sorted({m["lop"] for m in muc if m["dung"]})
    checks = {"node_ok": all(v == 0 for v in rc.values()) and len(chup) == 2,
              "moi_anh_dung_lop": bool(muc) and all(m["dung"] for m in muc),
              "du_10_lop": len(lop_da_chup) == 10,
              "rong_2560": bool(anh) and all(x["rong"] == 2560 for x in anh),
              "khong_loi_console": all(c["no_console_error_except_http"] for c in chup)}
    res = {"git": E.git_state(), "health": h, "node_exit": rc, "lop_da_chup": lop_da_chup, "anh": anh, "checks": checks}
    (run_dir / "summary.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    ok = all(checks.values())
    for x in anh:
        log(f"  {x['file']}: {x['rong']} x {x['cao']} điểm ảnh, sha256 {x['sha256'][:12]}…")
    if ok and docs is not None:
        docs.mkdir(parents=True)
        for x in anh:
            shutil.copy2(run_dir / "screens" / x["file"], docs / x["file"])
            assert E.sha256(docs / x["file"]) == x["sha256"]
        dong = [f"# Ảnh giao diện cho quyển ({a.docs})", "",
                f"Sinh bởi `ai/service/chup_anh_quyen.py` và `tools/demo_e2e/chup_anh_quyen.mjs` (lần chạy "
                f"`results/demo/chup_anh_quyen_{a.label}`, commit `{res['git']['commit'][:7]}`, {chup[0]['browser']}). "
                "Không sửa tay: sửa script hoặc giao diện rồi chạy lại.", "",
                "Khung nhìn 1280 x 800 điểm, tỉ lệ 200% (ảnh rộng 2560 điểm ảnh), chụp cả trang. Mỗi ảnh đã kiểm: tiêu "
                "đề màn hình đúng lớp, có đủ thành phần của lớp theo bảng lớp giao diện (thuộc tính data-tp trong mã), "
                "không còn dòng đang tải. Dữ liệu: Khách tìm \"nikon 35mm 1.8g\" (ống kính); kiểm tra thân 9022 (Nikon "
                "D3100) với ống 13212 (Nikon AF-S DX 35mm f/1.8G); thành viên tv409. Ảnh dịch vụ tắt chụp sau khi tắt "
                "Recommendation Service.", "",
                "| Ảnh | Lớp giao diện | Kích thước (điểm ảnh) | Tiêu đề màn hình | Hộp báo lỗi | sha256 |",
                "|---|---|---|---|---|---|"]
        for x in anh:
            dong.append(f"| [{x['file']}]({x['file']}) | {x['lop']} | {x['rong']} x {x['cao']} | {x['h1']} | "
                        f"{x['bao_loi'] or ''} | `{x['sha256'][:16]}…` |")
        (docs / "README.md").write_text("\n".join(dong) + "\n", encoding="utf-8")
        log(f"đã chép {len(anh)} ảnh và README.md vào {docs}")
    log(f"KẾT QUẢ: {checks} -> {'ĐẠT' if ok else 'KHÔNG ĐẠT'}; {len(anh)} ảnh, lớp đã chụp {lop_da_chup}")
    log.close()
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
