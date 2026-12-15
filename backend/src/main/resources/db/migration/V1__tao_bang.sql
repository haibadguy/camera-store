-- Thiết kế CSDL (quyết định điều phối 15/12 mục 4.5): 6 bảng, tiền tố tbl, khóa ngoại dạng idXxx.
-- Thân máy và ống kính (lớp ThanMay, OngKinh kế thừa SanPham) gộp vào tblSanPham với cột loai;
-- cột riêng của lớp con để NULL ở loại khác. KetQuaTuVan, GoiY, CauGiaiThich là dữ liệu dẫn xuất,
-- tính lại ở mỗi lần gọi Recommendation Service, nên không có bảng.

-- Thành viên: id = mã người dùng của dữ liệu (0..67.660); tài khoản demo tenDangNhap = 'tv' + id
CREATE TABLE tblThanhVien (
    id          INT          PRIMARY KEY,
    tenDangNhap VARCHAR(20)  NOT NULL UNIQUE,
    matKhau     VARCHAR(60)  NOT NULL            -- chuỗi băm BCrypt, không lưu mật khẩu gốc
);

-- Sản phẩm: id = mã sản phẩm của dữ liệu (0..27.939); loai: than | ong | phu_kien | khac
CREATE TABLE tblSanPham (
    id                     INT              PRIMARY KEY,
    asin                   VARCHAR(10)      NOT NULL,
    ten                    VARCHAR(1000)    NOT NULL,
    loai                   VARCHAR(10)      NOT NULL CHECK (loai IN ('than', 'ong', 'phu_kien', 'khac')),
    ngam                   VARCHAR(30),                 -- NULL: không xác định
    khoCamBien             VARCHAR(10),                 -- ff | apsc | khac | khong_ro; NULL: không có
    laMayPhim              BOOLEAN          NOT NULL,   -- chỉ có nghĩa với thân máy
    ngamKhongChac          BOOLEAN          NOT NULL,   -- chỉ có nghĩa với ống kính (QĐ 4: ống "không chắc" ngàm)
    nguonNgam              VARCHAR(30),                 -- quy tắc đọc ra ngàm (tieu_de, dong_may, ...)
    danhMuc                VARCHAR(300)     NOT NULL,   -- chuỗi danh mục của Amazon (có thể rỗng)
    tieuCuNhoNhat          DOUBLE PRECISION,            -- mm; chỉ ống kính, NULL nếu không đọc được
    tieuCuLonNhat          DOUBLE PRECISION,
    khauDoTaiTieuCuNhoNhat DOUBLE PRECISION,            -- số f lớn nhất mở được ở tiêu cự nhỏ nhất
    khauDoTaiTieuCuLonNhat DOUBLE PRECISION
);
CREATE INDEX idx_sanpham_loai ON tblSanPham(loai);

-- Mục đích chụp: 4 nhãn của đồ thị tri thức (phong_canh, the_thao_chim, chan_dung, macro)
CREATE TABLE tblMucDichChup (
    id  INT          PRIMARY KEY,
    ma  VARCHAR(20)  NOT NULL UNIQUE,
    ten VARCHAR(50)  NOT NULL
);

-- Ống kính phù hợp mục đích (cạnh suitable_for); id giữ thứ tự cạnh trong đồ thị
CREATE TABLE tblPhuHopMucDich (
    id            INT PRIMARY KEY,
    idOngKinh     INT NOT NULL REFERENCES tblSanPham(id),
    idMucDichChup INT NOT NULL REFERENCES tblMucDichChup(id),
    UNIQUE (idOngKinh, idMucDichChup)
);

-- Đánh giá: tập tương tác train + val + test, mỗi cặp (thành viên, sản phẩm) một dòng; id theo thứ tự thời gian
-- trong từng thành viên (như cách chia tập)
CREATE TABLE tblDanhGia (
    id          INT                      PRIMARY KEY,
    idThanhVien INT                      NOT NULL REFERENCES tblThanhVien(id),
    idSanPham   INT                      NOT NULL REFERENCES tblSanPham(id),
    soSao       INT                      NOT NULL CHECK (soSao BETWEEN 1 AND 5),
    thoiDiem    TIMESTAMP WITH TIME ZONE NOT NULL,
    UNIQUE (idThanhVien, idSanPham)
);
CREATE INDEX idx_danhgia_sanpham ON tblDanhGia(idSanPham);

-- Tương thích: mọi ô của ma trận M (537 thân x 1.033 ống), mỗi ô đúng một mức trong 5 mức và luật quyết định mức
-- (maLuat NULL: không luật nào khớp, mức mặc định incompatible). Bảng tra kết quả của M3; 22 luật nằm trong mã M3.
CREATE TABLE tblTuongThich (
    id        INT          PRIMARY KEY,
    idThanMay INT          NOT NULL REFERENCES tblSanPham(id),
    idOngKinh INT          NOT NULL REFERENCES tblSanPham(id),
    muc       VARCHAR(20)  NOT NULL
              CHECK (muc IN ('compatible_with', 'crops_sensor', 'requires_adapter', 'incompatible', 'unknown')),
    maLuat    VARCHAR(60),
    UNIQUE (idThanMay, idOngKinh)
);
CREATE INDEX idx_tuongthich_ongkinh ON tblTuongThich(idOngKinh);
