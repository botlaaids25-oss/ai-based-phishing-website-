"""Train the Random Forest. Run from project root:  python ml_model/train_model.py"""
import json, os, sys
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.model_selection import train_test_split
sys.path.insert(0, os.path.dirname(__file__))
from features import FEATURE_NAMES, feature_vector, normalize

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import csv
lab = {"phishing": 1, "bad": 1, "malicious": 1, "1": 1, "legitimate": 0, "good": 0, "benign": 0, "0": 0}
rows, seen = [], set()
with open(os.path.join(ROOT, "dataset", "urls.csv"), newline="", encoding="utf-8", errors="ignore") as f:
    rd = csv.DictReader(f)
    rd.fieldnames = [c.lower().strip() for c in rd.fieldnames]
    for r in rd:
        l = lab.get(str(r.get("label") or r.get("class") or r.get("status") or r.get("result") or "").lower().strip())
        u = r.get("url")
        if l is None or not u or u in seen: continue
        seen.add(u)
        try: rows.append((normalize(u), l))
        except ValueError: pass
X = [feature_vector(u) for u, _ in rows]; y = [l for _, l in rows]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
model = RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1).fit(Xtr, ytr)
p = model.predict(Xte)
synthetic = os.path.exists(os.path.join(ROOT, "dataset", "SYNTHETIC.txt"))
metrics = {"accuracy": accuracy_score(yte, p), "precision": precision_score(yte, p), "recall": recall_score(yte, p),
           "f1": f1_score(yte, p), "confusion_matrix": confusion_matrix(yte, p).tolist(),
           "train_rows": len(Xtr), "test_rows": len(Xte), "synthetic_dataset": synthetic,
           "importances": dict(sorted(zip(FEATURE_NAMES, map(float, model.feature_importances_)), key=lambda x: -x[1])[:10])}
joblib.dump(model, os.path.join(ROOT, "ml_model", "model.joblib"))
json.dump(metrics, open(os.path.join(ROOT, "ml_model", "metrics.json"), "w"), indent=2)
print(json.dumps(metrics, indent=2))
if synthetic: print("\nNOTE: trained on SYNTHETIC starter data. Use a real dataset for real-world accuracy.")
