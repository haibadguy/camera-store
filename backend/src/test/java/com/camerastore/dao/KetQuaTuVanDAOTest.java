package com.camerastore.dao;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertSame;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.camerastore.config.ModelServiceProperties;
import com.camerastore.controller.DichVuMoHinhGia;
import com.camerastore.model.CauGiaiThich;
import com.camerastore.model.GoiY;
import com.camerastore.model.KetQuaTuVan;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import com.camerastore.model.ThanhVien;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.math.BigInteger;
import java.net.ServerSocket;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

/**
 * Kiểm thử đơn vị KetQuaTuVanDAO (use case Xem sản phẩm được tư vấn). Không đọc CSDL, chỉ gửi GET tới Recommendation
 * Service giả lập: không có dữ liệu nào bị đổi nên không cần rollback.
 *
 * <p>Giá trị mong đợi lấy từ phản hồi thật của FastAPI (Gói mô hình v3 seed 1) đã lưu trong src/test/resources/fastapi/:
 * recommend_409.json, recommend_47.json (/recommend?user_id=..&k=10) và users_409_bodies.json, users_47_bodies.json.
 */
class KetQuaTuVanDAOTest extends KiemThuDAO {
    @Autowired
    KetQuaTuVanDAO ketQuaTuVanDAO;

    @Autowired
    ObjectMapper json;

    private JsonNode fixture(String file) throws Exception {
        return json.readTree(DichVuMoHinhGia.fixture(file));
    }

    private static void kiemSanPhamNgan(JsonNode n, SanPham sp) {
        assertEquals(n.get("item_id").intValue(), sp.getId());
        assertEquals(n.get("asin").textValue(), sp.getAsin());
        assertEquals(n.get("title").textValue(), sp.getTen());
        assertEquals(n.get("type").textValue(), sp.getLoai());
        switch (sp.getLoai()) {
            case "than" -> assertInstanceOf(ThanMay.class, sp);
            case "ong" -> assertInstanceOf(OngKinh.class, sp);
            default -> assertEquals(SanPham.class, sp.getClass());
        }
    }

