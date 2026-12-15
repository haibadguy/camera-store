import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;

/**
 * Băm mật khẩu demo chung của các tài khoản tv<mã> bằng BCrypt (cost 10), cùng thư viện backend dùng để kiểm đăng nhập
 * (spring-security-crypto). Chuỗi băm in ra được đưa vào ai/service/tao_du_lieu_csdl.py (--mat-khau-bam) và ghi trong
 * results/csdl/du_lieu_csdl_v1/csdl_manifest.json (mat_khau_bam). BCrypt có muối ngẫu nhiên nên mỗi lần chạy cho
 * một chuỗi khác; chuỗi nào cũng kiểm đúng mật khẩu gốc.
 *
 * <p>Chạy (Java 21+, jar lấy từ kho Maven cục bộ sau khi đã build backend):
 * <pre>
 * java -cp "%USERPROFILE%\.m2\repository\org\springframework\security\spring-security-crypto\6.5.10\spring-security-crypto-6.5.10.jar;%USERPROFILE%\.m2\repository\org\springframework\spring-jcl\6.2.6\spring-jcl-6.2.6.jar" tools\bam_mat_khau\BamMatKhau.java &lt;mật khẩu&gt;
 * </pre>
 * Dòng 1: chuỗi băm. Dòng 2: tự kiểm (mật khẩu đúng phải true, mật khẩu sai phải false).
 */
public class BamMatKhau {
    public static void main(String[] a) {
        BCryptPasswordEncoder enc = new BCryptPasswordEncoder(10);
        String h = enc.encode(a[0]);
        System.out.println(h);
        System.out.println("dung=" + enc.matches(a[0], h) + " sai=" + enc.matches(a[0] + "x", h));
    }
}
