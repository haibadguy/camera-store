package com.camerastore.model;

/**
 * Một gợi ý trong kết quả tư vấn: hạng (1..k), sản phẩm, điểm của mô hình, và tối đa một câu giải thích
 * (null khi sản phẩm không phải ống kính hoặc không có đường thành viên -> thân máy -> ống kính).
 */
public class GoiY {
    private int hang;
    private SanPham sanPham;
    private double diem;
    private CauGiaiThich cauGiaiThich;

    public int getHang() { return hang; }
    public void setHang(int hang) { this.hang = hang; }
    public SanPham getSanPham() { return sanPham; }
    public void setSanPham(SanPham sanPham) { this.sanPham = sanPham; }
    public double getDiem() { return diem; }
    public void setDiem(double diem) { this.diem = diem; }
    public CauGiaiThich getCauGiaiThich() { return cauGiaiThich; }
    public void setCauGiaiThich(CauGiaiThich cauGiaiThich) { this.cauGiaiThich = cauGiaiThich; }
}
