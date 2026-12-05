package com.camerastore.modules.advisor;

import com.camerastore.modules.accounts.StoreAccounts;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

@Component
@Profile("db")
public class StoreResearchDemo implements CommandLineRunner {
    private final StoreAccounts accounts;
    private final PasswordEncoder passwords;
    private final JdbcClient sql;
    private final String demoEmail;
    private final String demoPassword;

    public StoreResearchDemo(StoreAccounts accounts, PasswordEncoder passwords, JdbcClient sql,
                             @Value("${store.demo.email:}") String demoEmail,
                             @Value("${store.demo.password:}") String demoPassword) {
        this.accounts = accounts;
        this.passwords = passwords;
        this.sql = sql;
        this.demoEmail = demoEmail;
        this.demoPassword = demoPassword;
    }

    @Override
    public void run(String... args) {
        if (demoEmail.isBlank() && demoPassword.isBlank()) return;
        if (demoEmail.isBlank() || demoPassword.length() < 10) {
            throw new IllegalStateException("Cấu hình hồ sơ demo cần email và mật khẩu ít nhất 10 ký tự");
        }
        String email = StoreAccounts.normalize(demoEmail);
        try {
            var existing = accounts.loadUserByUsername(email);
            if (!passwords.matches(demoPassword, existing.getPassword()) || existing.getAuthorities().stream()
                    .noneMatch(authority -> authority.getAuthority().equals("ROLE_CUSTOMER"))) {
                throw new IllegalStateException("Tài khoản hiện tại không khớp cấu hình hồ sơ demo");
            }
        } catch (UsernameNotFoundException e) {
            accounts.register(email, "Hồ sơ nghiên cứu 409", demoPassword);
        }
        sql.sql("""
                INSERT INTO store_research_profiles(account_id, contract_version, embeddings_sha256, model_user_id)
                VALUES (:id, :version, :hash, 409) ON CONFLICT DO NOTHING
                """).param("id", accounts.profile(email).id()).param("version", StoreRecommendations.CONTRACT)
                .param("hash", StoreRecommendations.SEED_ONE_EMBEDDINGS).update();
    }
}
