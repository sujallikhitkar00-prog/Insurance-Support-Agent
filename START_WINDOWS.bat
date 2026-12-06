@echo off
cd /d %~dp0
if not exist .venv (
  py -3.11 -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo Edit .env and add your GEMINI_API_KEY, then run START_WINDOWS.bat again.
echo Opening app after 5 seconds...
timeout /t 5
python main.py
pause
