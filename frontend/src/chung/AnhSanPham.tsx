import { useState } from "react";

// Ảnh đối chiếu theo mã sản phẩm của bộ demo v3. Nguồn và giấy phép ở public/images/products/credits.html.
const anh: Record<number, string> = {
  1262: "canon-sd800-is",
  1889: "canon-sd1100-is",
  4091: "canon-s95",
  1291: "canon-rebel-xti-18-55",
  1665: "canon-eos-40d",
  12369: "nikon-d4s",
  14934: "nikon-d500",
  13466: "nikon-28-300-vr",
  13214: "nikon-micro-105-vr",
  13211: "nikon-24-70-f28",
  13434: "nikon-14-24-f28",
  13499: "nikon-16-35-vr",
  1310: "sigma-sd14",
  8109: "canon-eos-m-22",
  18261: "canon-eos-6d-ii",
  13419: "canon-ef-50-ii",
  12373: "nikon-d810",
  13429: "nikon-d800",
  1054: "nikon-en-el3e",
  13063: "canon-ef-85-usm",
  9022: "nikon-d3100-kit",
  2560: "nikon-dx-35-f18g",
  13322: "nikon-dx-35-f18g",
  13448: "canon-ef-24-70-f4",
  13212: "nikon-dx-35-f18g",
  15485: "nikon-dx-55-200-vr",
  13454: "nikon-sb700",
  7817: "sony-e-pz-16-50",
  10471: "sony-e-pz-16-50",
  24837: "sony-zve10-kit",
};

export default function AnhSanPham({ id }: { id: number }) {
  const [loi, setLoi] = useState(false);
  return anh[id] && !loi
    ? <img src={`/images/products/${anh[id]}.jpg`} alt="" onError={() => setLoi(true)} />
    : null;
}
