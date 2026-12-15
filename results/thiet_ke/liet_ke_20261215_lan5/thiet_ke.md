# Thiết kế thật của mã nguồn (sinh tự động)

Sinh bởi `tools/thiet_ke/liet_ke_thiet_ke.py` lần `20261215_lan5`, commit `a95b167`. Không sửa tay. Phạm vi: + public, # protected, - private, ~ trong gói. Getter / setter của lớp model liệt kê đủ vì quyển cần.

## 1. Lớp Java (backend)

### Gói `model` (10 lớp)

#### `CauGiaiThich` (backend/src/main/java/com/camerastore/model/CauGiaiThich.java)

Vai trò (chú thích đầu lớp): Câu giải thích cho một ống kính được gợi ý, theo đường thành viên -> thân máy b* -> ống kính (-> mục đích c*).

Khai báo: `public class CauGiaiThich`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `noiDung` | `String` | - |
| `daKiem` | `boolean` | - |
| `thanMay` | `ThanMay` | - |
| `mucDich` | `MucDichChup` | - |
| `quanHe` | `String` | - |
| `diemThanMay` | `double` | - |
| `nguonThanMay` | `String` | - |
| `danhSachIdThanUngVien` | `List<Integer>` | - |
| `danhSachLoi` | `List<String>` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getNoiDung` | — | `String` | + |  |
| `setNoiDung` | noiDung: `String` | `void` | + |  |
| `isDaKiem` | — | `boolean` | + |  |
| `setDaKiem` | daKiem: `boolean` | `void` | + |  |
| `getThanMay` | — | `ThanMay` | + |  |
| `setThanMay` | thanMay: `ThanMay` | `void` | + |  |
| `getMucDich` | — | `MucDichChup` | + |  |
| `setMucDich` | mucDich: `MucDichChup` | `void` | + |  |
| `getQuanHe` | — | `String` | + |  |
| `setQuanHe` | quanHe: `String` | `void` | + |  |
| `getDiemThanMay` | — | `double` | + |  |
| `setDiemThanMay` | diemThanMay: `double` | `void` | + |  |
| `getNguonThanMay` | — | `String` | + |  |
| `setNguonThanMay` | nguonThanMay: `String` | `void` | + |  |
| `getDanhSachIdThanUngVien` | — | `List<Integer>` | + |  |
| `setDanhSachIdThanUngVien` | danhSachIdThanUngVien: `List<Integer>` | `void` | + |  |
| `getDanhSachLoi` | — | `List<String>` | + |  |
| `setDanhSachLoi` | danhSachLoi: `List<String>` | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `thanMay` → ThanMay, `mucDich` → MucDichChup; dùng trong tham số / kiểu trả về: MucDichChup, ThanMay

#### `DanhGia` (backend/src/main/java/com/camerastore/model/DanhGia.java)

Vai trò (chú thích đầu lớp): Đánh giá (bảng tblDanhGia): thành viên đánh giá một sản phẩm, số sao 1..5, thời điểm (UTC).

Khai báo: `public class DanhGia`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `id` | `int` | - |
| `thanhVien` | `ThanhVien` | - |
| `sanPham` | `SanPham` | - |
| `soSao` | `int` | - |
| `thoiDiem` | `OffsetDateTime` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getId` | — | `int` | + |  |
| `setId` | id: `int` | `void` | + |  |
| `getThanhVien` | — | `ThanhVien` | + |  |
| `setThanhVien` | thanhVien: `ThanhVien` | `void` | + |  |
| `getSanPham` | — | `SanPham` | + |  |
| `setSanPham` | sanPham: `SanPham` | `void` | + |  |
| `getSoSao` | — | `int` | + |  |
| `setSoSao` | soSao: `int` | `void` | + |  |
| `getThoiDiem` | — | `OffsetDateTime` | + |  |
| `setThoiDiem` | thoiDiem: `OffsetDateTime` | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `thanhVien` → ThanhVien, `sanPham` → SanPham; dùng trong tham số / kiểu trả về: SanPham, ThanhVien

#### `GoiY` (backend/src/main/java/com/camerastore/model/GoiY.java)

Vai trò (chú thích đầu lớp): Một gợi ý trong kết quả tư vấn: hạng (1..k), sản phẩm, điểm của mô hình, và tối đa một câu giải thích (null khi sản phẩm không phải ống kính hoặc không có đường thành viên -> thân máy -> ống kính).

Khai báo: `public class GoiY`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `hang` | `int` | - |
| `sanPham` | `SanPham` | - |
| `diem` | `double` | - |
| `cauGiaiThich` | `CauGiaiThich` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getHang` | — | `int` | + |  |
| `setHang` | hang: `int` | `void` | + |  |
| `getSanPham` | — | `SanPham` | + |  |
| `setSanPham` | sanPham: `SanPham` | `void` | + |  |
| `getDiem` | — | `double` | + |  |
| `setDiem` | diem: `double` | `void` | + |  |
| `getCauGiaiThich` | — | `CauGiaiThich` | + |  |
| `setCauGiaiThich` | cauGiaiThich: `CauGiaiThich` | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `sanPham` → SanPham, `cauGiaiThich` → CauGiaiThich; dùng trong tham số / kiểu trả về: CauGiaiThich, SanPham

#### `KetQuaTuVan` (backend/src/main/java/com/camerastore/model/KetQuaTuVan.java)

Vai trò (chú thích đầu lớp): Kết quả tư vấn cho một thành viên: k gợi ý sau mặt nạ QĐ 4-9 và các thân máy dùng cho mặt nạ.

Khai báo: `public class KetQuaTuVan`; chú thích Spring: `@JsonSerialize(using = KetQuaTuVanJson.class)`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `thanhVien` | `ThanhVien` | - |
| `k` | `int` | - |
| `cheDoLoaiTru` | `String` | - |
| `coThanMay` | `boolean` | - |
| `soThanMay` | `int` | - |
| `danhSachGoiY` | `List<GoiY>` | - |
| `luatMatNa` | `String` | - |
| `soOngBiAn` | `int` | - |
| `soSanPhamBiLoai` | `int` | - |
| `danhSachSanPhamBiLoai` | `List<SanPham>` | - |
| `danhSachThanMay` | `List<ThanMay>` | - |
| `danhSachNguonThanMay` | `List<String>` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getThanhVien` | — | `ThanhVien` | + |  |
| `setThanhVien` | thanhVien: `ThanhVien` | `void` | + |  |
| `getK` | — | `int` | + |  |
| `setK` | k: `int` | `void` | + |  |
| `getCheDoLoaiTru` | — | `String` | + |  |
| `setCheDoLoaiTru` | cheDoLoaiTru: `String` | `void` | + |  |
| `isCoThanMay` | — | `boolean` | + |  |
| `setCoThanMay` | coThanMay: `boolean` | `void` | + |  |
| `getSoThanMay` | — | `int` | + |  |
| `setSoThanMay` | soThanMay: `int` | `void` | + |  |
| `getDanhSachGoiY` | — | `List<GoiY>` | + |  |
| `setDanhSachGoiY` | danhSachGoiY: `List<GoiY>` | `void` | + |  |
| `getLuatMatNa` | — | `String` | + |  |
| `setLuatMatNa` | luatMatNa: `String` | `void` | + |  |
| `getSoOngBiAn` | — | `int` | + |  |
| `setSoOngBiAn` | soOngBiAn: `int` | `void` | + |  |
| `getSoSanPhamBiLoai` | — | `int` | + |  |
| `setSoSanPhamBiLoai` | soSanPhamBiLoai: `int` | `void` | + |  |
| `getDanhSachSanPhamBiLoai` | — | `List<SanPham>` | + |  |
| `setDanhSachSanPhamBiLoai` | danhSachSanPhamBiLoai: `List<SanPham>` | `void` | + |  |
| `getDanhSachThanMay` | — | `List<ThanMay>` | + |  |
| `setDanhSachThanMay` | danhSachThanMay: `List<ThanMay>` | `void` | + |  |
| `getDanhSachNguonThanMay` | — | `List<String>` | + |  |
| `setDanhSachNguonThanMay` | danhSachNguonThanMay: `List<String>` | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `thanhVien` → ThanhVien, `danhSachGoiY` → GoiY, `danhSachSanPhamBiLoai` → SanPham, `danhSachThanMay` → ThanMay; dùng trong tham số / kiểu trả về: GoiY, SanPham, ThanMay, ThanhVien

