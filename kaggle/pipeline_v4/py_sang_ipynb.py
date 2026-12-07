"""Đổi file nguồn dạng "percent" (# %% / # %% [markdown]) thành .ipynb (nbformat 4, không cần thư viện ngoài).

Ô markdown viết dưới dạng chú thích: mỗi dòng bắt đầu bằng "# " (hoặc "#" với dòng trống).
Dùng:  python py_sang_ipynb.py <nguồn.py> <đích.ipynb>
Kiểm thêm: ô code nào dài quá GIOI_HAN dòng thì in cảnh báo (yêu cầu: mỗi ô khoảng 40 dòng).
"""
import json
import sys

GIOI_HAN = 45


def doc_o(path):
    cells, kind, buf = [], None, []
    for line in open(path, encoding="utf-8").read().splitlines():
        if line.startswith("# %%"):
            if kind is not None:
                cells.append((kind, buf))
            kind = "markdown" if "[markdown]" in line else "code"
            buf = []
            continue
        if kind is None:
            continue                      # bỏ phần đầu file (docstring của nguồn)
        buf.append(line)
    if kind is not None:
        cells.append((kind, buf))
    out = []
    for kind, lines in cells:
        while lines and not lines[-1].strip():
            lines.pop()
        while lines and not lines[0].strip():
            lines.pop(0)
        if kind == "markdown":
            lines = [l[2:] if l.startswith("# ") else l[1:] for l in lines]
        out.append((kind, lines))
    return out


def main(src, dst):
    cells = []
    for n, (kind, lines) in enumerate(doc_o(src), 1):
        text = [l + "\n" for l in lines]
        if text:
            text[-1] = text[-1].rstrip("\n")
        c = {"cell_type": kind, "metadata": {}, "source": text}
        if kind == "code":
            c.update(execution_count=None, outputs=[])
            if len(lines) > GIOI_HAN:
                print(f"CẢNH BÁO: ô {n} dài {len(lines)} dòng (> {GIOI_HAN})")
        cells.append(c)
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
    print(f"{dst}: {len(cells)} ô ({sum(c['cell_type'] == 'code' for c in cells)} ô code)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
