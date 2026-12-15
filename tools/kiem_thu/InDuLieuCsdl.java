import java.io.BufferedReader;
import java.io.FileDescriptor;
import java.io.FileOutputStream;
import java.io.InputStreamReader;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.ResultSetMetaData;
import java.sql.Statement;

/**
 * In dữ liệu của CSDL H2 cho kiểm thử hộp đen (tools/kiem_thu/hop_den.py gọi). Chỉ đọc: chỉ chạy câu SELECT, kết nối
 * đặt chế độ chỉ đọc. Nối qua AUTO_SERVER nên chạy được cả khi Spring Boot đang mở CSDL.
 *
 * <p>Đọc từ stdin (UTF-8) mỗi dòng "tên&lt;TAB&gt;câu SELECT", in mỗi kết quả một dòng JSON
 * {"ten": ..., "cot": [...], "dong": [[...], ...]} ra stdout (UTF-8).
 *
 * <pre>
 * java -cp ~/.m2/repository/com/h2database/h2/2.3.232/h2-2.3.232.jar tools/kiem_thu/InDuLieuCsdl.java \
 *      ./results/csdl/du_lieu_csdl_v1/h2/camera_store &lt; cac_cau.tsv
 * </pre>
 */
public class InDuLieuCsdl {
    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true, StandardCharsets.UTF_8);
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        try (Connection c = DriverManager.getConnection("jdbc:h2:file:" + a[0] + ";AUTO_SERVER=TRUE", "sa", "")) {
            c.setReadOnly(true);
            for (String dong; (dong = in.readLine()) != null; ) {
                if (dong.isBlank()) {
                    continue;
                }
                int tab = dong.indexOf('\t');
                String ten = dong.substring(0, tab);
                String sql = dong.substring(tab + 1).trim();
                if (!sql.regionMatches(true, 0, "SELECT", 0, 6)) {
                    throw new IllegalArgumentException("chỉ chạy câu SELECT: " + ten);
                }
                try (Statement s = c.createStatement(); ResultSet rs = s.executeQuery(sql)) {
                    ResultSetMetaData md = rs.getMetaData();
                    StringBuilder sb = new StringBuilder("{\"ten\":").append(q(ten)).append(",\"cot\":[");
                    for (int i = 1; i <= md.getColumnCount(); i++) {
                        sb.append(i > 1 ? "," : "").append(q(md.getColumnLabel(i)));
                    }
                    sb.append("],\"dong\":[");
                    boolean dau = true;
                    while (rs.next()) {
                        sb.append(dau ? "[" : ",[");
                        dau = false;
                        for (int i = 1; i <= md.getColumnCount(); i++) {
                            Object v = rs.getObject(i);
                            sb.append(i > 1 ? "," : "");
                            if (v == null) {
                                sb.append("null");
                            } else if (v instanceof Number || v instanceof Boolean) {
                                sb.append(v);
                            } else {
                                sb.append(q(String.valueOf(v)));
                            }
                        }
                        sb.append(']');
                    }
                    out.println(sb.append("]}"));
                }
            }
        }
    }

    private static String q(String s) {
        StringBuilder sb = new StringBuilder("\"");
        for (char ch : s.toCharArray()) {
            switch (ch) {
                case '"' -> sb.append("\\\"");
                case '\\' -> sb.append("\\\\");
                case '\n' -> sb.append("\\n");
                case '\r' -> sb.append("\\r");
                case '\t' -> sb.append("\\t");
                default -> {
                    if (ch < 0x20) {
                        sb.append(String.format("\\u%04x", (int) ch));
                    } else {
                        sb.append(ch);
                    }
                }
            }
        }
        return sb.append('"').toString();
    }
}