#### `MucDichChup` (backend/src/main/java/com/camerastore/model/MucDichChup.java)

Vai trò (chú thích đầu lớp): Mục đích chụp (bảng tblMucDichChup): 4 nhãn của đồ thị tri thức.

Khai báo: `public class MucDichChup`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `id` | `int` | - |
| `ma` | `String` | - |
| `ten` | `String` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `MucDichChup` | — | (hàm dựng) | + |  |
| `MucDichChup` | id: `int`, ma: `String`, ten: `String` | (hàm dựng) | + |  |
| `getId` | — | `int` | + |  |
| `setId` | id: `int` | `void` | + |  |
| `getMa` | — | `String` | + |  |
| `setMa` | ma: `String` | `void` | + |  |
| `getTen` | — | `String` | + |  |
| `setTen` | ten: `String` | `void` | + |  |

Quan hệ: không có với lớp khác của dự án

#### `OngKinh` (backend/src/main/java/com/camerastore/model/OngKinh.java)

Vai trò (chú thích đầu lớp): Ống kính (loai = ong).

Khai báo: `public class OngKinh extends SanPham`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `ngamKhongChac` | `boolean` | - |
| `tieuCuNhoNhat` | `Double` | - |
| `tieuCuLonNhat` | `Double` | - |
| `khauDoTaiTieuCuNhoNhat` | `Double` | - |
| `khauDoTaiTieuCuLonNhat` | `Double` | - |
| `danhSachMucDich` | `List<MucDichChup>` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `isNgamKhongChac` | — | `boolean` | + |  |
| `setNgamKhongChac` | ngamKhongChac: `boolean` | `void` | + |  |
| `getTieuCuNhoNhat` | — | `Double` | + |  |
| `setTieuCuNhoNhat` | tieuCuNhoNhat: `Double` | `void` | + |  |
| `getTieuCuLonNhat` | — | `Double` | + |  |
| `setTieuCuLonNhat` | tieuCuLonNhat: `Double` | `void` | + |  |
| `getKhauDoTaiTieuCuNhoNhat` | — | `Double` | + |  |
| `setKhauDoTaiTieuCuNhoNhat` | khauDoTaiTieuCuNhoNhat: `Double` | `void` | + |  |
| `getKhauDoTaiTieuCuLonNhat` | — | `Double` | + |  |
| `setKhauDoTaiTieuCuLonNhat` | khauDoTaiTieuCuLonNhat: `Double` | `void` | + |  |
| `getDanhSachMucDich` | — | `List<MucDichChup>` | + |  |
| `setDanhSachMucDich` | danhSachMucDich: `List<MucDichChup>` | `void` | + |  |

Quan hệ: kế thừa `SanPham`; có thuộc tính kiểu lớp của dự án: `danhSachMucDich` → MucDichChup; dùng trong tham số / kiểu trả về: MucDichChup

#### `SanPham` (backend/src/main/java/com/camerastore/model/SanPham.java)

Vai trò (chú thích đầu lớp): Sản phẩm (bảng tblSanPham).

