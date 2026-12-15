package com.camerastore.dao;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.model.CauGiaiThich;
import com.camerastore.model.GoiY;
import com.camerastore.model.KetQuaTuVan;
import com.camerastore.model.MucDichChup;
import com.camerastore.model.OngKinh;
import com.camerastore.model.SanPham;
import com.camerastore.model.ThanMay;
import com.camerastore.model.ThanhVien;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.math.BigInteger;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Repository;

/**
 * Lấy kết quả tư vấn từ Recommendation Service (qua KetNoiDichVuMoHinh), không đọc CSDL nên không kế thừa DAO.
 *
 * <p>Mỗi lần gọi: /recommend (k gợi ý sau mặt nạ QĐ 4-9, câu giải thích) rồi /users/{id}/bodies với cùng tham số
 * exclude (các thân máy dịch vụ đã dùng cho mặt nạ), dựng thành KetQuaTuVan. Không tự tính lại gợi ý hay câu giải
 * thích: câu giải thích giữ nguyên văn như dịch vụ trả về.
 *
 * <p>Để chắc việc dựng thực thể không làm mất hay đổi dữ liệu, JSON ghi lại từ thực thể (common/KetQuaTuVanJson) được
 * so với phản hồi gốc của dịch vụ (/recommend cộng mảng bodies của /users/{id}/bodies); lệch thì báo 502
 * MODEL_SERVICE_BAD_RESPONSE thay vì trả dữ liệu sai cho React.
 */
@Repository
public class KetQuaTuVanDAO {
    private final KetNoiDichVuMoHinh dichVu;
    private final ObjectMapper json;

    public KetQuaTuVanDAO(KetNoiDichVuMoHinh dichVu, ObjectMapper json) {
        this.dichVu = dichVu;
        this.json = json;
    }

    /** k gợi ý cho thành viên tv (chế độ loại trừ mặc định của dịch vụ: all_history). */
    public KetQuaTuVan layKetQuaTuVan(ThanhVien tv, int k) {
        KetQuaTuVan kq = layKetQuaTuVan(BigInteger.valueOf(tv.getId()), BigInteger.valueOf(k), null);
        kq.setThanhVien(tv);
        return kq;
    }

    /**
     * Bản dùng cho GET /api/recommend: tham số đúng như người gọi gửi, chuyển nguyên cho dịch vụ (số nguyên bao nhiêu
     * chữ số cũng được; k, exclude null thì không gửi, dịch vụ dùng mặc định 10, all_history). Dịch vụ là nơi kiểm
     * tham số duy nhất; lỗi của nó (USER_NOT_FOUND, INVALID_PARAM, ...) chuyển tiếp nguyên dạng.
     */
    public KetQuaTuVan layKetQuaTuVan(BigInteger idThanhVien, BigInteger k, String exclude) {
        JsonNode goiY = dichVu.get("/recommend", thamSo("user_id", idThanhVien, "k", k, "exclude", exclude),
                JsonNode.class);
        JsonNode than = dichVu.get("/users/" + idThanhVien + "/bodies", thamSo("exclude", exclude), JsonNode.class);
        KetQuaTuVan kq;
        try {
            kq = dung(goiY, than);
        } catch (RuntimeException e) {
            throw sai("không dựng được kết quả tư vấn: " + e);
        }
        ObjectNode goc = goiY.deepCopy();
        goc.set("bodies", than.get("bodies"));
        if (!json.valueToTree(kq).equals(goc)) {
            throw sai("JSON dựng lại từ thực thể khác phản hồi gốc của dịch vụ");
        }
        return kq;
    }

