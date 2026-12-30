@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if errorlevel 1 (
    python -m venv .venv
  ) else (
    py -3.12 -m venv .venv
  )
)
if not exist ".venv\Scripts\python.exe" (
  echo Install 64-bit Python 3.12 and run setup.cmd again.
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install -e ".[dev,rag]" || exit /b 1
if not exist ".env" copy /y ".env.example" ".env" >nul
echo Setup complete. Add OPENROUTER_API_KEY to .env for AI features. Run start.cmd to launch.
