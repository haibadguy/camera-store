# -*- coding: utf-8 -*-
"""Phiên D, tiếp (16/12/2026): chạy lại phần A3 của ai/survey/cakg/test_cakg.py (repo nộp) trên CPU.

A3: RGATLayer (ai/pipeline/rgat_layer.py) so với RGATConv của PyTorch Geometric, cùng trọng số:
 (a) đồ thị nhỏ ngẫu nhiên (40 nút, 5 quan hệ, 300 cạnh), q / k chung; (d) gradient theo đầu vào;
 (b) q^(r), k^(r) riêng từng quan hệ, so với tổng các RGATConv chạy riêng từng quan hệ;
 (c) 20.000 cạnh rút ngẫu nhiên của H thật (dựng bằng cakg_model.build_h từ ai/data/kg của repo nộp), d = 64;
 WIRGAT trên toàn H: tổng α theo (đích, quan hệ) = 1.
Mã A3 chép nguyên từ test_cakg.py (hàm copy_from_pyg, pyg, a3); chỉ đổi: buộc CPU, log ghi ra script_1512/log.
Import mã từ E:\\DATN\\camera-store-nop, không ghi file nào vào repo.
Chạy: ai\\.venv\\Scripts\\python.exe -X utf8 d9_a3_rgat.py <thư mục log> <nhãn>
"""
import os
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"        # buộc chạy CPU
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / "ai" / "pipeline"))
import torch  # noqa: E402
import torch_geometric  # noqa: E402
from torch_geometric.nn import RGATConv  # noqa: E402
import cakg_model as CK  # noqa: E402
import eval_05 as E      # noqa: E402
from rgat_layer import RGATLayer  # noqa: E402

DEV = torch.device("cpu")       # buộc CPU (lần 1 ngày 16/12 vẫn chạy cuda)
out_dir, nhan = Path(sys.argv[1]), sys.argv[2]
LOGF = open(out_dir / f"d9_a3_rgat_{nhan}.log", "w", encoding="utf-8")
fails = 0


def log(s):
    print(s, file=LOGF, flush=True)


def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    log(f"{'OK ' if ok else 'SAI'} {name}: {got}")


def check_le(name, got, bound):
    global fails
    ok = got <= bound
    fails += not ok
    log(f"{'OK ' if ok else 'SAI'} {name}: {got:.3e} (≤ {bound:g})")


def copy_from_pyg(mine, ref, r_only=None):
    with torch.no_grad():
        mine.weight.copy_(ref.weight)
        mine.q.copy_(ref.q[:, 0].expand_as(mine.q))
        mine.k.copy_(ref.k[:, 0].expand_as(mine.k))
        mine.bias.copy_(ref.bias)


def pyg(R, d, seed):
    torch.manual_seed(seed)
    ref = RGATConv(d, d, R, attention_mechanism="within-relation", attention_mode="additive-self-attention",
                   heads=1).to(DEV)
    with torch.no_grad():
        ref.bias.normal_()
    return ref


