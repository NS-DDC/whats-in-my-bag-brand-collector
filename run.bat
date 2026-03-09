@echo off
chcp 65001 > nul
echo.
echo ===================================================
echo  브랜드 정보 수집 프로그램 실행 중...
echo ===================================================
echo.

REM 가상환경이 있으면 활성화
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

python main.py

echo.
pause