    private static KetQuaTuVan dung(JsonNode r, JsonNode b) {
        if (!r.path("exclude").equals(b.path("exclude")) || !r.path("n_bodies").equals(b.path("n_bodies"))
                || !r.path("mask").path("n_lenses_blocked").equals(b.path("n_lenses_blocked"))) {
            throw new IllegalStateException("/recommend và /users/{id}/bodies không cùng chế độ hoặc cùng số thân");
        }
        KetQuaTuVan kq = new KetQuaTuVan();
        kq.setThanhVien(new ThanhVien(r.get("user_id").intValue(), null));
        kq.setK(r.get("k").intValue());
        kq.setCheDoLoaiTru(r.get("exclude").textValue());
        kq.setCoThanMay(r.get("has_bodies").booleanValue());
        kq.setSoThanMay(r.get("n_bodies").intValue());
        for (JsonNode it : r.get("items")) {
            GoiY g = new GoiY();
            g.setHang(it.get("rank").intValue());
            g.setSanPham(sanPhamNgan(it));
            g.setDiem(it.get("score").doubleValue());
            JsonNode e = it.get("explanation");
            if (!e.isNull()) {
                g.setCauGiaiThich(giaiThich(e));
            }
            kq.getDanhSachGoiY().add(g);
        }
        JsonNode m = r.get("mask");
        kq.setLuatMatNa(m.get("rule").textValue());
        kq.setSoOngBiAn(m.get("n_lenses_blocked").intValue());
        kq.setSoSanPhamBiLoai(m.get("n_blocked_in_topk_before_mask").intValue());
        for (JsonNode it : m.get("blocked_in_topk_before_mask")) {
            kq.getDanhSachSanPhamBiLoai().add(sanPhamNgan(it));
        }
        for (JsonNode t : b.get("bodies")) {
            ThanMay tm = new ThanMay();
            tm.setId(t.get("item_id").intValue());
            tm.setAsin(t.get("asin").textValue());
            tm.setTen(t.get("title").textValue());
            tm.setLoai("than");
            tm.setNgam(t.get("mount").textValue());
            tm.setKhoCamBien(t.get("khung").textValue());
            tm.setLaMayPhim(t.get("may_phim").booleanValue());
            tm.setTrongMaTran(t.get("in_matrix").booleanValue());
            tm.setSoOngLapDuoc(t.get("n_lenses_m1").intValue());
            kq.getDanhSachThanMay().add(tm);
            kq.getDanhSachNguonThanMay().add(t.get("source").textValue());
        }
        return kq;
    }

    /** Sản phẩm từ dạng ngắn của dịch vụ (item_id, asin, title, type); thân máy, ống kính dùng đúng lớp con. */
    private static SanPham sanPhamNgan(JsonNode n) {
        String loai = n.get("type").textValue();
        SanPham sp = "than".equals(loai) ? new ThanMay() : "ong".equals(loai) ? new OngKinh()
                : new SanPham();
        sp.setId(n.get("item_id").intValue());
        sp.setAsin(n.get("asin").textValue());
        sp.setTen(n.get("title").textValue());
        sp.setLoai(loai);
        return sp;
    }

    private static CauGiaiThich giaiThich(JsonNode e) {
        CauGiaiThich c = new CauGiaiThich();
        c.setNoiDung(e.get("text").textValue());
        c.setDaKiem(e.get("verified").booleanValue());
        JsonNode body = e.get("path").get(1);
        if (!"body".equals(body.get("role").textValue()) || body.get("item_id").intValue() != e.get("b_star").intValue()) {
            throw new IllegalStateException("nút thứ hai của path không phải thân b*");
        }
        c.setThanMay((ThanMay) sanPhamNgan(body));
        JsonNode cStar = e.get("c_star");
        if (!cStar.isNull()) {
            JsonNode uc = e.get("path").get(3);
            MucDichChup md = new MucDichChup();    // dịch vụ chỉ trả mã và nhãn, không có id của tblMucDichChup
            md.setMa(cStar.textValue());
            md.setTen(uc.get("label").textValue());
            c.setMucDich(md);
        }
        c.setQuanHe(e.get("rho").textValue());
        c.setDiemThanMay(e.get("b_star_score").doubleValue());
        c.setNguonThanMay(e.get("b_star_source").textValue());
        for (JsonNode id : e.get("candidate_bodies")) {
            c.getDanhSachIdThanUngVien().add(id.intValue());
        }
        for (JsonNode loi : e.get("errors")) {
            c.getDanhSachLoi().add(loi.textValue());
        }
        return c;
    }

    private static ApiException sai(String lyDo) {
        Map<String, Object> details = new LinkedHashMap<>();
        details.put("path", "/recommend");
        details.put("reason", lyDo);
        return new ApiException(HttpStatus.BAD_GATEWAY, ApiErrorResponse.of("MODEL_SERVICE_BAD_RESPONSE",
                "Dịch vụ gợi ý trả dữ liệu không đúng hợp đồng.", details));
    }

    /** Map giữ thứ tự, cho phép giá trị null (tham số null thì KetNoiDichVuMoHinh không gửi). */
    private static Map<String, Object> thamSo(Object... kv) {
        Map<String, Object> m = new LinkedHashMap<>();
        for (int i = 0; i < kv.length; i += 2) {
            m.put((String) kv[i], kv[i + 1]);
        }
        return m;
    }
}