Khai báo: `public class SanPham`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `id` | `int` | - |
| `asin` | `String` | - |
| `ten` | `String` | - |
| `loai` | `String` | - |
| `ngam` | `String` | - |
| `khoCamBien` | `String` | - |
| `nguonNgam` | `String` | - |
| `danhMuc` | `String` | - |
| `trongMaTran` | `boolean` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getId` | — | `int` | + |  |
| `setId` | id: `int` | `void` | + |  |
| `getAsin` | — | `String` | + |  |
| `setAsin` | asin: `String` | `void` | + |  |
| `getTen` | — | `String` | + |  |
| `setTen` | ten: `String` | `void` | + |  |
| `getLoai` | — | `String` | + |  |
| `setLoai` | loai: `String` | `void` | + |  |
| `getNgam` | — | `String` | + |  |
| `setNgam` | ngam: `String` | `void` | + |  |
| `getKhoCamBien` | — | `String` | + |  |
| `setKhoCamBien` | khoCamBien: `String` | `void` | + |  |
| `getNguonNgam` | — | `String` | + |  |
| `setNguonNgam` | nguonNgam: `String` | `void` | + |  |
| `getDanhMuc` | — | `String` | + |  |
| `setDanhMuc` | danhMuc: `String` | `void` | + |  |
| `isTrongMaTran` | — | `boolean` | + |  |
| `setTrongMaTran` | trongMaTran: `boolean` | `void` | + |  |

Quan hệ: không có với lớp khác của dự án

#### `ThanhVien` (backend/src/main/java/com/camerastore/model/ThanhVien.java)

Vai trò (chú thích đầu lớp): Thành viên (bảng tblThanhVien): người dùng có lịch sử đánh giá trong dữ liệu, đăng nhập bằng tài khoản demo tenDangNhap = "tv" + id.

Khai báo: `public class ThanhVien`; chú thích Spring: `@JsonInclude(JsonInclude.Include.NON_NULL)`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `id` | `int` | - |
| `tenDangNhap` | `String` | - |
| `matKhau` | `String` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `ThanhVien` | — | (hàm dựng) | + |  |
| `ThanhVien` | id: `int`, tenDangNhap: `String` | (hàm dựng) | + |  |
| `getId` | — | `int` | + |  |
| `setId` | id: `int` | `void` | + |  |
| `getTenDangNhap` | — | `String` | + |  |
| `setTenDangNhap` | tenDangNhap: `String` | `void` | + |  |
| `getMatKhau` | — | `String` | + |  |
| `setMatKhau` | matKhau: `String` | `void` | + |  |

Quan hệ: không có với lớp khác của dự án

#### `ThanMay` (backend/src/main/java/com/camerastore/model/ThanMay.java)

Vai trò (chú thích đầu lớp): Thân máy (loai = than).

Khai báo: `public class ThanMay extends SanPham`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `laMayPhim` | `boolean` | - |
| `soOngLapDuoc` | `int` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `isLaMayPhim` | — | `boolean` | + |  |
| `setLaMayPhim` | laMayPhim: `boolean` | `void` | + |  |
| `getSoOngLapDuoc` | — | `int` | + |  |
| `setSoOngLapDuoc` | soOngLapDuoc: `int` | `void` | + |  |

Quan hệ: kế thừa `SanPham`

#### `TuongThich` (backend/src/main/java/com/camerastore/model/TuongThich.java)

Vai trò (chú thích đầu lớp): Tương thích của một cặp thân máy - ống kính (bảng tblTuongThich, một ô của ma trận M).

Khai báo: `public class TuongThich`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `id` | `int` | - |
| `thanMay` | `ThanMay` | - |
| `ongKinh` | `OngKinh` | - |
| `muc` | `String` | - |
| `maLuat` | `String` | - |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `getId` | — | `int` | + |  |
| `setId` | id: `int` | `void` | + |  |
| `getThanMay` | — | `ThanMay` | + |  |
| `setThanMay` | thanMay: `ThanMay` | `void` | + |  |
| `getOngKinh` | — | `OngKinh` | + |  |
| `setOngKinh` | ongKinh: `OngKinh` | `void` | + |  |
| `getMuc` | — | `String` | + |  |
| `setMuc` | muc: `String` | `void` | + |  |
| `getMaLuat` | — | `String` | + |  |
| `setMaLuat` | maLuat: `String` | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `thanMay` → ThanMay, `ongKinh` → OngKinh; dùng trong tham số / kiểu trả về: OngKinh, ThanMay

### Gói `dao` (7 lớp)

#### `DanhGiaDAO` (backend/src/main/java/com/camerastore/dao/DanhGiaDAO.java)

Vai trò (chú thích đầu lớp): Đọc bảng tblDanhGia.

Khai báo: `public class DanhGiaDAO extends DAO`; chú thích Spring: `@Repository`

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `DanhGiaDAO` | csdl: `DataSource` | (hàm dựng) | + |  |
| `layDanhGiaCuaThanhVien` | idThanhVien: `int` | `List<DanhGia>` | + |  |

Quan hệ: kế thừa `DAO`; dùng trong tham số / kiểu trả về: DanhGia

#### `DAO` (backend/src/main/java/com/camerastore/dao/DAO.java)

Vai trò (chú thích đầu lớp): Lớp DAO trừu tượng: giữ kết nối CSDL dùng chung cho các DAO con (ThanhVienDAO, SanPhamDAO, TuongThichDAO, DanhGiaDAO).

Khai báo: `public abstract class DAO`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `log` = `LoggerFactory.getLogger(DAO.class)` | `Logger` | - static final |
| `MUC_M1` = `"('compatible_with', 'crops_sensor')"` | `String` | # static final |
| `csdl` | `DataSource` | # final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `DAO` | csdl: `DataSource` | (hàm dựng) | # |  |
| `layKetNoi` | — | `Connection` | # |  |
| `loiCsdl` | e: `SQLException` | `ApiException` | # static |  |
| `cotSanPham` | b: `String`, tienTo: `String` | `String` | # static |  |
| `docSanPham` | rs: `ResultSet`, tienTo: `String` | `SanPham` | # static |  |
| `napMucDich` | c: `Connection`, ds: `List<? extends SanPham>` | `void` | # static |  |

Quan hệ: dùng trong tham số / kiểu trả về: ApiException, SanPham

#### `KetNoiDichVuMoHinh` (backend/src/main/java/com/camerastore/dao/KetNoiDichVuMoHinh.java)

Vai trò (chú thích đầu lớp): Kết nối tới Recommendation Service (FastAPI) qua HTTP, hợp đồng docs/api_contract.md 1.3.

Khai báo: `public class KetNoiDichVuMoHinh`; chú thích Spring: `@Component`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `http` | `RestClient` | - final |
| `json` | `ObjectMapper` | - final |
| `props` | `ModelServiceProperties` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `KetNoiDichVuMoHinh` | props: `ModelServiceProperties`, json: `ObjectMapper` | (hàm dựng) | + |  |
| `get` | path: `String`, params: `Map<String, ?>`, type: `Class<T>` | `<T> T` | + |  |
| `read` | body: `InputStream`, type: `Class<T>`, path: `String`, status: `HttpStatusCode` | `<T> T` | - |  |
| `unreachable` | path: `String`, e: `ResourceAccessException` | `ApiException` | - |  |
| `upstreamError` | path: `String`, status: `HttpStatusCode`, body: `InputStream` | `ApiException` | - |  |
| `badResponse` | path: `String`, status: `HttpStatusCode`, why: `String` | `ApiException` | - |  |
| `details` | path: `String` | `Map<String, Object>` | - |  |
| `causedBy` | e: `Throwable`, type: `Class<? extends Throwable>` | `boolean` | - static |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `props` → ModelServiceProperties; nhận qua hàm dựng (Spring tiêm): ModelServiceProperties

#### `KetQuaTuVanDAO` (backend/src/main/java/com/camerastore/dao/KetQuaTuVanDAO.java)

Vai trò (chú thích đầu lớp): Lấy kết quả tư vấn từ Recommendation Service (qua KetNoiDichVuMoHinh), không đọc CSDL nên không kế thừa DAO.

Khai báo: `public class KetQuaTuVanDAO`; chú thích Spring: `@Repository`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `dichVu` | `KetNoiDichVuMoHinh` | - final |
| `json` | `ObjectMapper` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `KetQuaTuVanDAO` | dichVu: `KetNoiDichVuMoHinh`, json: `ObjectMapper` | (hàm dựng) | + |  |
| `layKetQuaTuVan` | tv: `ThanhVien`, k: `int` | `KetQuaTuVan` | + |  |
| `layKetQuaTuVan` | idThanhVien: `BigInteger`, k: `BigInteger`, exclude: `String` | `KetQuaTuVan` | + |  |
| `dung` | r: `JsonNode`, b: `JsonNode` | `KetQuaTuVan` | - static |  |
| `sanPhamNgan` | n: `JsonNode` | `SanPham` | - static |  |
| `giaiThich` | e: `JsonNode` | `CauGiaiThich` | - static |  |
| `sai` | lyDo: `String` | `ApiException` | - static |  |
| `thamSo` | kv: `Object...` | `Map<String, Object>` | - static |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `dichVu` → KetNoiDichVuMoHinh; nhận qua hàm dựng (Spring tiêm): KetNoiDichVuMoHinh; dùng trong tham số / kiểu trả về: KetQuaTuVan, ThanhVien

#### `SanPhamDAO` (backend/src/main/java/com/camerastore/dao/SanPhamDAO.java)

Vai trò (chú thích đầu lớp): Đọc bảng tblSanPham (kèm tblPhuHopMucDich, tblMucDichChup và hai thuộc tính dẫn xuất từ tblTuongThich).

Khai báo: `public class SanPhamDAO extends DAO`; chú thích Spring: `@Repository`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `SO_KET_QUA_TOI_DA` = `100` | `int` | + static final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `SanPhamDAO` | csdl: `DataSource` | (hàm dựng) | + |  |
| `timKiem` | tuKhoa: `String`, loai: `String` | `List<SanPham>` | + |  |
| `layChiTiet` | id: `int` | `SanPham` | + |  |
| `demSanPham` | — | `int` | + |  |

Quan hệ: kế thừa `DAO`; dùng trong tham số / kiểu trả về: SanPham

#### `ThanhVienDAO` (backend/src/main/java/com/camerastore/dao/ThanhVienDAO.java)

Vai trò (chú thích đầu lớp): Đọc bảng tblThanhVien.

Khai báo: `public class ThanhVienDAO extends DAO`; chú thích Spring: `@Repository`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `bcrypt` | `BCryptPasswordEncoder` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `ThanhVienDAO` | csdl: `DataSource` | (hàm dựng) | + |  |
| `kiemTraDangNhap` | tv: `ThanhVien` | `boolean` | + |  |

Quan hệ: kế thừa `DAO`; dùng trong tham số / kiểu trả về: ThanhVien

#### `TuongThichDAO` (backend/src/main/java/com/camerastore/dao/TuongThichDAO.java)

Vai trò (chú thích đầu lớp): Đọc bảng tblTuongThich (ma trận tương thích M: 537 thân x 1.033 ống).

Khai báo: `public class TuongThichDAO extends DAO`; chú thích Spring: `@Repository`

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `TuongThichDAO` | csdl: `DataSource` | (hàm dựng) | + |  |
| `kiemTra` | idThanMay: `int`, idOngKinh: `int` | `TuongThich` | + |  |

Quan hệ: kế thừa `DAO`; dùng trong tham số / kiểu trả về: TuongThich

### Gói `controller` (6 lớp)

#### `ChuyenTiepDichVuController` (backend/src/main/java/com/camerastore/controller/ChuyenTiepDichVuController.java)

Vai trò (chú thích đầu lớp): Các điểm cuối cũ chỉ chuyển tiếp sang Recommendation Service, giữ nguyên JSON để các script đối chiếu cũ (check_backend, check_demo) còn chạy: /api/users/{id}/bodies, /api/compat, /api/health.

Khai báo: `public class ChuyenTiepDichVuController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `dichVu` | `KetNoiDichVuMoHinh` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `ChuyenTiepDichVuController` | dichVu: `KetNoiDichVuMoHinh` | (hàm dựng) | + |  |
| `thanMayCuaNguoiDung` | idNguoiDung: `BigInteger` [path id], exclude: `String` [query exclude (không bắt buộc)] | `JsonNode` | + | GET /users/{id}/bodies |
| `compat` | idThan: `BigInteger` [query body_id], idOng: `BigInteger` [query lens_id] | `JsonNode` | + | GET /compat |
| `health` | — | `JsonNode` | + | GET /health |

