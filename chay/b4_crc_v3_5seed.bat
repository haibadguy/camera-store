@echo off
rem b4: CRC ban cuoi tren nhung LightGCN v3, 5 seed + phep kiem test QD 6 (CPU), moi seed mot tien trinh, 1 luong, khong luong phu; kiem tat dinh (seed 1 so lan1/lan2/lan3, seed 2 so lan3); gop. Chay trong Command Prompt MOI.
rem Moi buoc / moi seed la mot tien trinh rieng. Tien trinh chet do crash (ma thoat am, vd -1073741819 = access
rem violation) thi tu chay lai buoc do, toi da 3 lan; so lan chay lai ghi vao stdout va %DIR%\chay_lai.log.
rem Ma thoat duong (1 loi Python, 2 git ban, 3 kiem khong dat, 4 canh chuoi ngat) thi DUNG, khong chay lai.
rem Buoc / seed da xong (co ket qua day du) duoc bo qua, nen chay lai DUNG file nay la an toan.
setlocal
chcp 65001 >nul
cd /d E:\DATN\camera-store-test || exit /b 1
set PY=E:\DATN\camera-store\ai\.venv\Scripts\python.exe
set TN_NO_CTYPES=1
rem 08/11 (ke hoach 8.5): khong luong canh chuoi trong tien trinh; BLAS / torch 1 luong; thu muc ra moi lan4
set TN_NO_THREAD=1
set TN_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
set OMP_NUM_THREADS=1
set NUMEXPR_NUM_THREADS=1
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set TS=%%i
if not exist results\v3\cmd mkdir results\v3\cmd
set DIR=results\v3\crc\run_crc_v3_final_lan4
if not exist %DIR% mkdir %DIR%
set CL=%DIR%\chay_lai.log
set OUT=results\v3\cmd\b4_crc_v3_5seed_%TS%.txt
set > results\v3\cmd\b4_env_%TS%.txt
set TONG=
set RCS=0
echo b4 bat dau %TS%, cmd rieng, thu muc %DIR% > "%OUT%"
>> "%CL%" echo ===== b4 lan goi %TS% =====
echo Dang chay b4 (khoang 15-30 phut), stdout ghi vao %OUT% ...
set "TEN=CRC seed 1"
set CMD="%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final --seed-only 1 --out-dir results\v3\crc\run_crc_v3_final_lan4
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=CRC seed 2"
set CMD="%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final --seed-only 2 --out-dir results\v3\crc\run_crc_v3_final_lan4
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=CRC seed 3"
set CMD="%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final --seed-only 3 --out-dir results\v3\crc\run_crc_v3_final_lan4
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=CRC seed 4"
set CMD="%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final --seed-only 4 --out-dir results\v3\crc\run_crc_v3_final_lan4
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=CRC seed 5"
set CMD="%PY%" -B ai\survey\v3\crc\run_crc_v3.py --emb-dir results/v3/test_lightgcn_20261107_lan1 --label final --seed-only 5 --out-dir results\v3\crc\run_crc_v3_final_lan4
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=kiem tat dinh"
set CMD="%PY%" -B ai\survey\v3\crc\so_tat_dinh_crc.py --out-dir results\v3\crc\run_crc_v3_final_lan4 --ref-dir results/v3/crc/run_crc_v3_final_lan3
call :chay
if not "%RCS%"=="0" goto :ket
set "TEN=gop 5 seed"
set CMD="%PY%" -B ai\survey\v3\crc\gop_crc_v3.py --out-dir results\v3\crc\run_crc_v3_final_lan4 --seeds 1 2 3 4 5
call :chay
if not "%RCS%"=="0" goto :ket
goto :ket

:ket
echo. >> "%OUT%"
echo SO LAN CHAY LAI:%TONG% >> "%OUT%"
echo EXIT %RCS% >> "%OUT%"
>> "%CL%" echo b4 %TS% ket thuc: EXIT %RCS% ^| so lan chay lai:%TONG%
echo.
echo ===== b4 XONG: EXIT %RCS%  (0 = xong; 1 = loi / kiem tat dinh KHONG DAT; am = crash qua 3 lan) =====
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