    /** So từng thuộc tính của kq với phản hồi /recommend (r) và /users/{id}/bodies (b) của dịch vụ. */
    private static void kiemKetQua(JsonNode r, JsonNode b, KetQuaTuVan kq) {
        assertEquals(r.get("user_id").intValue(), kq.getThanhVien().getId());
        assertEquals(r.get("k").intValue(), kq.getK());
        assertEquals(r.get("exclude").textValue(), kq.getCheDoLoaiTru());
        assertEquals(r.get("has_bodies").booleanValue(), kq.isCoThanMay());
        assertEquals(r.get("n_bodies").intValue(), kq.getSoThanMay());
        assertEquals(r.get("items").size(), kq.getDanhSachGoiY().size());
        for (int i = 0; i < kq.getDanhSachGoiY().size(); i++) {
            JsonNode it = r.get("items").get(i);
            GoiY g = kq.getDanhSachGoiY().get(i);
            assertEquals(it.get("rank").intValue(), g.getHang());
            kiemSanPhamNgan(it, g.getSanPham());
            assertEquals(it.get("score").doubleValue(), g.getDiem());
            JsonNode e = it.get("explanation");
            CauGiaiThich c = g.getCauGiaiThich();
            if (e.isNull()) {
                assertNull(c);
                continue;
            }
            assertEquals(e.get("text").textValue(), c.getNoiDung());       // câu giải thích giữ nguyên văn
            assertEquals(e.get("verified").booleanValue(), c.isDaKiem());
            assertEquals(e.get("b_star").intValue(), c.getThanMay().getId());
            assertEquals(e.get("rho").textValue(), c.getQuanHe());
            assertEquals(e.get("b_star_score").doubleValue(), c.getDiemThanMay());
            assertEquals(e.get("b_star_source").textValue(), c.getNguonThanMay());
            if (e.get("c_star").isNull()) {
                assertNull(c.getMucDich());
            } else {
                assertEquals(e.get("c_star").textValue(), c.getMucDich().getMa());
            }
            List<Integer> ungVien = new ArrayList<>();
            e.get("candidate_bodies").forEach(x -> ungVien.add(x.intValue()));
            assertEquals(ungVien, c.getDanhSachIdThanUngVien());
            List<String> loi = new ArrayList<>();
            e.get("errors").forEach(x -> loi.add(x.textValue()));
            assertEquals(loi, c.getDanhSachLoi());
        }
        JsonNode m = r.get("mask");
        assertEquals(m.get("rule").textValue(), kq.getLuatMatNa());
        assertEquals(m.get("n_lenses_blocked").intValue(), kq.getSoOngBiAn());
        assertEquals(m.get("n_blocked_in_topk_before_mask").intValue(), kq.getSoSanPhamBiLoai());
        assertEquals(m.get("blocked_in_topk_before_mask").size(), kq.getDanhSachSanPhamBiLoai().size());
        for (int i = 0; i < kq.getDanhSachSanPhamBiLoai().size(); i++) {
            kiemSanPhamNgan(m.get("blocked_in_topk_before_mask").get(i), kq.getDanhSachSanPhamBiLoai().get(i));
        }
        JsonNode bodies = b.get("bodies");
        assertEquals(bodies.size(), kq.getDanhSachThanMay().size());
        for (int i = 0; i < bodies.size(); i++) {
            JsonNode t = bodies.get(i);
            ThanMay tm = kq.getDanhSachThanMay().get(i);
            assertEquals(t.get("item_id").intValue(), tm.getId());
            assertEquals(t.get("title").textValue(), tm.getTen());
            assertEquals(t.get("mount").textValue(), tm.getNgam());
            assertEquals(t.get("khung").textValue(), tm.getKhoCamBien());
            assertEquals(t.get("may_phim").booleanValue(), tm.isLaMayPhim());
            assertEquals(t.get("in_matrix").booleanValue(), tm.isTrongMaTran());
            assertEquals(t.get("n_lenses_m1").intValue(), tm.getSoOngLapDuoc());
            assertEquals(t.get("source").textValue(), kq.getDanhSachNguonThanMay().get(i));
        }
    }

    // ---- layKetQuaTuVan(ThanhVien, int): GDGoiY gọi với k = 10 ---------------------------------------------------------

    @Test
    void layKetQuaTuVan_testChuan1() throws Exception {
        // tv409 (MD1): 1 thân máy (D3100), mặt nạ ẩn ống không lắp được
        ThanhVien tv = new ThanhVien(409, "tv409");
        KetQuaTuVan kq = ketQuaTuVanDAO.layKetQuaTuVan(tv, 10);
        assertSame(tv, kq.getThanhVien());
        kiemKetQua(fixture("recommend_409.json"), fixture("users_409_bodies.json"), kq);
        assertTrue(kq.getSoOngBiAn() > 0);
    }

    @Test
    void layKetQuaTuVan_testChuan2() throws Exception {
        // tv47 (MD3): nhiều thân máy
        ThanhVien tv = new ThanhVien(47, "tv47");
        KetQuaTuVan kq = ketQuaTuVanDAO.layKetQuaTuVan(tv, 10);
        assertSame(tv, kq.getThanhVien());
        kiemKetQua(fixture("recommend_47.json"), fixture("users_47_bodies.json"), kq);
        assertTrue(kq.getSoThanMay() > 1);
    }

    @Test
    void layKetQuaTuVan_testNgoaile1() throws Exception {
        // thành viên dịch vụ không biết: lỗi USER_NOT_FOUND của dịch vụ chuyển tiếp nguyên dạng
        var loi = baoLoi(404, "USER_NOT_FOUND",
                () -> ketQuaTuVanDAO.layKetQuaTuVan(new ThanhVien(99999, "tv99999"), 10));
        assertEquals(fixture("error_user_not_found.json"), json.valueToTree(loi.getBody()));
    }