Quan hệ: có thuộc tính kiểu lớp của dự án: `dichVu` → KetNoiDichVuMoHinh; nhận qua hàm dựng (Spring tiêm): KetNoiDichVuMoHinh

#### `DanhGiaController` (backend/src/main/java/com/camerastore/controller/DanhGiaController.java)

Vai trò (chú thích đầu lớp): Xem lịch sử đánh giá (UC3).

Khai báo: `public class DanhGiaController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `danhGiaDAO` | `DanhGiaDAO` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `DanhGiaController` | danhGiaDAO: `DanhGiaDAO` | (hàm dựng) | + |  |
| `layDanhGiaCuaThanhVien` | id: `BigInteger` [path id] | `List<DanhGia>` | + | GET /users/{id}/reviews |

Quan hệ: có thuộc tính kiểu lớp của dự án: `danhGiaDAO` → DanhGiaDAO; nhận qua hàm dựng (Spring tiêm): DanhGiaDAO; dùng trong tham số / kiểu trả về: DanhGia

#### `SanPhamController` (backend/src/main/java/com/camerastore/controller/SanPhamController.java)

Vai trò (chú thích đầu lớp): Tìm kiếm sản phẩm (UC4) và xem chi tiết sản phẩm (UC6), đọc CSDL qua SanPhamDAO.

Khai báo: `public class SanPhamController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `sanPhamDAO` | `SanPhamDAO` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `SanPhamController` | sanPhamDAO: `SanPhamDAO` | (hàm dựng) | + |  |
| `timKiem` | tuKhoa: `String` [query keyword (không bắt buộc)], loai: `String` [query type (không bắt buộc)] | `List<SanPham>` | + | GET /products |
| `layChiTiet` | id: `BigInteger` [path id] | `Map<String, Object>` | + | GET /items/{id} |
| `khoang` | k1: `String`, v1: `Double`, k2: `String`, v2: `Double` | `Map<String, Object>` | - static |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `sanPhamDAO` → SanPhamDAO; nhận qua hàm dựng (Spring tiêm): SanPhamDAO; dùng trong tham số / kiểu trả về: SanPham

#### `ThanhVienController` (backend/src/main/java/com/camerastore/controller/ThanhVienController.java)

Vai trò (chú thích đầu lớp): Đăng nhập (UC1).

Khai báo: `public class ThanhVienController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `thanhVienDAO` | `ThanhVienDAO` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `ThanhVienController` | thanhVienDAO: `ThanhVienDAO` | (hàm dựng) | + |  |
| `dangNhap` | tv: `ThanhVien` [body] | `ThanhVien` | + | POST /login |

Quan hệ: có thuộc tính kiểu lớp của dự án: `thanhVienDAO` → ThanhVienDAO; nhận qua hàm dựng (Spring tiêm): ThanhVienDAO; dùng trong tham số / kiểu trả về: ThanhVien

#### `TuongThichController` (backend/src/main/java/com/camerastore/controller/TuongThichController.java)

Vai trò (chú thích đầu lớp): Kiểm tra ống kính lắp được với thân máy (UC5).

Khai báo: `public class TuongThichController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `tuongThichDAO` | `TuongThichDAO` | - final |
| `sanPhamDAO` | `SanPhamDAO` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `TuongThichController` | tuongThichDAO: `TuongThichDAO`, sanPhamDAO: `SanPhamDAO` | (hàm dựng) | + |  |
| `kiemTra` | idThanMay: `BigInteger` [query body_id], idOngKinh: `BigInteger` [query lens_id] | `TuongThich` | + | GET /compatibility |
| `layHoacBao` | id: `BigInteger`, tenThamSo: `String` | `SanPham` | - |  |
| `chiTiet` | kv: `Object...` | `Map<String, Object>` | - static |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `tuongThichDAO` → TuongThichDAO, `sanPhamDAO` → SanPhamDAO; nhận qua hàm dựng (Spring tiêm): SanPhamDAO, TuongThichDAO; dùng trong tham số / kiểu trả về: TuongThich

