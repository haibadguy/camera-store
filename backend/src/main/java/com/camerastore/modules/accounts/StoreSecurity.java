package com.camerastore.modules.accounts;

import com.camerastore.common.ApiErrorResponse;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpMethod;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.ProviderManager;
import org.springframework.security.authentication.dao.DaoAuthenticationProvider;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.csrf.HttpSessionCsrfTokenRepository;

@Configuration
public class StoreSecurity {
    @Bean
    @Profile("db")
    PasswordEncoder storePasswords() {
        return new BCryptPasswordEncoder();
    }

    @Bean
    @Profile("db")
    AuthenticationManager storeAuthentication(StoreAccounts accounts, PasswordEncoder passwords) {
        var provider = new DaoAuthenticationProvider();
        provider.setUserDetailsService(accounts);
        provider.setPasswordEncoder(passwords);
        return new ProviderManager(provider);
    }

    @Bean
    @Profile("db")
    HttpSessionSecurityContextRepository storeSessions() {
        return new HttpSessionSecurityContextRepository();
    }

    @Bean
    @Profile("db")
    HttpSessionCsrfTokenRepository storeCsrf() {
        return new HttpSessionCsrfTokenRepository();
    }

    @Bean
    @Order(1)
    @Profile("db")
    SecurityFilterChain storeApi(HttpSecurity http, HttpSessionSecurityContextRepository sessions,
                                 HttpSessionCsrfTokenRepository csrf, ObjectMapper json) throws Exception {
        return http.securityMatcher("/api/store/**")
                .cors(Customizer.withDefaults())
                .csrf(config -> config.csrfTokenRepository(csrf))
                .securityContext(config -> config.securityContextRepository(sessions))
                .requestCache(AbstractHttpConfigurer::disable)
                .logout(AbstractHttpConfigurer::disable)
                .exceptionHandling(config -> config
                        .authenticationEntryPoint((req, res, err) -> writeError(res, json, 401,
                                "SIGN_IN_REQUIRED", "Bạn cần đăng nhập để tiếp tục."))
                        .accessDeniedHandler((req, res, err) -> writeError(res, json, 403,
                                "ACCESS_DENIED", "Yêu cầu bị từ chối. Hãy kiểm tra quyền hoặc tải lại trang.")))
                .authorizeHttpRequests(config -> config
                        .requestMatchers("/api/store/admin/**").hasRole("ADMIN")
                        .requestMatchers(HttpMethod.GET, "/api/store/catalog", "/api/store/session", "/api/store/session/csrf").permitAll()
                        .requestMatchers(HttpMethod.POST, "/api/store/accounts", "/api/store/session").permitAll()
                        .anyRequest().authenticated())
                .build();
    }

    @Bean
    @Order(2)
    SecurityFilterChain publicReadApi(HttpSecurity http) throws Exception {
        return http.csrf(AbstractHttpConfigurer::disable)
                .logout(AbstractHttpConfigurer::disable)
                .authorizeHttpRequests(config -> config.anyRequest().permitAll())
                .build();
    }

    private static void writeError(HttpServletResponse response, ObjectMapper json, int status, String code,
                                   String message) throws IOException {
        response.setStatus(status);
        response.setContentType("application/json;charset=UTF-8");
        json.writeValue(response.getOutputStream(), ApiErrorResponse.of(code, message, null));
    }
}
