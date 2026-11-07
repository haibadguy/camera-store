@echo off
rem b6: bang 5 seed + so sanh C1, C2, C3, C6 cua CaKG-Rec v2 A tu mang da luu (CPU). Chay sau b1 va b5.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b6_tong_hop_test_cakg_%TS%.txt
set > results\v3\cmd\b6_env_%TS%.txt
echo b6 tong hop test CaKG-Rec v2 A, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b6 (vai phut), stdout ghi vao %OUT% ...
"%PY%" -B ai\survey\v3\tong_hop_test_cakg_v3.py --dir results\v3\test_cakg_20261108 >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT %RC% >> "%OUT%"
echo.
echo ===== b6 XONG: EXIT %RC%  (0 = xong, -1073741819 = access violation, 4 = canh chuoi ngat) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
