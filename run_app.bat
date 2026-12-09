@echo off
REM Windows launcher: double-click this file
cd /d "%~dp0"
if not exist venv python -m venv venv
call venv\Scripts\activate
pip install -q -r requirements.txt
if not exist dataset\urls.csv python ml_model\make_starter_dataset.py
if not exist ml_model\model.joblib python ml_model\train_model.py
echo Open http://127.0.0.1:5000 in Microsoft Edge
python backend\app.py
pause
