package com.camerastore.common;

import com.camerastore.model.CauGiaiThich;
import com.camerastore.model.GoiY;
import com.camerastore.model.KetQuaTuVan;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import com.fasterxml.jackson.core.JsonGenerator;
import com.fasterxml.jackson.databind.SerializerProvider;
import com.fasterxml.jackson.databind.ser.std.StdSerializer;
import java.io.IOException;
import java.util.List;

/**
 * Ghi KetQuaTuVan ra JSON đúng dạng /recommend của hợp đồng 1.3 (docs/api_contract.md mục 4.2, 4.3), thêm trường
 * "bodies" của hợp đồng 1.4 (các thân dùng cho mặt nạ, cùng dạng /users/{id}/bodies). Tên trường theo hợp đồng, không
 * theo tên thuộc tính tiếng Việt, để React và các script đối chiếu cũ dùng tiếp được.
 *
 * <p>Đường giải thích (path, edges) không lưu trong thực thể mà dựng lại: thành viên -> thân b* -> ống được gợi ý
 * (-> mục đích c*), giống cách dịch vụ dựng (core.explain). KetQuaTuVanDAO so JSON ghi ra ở đây với phản hồi gốc của
 * dịch vụ, lệch một trường là báo lỗi.
 */
public class KetQuaTuVanJson extends StdSerializer<KetQuaTuVan> {

    public KetQuaTuVanJson() {
        super(KetQuaTuVan.class);
    }

    @Override
    public void serialize(KetQuaTuVan kq, JsonGenerator g, SerializerProvider p) throws IOException {
        int idThanhVien = kq.getThanhVien().getId();
        g.writeStartObject();
        g.writeNumberField("user_id", idThanhVien);
        g.writeNumberField("k", kq.getK());
        g.writeStringField("exclude", kq.getCheDoLoaiTru());
        g.writeBooleanField("has_bodies", kq.isCoThanMay());
        g.writeNumberField("n_bodies", kq.getSoThanMay());
        g.writeArrayFieldStart("items");
        for (GoiY goiY : kq.getDanhSachGoiY()) {
            g.writeStartObject();
            g.writeNumberField("rank", goiY.getHang());
            ghiSanPhamNgan(g, goiY.getSanPham());
            g.writeNumberField("score", goiY.getDiem());
            g.writeFieldName("explanation");
            ghiGiaiThich(g, idThanhVien, goiY.getSanPham(), goiY.getCauGiaiThich());
            g.writeEndObject();
        }
        g.writeEndArray();
        g.writeObjectFieldStart("mask");
        g.writeStringField("rule", kq.getLuatMatNa());
        g.writeNumberField("n_lenses_blocked", kq.getSoOngBiAn());
        g.writeNumberField("n_blocked_in_topk_before_mask", kq.getSoSanPhamBiLoai());
        g.writeArrayFieldStart("blocked_in_topk_before_mask");
        for (SanPham sp : kq.getDanhSachSanPhamBiLoai()) {
            g.writeStartObject();
            ghiSanPhamNgan(g, sp);
            g.writeEndObject();
        }
        g.writeEndArray();
        g.writeEndObject();
        g.writeArrayFieldStart("bodies");
        List<ThanMay> than = kq.getDanhSachThanMay();
        for (int i = 0; i < than.size(); i++) {
            ThanMay t = than.get(i);
            g.writeStartObject();
            g.writeNumberField("item_id", t.getId());
            g.writeStringField("asin", t.getAsin());
            g.writeStringField("title", t.getTen());
            g.writeStringField("mount", t.getNgam());
            g.writeStringField("khung", t.getKhoCamBien());
            g.writeBooleanField("may_phim", t.isLaMayPhim());
            g.writeBooleanField("in_matrix", t.isTrongMaTran());
            g.writeNumberField("n_lenses_m1", t.getSoOngLapDuoc());
            g.writeStringField("source", kq.getDanhSachNguonThanMay().get(i));
            g.writeEndObject();
        }
        g.writeEndArray();
        g.writeEndObject();
    }

    /** item_id, asin, title, type, type_label (dạng item_brief của dịch vụ). */
    private static void ghiSanPhamNgan(JsonGenerator g, SanPham sp) throws IOException {
        g.writeNumberField("item_id", sp.getId());
        g.writeStringField("asin", sp.getAsin());
        g.writeStringField("title", sp.getTen());
        g.writeStringField("type", sp.getLoai());
        g.writeStringField("type_label", NhanHienThi.loai(sp.getLoai()));
    }

    private static void ghiGiaiThich(JsonGenerator g, int idThanhVien, SanPham ong, CauGiaiThich c) throws IOException {
        if (c == null) {
            g.writeNull();
            return;
        }
        g.writeStartObject();
        g.writeStringField("text", c.getNoiDung());
        g.writeArrayFieldStart("path");
        g.writeStartObject();
        g.writeStringField("kind", "user");
        g.writeNumberField("id", idThanhVien);
        g.writeEndObject();
        for (Object[] nut : new Object[][] {{"body", c.getThanMay()}, {"lens", ong}}) {
            g.writeStartObject();
            g.writeStringField("kind", "item");
            g.writeStringField("role", (String) nut[0]);
            ghiSanPhamNgan(g, (SanPham) nut[1]);
            g.writeEndObject();
        }
        if (c.getMucDich() != null) {
            g.writeStartObject();
            g.writeStringField("kind", "usecase");
            g.writeStringField("id", c.getMucDich().getMa());
            g.writeStringField("label", c.getMucDich().getTen());
            g.writeEndObject();
        }
        g.writeEndArray();
        g.writeArrayFieldStart("edges");
        g.writeString("owns");
        g.writeString(c.getQuanHe());
        if (c.getMucDich() != null) {
            g.writeString("suitable_for");
        }
        g.writeEndArray();
        g.writeNumberField("b_star", c.getThanMay().getId());
        g.writeStringField("rho", c.getQuanHe());
        g.writeStringField("c_star", c.getMucDich() == null ? null : c.getMucDich().getMa());
        g.writeNumberField("b_star_score", c.getDiemThanMay());
        g.writeStringField("b_star_source", c.getNguonThanMay());
        g.writeArrayFieldStart("candidate_bodies");
        for (int id : c.getDanhSachIdThanUngVien()) {
            g.writeNumber(id);
        }
        g.writeEndArray();
        g.writeBooleanField("verified", c.isDaKiem());
        g.writeArrayFieldStart("errors");
        for (String loi : c.getDanhSachLoi()) {
            g.writeString(loi);
        }
        g.writeEndArray();
        g.writeEndObject();
    }
}
