"""Single source of truth for URL feature extraction (used by training AND prediction)."""
import math, re
from urllib.parse import urlparse

KEYWORDS = ["login", "signin", "verify", "update", "secure", "account", "banking", "confirm",
            "password", "wallet", "paypal", "invoice", "suspend", "unlock", "billing", "support"]
SHORTENERS = {"bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd", "buff.ly", "rebrand.ly",
              "cutt.ly", "shorturl.at", "tiny.cc", "rb.gy"}
BAD_TLDS = {"xyz", "top", "tk", "ml", "ga", "cf", "gq", "click", "icu", "work", "support", "zip", "cn", "ru"}
TWO_LEVEL = {"co.uk", "co.in", "com.au", "co.jp", "org.uk", "ac.in", "gov.in", "com.br"}
IP_RE = re.compile(r"^(\d{1,3}\.){3}\d{1,3}$")
FEATURE_NAMES = ["url_length", "host_length", "path_length", "num_dots", "num_hyphens", "num_special",
                 "num_digits", "has_ip", "https", "num_subdomains", "num_keywords", "is_shortener",
                 "has_at", "path_depth", "hyphen_in_host", "digit_ratio", "has_punycode",
                 "bad_tld", "num_params", "host_entropy"]


def normalize(url):
    """Validate a URL and return it with a scheme. Raises ValueError if invalid."""
    url = (url or "").strip()
    if not url or len(url) > 2048 or re.search(r"\s", url):
        raise ValueError("Enter a URL without spaces (max 2048 characters).")
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    p = urlparse(url)
    if p.scheme not in ("http", "https"):
        raise ValueError("Only http:// and https:// URLs can be scanned.")
    host = (p.hostname or "").lower()
    if not host or not (IP_RE.match(host) or "." in host):
        raise ValueError("This does not look like a valid web address.")
    return url


def _entropy(s):
    if not s: return 0.0
    return -sum((s.count(c) / len(s)) * math.log2(s.count(c) / len(s)) for c in set(s))


def extract_features(url):
    p = urlparse(url)
    host, path = (p.hostname or "").lower(), p.path or ""
    parts = host.split(".")
    has_ip = bool(IP_RE.match(host))
    n_sub = 0 if has_ip else max(len(parts) - (3 if ".".join(parts[-2:]) in TWO_LEVEL else 2), 0)
    low = url.lower()
    return {
        "url_length": len(url), "host_length": len(host), "path_length": len(path),
        "num_dots": url.count("."), "num_hyphens": url.count("-"),
        "num_special": sum(url.count(c) for c in "@?&=_%~#$!*"),
        "num_digits": sum(c.isdigit() for c in url), "has_ip": int(has_ip),
        "https": int(p.scheme == "https"), "num_subdomains": n_sub,
        "num_keywords": sum(k in low for k in KEYWORDS),
        "is_shortener": int(host in SHORTENERS or host.replace("www.", "") in SHORTENERS),
        "has_at": int("@" in url), "path_depth": path.count("/"),
        "hyphen_in_host": host.count("-"), "digit_ratio": sum(c.isdigit() for c in url) / max(len(url), 1),
        "has_punycode": int("xn--" in host), "bad_tld": int(parts[-1] in BAD_TLDS),
        "num_params": len([q for q in p.query.split("&") if q]), "host_entropy": _entropy(host),
    }


def feature_vector(url):
    f = extract_features(url)
    return [f[n] for n in FEATURE_NAMES]


def explain(url):
    """Human-readable suspicious traits (rule-based explanation, separate from the model's decision)."""
    f, r = extract_features(url), []
    if f["has_ip"]: r.append("Uses a raw IP address instead of a domain name")
    if f["has_at"]: r.append("Contains an '@' symbol, which can hide the real destination")
    if f["is_shortener"]: r.append("Uses a URL-shortening service that hides the final destination")
    if not f["https"]: r.append("Does not use HTTPS")
    if f["num_keywords"] >= 2: r.append(f"Contains {f['num_keywords']} sensitive keywords (e.g. login, verify, account)")
    if f["num_subdomains"] >= 3: r.append(f"Has {f['num_subdomains']} subdomains")
    if f["hyphen_in_host"] >= 2: r.append("Domain name contains several hyphens")
    if f["bad_tld"]: r.append("Uses a top-level domain often abused in phishing")
    if f["has_punycode"]: r.append("Uses punycode (possible look-alike characters)")
    if f["url_length"] > 90: r.append(f"Unusually long URL ({f['url_length']} characters)")
    return r