def a3(H):
    log("\n=== A3. RGATLayer so với RGATConv của PyG (cùng trọng số) ===")
    g = torch.Generator().manual_seed(1)
    n, R, d, nE = 40, 5, 8, 300
    ei = torch.randint(0, n, (2, nE), generator=g).to(DEV)
    et = torch.randint(0, R, (nE,), generator=g).to(DEV)
    x = torch.randn(n, d, generator=g).to(DEV)
    ref = pyg(R, d, 2)
    mine = RGATLayer(d, d, R).to(DEV)
    copy_from_pyg(mine, ref)
    with torch.no_grad():
        o1, (_, a1_) = ref(x, ei, et, return_attention_weights=True)
        o2, a2_ = mine(x, ei, et)
    check_le("(a) đồ thị nhỏ (40 nút, 5 quan hệ, 300 cạnh): lệch đầu ra", float((o1 - o2).abs().max()), 1e-5)
    check_le("(a) lệch α", float((a1_.view(-1) - a2_).abs().max()), 1e-5)
    xa = x.clone().requires_grad_(True)
    xb = x.clone().requires_grad_(True)
    ref(xa, ei, et).pow(2).sum().backward()
    mine(xb, ei, et)[0].pow(2).sum().backward()
    check_le("(d) lệch gradient theo x", float((xa.grad - xb.grad).abs().max()), 1e-5)

    torch.manual_seed(3)
    mine = RGATLayer(d, d, R).to(DEV)
    with torch.no_grad():
        mine.bias.normal_()
        o_mine, a_mine = mine(x, ei, et)
        acc = torch.zeros(n, d, device=DEV)
        a_ref = torch.zeros(nE, device=DEV)
        for r in range(R):
            sel = (et == r).nonzero().view(-1)
            ref_r = RGATConv(d, d, 1, attention_mechanism="within-relation",
                             attention_mode="additive-self-attention", heads=1).to(DEV)
            ref_r.weight.copy_(mine.weight[r:r + 1])
            ref_r.q.copy_(mine.q[r].view(d, 1))
            ref_r.k.copy_(mine.k[r].view(d, 1))
            ref_r.bias.zero_()
            o_r, (_, a_r) = ref_r(x, ei[:, sel], torch.zeros(len(sel), dtype=torch.long, device=DEV),
                                  return_attention_weights=True)
            acc += o_r
            a_ref[sel] = a_r.view(-1)
        acc += mine.bias
    check_le("(b) q^(r), k^(r) riêng: lệch đầu ra so với Σ_r RGATConv(quan hệ r)", float((o_mine - acc).abs().max()),
             1e-5)
    check_le("(b) lệch α", float((a_mine - a_ref).abs().max()), 1e-5)
    check("(b) các q^(r) thật sự khác nhau (không phải trường hợp chung)",
          bool((mine.q - mine.q[0]).abs().max() > 1e-3), True)

    R = len(H.rel_names)
    perm = torch.randperm(H.ei.size(1), generator=torch.Generator().manual_seed(0))[:20000]
    e, t = H.ei[:, perm].to(DEV), H.et[perm].to(DEV)
    x = torch.randn(H.n_nodes, 64, generator=torch.Generator().manual_seed(4)).to(DEV)
    ref = pyg(R, 64, 5)
    mine = RGATLayer(64, 64, R).to(DEV)
    copy_from_pyg(mine, ref)
    with torch.no_grad():
        o1, (_, a1_) = ref(x, e, t, return_attention_weights=True)
        o2, a2_ = mine(x, e, t)
    log(f"   H: {H.n_nodes} đỉnh, {H.ei.size(1)} cạnh, {R} quan hệ; rút 20.000 cạnh")
    check_le("(c) H thật, 20.000 cạnh, d 64: lệch đầu ra", float((o1 - o2).abs().max()), 1e-5)
    check_le("(c) lệch α", float((a1_.view(-1) - a2_).abs().max()), 1e-5)
    with torch.no_grad():
        _, a = mine(x, H.ei.to(DEV), H.et.to(DEV))
        key = H.ei[1].to(DEV) * R + H.et.to(DEV)
        s = torch.zeros(H.n_nodes * R, device=DEV).index_add_(0, key, a)
        used = torch.unique(key)
    check_le("WIRGAT trên toàn H: max |Σ α theo (đích, quan hệ) − 1|", float((s[used] - 1).abs().max()), 1e-5)


head = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
log(f"repo đọc: {REPO} HEAD {head}")
log(f"thiết bị {DEV} | torch {torch.__version__} | torch_geometric {torch_geometric.__version__}")
H = CK.build_h()
a3(H)
log(f"\n{'ĐẠT CẢ' if fails == 0 else f'CÓ {fails} KIỂM TRA SAI'}")
LOGF.close()
