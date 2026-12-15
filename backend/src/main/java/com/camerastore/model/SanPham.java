package com.camerastore.model;

/**
 * Sản phẩm (bảng tblSanPham). loai: than | ong | phu_kien | khac; thân máy và ống kính dùng lớp con ThanMay, OngKinh.
 * trongMaTran: thân hoặc ống có trong ma trận tương thích M (có dòng trong tblTuongThich); phụ kiện, khác luôn false.
 */
public class SanPham {
    private int id;
    private String asin;
    private String ten;
    private String loai;
    private String ngam;
    private String khoCamBien;
    private String nguonNgam;
    private String danhMuc;
    private boolean trongMaTran;

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getAsin() { return asin; }
    public void setAsin(String asin) { this.asin = asin; }
    public String getTen() { return ten; }
    public void setTen(String ten) { this.ten = ten; }
    public String getLoai() { return loai; }
    public void setLoai(String loai) { this.loai = loai; }
    public String getNgam() { return ngam; }
    public void setNgam(String ngam) { this.ngam = ngam; }
    public String getKhoCamBien() { return khoCamBien; }
    public void setKhoCamBien(String khoCamBien) { this.khoCamBien = khoCamBien; }
    public String getNguonNgam() { return nguonNgam; }
    public void setNguonNgam(String nguonNgam) { this.nguonNgam = nguonNgam; }
    public String getDanhMuc() { return danhMuc; }
    public void setDanhMuc(String danhMuc) { this.danhMuc = danhMuc; }
    public boolean isTrongMaTran() { return trongMaTran; }
    public void setTrongMaTran(boolean trongMaTran) { this.trongMaTran = trongMaTran; }
}
