package com.camerastore.modules.accounts;

import com.camerastore.common.ApiErrorResponse;
import com.camerastore.common.ApiException;
import com.camerastore.common.ApiResponse;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.security.Principal;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.http.HttpStatus;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.security.web.csrf.CsrfToken;
import org.springframework.security.web.csrf.HttpSessionCsrfTokenRepository;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store")
public class StoreAccountController {
    private final StoreAccounts accounts;
    private final AuthenticationManager authentication;
    private final HttpSessionSecurityContextRepository sessions;
    private final HttpSessionCsrfTokenRepository csrf;

    public StoreAccountController(StoreAccounts accounts, AuthenticationManager authentication,
                                  HttpSessionSecurityContextRepository sessions, HttpSessionCsrfTokenRepository csrf) {
        this.accounts = accounts;
        this.authentication = authentication;
        this.sessions = sessions;
        this.csrf = csrf;
    }

    @GetMapping("/session/csrf")
    public ApiResponse<Csrf> csrf(CsrfToken token, HttpServletResponse response) {
        response.setHeader("Cache-Control", "no-store");
        return new ApiResponse<>(new Csrf(token.getHeaderName(), token.getToken()));
    }

    @PostMapping("/accounts")
    public ApiResponse<StoreAccounts.AccountProfile> register(@Valid @RequestBody Registration input) {
        return new ApiResponse<>(accounts.register(input.email(), input.displayName(), input.password()));
    }

    @PostMapping("/session")
    public ApiResponse<StoreAccounts.AccountProfile> signIn(@Valid @RequestBody Login input,
                                                           HttpServletRequest request, HttpServletResponse response) {
        try {
            var principal = authentication.authenticate(
                    UsernamePasswordAuthenticationToken.unauthenticated(input.email(), input.password()));
            request.getSession();
            request.changeSessionId();
            csrf.saveToken(null, request, response);
            var context = SecurityContextHolder.createEmptyContext();
            context.setAuthentication(principal);
            sessions.saveContext(context, request, response);
            return new ApiResponse<>(accounts.profile(principal.getName()));
        } catch (AuthenticationException e) {
            throw new ApiException(HttpStatus.UNAUTHORIZED,
                    ApiErrorResponse.of("INVALID_CREDENTIALS", "Email hoặc mật khẩu chưa đúng.", null));
        }
    }

    @GetMapping("/session")
    public ApiResponse<StoreAccounts.AccountProfile> current(Principal user) {
        return new ApiResponse<>(user == null ? null : accounts.profile(user.getName()));
    }

    @PatchMapping("/account")
    public ApiResponse<StoreAccounts.AccountProfile> rename(Principal user, @Valid @RequestBody ProfileEdit input) {
        return new ApiResponse<>(accounts.rename(user.getName(), input.displayName()));
    }

    @GetMapping("/admin/accounts")
    public ApiResponse<List<StoreAccounts.AccountProfile>> listAccounts() {
        return new ApiResponse<>(accounts.list());
    }

    @PostMapping("/session/logout")
    public ApiResponse<Boolean> signOut(HttpServletRequest request) {
        var session = request.getSession(false);
        if (session != null) session.invalidate();
        SecurityContextHolder.clearContext();
        return new ApiResponse<>(true);
    }

    public record Registration(@NotBlank @Email @Size(max = 254) String email,
                               @NotBlank @Size(max = 120) String displayName,
                               @NotBlank @Size(min = 10, max = 72) String password) {}

    public record Login(@NotBlank @Email @Size(max = 254) String email,
                        @NotBlank @Size(max = 72) String password) {}

    public record ProfileEdit(@NotBlank @Size(max = 120) String displayName) {}

    public record Csrf(String headerName, String token) {}
}
