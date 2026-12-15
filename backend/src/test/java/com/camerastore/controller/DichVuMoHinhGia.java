package com.camerastore.controller;

import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.UncheckedIOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.Executors;

/**
 * Recommendation Service (FastAPI) giả lập cho test: một máy chủ HTTP thật (JDK HttpServer) trên cổng ngẫu nhiên. Mỗi
 * đường dẫn + query ("/recommend?user_id=409&k=10") trả một phản hồi cố định, thường là phản hồi thật của FastAPI đã
 * lưu trong src/test/resources/fastapi/. Ghi lại các yêu cầu nhận được để kiểm Spring gửi đúng tham số.
 *
 * <p>CHUNG: một bản dùng chung cho các test controller (cùng địa chỉ nên Spring dùng lại một ngữ cảnh test) và test
 * KetQuaTuVanDAO.
 */
public class DichVuMoHinhGia {
    public static final DichVuMoHinhGia CHUNG = taoChung();

    private static DichVuMoHinhGia taoChung() {
        DichVuMoHinhGia f = new DichVuMoHinhGia();
        f.file("/health", 200, "health.json");
        for (String u : List.of("409", "47")) {
            f.file("/recommend?user_id=" + u + "&k=10", 200, "recommend_" + u + ".json");
            f.file("/users/" + u + "/bodies", 200, "users_" + u + "_bodies.json");
            f.file("/users/" + u + "/bodies?exclude=all_history", 200, "users_" + u + "_bodies.json");
        }
        f.file("/recommend?user_id=409&k=10&exclude=all_history", 200, "recommend_409.json");
        for (String c : List.of("9022_13448", "19071_9696", "9022_118", "9022_105")) {
            String[] bl = c.split("_");
            f.file("/compat?body_id=" + bl[0] + "&lens_id=" + bl[1], 200, "compat_" + c + ".json");
        }
        f.file("/recommend?user_id=99999", 404, "error_user_not_found.json");
        f.file("/recommend?user_id=99999&k=10", 404, "error_user_not_found.json");
        f.file("/recommend?user_id=409&k=0", 422, "error_invalid_k.json");
        f.file("/compat?body_id=9696&lens_id=19071", 400, "error_not_a_body.json");
        // số nguyên vượt kiểu long: Spring chuyển nguyên cho FastAPI (phản biện S2)
        f.file("/recommend?user_id=99999999999999999999", 404, "error_user_not_found_huge.json");
        f.file("/recommend?user_id=409&k=999999999999", 422, "error_invalid_k_huge.json");
        f.raw("/recommend?user_id=1", 500, "application/json",
                "{\"error\": {\"code\": \"INTERNAL_ERROR\", \"message\": \"KeyError: 1\", \"details\": {}}}", 0);
        f.raw("/recommend?user_id=2", 200, "application/json", "{}", 2000);     // chậm hơn read-timeout 500 ms
        f.raw("/recommend?user_id=3", 200, "text/html", "<html>không phải JSON</html>", 0);
        // phản hồi thật của 409 thêm một trường lạ: KetQuaTuVanDAO dựng thực thể sẽ làm mất trường, phải báo lỗi
        try {
            ObjectNode r = (ObjectNode) new ObjectMapper().readTree(fixture("recommend_409.json"));
            r.put("truong_la", 1);
            f.raw("/recommend?user_id=409&k=5", 200, "application/json", r.toString(), 0);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        return f;
    }
    record Reply(int status, String contentType, byte[] body, long delayMs) {}

    private final HttpServer server;
    private final Map<String, Reply> replies = new ConcurrentHashMap<>();
    public final List<String> received = new CopyOnWriteArrayList<>();

    DichVuMoHinhGia() {
        try {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
        server.setExecutor(Executors.newCachedThreadPool());   // yêu cầu chậm không chặn yêu cầu khác
        server.createContext("/", ex -> {
            String q = ex.getRequestURI().getRawQuery();
            String key = ex.getRequestURI().getPath() + (q == null ? "" : "?" + q);
            received.add(key);
            Reply r = replies.getOrDefault(key, new Reply(404, "application/json",
                    "{\"error\": {\"code\": \"NOT_FOUND\", \"message\": \"Not Found\", \"details\": {}}}"
                            .getBytes(StandardCharsets.UTF_8), 0));
            try {
                Thread.sleep(r.delayMs());
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
            try (OutputStream out = ex.getResponseBody()) {
                ex.getResponseHeaders().set("Content-Type", r.contentType());
                ex.sendResponseHeaders(r.status(), r.body().length);
                out.write(r.body());
            } catch (IOException ignored) {
                // Spring đã bỏ kết nối (hết giờ)
            }
        });
        server.start();
    }

    public String baseUrl() {
        return "http://127.0.0.1:" + server.getAddress().getPort();
    }

    /** Trả nguyên file src/test/resources/fastapi/{file} với mã HTTP status. */
    void file(String key, int status, String file) {
        replies.put(key, new Reply(status, "application/json", fixture(file), 0));
    }

    void raw(String key, int status, String contentType, String body, long delayMs) {
        replies.put(key, new Reply(status, contentType, body.getBytes(StandardCharsets.UTF_8), delayMs));
    }

    public static byte[] fixture(String file) {
        try (InputStream in = DichVuMoHinhGia.class.getResourceAsStream("/fastapi/" + file)) {
            if (in == null) {
                throw new IllegalArgumentException("Không có fixture " + file);
            }
            return in.readAllBytes();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
