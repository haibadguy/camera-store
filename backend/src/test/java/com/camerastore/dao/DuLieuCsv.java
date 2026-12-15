package com.camerastore.dao;

import java.io.IOException;
import java.io.PushbackReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.OffsetDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Predicate;

/**
 * Đọc thẳng 6 file CSV mà CSDL được nạp từ (ai/service/tao_du_lieu_csdl.py, thư mục csdl.thu-muc-du-lieu), để lấy giá
 * trị mong đợi cho test DAO từ dữ liệu nguồn, không viết số tay. Đọc độc lập với H2 (bộ đọc CSV riêng, không dùng
 * CSVREAD), nên test kiểm được câu SQL và cách DAO dựng thực thể.
 *
 * <p>Quy ước của file: mọi ô có giá trị đều nằm trong ngoặc kép (vd "409"), ô trống không ngoặc là NULL; "" trong
 * ngoặc là dấu ngoặc kép. Mỗi dòng đọc thành Map tên cột -> giá trị (null khi NULL).
 */
final class DuLieuCsv {
    static final DateTimeFormatter THOI_DIEM = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSSxxx");
    private final Path thuMuc;

    DuLieuCsv(String thuMuc) {
        this.thuMuc = Path.of(thuMuc);
    }

    /** Các dòng của bảng thỏa điều kiện, đúng thứ tự trong file. */
    List<Map<String, String>> loc(String bang, Predicate<Map<String, String>> dieuKien) {
        List<Map<String, String>> kq = new ArrayList<>();
        Path f = thuMuc.resolve(bang + ".csv");
        try (PushbackReader r = new PushbackReader(Files.newBufferedReader(f, StandardCharsets.UTF_8), 1)) {
            List<String> cot = docDong(r);
            for (List<String> dong = docDong(r); dong != null; dong = docDong(r)) {
                if (dong.size() != cot.size()) {
                    throw new IllegalStateException(f + ": dòng có " + dong.size() + " ô, tiêu đề có " + cot.size());
                }
                Map<String, String> m = new LinkedHashMap<>();
                for (int i = 0; i < cot.size(); i++) {
                    m.put(cot.get(i), dong.get(i));
                }
                if (dieuKien.test(m)) {
                    kq.add(m);
                }
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        return kq;
    }

    /** Dòng duy nhất thỏa điều kiện (không có hoặc nhiều hơn một thì báo lỗi). */
    Map<String, String> mot(String bang, Predicate<Map<String, String>> dieuKien) {
        List<Map<String, String>> ds = loc(bang, dieuKien);
        if (ds.size() != 1) {
            throw new IllegalStateException(bang + ": có " + ds.size() + " dòng thỏa điều kiện, cần đúng 1");
        }
        return ds.get(0);
    }

    /**
     * Hai thuộc tính dẫn xuất từ tblTuongThich (554.721 dòng, đọc một lần cho cả lượt test): số ống M = 1
     * (compatible_with, crops_sensor) của mỗi thân, và tập sản phẩm có mặt trong ma trận (là thân hoặc ống của ít nhất
     * một ô).
     */
    record TomTatTuongThich(Map<Integer, Integer> soOngLapDuoc, Set<Integer> trongMaTran) {
    }

    private static TomTatTuongThich tomTat;

    synchronized TomTatTuongThich tomTatTuongThich() {
        if (tomTat == null) {
            Map<Integer, Integer> so = new HashMap<>();
            Set<Integer> trong = new HashSet<>();
            loc("tblTuongThich", m -> {
                int than = Integer.parseInt(m.get("idThanMay"));
                trong.add(than);
                trong.add(Integer.parseInt(m.get("idOngKinh")));
                if (m.get("muc").equals("compatible_with") || m.get("muc").equals("crops_sensor")) {
                    so.merge(than, 1, Integer::sum);
                }
                return false;
            });
            tomTat = new TomTatTuongThich(so, trong);
        }
        return tomTat;
    }

    static Predicate<Map<String, String>> cot(String ten, Object giaTri) {
        String s = String.valueOf(giaTri);
        return m -> s.equals(m.get(ten));
    }

    static OffsetDateTime thoiDiem(String s) {
        return OffsetDateTime.parse(s, THOI_DIEM);
    }

    static Double soThuc(String s) {
        return s == null ? null : Double.valueOf(s);
    }

    /** Một bản ghi CSV (có thể nhiều dòng vật lý nếu ô trong ngoặc chứa xuống dòng); null khi hết file. */
    private static List<String> docDong(PushbackReader r) throws IOException {
        int c = r.read();
        if (c == -1) {
            return null;
        }
        List<String> dong = new ArrayList<>();
        while (true) {
            StringBuilder o = new StringBuilder();
            boolean coNgoac = c == '"';
            if (coNgoac) {
                while (true) {
                    int d = r.read();
                    if (d == -1) {
                        throw new IOException("CSV hỏng: hết file khi còn trong ngoặc kép");
                    }
                    if (d == '"') {
                        int e = r.read();
                        if (e == '"') {
                            o.append('"');
                            continue;
                        }
                        c = e;
                        break;
                    }
                    o.append((char) d);
                }
            } else {
                while (c != ',' && c != '\n' && c != '\r' && c != -1) {
                    o.append((char) c);
                    c = r.read();
                }
            }
            dong.add(coNgoac || o.length() > 0 ? o.toString() : null);
            if (c == ',') {
                c = r.read();
                continue;
            }
            if (c == '\r') {
                int n = r.read();
                if (n != '\n' && n != -1) {
                    r.unread(n);
                }
            }
            return dong;
        }
    }
}
