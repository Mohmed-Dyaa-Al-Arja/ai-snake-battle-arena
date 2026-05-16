@echo off
REM Backward-compatible wrapper. All logic lives in LAUNCH.bat
call "%~dp0LAUNCH.bat"
exit /b %errorlevel%
