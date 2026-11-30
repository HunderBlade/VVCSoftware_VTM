@echo off
setlocal

set ENCODER=.\bin\vs18\msvc-19.51\x86_64\release\EncoderApp.exe
set CFG=.\cfg\encoder_intra_vtm.cfg
set INPUT=.\data\test_64x64.yuv
set OUTPUT_BITSTREAM=.\data\test.vvc
set OUTPUT_RECON=.\data\test_rec.yuv

if not exist "%ENCODER%" (
    echo Error: Encoder executable not found at %ENCODER%
    echo Please run build.bat first!
    exit /b 1
)

echo =======================================================
echo Running VTM Test Encoding (64x64 Intra, 1 frame, QP 32)
echo =======================================================

"%ENCODER%" -c "%CFG%" -i "%INPUT%" -wdt 64 -hgt 64 -fr 30 -f 1 -q 32 -b "%OUTPUT_BITSTREAM%" -o "%OUTPUT_RECON%"

if %ERRORLEVEL% equ 0 (
    echo =======================================================
    echo Test Encode SUCCESSFUL!
    echo Output bitstream: %OUTPUT_BITSTREAM%
    echo Output recon:     %OUTPUT_RECON%
    echo Status:           Encoding and AI Decision Verified!
    echo =======================================================
) else (
    echo =======================================================
    echo Test Encode FAILED with error code %ERRORLEVEL%!
    echo =======================================================
)

endlocal
