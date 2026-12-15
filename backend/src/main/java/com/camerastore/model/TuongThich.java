package com.camerastore.model;

/**
 * Tương thích của một cặp thân máy - ống kính (bảng tblTuongThich, một ô của ma trận M). muc: compatible_with,
 * crops_sensor (M = 1), requires_adapter, incompatible, unknown (M = 0). maLuat: luật của M3 quyết định mức; null khi
 * không luật nào khớp (mức mặc định incompatible).
 */
public class TuongThich {
    private int id;
    private ThanMay thanMay;
    private OngKinh ongKinh;
    private String muc;
    private String maLuat;

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public ThanMay getThanMay() { return thanMay; }
    public void setThanMay(ThanMay thanMay) { this.thanMay = thanMay; }
    public OngKinh getOngKinh() { return ongKinh; }
    public void setOngKinh(OngKinh ongKinh) { this.ongKinh = ongKinh; }
    public String getMuc() { return muc; }
    public void setMuc(String muc) { this.muc = muc; }
    public String getMaLuat() { return maLuat; }
    public void setMaLuat(String maLuat) { this.maLuat = maLuat; }
}
