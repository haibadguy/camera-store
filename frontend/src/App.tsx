import { useNganXepManHinh } from "./chung/dieuHuong";

/**
 * Khung chứa các màn hình đang mở (chung/dieuHuong). Chỉ màn hình trên cùng hiện ra; màn hình dưới ẩn đi nhưng giữ
 * trạng thái để nút Quay lại trở về đúng chỗ. Màn hình đầu tiên là GDTrangChu (main.tsx).
 */
export default function App() {
  const nganXep = useNganXepManHinh();
  return (
    <>
      {nganXep.map((m, i) => (
        <div key={m.khoa} hidden={i !== nganXep.length - 1}>
          {m.manHinh}
        </div>
      ))}
    </>
  );
}
