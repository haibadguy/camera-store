package com.camerastore.model;

import com.camerastore.common.KetQuaTuVanJson;
import com.fasterxml.jackson.databind.annotation.JsonSerialize;
import java.util.ArrayList;
import java.util.List;

/**
 * Kết quả tư vấn cho một thành viên: k gợi ý sau mặt nạ QĐ 4-9 và các thân máy dùng cho mặt nạ. Dữ liệu dẫn xuất,
 * tính lại ở mỗi lần gọi Recommendation Service, không có bảng.
 *
 * <p>Ghi ra JSON bằng common/KetQuaTuVanJson: đúng các trường của /recommend theo hợp đồng 1.3 (user_id, k, exclude,
 * has_bodies, n_bodies, items, mask), thêm trường "bodies" (hợp đồng 1.4).
 *
 * <ul>
 *   <li>cheDoLoaiTru: all_history (bỏ mọi sản phẩm đã đánh giá) hoặc train_val (như lúc chấm test).</li>
 *   <li>coThanMay, soThanMay: thành viên có thân máy trong lịch sử không, có mấy thân.</li>
 *   <li>soOngBiAn: số ống kính bị ẩn vì không lắp được trên thân nào của thành viên (QĐ 4-9).</li>
 *   <li>soSanPhamBiLoai, danhSachSanPhamBiLoai: các ống đã lọt vào top-k trước mặt nạ và bị gỡ ra.</li>
 *   <li>danhSachThanMay, danhSachNguonThanMay: các thân dùng cho mặt nạ, và mỗi thân nằm ở train / val / test.</li>
 * </ul>
 */
@JsonSerialize(using = KetQuaTuVanJson.class)
public class KetQuaTuVan {
    private ThanhVien thanhVien;
    private int k;
    private String cheDoLoaiTru;
    private boolean coThanMay;
    private int soThanMay;
    private List<GoiY> danhSachGoiY = new ArrayList<>();
    private String luatMatNa;
    private int soOngBiAn;
    private int soSanPhamBiLoai;
    private List<SanPham> danhSachSanPhamBiLoai = new ArrayList<>();
    private List<ThanMay> danhSachThanMay = new ArrayList<>();
    private List<String> danhSachNguonThanMay = new ArrayList<>();

    public ThanhVien getThanhVien() { return thanhVien; }
    public void setThanhVien(ThanhVien thanhVien) { this.thanhVien = thanhVien; }
    public int getK() { return k; }
    public void setK(int k) { this.k = k; }
    public String getCheDoLoaiTru() { return cheDoLoaiTru; }
    public void setCheDoLoaiTru(String cheDoLoaiTru) { this.cheDoLoaiTru = cheDoLoaiTru; }
    public boolean isCoThanMay() { return coThanMay; }
    public void setCoThanMay(boolean coThanMay) { this.coThanMay = coThanMay; }
    public int getSoThanMay() { return soThanMay; }
    public void setSoThanMay(int soThanMay) { this.soThanMay = soThanMay; }
    public List<GoiY> getDanhSachGoiY() { return danhSachGoiY; }
    public void setDanhSachGoiY(List<GoiY> danhSachGoiY) { this.danhSachGoiY = danhSachGoiY; }
    public String getLuatMatNa() { return luatMatNa; }
    public void setLuatMatNa(String luatMatNa) { this.luatMatNa = luatMatNa; }
    public int getSoOngBiAn() { return soOngBiAn; }
    public void setSoOngBiAn(int soOngBiAn) { this.soOngBiAn = soOngBiAn; }
    public int getSoSanPhamBiLoai() { return soSanPhamBiLoai; }
    public void setSoSanPhamBiLoai(int soSanPhamBiLoai) { this.soSanPhamBiLoai = soSanPhamBiLoai; }
    public List<SanPham> getDanhSachSanPhamBiLoai() { return danhSachSanPhamBiLoai; }
    public void setDanhSachSanPhamBiLoai(List<SanPham> danhSachSanPhamBiLoai) { this.danhSachSanPhamBiLoai = danhSachSanPhamBiLoai; }
    public List<ThanMay> getDanhSachThanMay() { return danhSachThanMay; }
    public void setDanhSachThanMay(List<ThanMay> danhSachThanMay) { this.danhSachThanMay = danhSachThanMay; }
    public List<String> getDanhSachNguonThanMay() { return danhSachNguonThanMay; }
    public void setDanhSachNguonThanMay(List<String> danhSachNguonThanMay) { this.danhSachNguonThanMay = danhSachNguonThanMay; }
}
