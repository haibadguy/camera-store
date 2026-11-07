@echo off
rem b1: tong hop test LightGCN v3 5 seed tu mang da luu (CPU, khong cham lai). Chay trong Command Prompt MOI.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b1_tong_hop_test_lightgcn_%TS%.txt
set > results\v3\cmd\b1_env_%TS%.txt
echo b1 tong hop test LightGCN, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b1 (vai phut), stdout ghi vao %OUT% ...
"%PY%" -B ai\survey\v3\tong_hop_test_lightgcn_v3.py --dir results\v3\test_lightgcn_20261107_lan1 >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT %RC% >> "%OUT%"
echo.
echo ===== b1 XONG: EXIT %RC%  (0 = dat, -1073741819 = access violation, 4 = canh chuoi ngat) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
