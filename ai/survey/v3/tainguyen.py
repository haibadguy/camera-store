"""tainguyen.py -- Giới hạn tài nguyên và canh chuỗi v3 cho các script chạy song song với chuỗi (07/11/2026).

Điều kiện nhóm đặt 07/11: CPU, torch 2 luồng, batch người dùng nhỏ (đỉnh RAM dưới ~1,5 GB), ghi đỉnh RAM vào log;
canh chuỗi v3 (stdout_lan3.txt còn ghi dòng mới), chuỗi bị ảnh hưởng thì dừng việc ngay.

Dùng: import tainguyen as TN (TRƯỚC khi nạp torch: đặt CUDA_VISIBLE_DEVICES = -1), rồi
  TN.setup(log)            -> 2 luồng, vá batch của eval_05.full_rank / sampled_rank, bật faulthandler, bật canh chuỗi;
  TN.mem(log, "nhãn")      -> ghi RAM hiện tại / đỉnh của tiến trình.
Canh chuỗi (luồng nền, mỗi 30 s): DỪNG (os._exit(4)) nếu
  (a) stdout_lan3.txt không có dòng mới quá STALE_S giây, hoặc
  (b) trong CÙNG lần chạy với lúc bắt đầu, trung vị 5 epoch gần nhất > SLOW × trung vị 20 epoch trước khi bắt đầu.
Khi chuỗi chuyển sang lần chạy khác, (b) không so được (tốc độ khác mô hình) -> chỉ còn (a), có ghi vào log.
"""
import faulthandler
import functools
import os
import re
import sys
import threading
import time
from pathlib import Path

# TN_NO_CTYPES=1 (đặt trong .bat b4–b6, 08/11): không nạp ctypes, không đo RAM / VRAM trong tiến trình. Giữ faulthandler
# và canh chuỗi (chỉ đọc file log). Lý do: b4 crash access violation khi chạy bằng file .bat; nghi ctypes (kế hoạch 8.5).
NO_CTYPES = os.environ.get("TN_NO_CTYPES") == "1"
if not NO_CTYPES:
    import ctypes
    import ctypes.wintypes as W

# TN_NO_THREAD=1 (b4, 08/11): không khởi động luồng canh chuỗi nào trong tiến trình; chỉ đọc trạng thái chuỗi một lần
# lúc đầu để ghi log. TN_THREADS=<n>: số luồng torch (mặc định 2; b4 đặt 1). Lý do: b4 lần 3 seed 3 crash 4 lần, mọi
# faulthandler đều có luồng canh chuỗi chạy song song và crash nằm trong numpy/BLAS (kế hoạch 8.5).
NO_THREAD = os.environ.get("TN_NO_THREAD") == "1"
# TN_NO_CHAIN=1 (Kaggle, 08/11): máy khác không có chuỗi v3 -> không đọc log chuỗi, không luồng canh chuỗi.
NO_CHAIN = os.environ.get("TN_NO_CHAIN") == "1"
CHAIN_LOG = Path(r"E:\DATN\camera-store\results\v3\chain_20261106_uutien\stdout_lan3.txt")
THREADS = int(os.environ.get("TN_THREADS", "2"))
BATCH = 256
STALE_S = 600
SLOW = 1.20
SLOW_GPU = 2.00
CHECK_S = 30
RE_EP = re.compile(r"epoch\s+(\d+)/\d+ \| loss [\d.]+ \| ([\d.]+)s")
RE_RUN = re.compile(r"^\[(\d+)/(\d+)\] (\S+):", re.M)


