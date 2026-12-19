@echo off
REM Hap aplikacionin AI Repair Assistant me nje klik.
cd /d "%~dp0"
echo Po kontrolloj paketat (heren e pare zgjat disa minuta)...
python -m pip install -r requirements.txt --quiet --disable-pip-version-check
echo Po hap aplikacionin ne shfletues...
python -m streamlit run app.py
pause
