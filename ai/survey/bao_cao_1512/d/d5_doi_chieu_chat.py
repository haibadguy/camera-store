# -*- coding: utf-8 -*-
"""Phiên D (16/12/2026): đối chiếu chặt từng bảng của chương 2 v5 với ĐÚNG file nguồn của bảng đó
(không dò toàn bộ nguồn như d2), để tránh khớp ngẫu nhiên. Chỉ đọc.

Mỗi số của bảng (dòng của bảng trong chương) khớp khi một số trong các file nguồn được chỉ định,
làm tròn về đúng số chữ số thập phân của chương, bằng số đó (bỏ dấu). Số ngắn hơn 3 chữ số bỏ qua.

Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d5_doi_chieu_chat.py <thư mục log> <nhãn>
"""
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

CH = Path(r"E:\DATN\baocao\do_an\chuong_2_v5.md")
DS = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\camera-store-pipeline-data")
RP = Path(__file__).resolve().parents[4] / "results"
NB10 = Path(r"E:\DATN\baocao\do_an\script_1512\log\d1_o_kaggle_v10_20261216_lan1.txt")
O10 = Path(r"E:\DATN\kaggle_pkg\pipeline_v4\kmain_out_v10\out")
KG = Path(r"E:\DATN\camera-store-kaggle\results\kaggle")
KP = Path(r"E:\DATN\kaggle_pkg\ket_qua")
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOG = open(out_dir / f"d5_doi_chieu_chat_{nhan}.log", "w", encoding="utf-8")


def p(*a):
    print(*a, file=LOG)


def vi(t):
    t = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1\2", t)
    t = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1\2", t)
    return re.sub(r"(\d),(\d)", r"\1.\2", t)


RE = re.compile(r"[-−+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?")


def tap_so(files):
    s = {}
    for f in files:
        if not f.exists():
            p(f"   (thiếu file {f})")
            continue
        t = f.read_text(encoding="utf-8", errors="ignore")
        if f.suffix == ".md":
            t = vi(t)
        # số tách bằng dấu phẩy (csv, json) và số có dấu phẩy hàng nghìn (log in kiểu 1,234,567): lấy cả hai
        toks = [m.group(0) for m in RE.finditer(t)]
        if f.suffix != ".md":
            toks += [m.group(0).replace(",", "") for m in re.finditer(r"(?<![\d.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\d])", t)]
        for tok in toks:
            try:
                d = abs(Decimal(tok.replace("−", "-")))
            except Exception:
                continue
            if not d.is_finite() or d.adjusted() > 15 or d.adjusted() < -12:
                continue
            dec = max(0, -d.as_tuple().exponent)
            for k in range(0, min(dec, 8) + 1):
                s.setdefault(k, set()).add(d.quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))
            if d < 1 and dec >= 2:
                for k in range(0, min(dec - 2, 6) + 1):
                    s.setdefault(k, set()).add((d * 100).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP))
    return s


RE_VI = re.compile(r"(?<![\w,.])[−-]?(\d{1,3}(?:\.\d{3})+|\d+)(?:,(\d+))?")


def so_bang(so_bang_):
    lines = CH.read_text(encoding="utf-8").splitlines()
    i = next(k for k, l in enumerate(lines) if l.startswith(f"*Bảng {so_bang_}."))
    rows = []
    for l in lines[i + 1:]:
        if l.startswith("|"):
            rows.append(l)
        elif rows and not l.strip().startswith("|"):
            break
    res = []
    for r in rows[2:]:
        for m in RE_VI.finditer(re.sub(r"\$[^$]*\$|`[^`]*`|10⁻\S*|10\^\S*", " ", r)):
            n, le = m.group(1).replace(".", ""), m.group(2)
            if len(n.lstrip("0")) + (len(le) if le else 0) < 3:
                continue
            res.append((m.group(0), Decimal(n + ("." + le if le else "")), len(le) if le else 0, r[:60]))
    return res


def kiem(ten, files, ghi_chu=""):
    s = tap_so(files)
    so = so_bang(ten)
    khop = [x for x in so if x[1].quantize(Decimal(1).scaleb(-x[2])) in s.get(min(x[2], 8), set())]
    lech = [x for x in so if x not in khop]
    p(f"\n== Bảng {ten}: {len(khop)}/{len(so)} số khớp | nguồn: {[f.name for f in files]} {ghi_chu}")
    for x in lech:
        p(f"   không khớp: {x[0]:>12s} | dòng: {x[3]}")


