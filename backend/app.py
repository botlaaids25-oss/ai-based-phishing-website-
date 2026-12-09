import json, os, re, sqlite3, sys
from datetime import datetime, timedelta
from urllib.parse import urlparse
import joblib
from flask import Flask, jsonify, request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "ml_model"))
from features import feature_vector, explain, normalize  # same logic as training

DB = os.environ.get("PHISHSHIELD_DB", os.path.join(ROOT, "database", "scans.db"))
MODEL_PATH = os.path.join(ROOT, "ml_model", "model.joblib")
METRICS_PATH = os.path.join(ROOT, "ml_model", "metrics.json")
app = Flask(__name__, static_folder=os.path.join(ROOT, "frontend"), static_url_path="")
_model = joblib.load(MODEL_PATH) if os.path.exists(MODEL_PATH) else None


def db():
    c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
    c.execute("""CREATE TABLE IF NOT EXISTS scans(id INTEGER PRIMARY KEY, url TEXT, ts TEXT,
                 prediction TEXT, risk TEXT, source TEXT)""")
    return c


def predict(url):
    if _model is None: raise RuntimeError("Model not trained. Run: python ml_model/train_model.py")
    p = float(_model.predict_proba([feature_vector(url)])[0][1])
    pred = "phishing" if p >= 0.5 else "legitimate"
    risk = "High" if p >= 0.7 else "Medium" if p >= 0.3 else "Low"
    return {"prediction": pred, "phishing_probability": round(p, 4), "risk": risk, "reasons": explain(url)}


def privacy_trim(url):  # store host + path only: no query strings, fragments or credentials
    p = urlparse(url)
    return (p.scheme + "://" + (p.hostname or "") + (p.path or ""))[:200]


@app.get("/")
def index(): return app.send_static_file("index.html")


@app.post("/api/scan")
def scan():
    data = request.get_json(silent=True) or {}
    try: url = normalize(data.get("url"))
    except ValueError as e: return jsonify(error=str(e)), 400
    try: res = predict(url)
    except Exception as e: return jsonify(error="Unable to verify this website. " + str(e)), 503
    src = "Edge Extension" if data.get("source") == "extension" else "Website"
    if data.get("record", True):
        with db() as c:
            c.execute("INSERT INTO scans(url,ts,prediction,risk,source) VALUES(?,?,?,?,?)",
                      (privacy_trim(url), datetime.now().isoformat(timespec="seconds"), res["prediction"], res["risk"], src))
    return jsonify(url=url, source=src, scanned_at=datetime.now().isoformat(timespec="seconds"), **res)


@app.get("/api/stats")
def stats():
    c = db(); q = lambda s, *a: c.execute(s, a).fetchall()
    tot = q("SELECT prediction,COUNT(*) n FROM scans GROUP BY prediction")
    t = {r["prediction"]: r["n"] for r in tot}
    since = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
    days = {(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"): {"phishing": 0, "legitimate": 0} for i in range(6, -1, -1)}
    for r in q("SELECT substr(ts,1,10) d,prediction,COUNT(*) n FROM scans WHERE substr(ts,1,10)>=? GROUP BY d,prediction", since):
        days[r["d"]][r["prediction"]] = r["n"]
    src = {r["source"]: r["n"] for r in q("SELECT source,COUNT(*) n FROM scans GROUP BY source")}
    ext = {r["prediction"]: r["n"] for r in q("SELECT prediction,COUNT(*) n FROM scans WHERE source='Edge Extension' GROUP BY prediction")}
    m = json.load(open(METRICS_PATH)) if os.path.exists(METRICS_PATH) else None
    total = sum(t.values())
    return jsonify(total=total, phishing=t.get("phishing", 0), legitimate=t.get("legitimate", 0),
                   detection_rate=round(100 * t.get("phishing", 0) / total, 1) if total else 0,
                   daily=days, by_source=src, extension=ext, accuracy=m["accuracy"] if m else None, model_loaded=_model is not None)


@app.get("/api/history")
def history():
    s, f = request.args.get("q", ""), request.args.get("filter", "all")
    sql, a = "SELECT * FROM scans WHERE url LIKE ?", [f"%{s}%"]
    if f in ("phishing", "legitimate"): sql += " AND prediction=?"; a.append(f)
    rows = db().execute(sql + " ORDER BY id DESC LIMIT 200", a).fetchall()
    return jsonify([dict(r) for r in rows])


@app.delete("/api/history")
def clear():
    with db() as c: c.execute("DELETE FROM scans")
    return jsonify(ok=True)


@app.get("/api/metrics")
def metrics():
    if not os.path.exists(METRICS_PATH): return jsonify(error="No metrics yet. Train the model first."), 404
    return jsonify(json.load(open(METRICS_PATH)))


@app.get("/api/health")
def health(): return jsonify(status="ok", model_loaded=_model is not None)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)  # localhost only
