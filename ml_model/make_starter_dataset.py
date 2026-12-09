"""Creates a SYNTHETIC starter dataset (dataset/urls.csv) so the app runs offline.
For real accuracy, replace dataset/urls.csv with a real labelled dataset (see README)."""
import csv, random, os
random.seed(7)
W = "google amazon wikipedia github microsoft apple youtube reddit netflix linkedin bbc nytimes stackoverflow adobe dropbox spotify flipkart irctc sbi hdfcbank paypal".split()
TL = ["com", "org", "net", "in", "co.uk", "edu", "io"]
KW = ["login", "verify", "secure", "update", "account", "confirm", "banking", "signin", "wallet", "billing"]
SH = ["bit.ly", "tinyurl.com", "cutt.ly", "rb.gy"]
BT = ["xyz", "top", "tk", "ml", "click", "icu", "work"]
rs = lambda n: "".join(random.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))

def legit():
    w, t = random.choice(W), random.choice(TL)
    h = random.choice([f"www.{w}.{t}", f"{w}.{t}", f"en.{w}.{t}", f"support.{w}.{t}", f"{w}-{random.choice(W)}.{t}" if random.random() < .08 else f"{w}.{t}"])
    path = random.choice(["", "/", "/" + random.choice(["about", "news", "products", "help", "docs", "search"]),
                          "/" + "/".join(rs(random.randint(3, 8)) for _ in range(random.randint(1, 4))),
                          f"/{random.choice(['account','login','signin'])}" if random.random() < .15 else "/",
                          f"/search?q={rs(6)}&page={random.randint(1,9)}"])
    return f"{'https' if random.random() < .92 else 'http'}://{h}{path}"

def phish():
    k = random.random(); w = random.choice(W); kw = random.sample(KW, 2)
    if k < .22: return f"http://{'.'.join(str(random.randint(1,255)) for _ in range(4))}/{kw[0]}/{w}-{kw[1]}.php?id={rs(8)}"
    if k < .38: return f"http://{random.choice(SH)}/{rs(random.randint(5,7))}"
    if k < .52: return f"http://{w}.com@{rs(8)}.{random.choice(BT)}/{kw[0]}"
    if k < .72: return f"http://{w}-{kw[0]}-{kw[1]}.{random.choice(BT + ['com','net'])}/{rs(6)}/{kw[1]}.html"
    if k < .88: return f"https://{w}.{kw[0]}.{rs(5)}.{w}-{kw[1]}.{random.choice(['com','net','info'])}/{kw[1]}?session={rs(14)}"
    return f"https://{rs(random.randint(6,10))}.{random.choice(['com','net','online'])}/{random.choice(['home','index','secure'])}"  # hard cases

rows = [(legit(), 0) for _ in range(3000)] + [(phish(), 1) for _ in range(3000)]
random.shuffle(rows)
os.makedirs("dataset", exist_ok=True)
with open("dataset/urls.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["url", "label"]); w.writerows(rows)
open("dataset/SYNTHETIC.txt", "w").write("urls.csv is synthetic starter data. Replace it with a real dataset and retrain.\n")
print("Wrote dataset/urls.csv (synthetic):", len(rows), "rows")
