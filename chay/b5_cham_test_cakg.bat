@echo off
rem b5: cham test CaKG-Rec v2 A 5 seed (GPU ngan, batch 256, kiem val truoc). Chay trong Command Prompt MOI.
rem Bi ngat giua chung (canh chuoi): chay lai DUNG file nay, seed da xong duoc bo qua.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set OUT=results\v3\cmd\b5_cham_test_cakg_%TS%.txt
set > results\v3\cmd\b5_env_%TS%.txt
echo b5 cham test CaKG-Rec v2 A, bat dau %TS%, cmd rieng > "%OUT%"
echo Dang chay b5 (khoang 15-30 phut, co nghi cho chuoi giua cac seed), stdout ghi vao %OUT% ...
"%PY%" -B ai\survey\v3\cham_test_cakg_v3.py --label 20261108 >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo EXIT %RC% >> "%OUT%"
echo.
echo ===== b5 XONG: EXIT %RC%  (0 = xong, 3 = kiem val khong dat, 4 = canh chuoi ngat: chay lai b5, -1073741819 = access violation) =====
echo stdout: E:\DATN\camera-store-test\%OUT%
endlocal