if not NO_CTYPES:
    class _PMC(ctypes.Structure):
        _fields_ = [("cb", W.DWORD), ("PageFaultCount", W.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                    ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                    ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                    ("PeakPagefileUsage", ctypes.c_size_t)]

    class _MSX(ctypes.Structure):
        _fields_ = [("dwLength", W.DWORD), ("dwMemoryLoad", W.DWORD), ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def proc_mem():
    """(working set, đỉnh working set, commit riêng, đỉnh commit riêng) của tiến trình này, GB."""
    c = _PMC()
    c.cb = ctypes.sizeof(c)
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = W.HANDLE           # thiếu dòng này thì handle giả -1 bị cắt -> lời gọi thất bại, ra 0
    k32.K32GetProcessMemoryInfo.argtypes = [W.HANDLE, ctypes.POINTER(_PMC), W.DWORD]
    k32.K32GetProcessMemoryInfo.restype = W.BOOL
    ok = k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
    assert ok, "K32GetProcessMemoryInfo thất bại"
    g = 1024 ** 3
    return c.WorkingSetSize / g, c.PeakWorkingSetSize / g, c.PagefileUsage / g, c.PeakPagefileUsage / g


def sys_mem():
    """(RAM trống, commit còn lại, giới hạn commit), GB."""
    m = _MSX()
    m.dwLength = ctypes.sizeof(m)
    k32 = ctypes.windll.kernel32
    k32.GlobalMemoryStatusEx.argtypes = [ctypes.POINTER(_MSX)]
    k32.GlobalMemoryStatusEx.restype = W.BOOL
    assert k32.GlobalMemoryStatusEx(ctypes.byref(m)), "GlobalMemoryStatusEx thất bại"
    g = 1024 ** 3
    return m.ullAvailPhys / g, m.ullAvailPageFile / g, m.ullTotalPageFile / g


NAN = float("nan")
PEAK = {"ws": NAN, "commit": NAN, "vram": NAN} if NO_CTYPES else {"ws": 0.0, "commit": 0.0}


def mem(log, tag):
    if NO_CTYPES:                      # không đo (TN_NO_CTYPES=1); đỉnh ghi là nan
        log(f"  [RAM {tag}] không đo (TN_NO_CTYPES=1)")
        return
    ws, pws, pf, ppf = proc_mem()
    av, cav, ctot = sys_mem()
    PEAK["ws"], PEAK["commit"] = max(PEAK["ws"], pws), max(PEAK["commit"], ppf)
    vram = ""
    t = sys.modules.get("torch")
    if t is not None and t.cuda.is_available() and t.cuda.is_initialized():
        PEAK["vram"] = max(PEAK.get("vram", 0.0), t.cuda.max_memory_reserved() / 1024 ** 3)
        vram = (f" | VRAM tiến trình: cấp {t.cuda.memory_allocated() / 1024 ** 3:.2f} GB, đỉnh giữ chỗ "
                f"{t.cuda.max_memory_reserved() / 1024 ** 3:.2f} GB")
    log(f"  [RAM {tag}] tiến trình: working set {ws:.2f} GB (đỉnh {pws:.2f}), commit riêng {pf:.2f} GB (đỉnh {ppf:.2f})"
        f" | máy: RAM trống {av:.2f} GB, commit còn {cav:.2f} / {ctot:.2f} GB{vram}")


def _chain_state():
    txt = CHAIN_LOG.read_text(encoding="utf-8", errors="replace")
    runs = RE_RUN.findall(txt)
    cur = runs[-1][2] if runs else None
    tail = txt[txt.rfind(f"] {cur}:"):] if cur else txt
    secs = [float(m.group(2)) for m in RE_EP.finditer(tail)]
    return cur, secs, CHAIN_LOG.stat().st_mtime, CHAIN_LOG.stat().st_size


def _median(v):
    v = sorted(v)
    return v[len(v) // 2] if v else float("nan")


WATCH = {}


def wait_chain_ok(log, ratio=1.20, n=3, max_wait=600):
    """Nghỉ giữa hai việc GPU: chờ tới khi trung vị n epoch MỚI (sau lúc gọi) của chuỗi ≤ ratio × trung vị lúc bắt đầu
    canh, tối đa max_wait giây. Chuỗi đã sang lần chạy khác thì không so được -> có n epoch mới là đi tiếp."""
    if NO_CHAIN:
        return
    t0 = time.time()
    run_s, secs_s, _, _ = _chain_state()
    n_s = len(secs_s)
    while time.time() - t0 < max_wait:
        time.sleep(CHECK_S)
        run, secs, _, _ = _chain_state()
        if run != run_s:
            run_s, n_s = run, 0
            continue
        new = secs[n_s:]
        if len(new) < n:
            continue
        m = _median(new[-n:])
        if run != WATCH.get("run0") or m <= ratio * WATCH["base"]:
            log(f"  [nghỉ cho chuỗi] {time.time() - t0:.0f}s, trung vị {n} epoch mới {m:.1f}s "
                f"(lúc đầu {WATCH.get('base', float('nan')):.1f}s, lần chạy {run}) -> đi tiếp")
            return
    log(f"  [nghỉ cho chuỗi] hết {max_wait}s mà chuỗi chưa về ≤ {ratio:.2f}× -> đi tiếp (luồng canh vẫn ngắt nếu "
        f"> {SLOW:.2f}×)")


def start_watch(log):
    if NO_CHAIN:
        log("  [canh chuỗi] TN_NO_CHAIN=1: máy này không có chuỗi v3 -> không canh")
        return
    run0, secs0, mt0, _ = _chain_state()
    base = _median(secs0[-20:])
    WATCH.update(run0=run0, base=base)
    if NO_THREAD:
        log(f"  [canh chuỗi] {CHAIN_LOG.name}: lần chạy hiện tại {run0}, trung vị 20 epoch gần nhất {base:.1f}s, "
            f"dòng mới cách đây {time.time() - mt0:.0f}s | TN_NO_THREAD=1: KHÔNG có luồng canh chuỗi trong tiến trình")
        return
    log(f"  [canh chuỗi] {CHAIN_LOG.name}: lần chạy hiện tại {run0}, trung vị 20 epoch gần nhất {base:.1f}s, "
        f"dòng mới cách đây {time.time() - mt0:.0f}s | DỪNG nếu không có dòng mới > {STALE_S}s hoặc "
        f"trung vị 5 epoch > {SLOW:.2f} × {base:.1f}s (cùng lần chạy)")
    n0 = len(secs0)
    st = {"run_changed_logged": False}

    def loop():
        while True:
            time.sleep(CHECK_S)
            try:
                run, secs, mt, _ = _chain_state()
            except Exception as e:                     # đọc log lỗi: chỉ ghi, không dừng
                log(f"  [canh chuỗi] không đọc được log: {e}")
                continue
            stale = time.time() - mt
            reason = None
            if stale > STALE_S:
                reason = f"không có dòng mới {stale:.0f}s (> {STALE_S}s)"
            elif run == run0 and len(secs) >= n0 + 5:
                m5 = _median(secs[-5:])
                if m5 > SLOW * base:
                    reason = f"epoch chậm đi: trung vị 5 epoch {m5:.1f}s > {SLOW:.2f} × {base:.1f}s"
            elif run != run0 and not st["run_changed_logged"]:
                st["run_changed_logged"] = True
                log(f"  [canh chuỗi] chuỗi chuyển sang lần chạy {run}: từ đây chỉ canh 'có dòng mới'")
            if reason:
                log(f"\nDỪNG NGAY (canh chuỗi v3): {reason}. Việc này bị ngắt để không ảnh hưởng chuỗi.")
                mem(log, "lúc dừng")
                sys.stdout.flush()
                os._exit(4)

    threading.Thread(target=loop, daemon=True).start()


def setup(log, E=None, fault_file=None, gpu=False):
    """Đặt 2 luồng torch, vá batch của eval_05 (không sửa file eval_05; chỉ khi chạy CPU), bật faulthandler, bật canh
    chuỗi. gpu=True (Nam đồng ý 07/11 sau 2 lần crash torch.sort trên CPU): giữ batch mặc định của eval_05 để chấm khớp
    lúc huấn luyện; nới ngưỡng "chậm đi" lên SLOW_GPU vì GPU dùng chung làm epoch của chuỗi chậm trong vài phút."""
    global SLOW
    import torch
    if gpu:
        SLOW = SLOW_GPU
    torch.set_num_threads(THREADS)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    if fault_file is not None:
        faulthandler.enable(file=fault_file, all_threads=True)
    else:
        faulthandler.enable(all_threads=True)
    if E is not None:      # cả GPU: smoke 07/11 với batch mặc định giữ chỗ 3,05 GB VRAM (chuỗi dùng 2,57 / 6 GB)
        E.full_rank = functools.partial(E.full_rank, batch=BATCH)
        E.sampled_rank = functools.partial(E.sampled_rank, batch=BATCH)
    dev = (f"GPU {torch.cuda.get_device_name(0)}" if gpu
           else f"CPU (CUDA_VISIBLE_DEVICES={os.environ.get('CUDA_VISIBLE_DEVICES')})") + f", batch người dùng {BATCH}"
    blas = " ".join(f"{k}={os.environ.get(k, '-')}" for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS",
                                                                 "NUMEXPR_NUM_THREADS"))
    log(f"  [tài nguyên] {dev}, torch {torch.get_num_threads()} luồng CPU, faulthandler bật"
        + (" | TN_NO_CTYPES=1: không nạp ctypes, không đo RAM / VRAM" if NO_CTYPES else "")
        + (" | TN_NO_THREAD=1" if NO_THREAD else "") + (" | TN_NO_CHAIN=1" if NO_CHAIN else "")
        + f" | {blas} | luồng Python: {threading.active_count()} | CPU logic {os.cpu_count()}")
    mem(log, "đầu")
    start_watch(log)
    log(f"  [luồng] sau setup: {threading.active_count()} luồng Python ({', '.join(t.name for t in threading.enumerate())})")