    @Test
    void layKetQuaTuVan_testNgoaile2() {
        // dịch vụ trả thêm một trường lạ: dựng thực thể sẽ làm mất trường đó, phải báo lỗi thay vì trả dữ liệu thiếu
        baoLoi(502, "MODEL_SERVICE_BAD_RESPONSE", () -> ketQuaTuVanDAO.layKetQuaTuVan(new ThanhVien(409, "tv409"), 5));
    }

    @Test
    void layKetQuaTuVan_testNgoaile3() throws Exception {
        // dịch vụ tắt (cổng không ai nghe): lỗi 503 MODEL_SERVICE_UNAVAILABLE
        int cong;
        try (ServerSocket s = new ServerSocket(0)) {
            cong = s.getLocalPort();
        }
        KetNoiDichVuMoHinh tat = new KetNoiDichVuMoHinh(new ModelServiceProperties("http://127.0.0.1:" + cong,
                Duration.ofSeconds(1), Duration.ofSeconds(1)), json);
        KetQuaTuVanDAO dao = new KetQuaTuVanDAO(tat, json);
        baoLoi(503, "MODEL_SERVICE_UNAVAILABLE", () -> dao.layKetQuaTuVan(new ThanhVien(409, "tv409"), 10));
    }

    // ---- layKetQuaTuVan(BigInteger, BigInteger, String): GET /api/recommend chuyển nguyên tham số -----------------------

    @Test
    void layKetQuaTuVanTheoThamSo_testChuan1() throws Exception {
        // exclude gửi tường minh: cả /recommend và /users/{id}/bodies nhận cùng exclude
        DichVuMoHinhGia.CHUNG.received.clear();
        KetQuaTuVan kq = ketQuaTuVanDAO.layKetQuaTuVan(BigInteger.valueOf(409), BigInteger.TEN, "all_history");
        kiemKetQua(fixture("recommend_409.json"), fixture("users_409_bodies.json"), kq);
        assertEquals(List.of("/recommend?user_id=409&k=10&exclude=all_history", "/users/409/bodies?exclude=all_history"),
                DichVuMoHinhGia.CHUNG.received);
    }

    @Test
    void layKetQuaTuVanTheoThamSo_testNgoaile1() throws Exception {
        // tham số dịch vụ không nhận (k = 0, mã thành viên vượt kiểu long): lỗi của dịch vụ chuyển tiếp nguyên dạng
        var loi = baoLoi(422, "INVALID_PARAM",
                () -> ketQuaTuVanDAO.layKetQuaTuVan(BigInteger.valueOf(409), BigInteger.ZERO, null));
        assertEquals(fixture("error_invalid_k.json"), json.valueToTree(loi.getBody()));
        var loi2 = baoLoi(404, "USER_NOT_FOUND",
                () -> ketQuaTuVanDAO.layKetQuaTuVan(new BigInteger("99999999999999999999"), null, null));
        assertEquals(fixture("error_user_not_found_huge.json"), json.valueToTree(loi2.getBody()));
    }

    @Test
    void layKetQuaTuVanTheoThamSo_testNgoaile2() {
        // dịch vụ lỗi 500, trả chậm quá read-timeout, trả HTML thay vì JSON
        baoLoi(502, "MODEL_SERVICE_ERROR", () -> ketQuaTuVanDAO.layKetQuaTuVan(BigInteger.ONE, null, null));
        baoLoi(504, "MODEL_SERVICE_TIMEOUT", () -> ketQuaTuVanDAO.layKetQuaTuVan(BigInteger.TWO, null, null));
        baoLoi(502, "MODEL_SERVICE_BAD_RESPONSE",
                () -> ketQuaTuVanDAO.layKetQuaTuVan(BigInteger.valueOf(3), null, null));
    }
}
