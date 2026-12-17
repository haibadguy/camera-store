/** Hộp báo lỗi (sai mật khẩu, dịch vụ mô hình tắt...): không phải lớp giao diện, chỉ hiện trên màn hình đang mở. */
export default function HopBaoLoi({ noiDung, thuLai }: { noiDung: string; thuLai?: () => void }) {
  return (
    <div className="hop-bao-loi" role="alert">
      <p>{noiDung}</p>
      {thuLai && (
        <button type="button" className="nut-phu" onClick={thuLai}>
          <i className="fa fa-repeat" aria-hidden="true" /> Thử lại
        </button>
      )}
    </div>
  );
}
