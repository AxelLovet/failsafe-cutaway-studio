@echo off
cd /d "%~dp0"
"C:\Users\axel\MediaStudio\venv\Scripts\python.exe" -u -m studio.auto %*
exit /b %ERRORLEVEL%