#### `TuVanController` (backend/src/main/java/com/camerastore/controller/TuVanController.java)

Vai trò (chú thích đầu lớp): Xem sản phẩm được tư vấn (UC2).

Khai báo: `public class TuVanController`; chú thích Spring: `@RestController`, `@RequestMapping("/api")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `ketQuaTuVanDAO` | `KetQuaTuVanDAO` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `TuVanController` | ketQuaTuVanDAO: `KetQuaTuVanDAO` | (hàm dựng) | + |  |
| `layKetQuaTuVan` | idThanhVien: `BigInteger` [query user_id], k: `BigInteger` [query k (không bắt buộc)], exclude: `String` [query exclude (không bắt buộc)] | `KetQuaTuVan` | + | GET /recommend |

Quan hệ: có thuộc tính kiểu lớp của dự án: `ketQuaTuVanDAO` → KetQuaTuVanDAO; nhận qua hàm dựng (Spring tiêm): KetQuaTuVanDAO; dùng trong tham số / kiểu trả về: KetQuaTuVan

### Gói `common` (6 lớp)

#### `ApiErrorResponse` (backend/src/main/java/com/camerastore/common/ApiErrorResponse.java)

Vai trò (chú thích đầu lớp): Định dạng lỗi chung của hợp đồng (docs/api_contract.md mục 7), dùng cho mọi lỗi của /api/**: {"error": {"code": "USER_NOT_FOUND", "message": "...", "details": {...}}}.

Khai báo: `public record ApiErrorResponse(ErrorBody error)`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `error` | `ErrorBody` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `of` | code: `String`, message: `String`, details: `Map<String, Object>` | `ApiErrorResponse` | + static |  |

Lớp lồng: `public record ErrorBody(String code, String message, Map<String, Object> details)`

Quan hệ: không có với lớp khác của dự án

#### `ApiException` (backend/src/main/java/com/camerastore/common/ApiException.java)

Vai trò (chú thích đầu lớp): Lỗi trả cho React: mã HTTP + thân lỗi theo định dạng chung.

Khai báo: `public class ApiException extends RuntimeException`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `status` | `HttpStatusCode` | - final |
| `body` | `ApiErrorResponse` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `ApiException` | status: `HttpStatusCode`, body: `ApiErrorResponse` | (hàm dựng) | + |  |
| `getStatus` | — | `HttpStatusCode` | + |  |
| `getBody` | — | `ApiErrorResponse` | + |  |

Quan hệ: kế thừa `RuntimeException`; có thuộc tính kiểu lớp của dự án: `body` → ApiErrorResponse; nhận qua hàm dựng (Spring tiêm): ApiErrorResponse; dùng trong tham số / kiểu trả về: ApiErrorResponse

#### `GlobalExceptionHandler` (backend/src/main/java/com/camerastore/common/GlobalExceptionHandler.java)

Vai trò (chú thích đầu lớp): Đổi mọi lỗi sang định dạng lỗi chung của hợp đồng (mục 7).

Khai báo: `public class GlobalExceptionHandler`; chú thích Spring: `@RestControllerAdvice`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `log` = `LoggerFactory.getLogger(GlobalExceptionHandler.class)` | `Logger` | - static final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `api` | e: `ApiException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `missing` | e: `MissingServletRequestParameterException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `typeMismatch` | e: `MethodArgumentTypeMismatchException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `unreadable` | e: `HttpMessageNotReadableException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `mediaType` | e: `HttpMediaTypeNotSupportedException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `notFound` | e: `NoResourceFoundException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `method` | e: `HttpRequestMethodNotSupportedException` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `other` | e: `Exception` | `ResponseEntity<ApiErrorResponse>` | ~ |  |
| `invalid` | where: `String`, name: `String`, msg: `String` | `ResponseEntity<ApiErrorResponse>` | - static |  |

Quan hệ: dùng trong tham số / kiểu trả về: ApiErrorResponse, ApiException

#### `KetQuaTuVanJson` (backend/src/main/java/com/camerastore/common/KetQuaTuVanJson.java)

Vai trò (chú thích đầu lớp): Ghi KetQuaTuVan ra JSON đúng dạng /recommend của hợp đồng 1.3 (docs/api_contract.md mục 4.2, 4.3), thêm trường "bodies" của hợp đồng 1.4 (các thân dùng cho mặt nạ, cùng dạng /users/{id}/bodies).

Khai báo: `public class KetQuaTuVanJson extends StdSerializer<KetQuaTuVan>`

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `KetQuaTuVanJson` | — | (hàm dựng) | + |  |
| `serialize` | kq: `KetQuaTuVan`, g: `JsonGenerator`, p: `SerializerProvider` | `void` | + |  |
| `ghiSanPhamNgan` | g: `JsonGenerator`, sp: `SanPham` | `void` | - static |  |
| `ghiGiaiThich` | g: `JsonGenerator`, idThanhVien: `int`, ong: `SanPham`, c: `CauGiaiThich` | `void` | - static |  |

Quan hệ: kế thừa `StdSerializer<KetQuaTuVan>`; dùng trong tham số / kiểu trả về: KetQuaTuVan

#### `LoiThamSo` (backend/src/main/java/com/camerastore/common/LoiThamSo.java)

Khai báo: `public final class LoiThamSo`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `INT_MAX` = `BigInteger.valueOf(Integer.MAX_VALUE)` | `BigInteger` | - static final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `LoiThamSo` | — | (hàm dựng) | - |  |
| `of` | where: `String`, name: `String`, msg: `String` | `ApiException` | + static |  |
| `trongKhoangInt` | id: `BigInteger` | `boolean` | + static |  |

Quan hệ: dùng trong tham số / kiểu trả về: ApiException

#### `NhanHienThi` (backend/src/main/java/com/camerastore/common/NhanHienThi.java)

Khai báo: `public final class NhanHienThi`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `LOAI` | `Map<String, String>` | + static final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `NhanHienThi` | — | (hàm dựng) | - |  |
| `loai` | loai: `String` | `String` | + static |  |

Quan hệ: không có với lớp khác của dự án

### Gói `config` (5 lớp)

#### `CorsConfig` (backend/src/main/java/com/camerastore/config/CorsConfig.java)

Vai trò (chú thích đầu lớp): Cho React chạy ở cổng dev của Vite (cors.allowed-origins trong application.yml) gọi /api/**.

Khai báo: `public class CorsConfig implements WebMvcConfigurer`; chú thích Spring: `@Configuration`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `allowedOrigins` | `List<String>` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `CorsConfig` | allowedOrigins: `List<String>` | (hàm dựng) | + |  |
| `addCorsMappings` | registry: `CorsRegistry` | `void` | + |  |

Quan hệ: không có với lớp khác của dự án

#### `CsdlConfig` (backend/src/main/java/com/camerastore/config/CsdlConfig.java)

Vai trò (chú thích đầu lớp): CSDL nhúng H2 dạng tệp và cách dựng nó.

Khai báo: `public class CsdlConfig`; chú thích Spring: `@Configuration`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `log` = `LoggerFactory.getLogger(CsdlConfig.class)` | `Logger` | - static final |
| `BANG` | `List<String>` | ~ static final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `dataSource` | p: `CsdlProperties` | `DataSource` | + |  |
| `thuMucDuLieuCsv` | p: `CsdlProperties` | `FlywayConfigurationCustomizer` | + |  |
| `dungVaKiemCsdl` | p: `CsdlProperties`, json: `ObjectMapper` | `FlywayMigrationStrategy` | + |  |
| `docManifest` | thuMuc: `Path`, json: `ObjectMapper` | `JsonNode` | - static |  |
| `kiemSha256` | thuMuc: `Path`, bang: `JsonNode` | `void` | - static |  |
| `kiemSoDong` | ds: `DataSource`, bang: `JsonNode`, p: `CsdlProperties` | `void` | - static |  |
| `sha256` | f: `Path` | `String` | - static |  |
| `tuyetDoi` | duongDan: `String` | `String` | ~ static |  |

Quan hệ: dùng trong tham số / kiểu trả về: CsdlProperties

#### `CsdlProperties` (backend/src/main/java/com/camerastore/config/CsdlProperties.java)

Vai trò (chú thích đầu lớp): Vị trí dữ liệu CSDL (khối csdl trong application.yml).

Khai báo: `public record CsdlProperties(String thuMucDuLieu, String tepH2)`; chú thích Spring: `@ConfigurationProperties(prefix = "csdl")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `thuMucDuLieu` | `String` | - final |
| `tepH2` | `String` | - final |

