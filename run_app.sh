#!/usr/bin/env bash
# Mac/Linux launcher:  bash run_app.sh
cd "$(dirname "$0")"
[ -d venv ] || python3 -m venv venv
source venv/bin/activate
pip install -q -r requirements.txt
[ -f dataset/urls.csv ] || python ml_model/make_starter_dataset.py
[ -f ml_model/model.joblib ] || python ml_model/train_model.py
echo "Open http://127.0.0.1:5000 in Microsoft Edge"
python backend/app.py