kiem("2.16", [DS / "v3_b_do_luoi_seed1.csv"] + sorted(KG.glob("tom_tat_2026110*_*.txt")) + sorted(KG.glob("tom_tat_202611*_*.txt")))
kiem("2.17", [DS / "v3_a_duong_cong_val.csv"] + sorted(KP.glob("*/results/*/result.json")))
kiem("2.21", [DS / "v3_c_val_test_5seed.csv", DS / "v3_tb_tong_hop_baseline.json"])
kiem("2.22", [DS / "v3_c_val_test_5seed.csv", DS / "v3_tb_tong_hop_baseline.json", DS / "v3_b1_test_lightgcn_summary.json",
              DS / "v3_b6_test_cakg_summary.json", DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_pop_test_n5.json"])
kiem("2.23", [DS / "v3_b6_test_cakg_summary.json", DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_tb_tong_hop_baseline.json",
              DS / "v3_c9_cakg_tong_hop.json", DS / "v3_pop_test_n5.json", DS / "v3_b1_test_lightgcn_summary.json"])
kiem("2.24", [DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_b6_test_cakg_summary.json", DS / "v3_b1_test_lightgcn_summary.json",
              DS / "v3_pop_test_n5.json", DS / "v3_c_val_test_5seed.csv"])
kiem("2.25", [DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_b6_test_cakg_summary.json", DS / "v3_b1_test_lightgcn_summary.json",
              DS / "v3_a_duong_cong_val.csv"])
kiem("2.26", [Path(r"E:\DATN\camera-store-test\results\v3\chan_doan_itemknn_20261112\ket_qua_20261112_045009.json")])
kiem("2.27", [Path(r"E:\DATN\phan_tich\test_vs_val\bang_lan2_20261107_002518.md")])
kiem("2.28", [DS / "v3_c_val_test_5seed.csv", DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_b6_test_cakg_summary.json"])
kiem("2.29", [DS / "v3_tt_tong_hop_mohinh.json", DS / "v3_b6_test_cakg_summary.json", DS / "v3_b1_test_lightgcn_summary.json"])
kiem("2.30", [RP / "n5/test_final_20261009/summary_test_20261009_125536.json",
              RP / "cakg/test_final_20261015/summary_test_20261015_183745.json"])
kiem("2.31", [RP / "cakg/test_final_20261015/summary_test_20261015_183745.json",
              RP / "cakg/test_final_20261015/compare_test_20261015_183817.json"],
     "(Bảng 2.31 là chẩn đoán đợt v2; nguồn gốc ghi ở CHANGELOG)")
kiem("2.32", [RP / "cakg/val_sweep_v2_20261016/summary_v2_20261016_134118.json",
              RP / "cakg/val_sweep_v2seeds_20261016/summary_v2seeds_20261016_195702.json"])
kiem("2.33", [NB10])
kiem("2.34", [DS / "v3_b6_test_cakg_summary.json", DS / "v3_c9_cakg_tong_hop.json", DS / "v3_c9lg_tong_hop.json",
              DS / "v3_b1_test_lightgcn_summary.json", DS / "v3_tt_tong_hop_mohinh.json"])
kiem("2.35", sorted(RP.glob("cakg/test_final_20261015/explain_s*/summary.json"))
     + [RP / "cakg/test_final_20261015/summary_test_20261015_183745.json"]
     + sorted(RP.glob("n5/**/explain*/*.json")) + sorted(RP.glob("cakg/**/explain_lg*/*.json")))
kiem("2.36", [DS / "v3_crc_summary_gop.json"])
kiem("2.37", [DS / "v3_crc_summary_gop.json"])
kiem("2.38", [O10 / "E8_bang_so_sanh.csv", O10 / "E8_chi_phi.csv", DS / "v3_tb_tong_hop_baseline.json",
              Path(r"E:\DATN\baocao\do_an\scripts\dem_tham_so\run_dem_tham_so_simgcl_20261208_lan1.log")])
kiem("2.39", [DS / "v3_tb_tong_hop_baseline.json", DS / "ckpt_lightgcn_s1_result.json", DS / "ckpt_cakg_s1_result.json",
              DS / "v3_a_duong_cong_val.csv"])
kiem("2.8", [O10 / "goi_mo_hinh" / "mount_compat_stats.json"])
kiem("2.11", [NB10])
kiem("2.3", [NB10])
kiem("2.7", [NB10])
kiem("2.13", [NB10, Path(r"E:\DATN\baocao\do_an\script_1512\log\c4_so_m6_m8_409_20261216_lan4.log")])
kiem("2.12", [Path(r"E:\DATN\baocao\do_an\script_1512\log\c4_so_m6_m8_409_20261216_lan4.log")])
kiem("2.6", [Path(__file__).resolve().parents[4] / "docs" / "STATUS.md", Path(__file__).resolve().parents[4] / "docs" / "CHANGELOG.md"],
     "(chỉ là tài liệu; log gốc ghi ở STATUS 08/10/2026)")
LOG.close()
