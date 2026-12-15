@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if not errorlevel 1 (
  py -3 "%~dp0KEYFLOW_DIAG.pyw"
) else (
  python "%~dp0KEYFLOW_DIAG.pyw"
)
if errorlevel 1 pause