Quan hệ: không có với lớp khác của dự án

#### `KiemDichVuMoHinh` (backend/src/main/java/com/camerastore/config/KiemDichVuMoHinh.java)

Vai trò (chú thích đầu lớp): Gọi /health của Recommendation Service một lần lúc Spring khởi động xong (hợp đồng mục 3, 8) và ghi log.

Khai báo: `public class KiemDichVuMoHinh`; chú thích Spring: `@Component`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `log` = `LoggerFactory.getLogger(KiemDichVuMoHinh.class)` | `Logger` | - static final |
| `HOP_DONG_DICH_VU` = `"1.3"` | `String` | ~ static final |
| `dichVu` | `KetNoiDichVuMoHinh` | - final |

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `KiemDichVuMoHinh` | dichVu: `KetNoiDichVuMoHinh` | (hàm dựng) | + |  |
| `kiem` | — | `void` | + |  |

Quan hệ: có thuộc tính kiểu lớp của dự án: `dichVu` → KetNoiDichVuMoHinh; nhận qua hàm dựng (Spring tiêm): KetNoiDichVuMoHinh

#### `ModelServiceProperties` (backend/src/main/java/com/camerastore/config/ModelServiceProperties.java)

Vai trò (chú thích đầu lớp): Địa chỉ và thời gian chờ của dịch vụ mô hình FastAPI (khối model-service trong application.yml).

Khai báo: `public record ModelServiceProperties(String baseUrl, Duration connectTimeout, Duration readTimeout)`; chú thích Spring: `@ConfigurationProperties(prefix = "model-service")`

| Thuộc tính | Kiểu | Phạm vi |
|---|---|---|
| `baseUrl` | `String` | - final |
| `connectTimeout` | `Duration` | - final |
| `readTimeout` | `Duration` | - final |

Quan hệ: không có với lớp khác của dự án

### Gói `camerastore` (1 lớp)

#### `CameraStoreApplication` (backend/src/main/java/com/camerastore/CameraStoreApplication.java)

Khai báo: `public class CameraStoreApplication`; chú thích Spring: `@SpringBootApplication`, `@ConfigurationPropertiesScan`

| Phương thức | Tham số (tên: kiểu [nguồn HTTP]) | Trả về | Phạm vi | HTTP |
|---|---|---|---|---|
| `main` | args: `String[]` | `void` | + static |  |

Quan hệ: không có với lớp khác của dự án

## 2. Giao diện React (frontend)

### Màn hình `view/` (10 lớp GD…)

#### `GDChinhThanhVien` (frontend/src/view/GDChinhThanhVien.tsx)

Tiêu đề màn hình: “Trang chính thành viên”
Thuộc tính truyền vào (props): `thanhVien: ThanhVien`
Trạng thái (useState): không có
Hàm bên trong: không có
Thành phần (data-tp): `outTenDangNhap`, `subXemGoiY`, `subXemLichSu`, `subTimKiem`, `subKiemTraLapDuoc`, `subDangXuat`
Gọi service: không gọi
Mở màn hình: `moLaiTuDau(GDTrangChu)`, `moManHinh(GDChonThanMay)`, `moManHinh(GDGoiY)`, `moManHinh(GDLichSuDanhGia)`, `moManHinh(GDTimKiemSanPham)`

#### `GDChiTietSanPham` (frontend/src/view/GDChiTietSanPham.tsx)

Tiêu đề màn hình: “Chi tiết sản phẩm”
Thuộc tính truyền vào (props): `thanhVien: ThanhVien | null`, `sanPham: SanPham`, `goiY: GoiY | null`
Trạng thái (useState): `chiTiet: ChiTietSanPham | null` (đầu `null`), `loi: string | null` (đầu `null`)
Hàm bên trong: `tai`
Hàm / thành phần phụ cùng tệp: `BangThongTin`
Thành phần (data-tp): `outSanPham`, `outCauGiaiThich`
Gọi service: `api.cauBaoLoi`, `sanPhamService.layChiTiet`
Mở màn hình: không mở

#### `GDChonOngKinh` (frontend/src/view/GDChonOngKinh.tsx)

Tiêu đề màn hình: “Kiểm tra ống kính lắp được: chọn ống kính”
Thuộc tính truyền vào (props): `thanMay: SanPham`
Trạng thái (useState): `tuKhoa: string` (đầu `""`), `ds: SanPham[] | null` (đầu `null`), `loi: string | null` (đầu `null`), `dangTim: boolean` (đầu `false`)
Hàm bên trong: `tim`
Thành phần (data-tp): `outThanMay`, `inTuKhoa`, `subTim`, `outsubDanhSachOngKinh`
Gọi service: `api.cauBaoLoi`, `sanPhamService.timKiem`
Mở màn hình: `moManHinh(GDKetQuaTuongThich)`

#### `GDChonThanMay` (frontend/src/view/GDChonThanMay.tsx)

