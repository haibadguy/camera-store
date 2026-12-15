package com.camerastore.model;

import java.time.OffsetDateTime;

/** Đánh giá (bảng tblDanhGia): thành viên đánh giá một sản phẩm, số sao 1..5, thời điểm (UTC). */
public class DanhGia {
    private int id;
    private ThanhVien thanhVien;
    private SanPham sanPham;
    private int soSao;
    private OffsetDateTime thoiDiem;

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public ThanhVien getThanhVien() { return thanhVien; }
    public void setThanhVien(ThanhVien thanhVien) { this.thanhVien = thanhVien; }
    public SanPham getSanPham() { return sanPham; }
    public void setSanPham(SanPham sanPham) { this.sanPham = sanPham; }
    public int getSoSao() { return soSao; }
    public void setSoSao(int soSao) { this.soSao = soSao; }
    public OffsetDateTime getThoiDiem() { return thoiDiem; }
    public void setThoiDiem(OffsetDateTime thoiDiem) { this.thoiDiem = thoiDiem; }
}
