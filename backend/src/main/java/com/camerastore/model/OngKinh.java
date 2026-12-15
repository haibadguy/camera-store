package com.camerastore.model;

import java.util.ArrayList;
import java.util.List;

/**
 * Ống kính (loai = ong). Tiêu cự (mm) và khẩu độ lớn nhất (số f) đọc từ tên sản phẩm ở bước dựng đồ thị tri thức;
 * null nếu không đọc được. Ống một tiêu cự: tieuCuNhoNhat = tieuCuLonNhat. Vd ống 55-200mm f/4-5.6: tiêu cự 55..200,
 * khẩu độ f/4 ở 55 mm và f/5.6 ở 200 mm. ngamKhongChac: ống "không chắc" ngàm (QĐ 4), không có trong ma trận M.
 * danhSachMucDich: các mục đích chụp phù hợp (bảng tblPhuHopMucDich), giữ thứ tự cạnh trong đồ thị.
 */
public class OngKinh extends SanPham {
    private boolean ngamKhongChac;
    private Double tieuCuNhoNhat;
    private Double tieuCuLonNhat;
    private Double khauDoTaiTieuCuNhoNhat;
    private Double khauDoTaiTieuCuLonNhat;
    private List<MucDichChup> danhSachMucDich = new ArrayList<>();

    public boolean isNgamKhongChac() { return ngamKhongChac; }
    public void setNgamKhongChac(boolean ngamKhongChac) { this.ngamKhongChac = ngamKhongChac; }
    public Double getTieuCuNhoNhat() { return tieuCuNhoNhat; }
    public void setTieuCuNhoNhat(Double tieuCuNhoNhat) { this.tieuCuNhoNhat = tieuCuNhoNhat; }
    public Double getTieuCuLonNhat() { return tieuCuLonNhat; }
    public void setTieuCuLonNhat(Double tieuCuLonNhat) { this.tieuCuLonNhat = tieuCuLonNhat; }
    public Double getKhauDoTaiTieuCuNhoNhat() { return khauDoTaiTieuCuNhoNhat; }
    public void setKhauDoTaiTieuCuNhoNhat(Double khauDoTaiTieuCuNhoNhat) { this.khauDoTaiTieuCuNhoNhat = khauDoTaiTieuCuNhoNhat; }
    public Double getKhauDoTaiTieuCuLonNhat() { return khauDoTaiTieuCuLonNhat; }
    public void setKhauDoTaiTieuCuLonNhat(Double khauDoTaiTieuCuLonNhat) { this.khauDoTaiTieuCuLonNhat = khauDoTaiTieuCuLonNhat; }
    public List<MucDichChup> getDanhSachMucDich() { return danhSachMucDich; }
    public void setDanhSachMucDich(List<MucDichChup> danhSachMucDich) { this.danhSachMucDich = danhSachMucDich; }
}
