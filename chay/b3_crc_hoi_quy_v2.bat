@echo off
rem b3: (a) kiem thu dung tay crc_core, (b) CRC chay lai v2 seed 1 bang run_crc_v3.py (CPU), (c) so voi ban v2 cu.
rem Chay trong Command Prompt MOI. Dung ngay neu mot buoc khong dat.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b3_crc_hoi_quy_v2_%TS%.txt
set > results\v3\cmd\b3_env_%TS%.txt
echo b3 CRC hoi quy v2, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b3 (khoang 2-4 phut), stdout ghi vao %OUT% ...

echo ----- b3a test_crc_core ----- >> "%OUT%"
"%PY%" -B ai\survey\v3\crc\test_crc_core.py >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT b3a %RC% >> "%OUT%"
if not "%RC%"=="0" goto het

echo ----- b3b run_crc_v3 --emb-v2 ----- >> "%OUT%"
"%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-v2 E:/DATN/camera-store/results/service/emb_s1_20261021 --label hoiquy >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT b3b %RC% >> "%OUT%"
if not "%RC%"=="0" goto het

echo ----- b3c so_crc_v2 ----- >> "%OUT%"
"%PY%" -B ai\survey\v3\crc\so_crc_v2.py >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT b3c %RC% >> "%OUT%"

:het
echo.
echo ===== b3 XONG: EXIT %RC%  (0 = dat ca 3 buoc, -1073741819 = access violation, 4 = canh chuoi ngat) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
