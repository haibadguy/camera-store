-- Nạp 6 bảng từ CSV của ai/service/tao_du_lieu_csdl.py (thư mục csdl.thu-muc-du-lieu). Trước khi chạy file này
-- CsdlConfig đã kiểm sha256 từng CSV trùng csdl_manifest.json; sau khi chạy kiểm số dòng từng bảng.
-- CSV: ô rỗng không ngoặc = NULL, "" có ngoặc = chuỗi rỗng (H2 CSVREAD đọc đúng như vậy).

INSERT INTO tblThanhVien (id, tenDangNhap, matKhau)
SELECT CAST(id AS INT), tenDangNhap, matKhau
FROM CSVREAD('${thuMucDuLieu}/tblThanhVien.csv', NULL, 'charset=UTF-8');

INSERT INTO tblSanPham (id, asin, ten, loai, ngam, khoCamBien, laMayPhim, ngamKhongChac, nguonNgam, danhMuc,
                        tieuCuNhoNhat, tieuCuLonNhat, khauDoTaiTieuCuNhoNhat, khauDoTaiTieuCuLonNhat)
SELECT CAST(id AS INT), asin, ten, loai, ngam, khoCamBien, CAST(laMayPhim AS BOOLEAN), CAST(ngamKhongChac AS BOOLEAN),
       nguonNgam, danhMuc, CAST(tieuCuNhoNhat AS DOUBLE PRECISION), CAST(tieuCuLonNhat AS DOUBLE PRECISION),
       CAST(khauDoTaiTieuCuNhoNhat AS DOUBLE PRECISION), CAST(khauDoTaiTieuCuLonNhat AS DOUBLE PRECISION)
FROM CSVREAD('${thuMucDuLieu}/tblSanPham.csv', NULL, 'charset=UTF-8');

INSERT INTO tblMucDichChup (id, ma, ten)
SELECT CAST(id AS INT), ma, ten
FROM CSVREAD('${thuMucDuLieu}/tblMucDichChup.csv', NULL, 'charset=UTF-8');

INSERT INTO tblPhuHopMucDich (id, idOngKinh, idMucDichChup)
SELECT CAST(id AS INT), CAST(idOngKinh AS INT), CAST(idMucDichChup AS INT)
FROM CSVREAD('${thuMucDuLieu}/tblPhuHopMucDich.csv', NULL, 'charset=UTF-8');

INSERT INTO tblDanhGia (id, idThanhVien, idSanPham, soSao, thoiDiem)
SELECT CAST(id AS INT), CAST(idThanhVien AS INT), CAST(idSanPham AS INT), CAST(soSao AS INT),
       CAST(thoiDiem AS TIMESTAMP WITH TIME ZONE)
FROM CSVREAD('${thuMucDuLieu}/tblDanhGia.csv', NULL, 'charset=UTF-8');

INSERT INTO tblTuongThich (id, idThanMay, idOngKinh, muc, maLuat)
SELECT CAST(id AS INT), CAST(idThanMay AS INT), CAST(idOngKinh AS INT), muc, maLuat
FROM CSVREAD('${thuMucDuLieu}/tblTuongThich.csv', NULL, 'charset=UTF-8');
