# PhishShield AI

Website + Microsoft Edge extension (Manifest V3), one Flask backend, one Random Forest model.

## 1. Start the app
Install Python 3.10+ from python.org (tick **Add Python to PATH** on Windows).
- **Windows:** double-click `run_app.bat`
- **Mac/Linux:** `bash run_app.sh`

The first run creates a virtual environment, installs packages, builds the dataset and trains the model. Leave the window open. Open **http://127.0.0.1:5000** in Edge.

Manual steps (if the script fails), from this folder:
```
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python ml_model/make_starter_dataset.py
python ml_model/train_model.py
python backend/app.py
```

## 2. IMPORTANT: dataset and accuracy
No internet was available when this project was built, so `dataset/urls.csv` is a **synthetic starter dataset** (labelled `dataset/SYNTHETIC.txt`). The metrics shown are genuinely computed on a held-out 20% test split, but they describe the synthetic data and will NOT match real-world accuracy. The website shows a yellow banner while this is the case.

For a real model, download a labelled URL dataset (e.g. Kaggle: "Phishing Site URLs" or "Malicious and Benign URLs"; PhishTank + Tranco for sources), save it as `dataset/urls.csv` with columns `url,label` (label: `phishing`/`legitimate` or `1`/`0`), delete `dataset/SYNTHETIC.txt`, then run `python ml_model/train_model.py` and restart the backend.

## 3. Install the extension in Edge
1. Open `edge://extensions`.
2. Turn on **Developer mode** (left side or bottom).
3. Click **Load unpacked** and pick the `edge_extension` folder.
4. Pin the shield icon (puzzle icon → pin). Keep the backend running.

Click the icon on any website: it reads the tab URL itself and scans it. Use the toggle to switch protection ON/OFF.

## 4. Testing
Automated: `python tests/test_app.py` (uses a temporary database; no websites are visited).
Manual, safe demos (URLs are only analysed as text, never opened):
- Legitimate: `https://www.wikipedia.org/`
- Simulated phishing: `http://192.168.4.7/secure-login/paypal-verify.php?id=9x8`, `http://paypal.com@x7k2.top/login`
- Invalid: `hello world` → error message.
- Backend unavailable: stop the backend, click Scan Website → "Unable to verify this website" (never shown as legitimate).
- Link interception: open any page with a link to another site and click it; a flagged link opens the warning page instead. To see the warning page without visiting anything malicious, scan a phishing-looking URL from a local test page containing `<a href="http://192.168.4.7/secure-login/paypal-verify.php">test</a>`.
- Protection OFF: toggle off in the popup; links and page loads are no longer checked.
- Repeat scans: the same URL is cached for 5 minutes for automatic checks; the popup's Scan button always re-scans.

## 5. What the extension can and cannot do (browser limits)
- **Link clicks (reliable):** a content script catches plain left-clicks on links to other sites, pauses navigation, asks the backend, then continues (legitimate), shows the warning page (phishing) or asks you to confirm (could not verify, 4 s timeout). Ctrl/middle/shift-clicks and same-site links are not intercepted.
- **Address bar, redirects, links from other apps, new-tab clicks:** Manifest V3 cannot pause a navigation while waiting for an async ML request. The extension instead scans the page the moment it loads and replaces it with the warning page if phishing. The page may flash briefly before this happens, so this is strong but not preventive.
- Redirect chains are judged by the URL that actually loads; the backend never follows redirects itself.
- Edge/SmartScreen warnings are never bypassed. Pages like `edge://` are not scanned.

## 6. Privacy
Only the URL is sent, to your own computer (127.0.0.1). No cookies, passwords or page content. History stores scheme + host + path only (no query strings). Permissions: `activeTab`, `tabs`, `storage`, `webNavigation`, and the local backend address.

## 7. Troubleshooting
- *"Unable to verify this website"*: backend not running → start it and open http://127.0.0.1:5000/api/health (should say ok).
- *model NOT trained*: run `python ml_model/train_model.py`, restart.
- *Port 5000 in use*: close other apps (on Mac, turn off AirPlay Receiver) or change the port in `backend/app.py`, `background.js` and `manifest.json`.
- *Extension changes not showing*: edge://extensions → reload button.
- *python not found*: reinstall Python with "Add to PATH".

## Structure
`frontend/` site · `backend/app.py` API + SQLite · `ml_model/` features, training, model · `edge_extension/` extension · `database/` scans.db · `dataset/` · `tests/`