Tiêu đề màn hình: “Kiểm tra ống kính lắp được: chọn thân máy”
Thuộc tính truyền vào (props): `không có`
Trạng thái (useState): `tuKhoa: string` (đầu `""`), `ds: SanPham[] | null` (đầu `null`), `loi: string | null` (đầu `null`), `dangTim: boolean` (đầu `false`)
Hàm bên trong: `tim`
Thành phần (data-tp): `inTuKhoa`, `subTim`, `outsubDanhSachThanMay`
Gọi service: `api.cauBaoLoi`, `sanPhamService.timKiem`
Mở màn hình: `moManHinh(GDChonOngKinh)`

#### `GDDangNhap` (frontend/src/view/GDDangNhap.tsx)

Tiêu đề màn hình: “Đăng nhập”
Thuộc tính truyền vào (props): `không có`
Trạng thái (useState): `tenDangNhap: string` (đầu `""`), `matKhau: string` (đầu `""`), `loi: string | null` (đầu `null`), `dangGui: boolean` (đầu `false`)
Hàm bên trong: `guiDangNhap`
Thành phần (data-tp): `inTenDangNhap`, `inMatKhau`, `subDangNhap`
Gọi service: `api.cauBaoLoi`, `thanhVienService.dangNhap`
Mở màn hình: `moLaiTuDau(GDChinhThanhVien)`

#### `GDGoiY` (frontend/src/view/GDGoiY.tsx)

Tiêu đề màn hình: “Sản phẩm được tư vấn”
Thuộc tính truyền vào (props): `thanhVien: ThanhVien`
Trạng thái (useState): `ketQua: KetQuaTuVan | null` (đầu `null`), `loi: string | null` (đầu `null`)
Hàm bên trong: `tai`
Hàm / thành phần phụ cùng tệp: `ThanMayVaSoOngBiAn`, `sanPhamCuaGoiY`
Thành phần (data-tp): `outsubDanhSachGoiY`, `outThanMay`, `outSoOngBiAn`
Gọi service: `api.cauBaoLoi`, `tuVanService.layKetQuaTuVan`
Mở màn hình: `moManHinh(GDChiTietSanPham)`

#### `GDKetQuaTuongThich` (frontend/src/view/GDKetQuaTuongThich.tsx)

Tiêu đề màn hình: “Kết quả kiểm tra ống kính lắp được”
Thuộc tính truyền vào (props): `thanMay: SanPham`, `ongKinh: SanPham`
Trạng thái (useState): `ketQua: TuongThich | null` (đầu `null`), `loi: string | null` (đầu `null`)
Hàm bên trong: `tai`
Hàm / thành phần phụ cùng tệp: `cauLoiCap`
Thành phần (data-tp): `outThanMay`, `outOngKinh`, `outMucTuongThich`, `outLuat`, `subKiemTraTiep`
Gọi service: `api.cauBaoLoi`, `tuongThichService.kiemTra`
Mở màn hình: không mở

#### `GDLichSuDanhGia` (frontend/src/view/GDLichSuDanhGia.tsx)

Tiêu đề màn hình: “Lịch sử đánh giá”
Thuộc tính truyền vào (props): `thanhVien: ThanhVien`
Trạng thái (useState): `ds: DanhGia[] | null` (đầu `null`), `loi: string | null` (đầu `null`)
Hàm bên trong: `tai`
Thành phần (data-tp): `outsubDanhSachDanhGia`
Gọi service: `api.cauBaoLoi`, `danhGiaService.layDanhGiaCuaThanhVien`
Mở màn hình: `moManHinh(GDChiTietSanPham)`

#### `GDTimKiemSanPham` (frontend/src/view/GDTimKiemSanPham.tsx)

Tiêu đề màn hình: “Tìm kiếm sản phẩm”
Thuộc tính truyền vào (props): `thanhVien: ThanhVien | null`
Trạng thái (useState): `tuKhoa: string` (đầu `""`), `loai: LoaiSanPham | ""` (đầu `""`), `ds: SanPham[] | null` (đầu `null`), `loi: string | null` (đầu `null`), `dangTim: boolean` (đầu `false`)
Hàm bên trong: `tim`
Hàm / thành phần phụ cùng tệp: `KetQuaTim`
Thành phần (data-tp): `inTuKhoa`, `inLoai`, `subTim`, `outsubDanhSachSanPham`
Gọi service: `api.cauBaoLoi`, `sanPhamService.timKiem`
Mở màn hình: `moManHinh(GDChiTietSanPham)`

#### `GDTrangChu` (frontend/src/view/GDTrangChu.tsx)

Tiêu đề màn hình: “Trang chủ”
Thuộc tính truyền vào (props): `không có`
Trạng thái (useState): không có
Hàm bên trong: không có
Thành phần (data-tp): `subTimKiem`, `subKiemTraLapDuoc`, `subDangNhap`
Gọi service: không gọi
Mở màn hình: `moManHinh(GDChonThanMay)`, `moManHinh(GDDangNhap)`, `moManHinh(GDTimKiemSanPham)`

### Thành phần chung `chung/` (.tsx)

#### `HopBaoLoi` (frontend/src/chung/HopBaoLoi.tsx)

Thuộc tính truyền vào (props): `noiDung: string`, `thuLai?: () => void`
Trạng thái (useState): không có
Hàm bên trong: không có
Thành phần (data-tp): không có
Gọi service: không gọi
Mở màn hình: không mở

#### `KhungTrang` (frontend/src/chung/KhungTrang.tsx)

Thuộc tính truyền vào (props): `tieuDe: string`, `tenDangNhap?: string | null`, `coQuayLai?: boolean`, `children: ReactNode`
Trạng thái (useState): không có
Hàm bên trong: không có
Thành phần (data-tp): `subQuayLai`
Gọi service: không gọi
Mở màn hình: không mở

### Service phía giao diện `services/`

#### `frontend/src/services/api.ts`

Lớp: `LoiApi` kế thừa `Error`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `goiApi` | `duongDan: string, tuyChon: RequestInit = {}` | `Promise<T>` | — |
| `cauBaoLoi` | `loi: unknown` | `string` | — |

#### `frontend/src/services/danhGiaService.ts`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `layDanhGiaCuaThanhVien` | `idThanhVien: number` | `Promise<DanhGia[]>` | `GET /users/${idThanhVien}/reviews` |

#### `frontend/src/services/sanPhamService.ts`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `timKiem` | `tuKhoa: string, loai: LoaiSanPham \| null` | `Promise<SanPham[]>` | `GET /products?${q}` |
| `layChiTiet` | `id: number` | `Promise<ChiTietSanPham>` | `GET /items/${id}` |

#### `frontend/src/services/thanhVienService.ts`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `dangNhap` | `tenDangNhap: string, matKhau: string` | `Promise<ThanhVien>` | `POST /login` |

#### `frontend/src/services/tuongThichService.ts`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `kiemTra` | `idThanMay: number, idOngKinh: number` | `Promise<TuongThich>` | `GET /compatibility?body_id=${idThanMay}&lens_id=${idOngKinh}` |

#### `frontend/src/services/tuVanService.ts`

