package com.camerastore.model;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonProperty;

/**
 * Thành viên (bảng tblThanhVien): người dùng có lịch sử đánh giá trong dữ liệu, đăng nhập bằng tài khoản demo
 * tenDangNhap = "tv" + id. matKhau chỉ đọc vào từ yêu cầu đăng nhập, không bao giờ ghi ra JSON.
 */
@JsonInclude(JsonInclude.Include.NON_NULL)
public class ThanhVien {
    private int id;
    private String tenDangNhap;
    @JsonProperty(access = JsonProperty.Access.WRITE_ONLY)
    private String matKhau;

    public ThanhVien() {
    }

    public ThanhVien(int id, String tenDangNhap) {
        this.id = id;
        this.tenDangNhap = tenDangNhap;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getTenDangNhap() { return tenDangNhap; }
    public void setTenDangNhap(String tenDangNhap) { this.tenDangNhap = tenDangNhap; }
    public String getMatKhau() { return matKhau; }
    public void setMatKhau(String matKhau) { this.matKhau = matKhau; }
}
