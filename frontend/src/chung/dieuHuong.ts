// Chuyển màn hình. Mỗi lớp giao diện GD… là một component React; mở màn hình mới bằng moManHinh(<GDGoiY thanhVien={tv} />),
// giống "new GDGoiY(tv).setVisible(true)" trong mẫu Swing: thuộc tính ẩn của màn hình truyền qua props.
// Các màn hình đã mở xếp chồng; màn hình dưới vẫn giữ trạng thái (từ khóa, danh sách đã tìm) để quayLai() trở về đúng
// như lúc rời đi.
import { ReactElement, useSyncExternalStore } from "react";

export type ManHinhMo = { khoa: number; viTri?: number; manHinh: ReactElement };

let dem = 0;
let nganXep: ManHinhMo[] = [];
const nguoiNghe = new Set<() => void>();

function baoThayDoi(moi: ManHinhMo[]) {
  nganXep = moi;
  nguoiNghe.forEach((f) => f());
}

/** Mở màn hình mới trên màn hình hiện tại. */
export function moManHinh(manHinh: ReactElement) {
  const truoc = nganXep.slice();
  const i = truoc.length - 1;
  if (i >= 0) truoc[i] = { ...truoc[i], viTri: window.scrollY };
  baoThayDoi([...truoc, { khoa: ++dem, manHinh }]);
}

/** Đóng màn hình hiện tại, trở về màn hình trước. */
export function quayLai() {
  if (nganXep.length > 1) baoThayDoi(nganXep.slice(0, -1));
}

/** Đóng mọi màn hình, mở manHinh làm màn hình đầu (vd đăng xuất về GDTrangChu). */
export function moLaiTuDau(manHinh: ReactElement, tiepTheo?: ReactElement) {
  const moi = [{ khoa: ++dem, manHinh }];
  if (tiepTheo) moi.push({ khoa: ++dem, manHinh: tiepTheo });
  baoThayDoi(moi);
}

export function useNganXepManHinh(): ManHinhMo[] {
  return useSyncExternalStore(
    (f) => {
      nguoiNghe.add(f);
      return () => nguoiNghe.delete(f);
    },
    () => nganXep,
  );
}
