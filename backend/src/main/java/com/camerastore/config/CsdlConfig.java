package com.camerastore.config;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import javax.sql.DataSource;
import org.flywaydb.core.api.MigrationInfo;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.autoconfigure.flyway.FlywayConfigurationCustomizer;
import org.springframework.boot.autoconfigure.flyway.FlywayMigrationStrategy;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * CSDL nhúng H2 dạng tệp và cách dựng nó.
 *
 * <p>Lần chạy đầu (chưa có tệp H2): Flyway chạy V1 (tạo 6 bảng) và V2 (nạp 6 file CSV bằng CSVREAD). Trước khi nạp,
 * kiểm sha256 từng CSV trùng csdl_manifest.json, để CSDL chắc chắn dựng từ đúng dữ liệu đã kiểm ở
 * tao_du_lieu_csdl.py. Các lần sau dùng lại tệp H2, không nạp lại. Mỗi lần khởi động đều đếm số dòng 6 bảng và so với
 * manifest; lệch thì dừng Spring và báo cách dựng lại (xóa thư mục h2).
 *
 * <p>AUTO_SERVER=TRUE: tiến trình khác (script in dữ liệu trước / sau của kiểm thử hộp đen) mở được cùng tệp lúc
 * Spring đang chạy.
 */
@Configuration
public class CsdlConfig {
    private static final Logger log = LoggerFactory.getLogger(CsdlConfig.class);
    static final List<String> BANG = List.of("tblThanhVien", "tblSanPham", "tblMucDichChup", "tblPhuHopMucDich",
            "tblDanhGia", "tblTuongThich");

    @Bean
    public DataSource dataSource(CsdlProperties p) {
        HikariConfig c = new HikariConfig();
        c.setPoolName("csdl-h2");
        c.setJdbcUrl("jdbc:h2:file:" + tuyetDoi(p.tepH2()) + ";AUTO_SERVER=TRUE");
        c.setUsername("sa");
        c.setPassword("");
        return new HikariDataSource(c);
    }

    /** Điền ${thuMucDuLieu} trong V2__nap_du_lieu.sql: đường dẫn tuyệt đối, dấu /, nháy đơn nhân đôi cho chuỗi SQL. */
    @Bean
    public FlywayConfigurationCustomizer thuMucDuLieuCsv(CsdlProperties p) {
        String thuMuc = tuyetDoi(p.thuMucDuLieu()).replace("'", "''");
        return cfg -> cfg.placeholders(Map.of("thuMucDuLieu", thuMuc));
    }

    @Bean
    public FlywayMigrationStrategy dungVaKiemCsdl(CsdlProperties p, ObjectMapper json) {
        return flyway -> {
            Path thuMuc = Path.of(p.thuMucDuLieu()).toAbsolutePath().normalize();
            JsonNode bang = docManifest(thuMuc, json).get("bang");
            MigrationInfo[] cho = flyway.info().pending();
            if (cho.length > 0) {
                log.info("CSDL {} chưa dựng xong ({} migration chờ chạy): kiểm sha256 CSV rồi nạp từ {}",
                        tuyetDoi(p.tepH2()), cho.length, thuMuc);
                kiemSha256(thuMuc, bang);
                long t0 = System.nanoTime();
                flyway.migrate();
                log.info("Đã dựng CSDL trong {} s", String.format("%.1f", (System.nanoTime() - t0) / 1e9));
            } else {
                flyway.migrate();   // không còn gì để chạy; vẫn kiểm checksum V1, V2 trùng lúc dựng
            }
            kiemSoDong(flyway.getConfiguration().getDataSource(), bang, p);
        };
    }

    private static JsonNode docManifest(Path thuMuc, ObjectMapper json) {
        Path f = thuMuc.resolve("csdl_manifest.json");
        try {
            return json.readTree(f.toFile());
        } catch (IOException e) {
            throw new IllegalStateException("Không đọc được " + f + " (do ai/service/tao_du_lieu_csdl.py tạo, có trong "
                    + "repo và trong demo_data_v3.zip): " + e.getMessage(), e);
        }
    }

    private static void kiemSha256(Path thuMuc, JsonNode bang) {
        for (String b : BANG) {
            Path f = thuMuc.resolve(bang.get(b).get("file").textValue());
            String moi = sha256(f);
            String ky = bang.get(b).get("sha256").textValue();
            if (!moi.equals(ky)) {
                throw new IllegalStateException("CSV " + f + " có sha256 " + moi + ", khác manifest " + ky
                        + ". Giải nén lại demo_data_v3.zip hoặc chạy lại tao_du_lieu_csdl.py.");
            }
            log.info("  sha256 đúng: {} {}", f.getFileName(), moi);
        }
    }

    private static void kiemSoDong(DataSource ds, JsonNode bang, CsdlProperties p) {
        try (Connection c = ds.getConnection(); Statement st = c.createStatement()) {
            StringBuilder ghi = new StringBuilder();
            for (String b : BANG) {
                long ky = bang.get(b).get("so_dong").longValue();
                try (ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM " + b)) {
                    rs.next();
                    long co = rs.getLong(1);
                    if (co != ky) {
                        throw new IllegalStateException("Bảng " + b + " có " + co + " dòng, manifest ghi " + ky
                                + ". Dừng Spring, xóa thư mục chứa " + tuyetDoi(p.tepH2()) + " rồi chạy lại để dựng "
                                + "CSDL từ CSV.");
                    }
                    ghi.append(' ').append(b).append('=').append(co);
                }
            }
            log.info("CSDL {}: số dòng trùng manifest:{}", tuyetDoi(p.tepH2()), ghi);
        } catch (SQLException e) {
            throw new IllegalStateException("Không đếm được số dòng CSDL: " + e.getMessage(), e);
        }
    }

    private static String sha256(Path f) {
        try (InputStream in = Files.newInputStream(f)) {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] buf = new byte[1 << 16];
            for (int n; (n = in.read(buf)) > 0; ) {
                md.update(buf, 0, n);
            }
            return HexFormat.of().formatHex(md.digest());
        } catch (IOException e) {
            throw new IllegalStateException("Không đọc được " + f + ". CSV của CSDL nằm trong demo_data_v3.zip (giải "
                    + "nén vào gốc repo) hoặc tạo bằng ai/service/tao_du_lieu_csdl.py.", e);
        } catch (NoSuchAlgorithmException e) {
            throw new IllegalStateException(e);
        }
    }

    /** Đường dẫn tuyệt đối, chuẩn hóa, dùng dấu / (H2 và CSVREAD nhận được trên cả Windows). */
    static String tuyetDoi(String duongDan) {
        return Path.of(duongDan).toAbsolutePath().normalize().toString().replace('\\', '/');
    }
}
