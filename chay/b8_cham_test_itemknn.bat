@echo off
rem b8: cham test ItemKNN (k chot trong v3_final.toml sau b8a, tat dinh) bang venv RecBole: kiem cau hinh, kiem val, roi cham test. Chay trong Command Prompt MOI, sau b7 va sau khi da commit toml cua b8a.
rem Moi buoc / moi seed la mot tien trinh rieng. Tien trinh chet do crash (ma thoat am, vd -1073741819 = access
rem violation) thi tu chay lai buoc do, toi da 3 lan; so lan chay lai ghi vao stdout va %DIR%\chay_lai.log.
rem Ma thoat duong (1 loi Python, 2 git ban, 3 kiem khong dat, 4 canh chuoi ngat) thi DUNG, khong chay lai.
rem Buoc / seed da xong (co ket qua day du) duoc bo qua, nen chay lai DUNG file nay la an toan.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
rem ItemKNN chay bang venv RecBole (numpy 1.26, RecBole 1.2.1)
set PY=E:\DATN\venvs\recbole\Scripts\python.exe
rem 11/11: chuoi v3 da xong (10/11) -> khong canh chuoi
set TN_NO_CHAIN=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set DIR=results\v3\test_itemknn_20261111
if not exist %DIR% mkdir %DIR%
set CL=%DIR%\chay_lai.log
set OUT=results\v3\cmd\b8_cham_test_itemknn_%TS%.txt
set > results\v3\cmd\b8_env_%TS%.txt
set TONG=
set RCS=0
echo b8 bat dau %TS%, cmd rieng, thu muc %DIR% > "%OUT%"
>> "%CL%" echo ===== b8 lan goi %TS% =====
echo Dang chay b8 (khoang 10-30 phut), stdout ghi vao %OUT% ...
set "TEN=itemknn check"
set CMD="%PY%" -B ai\survey\v3\cham_test_itemknn_v3.py --label 20261111 --phase check
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=itemknn val"
set CMD="%PY%" -B ai\survey\v3\cham_test_itemknn_v3.py --label 20261111 --phase val
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=itemknn test"
set CMD="%PY%" -B ai\survey\v3\cham_test_itemknn_v3.py --label 20261111 --phase test
call :chay
if not "%RCS%"=="0" goto :ket
goto :ket

:ket
echo. >> "%OUT%"
echo SO LAN CHAY LAI:%TONG% >> "%OUT%"
echo EXIT %RCS% >> "%OUT%"
>> "%CL%" echo b8 %TS% ket thuc: EXIT %RCS% ^| so lan chay lai:%TONG%
echo.
echo ===== b8 XONG: EXIT %RCS%  (0 = xong; 2 = git clone ban; 3 = kiem val khong dat; am = crash qua 3 lan) =====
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
