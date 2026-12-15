package com.camerastore.common;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.HttpMediaTypeNotSupportedException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

/**
 * Đổi mọi lỗi sang định dạng lỗi chung của hợp đồng (mục 7). Mã lỗi phía Spring dùng lại đúng mã của FastAPI
 * (INVALID_PARAM 422, NOT_FOUND 404, INTERNAL_ERROR 500) để React chỉ phải xử lý một bảng mã.
 */
@RestControllerAdvice
public class GlobalExceptionHandler {
    private static final Logger log = LoggerFactory.getLogger(GlobalExceptionHandler.class);

    /** Lỗi đã có sẵn mã + thân: lỗi FastAPI chuyển tiếp, lỗi gọi FastAPI (KetNoiDichVuMoHinh), lỗi của controller / DAO. */
    @ExceptionHandler(ApiException.class)
    ResponseEntity<ApiErrorResponse> api(ApiException e) {
        return ResponseEntity.status(e.getStatus()).body(e.getBody());
    }

    /** Thiếu tham số bắt buộc, vd /api/recommend không có user_id. */
    @ExceptionHandler(MissingServletRequestParameterException.class)
    ResponseEntity<ApiErrorResponse> missing(MissingServletRequestParameterException e) {
        return invalid("query", e.getParameterName(), "Thiếu tham số bắt buộc.");
    }

    /** Sai kiểu, vd user_id=abc. */
    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ResponseEntity<ApiErrorResponse> typeMismatch(MethodArgumentTypeMismatchException e) {
        boolean inPath = e.getParameter().hasParameterAnnotation(PathVariable.class);
        return invalid(inPath ? "path" : "query", e.getName(), "Phải là số nguyên.");
    }

    /** Thân yêu cầu không đọc được, vd POST /api/login với thân không phải JSON. */
    @ExceptionHandler(HttpMessageNotReadableException.class)
    ResponseEntity<ApiErrorResponse> unreadable(HttpMessageNotReadableException e) {
        return invalid("body", "body", "Thân yêu cầu phải là JSON hợp lệ.");
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    ResponseEntity<ApiErrorResponse> mediaType(HttpMediaTypeNotSupportedException e) {
        return ResponseEntity.status(HttpStatus.UNSUPPORTED_MEDIA_TYPE)
                .body(ApiErrorResponse.of("HTTP_ERROR", "Thân yêu cầu phải có Content-Type application/json.", null));
    }

    @ExceptionHandler(NoResourceFoundException.class)
    ResponseEntity<ApiErrorResponse> notFound(NoResourceFoundException e) {
        return ResponseEntity.status(HttpStatus.NOT_FOUND)
                .body(ApiErrorResponse.of("NOT_FOUND", "Không có đường dẫn /" + e.getResourcePath(), null));
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    ResponseEntity<ApiErrorResponse> method(HttpRequestMethodNotSupportedException e) {
        return ResponseEntity.status(HttpStatus.METHOD_NOT_ALLOWED)
                .body(ApiErrorResponse.of("HTTP_ERROR", "Phương thức " + e.getMethod() + " không được hỗ trợ.", null));
    }

    @ExceptionHandler(Exception.class)
    ResponseEntity<ApiErrorResponse> other(Exception e) {
        log.error("Lỗi không lường trước", e);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body(ApiErrorResponse.of("INTERNAL_ERROR", "Lỗi trong backend.", null));
    }

    /** Cùng dạng details của INVALID_PARAM bên FastAPI (LoiThamSo). */
    private static ResponseEntity<ApiErrorResponse> invalid(String where, String name, String msg) {
        ApiException e = LoiThamSo.of(where, name, msg);
        return ResponseEntity.status(e.getStatus()).body(e.getBody());
    }
}
