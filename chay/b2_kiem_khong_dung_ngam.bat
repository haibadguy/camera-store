@echo off
rem b2: kiem LightGCN v3 khong dung tri thuc ngam (muc 1-6 CPU, muc 7 GPU ngan ~15 s). Chay trong Command Prompt MOI.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b2_kiem_khong_dung_ngam_%TS%.txt
set > results\v3\cmd\b2_env_%TS%.txt
echo b2 kiem khong dung ngam, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b2 (1-3 phut), stdout ghi vao %OUT% ...
"%PY%" -B ai\survey\v3\crc\kiem_khong_dung_ngam.py >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT %RC% >> "%OUT%"
echo.
echo ===== b2 XONG: EXIT %RC%  (0 = 7/7 dat, 1 = co muc khong dat, -1073741819 = access violation, 4 = canh chuoi ngat) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