| Hàm | Tham số | Trả về | Gọi điểm cuối |
|---|---|---|---|
| `layKetQuaTuVan` | `idThanhVien: number, k: number` | `Promise<KetQuaTuVan>` | `GET /recommend?user_id=${idThanhVien}&k=${k}` |

### Kiểu dữ liệu `services/kieu.ts`

- `ThanhVien`: `id: number`, `ten_dang_nhap: string`
- `LoaiSanPham` = `"than" | "ong" | "phu_kien" | "khac"`
- `MucDichChup`: `id: number`, `ma: string`, `ten: string`
- `SanPham`: `id: number`, `asin: string`, `ten: string`, `loai: LoaiSanPham`, `ngam: string | null`, `kho_cam_bien: string | null`, `nguon_ngam: string | null`, `danh_muc: string`, `trong_ma_tran: boolean`, `la_may_phim?: boolean`, `so_ong_lap_duoc?: number`, `ngam_khong_chac?: boolean`, `tieu_cu_nho_nhat?: number | null`, `tieu_cu_lon_nhat?: number | null`, `khau_do_tai_tieu_cu_nho_nhat?: number | null`, `khau_do_tai_tieu_cu_lon_nhat?: number | null`, `danh_sach_muc_dich?: MucDichChup[]`
- `ChiTietSanPham`: `item_id: number`, `asin: string`, `title: string`, `type: LoaiSanPham`, `type_label: string`, `mount: string | null`, `khung: string | null`, `may_phim: boolean`, `mount_uncertain: boolean`, `mount_source: string | null`, `categories: string`, `in_matrix: boolean`, `focal_mm: { min: number; max: number } | null`, `max_aperture_f: { at_min_focal: number; at_max_focal: number } | null`, `usecases: string[]`, `usecases_label: string[]`, `n_lenses_m1?: number`
- `DanhGia`: `id: number`, `thanh_vien: ThanhVien`, `san_pham: SanPham`, `so_sao: number`, `thoi_diem: string`
- `TuongThich`: `id: number`, `than_may: SanPham`, `ong_kinh: SanPham`, `muc: string`, `ma_luat: string | null`
- `CauGiaiThich`: `text: string`, `b_star: number`, `rho: string`, `c_star: string | null`, `b_star_source: "train" | "val" | "test" | null`, `verified: boolean`, `errors: string[]`
- `GoiY`: `rank: number`, `item_id: number`, `asin: string`, `title: string`, `type: LoaiSanPham`, `type_label: string`, `score: number`, `explanation: CauGiaiThich | null`
- `ThanMayDungDeLoc`: `item_id: number`, `asin: string`, `title: string`, `mount: string | null`, `khung: string | null`, `may_phim: boolean`, `in_matrix: boolean`, `n_lenses_m1: number`, `source: "train" | "val" | "test"`
- `KetQuaTuVan`: `user_id: number`, `k: number`, `exclude: "all_history" | "train_val"`, `has_bodies: boolean`, `n_bodies: number`, `items: GoiY[]`, `mask: { rule: string; n_lenses_blocked: number; n_blocked_in_topk_before_mask: number; blocked_in_topk_before_mask: Array<Pick<GoiY, "item_id" | "asin" | "title" | "type" | "type_label">>; }`, `bodies: ThanMayDungDeLoc[]`

## 3. Cây thư mục mã nguồn (tệp trong git)

```
├── backend/
│   ├── src/
│   │   └── main/
│   │       ├── java/
│   │       │   └── com/
│   │       │       └── camerastore/
│   │       │           ├── common/
│   │       │           │   ├── ApiErrorResponse.java
│   │       │           │   ├── ApiException.java
│   │       │           │   ├── GlobalExceptionHandler.java
│   │       │           │   ├── KetQuaTuVanJson.java
│   │       │           │   ├── LoiThamSo.java
│   │       │           │   └── NhanHienThi.java
│   │       │           ├── config/
│   │       │           │   ├── CorsConfig.java
│   │       │           │   ├── CsdlConfig.java
│   │       │           │   ├── CsdlProperties.java
│   │       │           │   ├── KiemDichVuMoHinh.java
│   │       │           │   └── ModelServiceProperties.java
│   │       │           ├── controller/
│   │       │           │   ├── ChuyenTiepDichVuController.java
│   │       │           │   ├── DanhGiaController.java
│   │       │           │   ├── SanPhamController.java
│   │       │           │   ├── ThanhVienController.java
│   │       │           │   ├── TuVanController.java
│   │       │           │   └── TuongThichController.java
│   │       │           ├── dao/
│   │       │           │   ├── DAO.java
│   │       │           │   ├── DanhGiaDAO.java
│   │       │           │   ├── KetNoiDichVuMoHinh.java
│   │       │           │   ├── KetQuaTuVanDAO.java
│   │       │           │   ├── SanPhamDAO.java
│   │       │           │   ├── ThanhVienDAO.java
│   │       │           │   └── TuongThichDAO.java
│   │       │           ├── model/
│   │       │           │   ├── CauGiaiThich.java
│   │       │           │   ├── DanhGia.java
│   │       │           │   ├── GoiY.java
│   │       │           │   ├── KetQuaTuVan.java
│   │       │           │   ├── MucDichChup.java
│   │       │           │   ├── OngKinh.java
│   │       │           │   ├── SanPham.java
│   │       │           │   ├── ThanMay.java
│   │       │           │   ├── ThanhVien.java
│   │       │           │   └── TuongThich.java
│   │       │           └── CameraStoreApplication.java
│   │       └── resources/
│   │           ├── db/
│   │           │   └── migration/
│   │           │       ├── V1__tao_bang.sql
│   │           │       └── V2__nap_du_lieu.sql
│   │           └── application.yml
│   └── pom.xml
├── frontend/
│   ├── src/
│   │   ├── chung/
│   │   │   ├── HopBaoLoi.tsx
│   │   │   ├── KhungTrang.tsx
│   │   │   ├── dieuHuong.ts
│   │   │   └── dinhDang.ts
│   │   ├── services/
│   │   │   ├── api.ts
│   │   │   ├── danhGiaService.ts
│   │   │   ├── kieu.ts
│   │   │   ├── sanPhamService.ts
│   │   │   ├── thanhVienService.ts
│   │   │   ├── tuVanService.ts
│   │   │   └── tuongThichService.ts
│   │   ├── view/
│   │   │   ├── GDChiTietSanPham.tsx
│   │   │   ├── GDChinhThanhVien.tsx
│   │   │   ├── GDChonOngKinh.tsx
│   │   │   ├── GDChonThanMay.tsx
│   │   │   ├── GDDangNhap.tsx
│   │   │   ├── GDGoiY.tsx
│   │   │   ├── GDKetQuaTuongThich.tsx
│   │   │   ├── GDLichSuDanhGia.tsx
│   │   │   ├── GDTimKiemSanPham.tsx
│   │   │   └── GDTrangChu.tsx
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── styles.css
│   │   └── vite-env.d.ts
│   ├── index.html
│   └── package.json
└── run_demo.ps1
```

