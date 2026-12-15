package com.camerastore.model;

/** Thân máy (loai = than). soOngLapDuoc: số ống kính có M = 1 với thân này (mức compatible_with hoặc crops_sensor). */
public class ThanMay extends SanPham {
    private boolean laMayPhim;
    private int soOngLapDuoc;

    public boolean isLaMayPhim() { return laMayPhim; }
    public void setLaMayPhim(boolean laMayPhim) { this.laMayPhim = laMayPhim; }
    public int getSoOngLapDuoc() { return soOngLapDuoc; }
    public void setSoOngLapDuoc(int soOngLapDuoc) { this.soOngLapDuoc = soOngLapDuoc; }
}
