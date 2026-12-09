import os, sys, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend")); sys.path.insert(0, os.path.join(ROOT, "ml_model"))
os.environ["PHISHSHIELD_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
import app as A
from features import feature_vector, normalize

class T(unittest.TestCase):
    def setUp(self): self.c = A.app.test_client()
    def scan(self, u, **k): return self.c.post("/api/scan", json={"url": u, **k})
    def test_legit(self): self.assertEqual(self.scan("https://www.wikipedia.org/").get_json()["prediction"], "legitimate")
    def test_phish(self): self.assertEqual(self.scan("http://192.168.4.7/secure-login/paypal-verify.php?id=9").get_json()["prediction"], "phishing")
    def test_suspicious(self):
        d = self.scan("http://paypal.com@x7k2.top/login").get_json(); self.assertEqual(d["prediction"], "phishing"); self.assertTrue(d["reasons"])
    def test_invalid(self):
        for u in ["", "not a url", "ftp://x.com", "http://nodot"]: self.assertEqual(self.scan(u).status_code, 400)
    def test_redirect_style_url_not_followed(self): self.assertEqual(self.scan("https://example.com/redirect?to=http://evil.top").status_code, 200)
    def test_model_missing_is_not_legit(self):
        m, A._model = A._model, None
        try:
            r = self.scan("https://google.com"); self.assertEqual(r.status_code, 503); self.assertNotIn("prediction", r.get_json())
        finally: A._model = m
    def test_history_and_stats(self):
        self.c.delete("/api/history"); self.scan("https://www.google.com/", source="extension"); self.scan("http://bit.ly/abc123")
        s = self.c.get("/api/stats").get_json(); self.assertEqual(s["total"], 2); self.assertEqual(s["by_source"]["Edge Extension"], 1)
        self.assertEqual(len(self.c.get("/api/history?filter=phishing").get_json()) + len(self.c.get("/api/history?filter=legitimate").get_json()), 2)
        self.assertEqual(len(self.c.get("/api/history?q=google").get_json()), 1)
        self.c.delete("/api/history"); self.assertEqual(self.c.get("/api/stats").get_json()["total"], 0)
    def test_privacy_query_not_stored(self):
        self.c.delete("/api/history"); self.scan("https://example.com/p?token=SECRET")
        self.assertNotIn("SECRET", self.c.get("/api/history").get_data(as_text=True))
    def test_same_features_for_repeat_scans(self):
        u = normalize("https://www.google.com"); self.assertEqual(feature_vector(u), feature_vector(u))
        self.assertEqual(self.scan(u).get_json()["phishing_probability"], self.scan(u).get_json()["phishing_probability"])

if __name__ == "__main__": unittest.main()
