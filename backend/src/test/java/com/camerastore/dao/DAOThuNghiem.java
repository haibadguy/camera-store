package com.camerastore.dao;

import java.io.PrintWriter;
import java.sql.Connection;
import java.sql.SQLException;
import java.sql.SQLFeatureNotSupportedException;
import java.util.logging.Logger;
import javax.sql.DataSource;

/** Tiện ích cho test DAO. */
final class DAOThuNghiem {
    private DAOThuNghiem() {
    }

    /** Nguồn kết nối luôn lỗi, giả lập CSDL không mở được, cho các ca ngoại lệ DATABASE_ERROR. */
    static DataSource csdlHong() {
        return new DataSource() {
            @Override public Connection getConnection() throws SQLException {
                throw new SQLException("CSDL không mở được (giả lập trong test)");
            }
            @Override public Connection getConnection(String u, String p) throws SQLException {
                return getConnection();
            }
            @Override public PrintWriter getLogWriter() { return null; }
            @Override public void setLogWriter(PrintWriter out) { }
            @Override public void setLoginTimeout(int seconds) { }
            @Override public int getLoginTimeout() { return 0; }
            @Override public Logger getParentLogger() throws SQLFeatureNotSupportedException {
                throw new SQLFeatureNotSupportedException();
            }
            @Override public <T> T unwrap(Class<T> iface) throws SQLException { throw new SQLException("không hỗ trợ"); }
            @Override public boolean isWrapperFor(Class<?> iface) { return false; }
        };
    }
}
