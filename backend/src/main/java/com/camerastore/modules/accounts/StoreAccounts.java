package com.camerastore.modules.accounts;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.List;
import org.springframework.boot.CommandLineRunner;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.core.userdetails.User;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
@Profile("db")
public class StoreAccounts implements UserDetailsService, CommandLineRunner {
    private final JdbcClient sql;
    private final PasswordEncoder passwords;
    private final String adminEmail;
    private final String adminPassword;

    public StoreAccounts(JdbcClient sql, PasswordEncoder passwords,
                         @Value("${store.admin.email:}") String adminEmail,
                         @Value("${store.admin.password:}") String adminPassword) {
        this.sql = sql;
        this.passwords = passwords;
        this.adminEmail = adminEmail;
        this.adminPassword = adminPassword;
    }

    public AccountProfile register(String email, String name, String password) {
        email = normalize(email);
        if (!insert(email, name.strip(), password, "CUSTOMER")) {
            throw new ApiException(HttpStatus.CONFLICT, ApiErrorResponse.of("EMAIL_EXISTS", "Email đã được sử dụng.", null));
        }
        return profile(email);
    }

    private boolean insert(String email, String name, String password, String role) {
        if (password.getBytes(StandardCharsets.UTF_8).length > 72) {
            throw new ApiException(HttpStatus.UNPROCESSABLE_ENTITY,
                    ApiErrorResponse.of("INVALID_PASSWORD", "Mật khẩu dài tối đa 72 byte UTF-8.", null));
        }
        return sql.sql("""
                INSERT INTO store_accounts(email, display_name, password_hash, role)
                VALUES (:email, :name, :password, :role) ON CONFLICT (email) DO NOTHING
                """).param("email", email).param("name", name).param("password", passwords.encode(password))
                .param("role", role).update() == 1;
    }

    @Override
    public UserDetails loadUserByUsername(String input) {
        String email = normalize(input);
        return sql.sql("SELECT password_hash, role FROM store_accounts WHERE email = :email")
                .param("email", email).query((row, index) -> User.withUsername(email)
                        .password(row.getString("password_hash")).roles(row.getString("role")).build())
                .optional().orElseThrow(() -> new UsernameNotFoundException("Tài khoản cửa hàng không tồn tại"));
    }

    public AccountProfile profile(String email) {
        return sql.sql("SELECT id, email, display_name, role FROM store_accounts WHERE email = :email")
                .param("email", email).query((row, index) -> new AccountProfile(row.getLong("id"),
                        row.getString("email"), row.getString("display_name"), row.getString("role")))
                .optional().orElseThrow(() -> new ApiException(HttpStatus.UNAUTHORIZED,
                        ApiErrorResponse.of("SIGN_IN_REQUIRED", "Bạn cần đăng nhập để tiếp tục.", null)));
    }

    public AccountProfile rename(String email, String name) {
        sql.sql("UPDATE store_accounts SET display_name = :name WHERE email = :email")
                .param("name", name.strip()).param("email", email).update();
        return profile(email);
    }

    public List<AccountProfile> list() {
        return sql.sql("SELECT id, email, display_name, role FROM store_accounts ORDER BY id DESC LIMIT 100")
                .query((row, index) -> new AccountProfile(row.getLong("id"), row.getString("email"),
                        row.getString("display_name"), row.getString("role"))).list();
    }

    @Override
    public void run(String... args) {
        if (adminEmail.isBlank() && adminPassword.isBlank()) return;
        if (adminEmail.isBlank() || adminPassword.length() < 10) {
            throw new IllegalStateException("Cấu hình quản trị cần email và mật khẩu ít nhất 10 ký tự");
        }
        String email = normalize(adminEmail);
        if (!insert(email, "Quản trị cửa hàng", adminPassword, "ADMIN") && !profile(email).role().equals("ADMIN")) {
            throw new IllegalStateException("Email cấu hình quản trị đang thuộc tài khoản khách hàng");
        }
    }

    public static String normalize(String email) {
        return email.strip().toLowerCase(Locale.ROOT);
    }

    public record AccountProfile(long id, String email, String displayName, String role) {}
}
