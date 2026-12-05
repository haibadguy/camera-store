package com.camerastore.modules.advisor;

import com.camerastore.common.ApiResponse;
import com.camerastore.modules.accounts.StoreAccounts;
import java.security.Principal;
import org.springframework.context.annotation.Profile;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@Profile("db")
@RequestMapping("/api/store/recommendations")
public class StoreRecommendationController {
    private final StoreRecommendations recommendations;
    private final StoreAccounts accounts;

    public StoreRecommendationController(StoreRecommendations recommendations, StoreAccounts accounts) {
        this.recommendations = recommendations;
        this.accounts = accounts;
    }

    @GetMapping
    public ApiResponse<StoreRecommendations.StoreResult> find(Principal user,
                                                             @RequestParam(defaultValue = "10") int k,
                                                             @RequestParam(name = "body_id", required = false) Integer bodyId) {
        return new ApiResponse<>(recommendations.find(accounts.profile(user.getName()).id(), k, bodyId));
    }
}
