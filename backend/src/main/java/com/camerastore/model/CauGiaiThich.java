package com.camerastore.model;

import java.util.ArrayList;
import java.util.List;

/**
 * Câu giải thích cho một ống kính được gợi ý, theo đường thành viên -> thân máy b* -> ống kính (-> mục đích c*).
 * noiDung: câu tiếng Việt đúng như Recommendation Service trả về. daKiem: câu đã qua bước kiểm (mọi quan hệ nhắc
 * trong câu có trong đồ thị); danhSachLoi: lỗi của bước kiểm (rỗng khi daKiem). thanMay: thân b*. mucDich: nhãn c*
 * (có thể null). quanHe: quan hệ thân - ống (compatible_with hoặc crops_sensor). diemThanMay, nguonThanMay,
 * danhSachIdThanUngVien: điểm của b*, b* nằm ở phần train / val / test của lịch sử, các thân đã xét để chọn b*.
 */
public class CauGiaiThich {
    private String noiDung;
    private boolean daKiem;
    private ThanMay thanMay;
    private MucDichChup mucDich;
    private String quanHe;
    private double diemThanMay;
    private String nguonThanMay;
    private List<Integer> danhSachIdThanUngVien = new ArrayList<>();
    private List<String> danhSachLoi = new ArrayList<>();

    public String getNoiDung() { return noiDung; }
    public void setNoiDung(String noiDung) { this.noiDung = noiDung; }
    public boolean isDaKiem() { return daKiem; }
    public void setDaKiem(boolean daKiem) { this.daKiem = daKiem; }
    public ThanMay getThanMay() { return thanMay; }
    public void setThanMay(ThanMay thanMay) { this.thanMay = thanMay; }
    public MucDichChup getMucDich() { return mucDich; }
    public void setMucDich(MucDichChup mucDich) { this.mucDich = mucDich; }
    public String getQuanHe() { return quanHe; }
    public void setQuanHe(String quanHe) { this.quanHe = quanHe; }
    public double getDiemThanMay() { return diemThanMay; }
    public void setDiemThanMay(double diemThanMay) { this.diemThanMay = diemThanMay; }
    public String getNguonThanMay() { return nguonThanMay; }
    public void setNguonThanMay(String nguonThanMay) { this.nguonThanMay = nguonThanMay; }
    public List<Integer> getDanhSachIdThanUngVien() { return danhSachIdThanUngVien; }
    public void setDanhSachIdThanUngVien(List<Integer> danhSachIdThanUngVien) { this.danhSachIdThanUngVien = danhSachIdThanUngVien; }
    public List<String> getDanhSachLoi() { return danhSachLoi; }
    public void setDanhSachLoi(List<String> danhSachLoi) { this.danhSachLoi = danhSachLoi; }
}
