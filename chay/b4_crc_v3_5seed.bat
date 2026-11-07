@echo off
rem b4: CRC ban cuoi tren nhung LightGCN v3, 5 seed, kem phep kiem test QD 6 (CPU). Chay trong Command Prompt MOI.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b4_crc_v3_5seed_%TS%.txt
set > results\v3\cmd\b4_env_%TS%.txt
echo b4 CRC v3 5 seed, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b4 (khoang 10-20 phut), stdout ghi vao %OUT% ...
"%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT %RC% >> "%OUT%"
echo.
echo ===== b4 XONG: EXIT %RC%  (0 = xong, -1073741819 = access violation, 4 = canh chuoi ngat) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
