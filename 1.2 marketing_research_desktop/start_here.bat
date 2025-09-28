@echo off
setlocal
cd /d %~dp0
python -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip >NUL 2>&1
pip install -r requirements.txt
python app.py
