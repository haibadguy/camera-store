@echo off
rem b9: bang 5 seed + so sanh C4, C5, C7, C8, S1, S2, S4, ItemKNN tu mang da luu (CPU), roi bang (b) do luoi (co k = 400) va (c) val + test vao E:\DATN\phan_tich\v3_bang_hinh. Chay sau b7 va b8.
rem Moi buoc / moi seed la mot tien trinh rieng. Tien trinh chet do crash (ma thoat am, vd -1073741819 = access
rem violation) thi tu chay lai buoc do, toi da 3 lan; so lan chay lai ghi vao stdout va %DIR%\chay_lai.log.
rem Ma thoat duong (1 loi Python, 2 git ban, 3 kiem khong dat, 4 canh chuoi ngat) thi DUNG, khong chay lai.
rem Buoc / seed da xong (co ket qua day du) duoc bo qua, nen chay lai DUNG file nay la an toan.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
rem 11/11: chuoi v3 da xong (10/11) -> khong canh chuoi
set TN_NO_CHAIN=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set DIR=results\v3\tong_hop_mohinh_20261111
if not exist %DIR% mkdir %DIR%
set CL=%DIR%\chay_lai.log
set OUT=results\v3\cmd\b9_tong_hop_mohinh_%TS%.txt
set > results\v3\cmd\b9_env_%TS%.txt
set TONG=
set RCS=0
echo b9 bat dau %TS%, cmd rieng, thu muc %DIR% > "%OUT%"
>> "%CL%" echo ===== b9 lan goi %TS% =====
echo Dang chay b9 (vai phut), stdout ghi vao %OUT% ...
set "TEN=tong hop"
set CMD="%PY%" -B ai\survey\v3\tong_hop_test_mohinh_v3.py --label 20261111
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=bang b c"
set CMD="%PY%" -B ai\survey\v3\bang_hinh_v3.py --phan b c --nhan-test 20261111
call :chay
if not "%RCS%"=="0" goto :ket
goto :ket

:ket
echo. >> "%OUT%"
echo SO LAN CHAY LAI:%TONG% >> "%OUT%"
echo EXIT %RCS% >> "%OUT%"
>> "%CL%" echo b9 %TS% ket thuc: EXIT %RCS% ^| so lan chay lai:%TONG%
echo.
echo ===== b9 XONG: EXIT %RCS%  (0 = xong; 1 = loi / thieu ket qua; am = crash qua 3 lan) =====
echo so lan chay lai:%TONG%
echo stdout: E:\DATN\camera-store-test\%OUT%
echo chay lai: E:\DATN\camera-store-test\%CL%
endlocal
exit /b

rem ---- chay %CMD% (nhan %TEN%), crash (ma am) thi chay lai toi da 3 lan ----
:chay
set N=0
:chay_lap
echo. >> "%OUT%"
echo ==== %TEN%: lan chay %N% (0 = lan dau) ==== >> "%OUT%"
echo   %TEN%: lan chay %N% ...
%CMD% >> "%OUT%" 2>&1
set RC=%ERRORLEVEL%
echo ==== %TEN%: EXIT %RC% ==== >> "%OUT%"
>> "%CL%" echo %date% %time% %TEN% lan %N%: EXIT %RC%
if "%RC%"=="0" goto chay_ok
if %RC% GEQ 0 goto chay_hong
if %N% GEQ 3 goto chay_hong
set /a N+=1
echo   %TEN%: CRASH (EXIT %RC%) -^> chay lai lan %N%/3
>> "%CL%" echo   %TEN%: crash EXIT %RC% -^> chay lai lan %N%/3
goto chay_lap
:chay_ok
set TONG=%TONG% [%TEN%: %N%]
>> "%CL%" echo   %TEN%: XONG, so lan chay lai %N%
set RCS=0
exit /b 0
:chay_hong
set TONG=%TONG% [%TEN%: %N%, DUNG]
>> "%CL%" echo   %TEN%: DUNG (EXIT %RC%, da chay lai %N% lan)
echo   %TEN%: DUNG (EXIT %RC%, da chay lai %N% lan)
set RCS=%RC%
exit /b 1
