@echo off
setlocal

set CONFIG=Release
if not "%~1"=="" set CONFIG=%~1

echo =======================================================
echo Building VVCSoftware_VTM [%CONFIG%]
echo =======================================================

if not exist build (
    echo Creating build directory...
    mkdir build
    cd build
    cmake .. -G "Visual Studio 18 2026" -A x64
    cd ..
)

cmake --build build --config %CONFIG% --parallel

if %ERRORLEVEL% equ 0 (
    echo =======================================================
    echo Build SUCCESSFUL!
    echo Executables are located in: bin\vs18\msvc-19.51\x86_64\%CONFIG%\
    echo =======================================================
) else (
    echo =======================================================
    echo Build FAILED with error code %ERRORLEVEL%!
    echo =======================================================
)

endlocal
