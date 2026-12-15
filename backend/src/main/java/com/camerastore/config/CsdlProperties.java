package com.camerastore.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * Vị trí dữ liệu CSDL (khối csdl trong application.yml). Đường dẫn tương đối tính từ thư mục làm việc của tiến trình
 * Spring (backend/ khi chạy bằng mvn hoặc run_demo.ps1).
 *
 * @param thuMucDuLieu thư mục chứa 6 file CSV và csdl_manifest.json (ai/service/tao_du_lieu_csdl.py)
 * @param tepH2        tệp CSDL H2, không kèm đuôi .mv.db
 */
@ConfigurationProperties(prefix = "csdl")
public record CsdlProperties(String thuMucDuLieu, String tepH2) {}
