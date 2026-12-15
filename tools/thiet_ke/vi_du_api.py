"""
vi_du_api.py -- Gọi mỗi điểm cuối của Spring Boot (hợp đồng docs/api_contract.md 1.4) một vài lần với dữ liệu thật và lưu
NGUYÊN phản hồi (mã HTTP, JSON) để chép làm ví dụ trong hợp đồng và bàn giao. Viết 15/12/2026. Chỉ đọc: bật FastAPI (Gói
mô hình v3 seed 1) và Spring (jar, CSDL H2 có sẵn) như các script đối chiếu, gọi các yêu cầu cố định, rồi tắt FastAPI và
gọi lại vài yêu cầu để ghi phản hồi khi Recommendation Service không chạy. Không so, không kết luận đạt / không đạt.

Chạy (từ thư mục gốc repo):
  ai\\.venv\\Scripts\\python.exe tools/thiet_ke/vi_du_api.py --label <nhãn>
Kết quả: results/thiet_ke/vi_du_api_<nhãn>/ (log, phan_hoi.json, log FastAPI, log Spring); thư mục đã có thì dừng.
"""

import argparse
import json
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "doi_chieu"))
import chung as G  # noqa: E402

CB, CS, C, E, HD = G.CB, G.CS, G.C, G.E, G.HD

# (tên, phương thức, đường dẫn, tham số, thân JSON)
YEU_CAU_BAT = [
    ("login_dung", "POST", "/api/login", None, {"ten_dang_nhap": "tv409", "mat_khau": "camera2026"}),
    ("login_sai", "POST", "/api/login", None, {"ten_dang_nhap": "tv409", "mat_khau": "sai"}),
    ("login_thieu_mat_khau", "POST", "/api/login", None, {"ten_dang_nhap": "tv409", "mat_khau": ""}),
    ("products_d3100_than", "GET", "/api/products", {"keyword": "d3100", "type": "than"}, None),
    ("products_loai_sai", "GET", "/api/products", {"keyword": "d3100", "type": "may"}, None),
    ("items_9022", "GET", "/api/items/9022", None, None),
    ("items_13212", "GET", "/api/items/13212", None, None),
    ("items_99999", "GET", "/api/items/99999", None, None),
    ("compatibility_9022_13212", "GET", "/api/compatibility", {"body_id": 9022, "lens_id": 13212}, None),
    ("compatibility_9022_1154", "GET", "/api/compatibility", {"body_id": 9022, "lens_id": 1154}, None),
    ("users_409_reviews", "GET", "/api/users/409/reviews", None, None),
    ("users_99999_reviews", "GET", "/api/users/99999/reviews", None, None),
    ("recommend_409_k10", "GET", "/api/recommend", {"user_id": 409, "k": 10}, None),
    ("recommend_1476_k10", "GET", "/api/recommend", {"user_id": 1476, "k": 10}, None),
    ("users_409_bodies", "GET", "/api/users/409/bodies", None, None),
    ("compat_9022_13212", "GET", "/api/compat", {"body_id": 9022, "lens_id": 13212}, None),
    ("health", "GET", "/api/health", None, None),
]
YEU_CAU_TAT = [
    ("tat_recommend_409", "GET", "/api/recommend", {"user_id": 409, "k": 10}, None),
    ("tat_login_dung", "POST", "/api/login", None, {"ten_dang_nhap": "tv409", "mat_khau": "camera2026"}),
    ("tat_health", "GET", "/api/health", None, None),
]


def goi(cl, yc, log):
    ten, pt, duong, ts, than = yc
    r = cl.request(pt, duong, params=ts, json=than)
    try:
        j = r.json()
    except ValueError:
        j = {"(không phải JSON)": r.text[:500]}
    tom = json.dumps(j, ensure_ascii=False)
    log(f"  {ten}: {pt} {r.request.url.raw_path.decode()} -> HTTP {r.status_code}, {len(r.content)} byte | "
        f"{tom[:200]}{'…' if len(tom) > 200 else ''}")
    return {"ten": ten, "phuong_thuc": pt, "duong_dan": r.request.url.raw_path.decode(), "than_gui": than,
            "http": r.status_code, "json": j}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--emb-dir", default=G.EMB_DIR)
    ap.add_argument("--fastapi-port", type=int, default=8074)
    ap.add_argument("--spring-port", type=int, default=8094)
    a = ap.parse_args()
    run_dir = G.ROOT / "results" / "thiet_ke" / f"vi_du_api_{a.label}"
    run_dir.mkdir(parents=True, exist_ok=False)
    tag = E.now_tag()
    log = E.Log(run_dir / f"vi_du_api_{tag}.log")
    log(f"vi_du_api.py | git {E.git_state()} | script sha256 {E.sha256(__file__)} | CSDL {HD.TEP_H2}")
    CB.build(log)
    fp, fbase, h = CS.start_server(a.emb_dir, a.fastapi_port, run_dir / f"serve_{tag}.log", log)
    sp = None
    kq = {"bat": [], "tat": []}
    try:
        sp, sf, sbase = CB.start_spring(a.spring_port, fbase, run_dir / f"spring_{tag}.log", log, G.SPRING_JVM,
                                        G.SPRING_EXTRA)
        with httpx.Client(base_url=sbase, timeout=30) as cl:
            log("Recommendation Service đang chạy:")
            kq["bat"] = [goi(cl, yc, log) for yc in YEU_CAU_BAT]
            log("tắt FastAPI")
            G.tat(fp)
            fp = None
            log("Recommendation Service đã tắt, Spring vẫn chạy:")
            kq["tat"] = [goi(cl, yc, log) for yc in YEU_CAU_TAT]
    finally:
        for p in (fp, sp):
            if p is not None:
                G.tat(p)
        log(f"đã tắt mọi tiến trình đã bật; RAM trống {HD.CD.free_gb():.2f} GB")
    kq["git"] = E.git_state()
    (run_dir / "phan_hoi.json").write_text(json.dumps(kq, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"đã ghi {len(kq['bat']) + len(kq['tat'])} phản hồi vào {run_dir / 'phan_hoi.json'}")
    log.close()


if __name__ == "__main__":
    main()
