package com.camerastore.model;

/** Mục đích chụp (bảng tblMucDichChup): 4 nhãn của đồ thị tri thức. ma vd "phong_canh", ten vd "phong cảnh". */
public class MucDichChup {
    private int id;
    private String ma;
    private String ten;

    public MucDichChup() {
    }

    public MucDichChup(int id, String ma, String ten) {
        this.id = id;
        this.ma = ma;
        this.ten = ten;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getMa() { return ma; }
    public void setMa(String ma) { this.ma = ma; }
    public String getTen() { return ten; }
    public void setTen(String ten) { this.ten = ten; }
}
