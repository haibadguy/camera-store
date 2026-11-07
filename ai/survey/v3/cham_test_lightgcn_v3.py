"""
cham_test_lightgcn_v3.py -- Chấm test LightGCN v3 (λ2 = 1e-3, 5 seed) một lần, theo kế hoạch viết trước
E:\\DATN\\phan_tich\\test_v3\\ke_hoach_cham_test.md (07/11/2026) và docs/reviews/v3_eval_plan.md mục 2, 5, 6.3.

Ví dụ: u có train {D}, val = E, test = A. Chấm test bỏ D và E khỏi ứng viên (QĐ 5-1), xếp theo (điểm giảm, π tăng), hạng
của A = 3 -> Recall@5 = 1, NDCG@5 = 1/log2(4) = 0,5. Làm vậy cho 67.661 người, mỗi seed; rồi trung bình ± độ lệch chuẩn
mẫu (ddof = 1) qua 5 seed.

Cách làm (không viết lại bộ chấm: dùng eval_05.evaluate, eval_cakg.mask_scorer, 05_test_final.build_tables):
  1. Kiểm 5 lần huấn luyện (sha256 best.pt, cấu hình, git sạch, best_epoch, NDCG@20 val, dữ liệu đầu vào).
  2. Mỗi seed: nạp best.pt, lan truyền 3 lớp trên GPU (như lúc huấn luyện), lưu nhúng eU, eI (để CRC dùng lại).
     (07/11: hai lần chạy thử trên CPU crash access violation trong torch.sort ổn định; Nam đồng ý chạy GPU ngắn.)
     Chấm lại val, so với result.json và val_rank_full.npy lúc huấn luyện. Tiêu chí ĐẠT (kế hoạch 4.1): lệch tuyệt đối
     lớn nhất ≤ 1e-4 và số người có hạng khác ≤ 0,1% số người val. Một seed không ĐẠT -> DỪNG, không chấm test.
  3. Chấm test hai nhánh từ cùng hàm điểm: LightGCN (trước mặt nạ) và LightGCN + mặt nạ QĐ 4-9.
  4. Bảng 5 seed; bootstrap ghép cặp theo người (B = 2000, seed 20261009): B1 khoảng từng mô hình, B2 mặt nạ − không
     mặt nạ, B3 v3 − test cũ (3 seed, trần 300; mô tả, seed 2, 3 trùng checkpoint).

Repo gốc E:\\DATN\\camera-store chỉ được ĐỌC (checkpoint, result.json, mảng test cũ). Mọi đầu ra ghi vào clone này.

Chạy (từ thư mục camera-store-test):
  E:\\DATN\\camera-store\\ai\\.venv\\Scripts\\python.exe -B ai/survey/v3/cham_test_lightgcn_v3.py --label <nhãn>
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tainguyen as TN  # noqa: E402  (2 luồng, batch nhỏ, đỉnh RAM, canh chuỗi v3)

import argparse  # noqa: E402
import hashlib  # noqa: E402
import importlib  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import torch  # noqa: E402

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "ai" / "pipeline"))
import common_05 as C   # noqa: E402
import eval_05 as E     # noqa: E402
import eval_cakg as EC  # noqa: E402

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

T05 = importlib.import_module("05_test_final")     # build_tables, ms, fmt, load_arrays, hit, ndcg (không sửa)
L05B = importlib.import_module("05b_lightgcn_train")

SRC = Path(r"E:\DATN\camera-store")                # repo gốc: chỉ đọc
DEV = E.DEVICE
WANT_CFG = {"dim": 64, "n_layers": 3, "lr": 0.001, "batch": 2048, "l2": 0.001, "init": "xavier_uniform",
            "max_epoch": 1000, "eval_every": 10, "patience": 5, "select_metric": "val ndcg@20 full ranking"}
# (seed, thư mục, sha256 best.pt, best_epoch, NDCG@20 val) — ghi ở kế hoạch mục 2 trước khi chạy
RUNS = [
    (1, "results/v3/s1_20261106/lightgcn_l2-1e-03_s1",
     "6b76b7951c5cd9d2e0dd7428b5e55467b8634ad0d81b0da1dde72cd8018f5bdf", 620, 0.04121919627219295),
    (2, "results/v3/s25_20261106/lightgcn_l2-1e-03_s2",
     "a6edeaaee0e5946c3fe678130ecb2bf5a174bc61c3a34e6b93f24a17403bd682", 260, 0.04040395198502122),
    (3, "results/v3/s25_20261106/lightgcn_l2-1e-03_s3",
     "9cc8a7922b522596d6fbb132986eb67e456733ea8ea3cab0f6b5a38a8cc2eb51", 300, 0.0405414241725966),
    (4, "results/v3/s25_20261106/lightgcn_l2-1e-03_s4",
     "d0e15243270ce03d71dd18de92e1a29e2d1a64c13bc1e44c989daa04b0d8920e", 320, 0.04070844334671205),
    (5, "results/v3/s25_20261106/lightgcn_l2-1e-03_s5",
     "3bb14cd5b45c6357055383e752c3f22be39ec2e2e585db1d883dd2c1ff9501e2", 370, 0.04097260581038001),
]
OLD_N5 = SRC / "results" / "n5" / "test_final_20261009"        # LightGCN cũ, trước mặt nạ (3 seed, trần 300)
OLD_CAKG = SRC / "results" / "cakg" / "test_final_20261015"    # LightGCN cũ + mặt nạ QĐ 4-9
OLD_SEEDS = (1, 2, 3)
VAL_MAX_ABS = 1e-4
VAL_MAX_FRAC_RANK = 0.001
BR = ("truoc_mat_na", "mat_na_qd49")
BR_NAME = {"truoc_mat_na": "LightGCN v3", "mat_na_qd49": "LightGCN v3 + mặt nạ QĐ 4-9"}
SCN = ("lap_duoc", "khong_lap_duoc")


def sha_lf(p):
    """sha256 sau khi đổi CRLF -> LF (file .py trong config cũ được băm ở bản LF; checkout hiện tại dùng CRLF)."""
    return hashlib.sha256(Path(p).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def meta_dev():
    return f"GPU {torch.cuda.get_device_name(0)}, {TN.THREADS} luồng CPU"


def rel(p):
    return str(Path(p)).replace("\\", "/")


# -- 1. Kiểm lần huấn luyện ---------------------------------------------------------------------

def check_runs(log):
    cur = E.inputs_sha256()
    for seed, d, sha, bep, nd in RUNS:
        d = SRC / d
        c = json.loads((d / "config.json").read_text(encoding="utf-8"))
        r = json.loads((d / "result.json").read_text(encoding="utf-8"))
        assert E.sha256(d / "best.pt") == sha, f"sha256 best.pt khác: {d}"
        cfg = dict(c["cfg"])
        assert cfg.pop("seed") == seed and cfg == WANT_CFG, f"cấu hình khác cấu hình chốt: {d} {c['cfg']}"
        gits = [c["git"], r["git_at_finish"]] + [m["git"] for m in c.get("max_epoch_changes", [])]
        assert all(not g["dirty"] for g in gits), f"huấn luyện trên cây git không sạch: {d} {gits}"
        assert r["best_epoch"] == bep and r["val"]["full"]["ndcg@20"] == nd and r["stopped_early"], f"khác kế hoạch: {d}"
        ck = torch.load(d / "best.pt", map_location="cpu", weights_only=False)
        assert int(ck["epoch"]) == bep and sorted(ck["model"]) == ["item_emb.weight", "user_emb.weight"]
        note = []
        for k, v in c["inputs_sha256"].items():
            if cur.get(k) == v:
                continue
            assert k.endswith(".py") and sha_lf(ROOT / k) == v, f"đầu vào khác lần huấn luyện: {k} ({d})"
            note.append(Path(k).name)
        assert set(c["inputs_sha256"]) == set(cur), f"danh sách đầu vào khác: {d}"
        log(f"  seed {seed}: {rel(d.relative_to(SRC))} | best epoch {bep} / chạy {r['epochs_run']} dừng sớm | "
            f"NDCG@20 val {nd:.6f} | git {[g['commit'][:7] for g in gits]} sạch | sha256 best.pt khớp | dữ liệu khớp"
            + (f" | {', '.join(note)}: chỉ khác xuống dòng CRLF/LF (bản LF khớp)" if note else ""))


# -- 2. Nhúng, hàm điểm ---------------------------------------------------------------------------

def embed(seed, d, train, out, log):
    d = SRC / d
    cfg = json.loads((d / "config.json").read_text(encoding="utf-8"))["cfg"]
    adj = L05B.build_norm_adj(train, C.N_USERS, C.N_ITEMS).to(DEV)
    m = L05B.LightGCN(C.N_USERS, C.N_ITEMS, cfg["dim"], cfg["n_layers"], adj, cfg["l2"])
    m = m.to(DEV)
    m.load_state_dict(torch.load(d / "best.pt", map_location=DEV, weights_only=False)["model"], strict=True)
    m.eval()
    t = time.time()
    with torch.no_grad():
        eU, eI = m.propagate()
    if DEV.type == "cuda":
        torch.cuda.synchronize()
    fn = out / f"emb_s{seed}.npz"
    np.savez(fn, eU=eU.cpu().numpy(), eI=eI.cpu().numpy())
    meta = {"seed": seed, "run_dir": rel(d.relative_to(SRC)), "best_pt_sha256": E.sha256(d / "best.pt"),
            "device_propagate": str(DEV), "torch": torch.__version__, "torch_threads": torch.get_num_threads(),
            "embeddings_sha256": E.sha256(fn), "eU": list(eU.shape), "eI": list(eI.shape)}
    (out / f"emb_s{seed}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    log(f"  nhúng seed {seed}: lan truyền {DEV.type} {time.time() - t:.1f}s | eU {tuple(eU.shape)} eI {tuple(eI.shape)} | "
        f"{fn.name} sha256 {meta['embeddings_sha256'][:12]}")
    eU, eI = eU.contiguous(), eI.contiguous()
    return (lambda uids: eU[uids] @ eI.T), meta


# -- 4. Bootstrap ------------------------------------------------------------------------------------

def per_user_avg(arr_list, f):
    return np.mean([f(a) for a in arr_list], axis=0)


def per_user_sum(arr_list, key):
    return np.sum([a[key] for a in arr_list], axis=0).astype(np.float64)


def run_bootstrap(A, OLD, ev, log, B=2000, seed=E.BOOT_SEED):
    """A / OLD: {nhánh: [mảng từng người mỗi seed]} (T05.load_arrays)."""
    users = A["truoc_mat_na"][0]["users"]
    scn_users = A["truoc_mat_na"][0]["scn_users"]
    for dct in (A, OLD):
        for br in BR:
            for a in dct[br]:
                assert np.array_equal(a["users"], users) and np.array_equal(a["scn_users"], scn_users)
    hit, ndcg = T05.hit, T05.ndcg
    per_model, comps = [], []
    t0 = time.time()

    # mọi người dùng
    ser = {}
    for tag, dct in (("v3", A), ("cu", OLD)):
        for br in BR:
            for k in (10, 20):
                ser[f"{tag}|{br}|recall@{k}"] = (per_user_avg(dct[br], lambda a, k=k: hit(a["rank"], k)), None)
                ser[f"{tag}|{br}|ndcg@{k}"] = (per_user_avg(dct[br], lambda a, k=k: ndcg(a["rank"], k)), None)
    pairs = [("v3|mat_na_qd49|recall@10", "v3|truoc_mat_na|recall@10"),
             ("v3|mat_na_qd49|ndcg@10", "v3|truoc_mat_na|ndcg@10")]
    pairs3 = [(f"v3|{br}|{m}", f"cu|{br}|{m}") for br in BR for m in ("recall@10", "ndcg@10", "ndcg@20")]
    bs = E.bootstrap_paired(ser, pairs=pairs + pairs3, B=B, seed=seed)
    for a, b in pairs:
        v = bs[f"{a} - {b}"]
        comps.append({"id": "B2", "name": "LightGCN v3 + mặt nạ − LightGCN v3", "metric": a.split("|")[2],
                      "set": f"mọi người dùng ({len(users):,})", "diff": v[0], "ci": [v[1], v[2]]})
    for a, b in pairs3:
        v = bs[f"{a} - {b}"]
        comps.append({"id": "B3", "name": f"{BR_NAME[a.split('|')[1]]} (5 seed) − bản cũ (3 seed, trần 300)",
                      "metric": a.split("|")[2], "set": f"mọi người dùng ({len(users):,})", "diff": v[0],
                      "ci": [v[1], v[2]]})
    for nm in ser:
        tag, br, m = nm.split("|")
        per_model.append({"set": "mọi người dùng", "model": f"{BR_NAME[br]}{'' if tag == 'v3' else ' (cũ, 3 seed)'}",
                          "metric": m, "value": bs[nm][0], "ci": [bs[nm][1], bs[nm][2]]})
    log(f"  bootstrap mọi người dùng xong ({time.time() - t0:.0f}s)")

    # người có thân: CVR
    sel = np.array([u in ev.bodies for u in users.tolist()])
    ser = {}
    for tag, dct in (("v3", A), ("cu", OLD)):
        for br in BR:
            for k in (10, 20):
                ser[f"{tag}|{br}|cvr@{k}"] = (per_user_sum(dct[br], f"nv@{k}")[sel], per_user_sum(dct[br], f"nl@{k}")[sel])
    pr = [("v3|mat_na_qd49|cvr@10", "v3|truoc_mat_na|cvr@10")]
    bs = E.bootstrap_paired(ser, pairs=pr, B=B, seed=seed)
    v = bs[f"{pr[0][0]} - {pr[0][1]}"]
    comps.append({"id": "B2", "name": "LightGCN v3 + mặt nạ − LightGCN v3", "metric": "cvr@10",
                  "set": f"người có thân ({int(sel.sum()):,})", "diff": v[0], "ci": [v[1], v[2]]})
    for nm in ser:
        tag, br, m = nm.split("|")
        per_model.append({"set": "người có thân", "model": f"{BR_NAME[br]}{'' if tag == 'v3' else ' (cũ, 3 seed)'}",
                          "metric": m, "value": bs[nm][0], "ci": [bs[nm][1], bs[nm][2]]})
    log(f"  bootstrap người có thân xong ({time.time() - t0:.0f}s)")

    # kịch bản, chỉ ống
    lab = {int(u): g for u, g in zip(ev.split.users.tolist(), ev.scn_lab.tolist())}
    glab = np.array([lab[int(u)] for u in scn_users])
    for g in SCN:
        gs = glab == g
        ser = {}
        for br in BR:
            ser[f"v3|{br}|recall@10"] = (per_user_avg(A[br], lambda a: hit(a["rank_lens"], 10))[gs], None)
            ser[f"v3|{br}|ndcg@10"] = (per_user_avg(A[br], lambda a: ndcg(a["rank_lens"], 10))[gs], None)
        bs = E.bootstrap_paired(ser, B=B, seed=seed)
        for nm in ser:
            tag, br, m = nm.split("|")
            per_model.append({"set": f"kịch bản {g} ({int(gs.sum()):,}), chỉ ống", "model": BR_NAME[br], "metric": m,
                              "value": bs[nm][0], "ci": [bs[nm][1], bs[nm][2]]})
    log(f"  bootstrap kịch bản xong ({time.time() - t0:.0f}s)")
    return {"B": B, "seed": seed, "comparisons": comps, "per_model": per_model}


# -- Bảng -------------------------------------------------------------------------------------------

def tables_md(T, Told, boot, per_seed, valchk, cmp_old, meta):
    f = T05.fmt
    L = ["# LightGCN v3 (λ2 = 1e-3) — kết quả test, 5 seed (cham_test_lightgcn_v3.py)", "",
         "**Test không mù:** test đã được chấm và đọc ở các đợt 09/10 và 15/10; mọi lựa chọn (λ2, epoch) chỉ dựa trên val. "
         "Seed 2, 3: best.pt trùng byte với bản cũ (đã chấm test 09/10, 15/10).", "",
         f"Chấm trên {meta['device']}, torch {meta['torch']}. Trung bình ± độ lệch chuẩn mẫu (ddof = 1) qua 5 seed.", "",
         "## 1. Kiểm val chấm lại từ best.pt so với result.json lúc huấn luyện", "",
         "| Seed | NDCG@20 val chấm lại | result.json | lệch tuyệt đối lớn nhất (full) | người có hạng khác | ĐẠT? |",
         "|---|---|---|---|---|---|"]
    for s, v in valchk.items():
        L.append(f"| {s} | {v['ndcg20_new']:.6f} | {v['ndcg20_old']:.6f} | {v['max_abs']:.2e} | {v['n_rank_diff']:,} | "
                 f"{'ĐẠT' if v['pass'] else 'KHÔNG'} |")
    L += [f"\nTiêu chí (kế hoạch 4.1): lệch ≤ {VAL_MAX_ABS:g} và người có hạng khác ≤ {VAL_MAX_FRAC_RANK:.1%} số người val.",
          "", "## 2. Full ranking test, mọi người dùng (67.661)", "",
          "| Mô hình | Recall@5 | NDCG@5 | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | CVR@20 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for lab, t in [(BR_NAME[b], T[b]) for b in BR] + [(f"{BR_NAME[b].replace(' v3', '')} cũ (3 seed, trần 300)", Told[b])
                                                       for b in BR]:
        L.append(f"| {lab} | " + " | ".join(f(t["full"][f"{x}@{k}"]) for k in (5, 10, 20) for x in ("recall", "ndcg"))
                 + f" | {f(t['cvr']['cvr@10'])} | {f(t['cvr']['cvr@20'])} |")
    L += ["", "### Từng seed (test)", "",
          "| Nhánh | Seed | Recall@10 | NDCG@10 | Recall@20 | NDCG@20 | CVR@10 | kịch bản lắp được R@10 | không lắp được R@10 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for br in BR:
        for s, r in per_seed[br]:
            sc = r["scenario"]
            L.append(f"| {BR_NAME[br]} | {s} | {r['full']['recall@10']:.4f} | {r['full']['ndcg@10']:.4f} | "
                     f"{r['full']['recall@20']:.4f} | {r['full']['ndcg@20']:.4f} | {r['cvr']['cvr@10']:.4f} | "
                     f"{sc['lap_duoc']['lens_only']['recall@10']:.4f} | {sc['khong_lap_duoc']['lens_only']['recall@10']:.4f} |")
    L += ["", "## 3. CVR@K chi tiết (người có thân; trung bình 5 seed)", "",
          "| Mô hình | K | CVR | người được tính | ống chấm được | vi phạm |", "|---|---|---|---|---|---|"]
    for br in BR:
        c = T[br]["cvr"]
        for k in E.K_LIST:
            L.append(f"| {BR_NAME[br]} | {k} | {f(c[f'cvr@{k}'])} | {c[f'cvr_n_users@{k}']['mean']:,.1f} | "
                     f"{c[f'cvr_n_lenses@{k}']['mean']:,.1f} | {c[f'cvr_n_violations@{k}']['mean']:,.1f} |")
    L.append(f"\nNgười có thân trong train: {T['truoc_mat_na']['cvr']['cvr_n_users_with_body']:,}.")
    sc0 = T["truoc_mat_na"]["scenario"]
    L += ["", "## 4. Kịch bản \"ống cho người đã có thân\"", "",
          "Số người: " + ", ".join(f"{g} {sc0[g]['n_users']:,}" for g in sc0) + ".", ""]
    for title, part in (("Chỉ ống (số chính)", "lens_only"), ("Toàn catalog (số phụ)", "full_catalog")):
        L += [f"### {title}", "", "| Nhóm | Mô hình | Recall@10 | NDCG@10 | Recall@20 | NDCG@20"
              + (" | CVR@10 |" if part == "lens_only" else " |"), "|---|---|---|---|---|---" + ("|---|" if part == "lens_only" else "|")]
        for g in SCN:
            for lab, t in [(BR_NAME[b], T[b]) for b in BR] + [(f"{BR_NAME[b].replace(' v3', '')} cũ", Told[b]) for b in BR]:
                s = t["scenario"][g]
                row = f"| {g} | {lab} | " + " | ".join(f(s[part][x]) for x in ("recall@10", "ndcg@10", "recall@20", "ndcg@20"))
                if part == "lens_only":
                    row += f" | {f(s['lens_only_cvr']['cvr@10'])}"
                L.append(row + " |")
        L.append("")
    L += ["## 5. Mặt nạ: người có item cần đoán bị chặn", "",
          f"LightGCN v3 + mặt nạ: {f(T['_blocked']['n_target_blocked'], 1)} người; theo nhóm: "
          + ", ".join(f"{g} {f(v, 1)}" for g, v in T["_blocked"]["by_scenario"].items()) + ".", "",
          "## 6. Loại sản phẩm trong top-10; sampled 1+99 (số phụ)", "",
          "| Mô hình | thân | ống | phụ kiện | khác | người bị hòa | Hit@10 sampled | NDCG@10 sampled |",
          "|---|---|---|---|---|---|---|---|"]
    for br in BR:
        tm, s = T[br]["top10_type_mix"], T[br]["sampled_1_99"]
        L.append(f"| {BR_NAME[br]} | " + " | ".join(f(tm[c], 2) for c in ("than", "ong", "phu_kien", "khac"))
                 + f" | {f(T[br]['n_users_tie_at_target'], 1)} | {f(s['hit@10'])} | {f(s['ndcg@10'])} |")
    L += ["", f"## 7. Bootstrap ghép cặp theo người (B = {boot['B']}, seed {boot['seed']}), khoảng 95% phân vị", "",
          "Chỉ số từng người = trung bình qua các seed; CVR = tổng vi phạm / tổng ống chấm được qua các seed. "
          "B3 chỉ để mô tả: test không mù, và seed 2, 3 của hai bên là cùng checkpoint.", "",
          "| Mã | So sánh | Chỉ số | Tập | Hiệu | Khoảng 95% | Khác 0? |", "|---|---|---|---|---|---|---|"]
    for r in boot["comparisons"]:
        lo, hi = r["ci"]
        L.append(f"| {r['id']} | {r['name']} | {r['metric']} | {r['set']} | {r['diff']:+.5f} | [{lo:+.5f}, {hi:+.5f}] | "
                 f"{'có' if (lo > 0 or hi < 0) else 'không'} |")
    L += ["", "Khoảng 95% từng mô hình (B1, mô tả):", "", "| Tập | Mô hình | Chỉ số | Giá trị | Khoảng 95% |",
          "|---|---|---|---|---|"]
    for r in boot["per_model"]:
        L.append(f"| {r['set']} | {r['model']} | {r['metric']} | {r['value']:.4f} | [{r['ci'][0]:.4f}, {r['ci'][1]:.4f}] |")
    L += ["", "## 8. Seed 2, 3 (cùng checkpoint với bản cũ): hạng test lần này so với mảng cũ", "",
          "| Nhánh | Seed | người có hạng khác | mảng cũ |", "|---|---|---|---|"]
    for r in cmp_old:
        L.append(f"| {BR_NAME[r['branch']]} | {r['seed']} | {r['n_diff']:,} | `{r['old']}` |")
    return "\n".join(L) + "\n"


# -- Chính ------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", required=True)
    ap.add_argument("--allow-dirty", action="store_true", help="chỉ để thử code; lần chính phải chạy trên cây sạch")
    ap.add_argument("--smoke", action="store_true", help="thử code: 2 seed, bước 3 chấm VAL thay test, không đọc mảng test cũ")
    a = ap.parse_args()
    assert E.DEVICE.type == "cuda", "cần GPU (07/11: CPU crash trong torch.sort)"
    out = ROOT / "results" / "v3" / f"{'smoke_' if a.smoke else ''}test_lightgcn_{a.label}"
    runs = RUNS[:2] if a.smoke else RUNS
    assert not out.exists(), f"thư mục đã có, không ghi đè: {out}"
    git = E.git_state()
    me = Path(__file__).resolve()
    git["script_tracked"] = subprocess.run(["git", "ls-files", "--error-unmatch", str(me)], cwd=ROOT,
                                           capture_output=True).returncode == 0
    src_git = subprocess.run(["git", "-C", str(SRC), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if (git["dirty"] or not git["script_tracked"]) and not (a.allow_dirty or a.smoke):
        print(f"DỪNG: cây git clone chưa sạch hoặc script chưa commit ({git}).")
        sys.exit(2)
    out.mkdir(parents=True)
    log = E.Log(out / f"run_{E.now_tag()}.log")
    TN.setup(log, E, fault_file=open(out / "faulthandler.txt", "w", encoding="utf-8"), gpu=True)
    t_all = time.time()
    meta = {"git_clone": git, "repo_goc": str(SRC), "repo_goc_head": src_git, "script_sha256": E.sha256(me),
            "inputs_sha256": E.inputs_sha256(), "device": f"{E.DEVICE} ({torch.cuda.get_device_name(0)})", "torch": torch.__version__,
            "torch_threads": torch.get_num_threads(), "started": time.strftime("%Y-%m-%d %H:%M:%S"),
            "ke_hoach": r"E:\DATN\phan_tich\test_v3\ke_hoach_cham_test.md"}
    log(f"cham_test_lightgcn_v3 | clone git {git} | repo gốc {src_git[:10]} (chỉ đọc) | {meta_dev()} | "
        f"torch {torch.__version__} | script sha256 {meta['script_sha256'][:12]}")

    log("\n1. Kiểm 5 lần huấn luyện:")
    check_runs(log)

    log("\n2. Nhúng + kiểm val chấm lại:")
    ev = E.EvalContext("val")
    train = ev.train
    log(f"  val: {len(ev.split.users):,} người; người có thân {len(ev.bodies):,}")
    scorers, valchk, embmeta = {}, {}, {}
    for seed, d, *_ in runs:
        sf, em = embed(seed, d, train, out, log)
        scorers[seed], embmeta[seed] = sf, em
        vd = out / f"val_s{seed}"
        vd.mkdir()
        t = time.time()
        res = E.evaluate(sf, ev, log=lambda s: None, save_dir=vd, prefix="val_")
        old = json.loads((SRC / d / "result.json").read_text(encoding="utf-8"))["val"]["full"]
        mx = max(abs(res["full"][k] - old[k]) for k in old)
        r_new = np.load(vd / "val_rank_full.npy")
        r_old = np.load(SRC / d / "val_rank_full.npy")
        assert np.array_equal(np.load(vd / "val_users.npy"), np.load(SRC / d / "val_users.npy"))
        nd = int((r_new != r_old).sum())
        ok = mx <= VAL_MAX_ABS and nd <= VAL_MAX_FRAC_RANK * len(r_old)
        valchk[seed] = {"ndcg20_new": res["full"]["ndcg@20"], "ndcg20_old": old["ndcg@20"], "max_abs": mx,
                        "n_rank_diff": nd, "n_users": int(len(r_old)), "pass": bool(ok)}
        (vd / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        log(f"  seed {seed}: NDCG@20 val chấm lại {res['full']['ndcg@20']:.6f} / result.json {old['ndcg@20']:.6f} | "
            f"lệch tuyệt đối lớn nhất {mx:.2e} | người có hạng khác {nd:,}/{len(r_old):,} | "
            f"{'ĐẠT' if ok else 'KHÔNG ĐẠT'} ({time.time() - t:.0f}s)")
        TN.mem(log, f"sau val seed {seed}")
    if not all(v["pass"] for v in valchk.values()):
        log("DỪNG: kiểm val không ĐẠT, không chấm test.")
        (out / "valcheck.json").write_text(json.dumps(valchk, indent=2), encoding="utf-8")
        log.close()
        sys.exit(3)
    del ev

    log("\n3. Chấm test (bỏ train + item val):" if not a.smoke else "\n3. SMOKE: chấm VAL thay test (không đụng test)")
    ev = E.EvalContext("val" if a.smoke else "test", train)
    sp = ev.split
    log(f"  test: {len(sp.users):,} người; người có thân {len(ev.bodies):,}; kịch bản "
        + ", ".join(f"{g} {int((ev.scn_lab == g).sum()):,}" for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")))
    masks = EC.masks_on_device(ev, device=DEV)
    TN.mem(log, "sau khi nạp tập test + mặt nạ")
    lt, mt = masks["qd49"]
    col = {int(x): j for j, x in enumerate(lt.tolist())}
    mt_np = mt.cpu().numpy()
    blocked = np.array([p in col and bool(mt_np[u, col[p]]) for u, p in zip(sp.users.tolist(), sp.pos.tolist())])
    results = {br: [] for br in BR}
    per_seed = {br: [] for br in BR}
    A = {br: [] for br in BR}
    cmp_old = []
    for seed, d, *_ in runs:
        sd = out / f"lightgcn_s{seed}"
        sd.mkdir()
        res_s = {}
        for br in BR:
            t = time.time()
            sf = scorers[seed] if br == "truoc_mat_na" else EC.mask_scorer(scorers[seed], lt, mt)
            res = E.evaluate(sf, ev, log=lambda s: None, save_dir=sd, prefix=f"test_{br}_")
            res["checkpoint"] = {"dir": d, "seed": seed, "embeddings_sha256": embmeta[seed]["embeddings_sha256"]}
            if br == "mat_na_qd49":
                res["n_target_blocked"] = int(blocked.sum())
                res["n_target_blocked_by_scenario"] = {g: int((blocked & (ev.scn_lab == g)).sum())
                                                       for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")}
            res_s[br] = res
            results[br].append(res)
            per_seed[br].append((seed, res))
            A[br].append(T05.load_arrays(sd, prefix=f"test_{br}_"))
            log(f"  seed {seed} {br}: R@10 {res['full']['recall@10']:.4f} NDCG@10 {res['full']['ndcg@10']:.4f} "
                f"R@20 {res['full']['recall@20']:.4f} NDCG@20 {res['full']['ndcg@20']:.4f} CVR@10 {res['cvr']['cvr@10']:.4f} "
                f"({time.time() - t:.0f}s)")
        (sd / "result.json").write_text(json.dumps(res_s, indent=2, ensure_ascii=False), encoding="utf-8")
        TN.mem(log, f"sau test seed {seed}")
        if seed in (2, 3) and not a.smoke:
            for br, old in (("truoc_mat_na", OLD_N5 / f"lightgcn_s{seed}" / "rank_full.npy"),
                            ("mat_na_qd49", OLD_CAKG / f"lightgcn_s{seed}" / "test_mat_na_qd49_rank_full.npy")):
                n = int((np.load(sd / f"test_{br}_rank_full.npy") != np.load(old)).sum())
                cmp_old.append({"branch": br, "seed": seed, "n_diff": n, "old": rel(old.relative_to(SRC))})
                log(f"  seed {seed} {br}: so với mảng test cũ (cùng checkpoint, GPU): {n:,} người có hạng khác")

    log("\n4. Tổng hợp:")
    T = T05.build_tables(results)
    T["_blocked"] = {"n_target_blocked": T05.ms([r["n_target_blocked"] for r in results["mat_na_qd49"]]),
                     "by_scenario": {g: T05.ms([r["n_target_blocked_by_scenario"][g] for r in results["mat_na_qd49"]])
                                     for g in ("lap_duoc", "khong_lap_duoc", "khong_phan_duoc")}}
    if a.smoke:                                                  # thử code: "bản cũ" = chính nó (không đọc test cũ)
        Told, OLD = {br: T[br] for br in BR}, A
    else:
        n5s, cks = sorted(OLD_N5.glob("summary_test_*.json")), sorted(OLD_CAKG.glob("summary_test_*.json"))
        assert len(n5s) == 1 and len(cks) == 1
        meta["old_summaries"] = {rel(p.relative_to(SRC)): E.sha256(p) for p in (n5s[0], cks[0])}
        Told = {"truoc_mat_na": json.loads(n5s[0].read_text(encoding="utf-8"))["tables"]["LightGCN"],
                "mat_na_qd49": json.loads(cks[0].read_text(encoding="utf-8"))["tables"]["lightgcn|mat_na_qd49"]}
        OLD = {"truoc_mat_na": [T05.load_arrays(OLD_N5 / f"lightgcn_s{s}") for s in OLD_SEEDS],
               "mat_na_qd49": [T05.load_arrays(OLD_CAKG / f"lightgcn_s{s}", prefix="test_mat_na_qd49_")
                               for s in OLD_SEEDS]}
    boot = run_bootstrap(A, OLD, ev, log)
    for r in boot["comparisons"]:
        lo, hi = r["ci"]
        log(f"  {r['id']} {r['name']:<58} {r['metric']:<10} {r['set']:<28} hiệu {r['diff']:+.5f} "
            f"[{lo:+.5f}, {hi:+.5f}] {'KHÁC 0' if (lo > 0 or hi < 0) else 'chứa 0'}")
    TN.mem(log, "sau bootstrap")
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    meta["minutes"] = round((time.time() - t_all) / 60, 1)
    tag = E.now_tag()
    meta["smoke"] = a.smoke
    meta["peak_ram_gb"] = {"working_set": round(TN.PEAK["ws"], 3), "private_commit": round(TN.PEAK["commit"], 3)}
    meta["resource_limits"] = {"torch_threads": TN.THREADS, "user_batch": TN.BATCH}
    summary = {"meta": meta, "runs": [{"seed": s, "dir": d, "best_pt_sha256": h, "best_epoch": b, "val_ndcg20": n}
                                      for s, d, h, b, n in runs],
               "embeddings": embmeta, "val_check": valchk, "tables": T, "tables_old": Told, "bootstrap": boot,
               "compare_old_arrays": cmp_old}
    (out / f"summary_test_{tag}.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    md = tables_md(T, Told, boot, per_seed, valchk, cmp_old, meta)
    (out / f"summary_test_{tag}.md").write_text(md, encoding="utf-8")
    log("\n" + md)
    log(f"-> {out / f'summary_test_{tag}.json'} ({meta['minutes']} phút) | ĐỈNH RAM tiến trình: working set "
        f"{TN.PEAK['ws']:.2f} GB, commit riêng {TN.PEAK['commit']:.2f} GB")
    log.close()


if __name__ == "__main__":
    main()
