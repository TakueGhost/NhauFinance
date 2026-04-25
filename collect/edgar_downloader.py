import requests
from bs4 import BeautifulSoup
from collect.base import BaseCollector

COMPANIES = {
    "AngloGold":  {"cik": "1097325", "ticker": "AU"},
    "GoldFields": {"cik": "1121418", "ticker": "GFI"},
    "Sasol":      {"cik": "1060349", "ticker": "SSL"},
    "Sibanye":    {"cik": "1638922", "ticker": "SBSW"},
    "Harmony":    {"cik": "1089113", "ticker": "HMY"},
}

FORMS        = {"20-F", "6-K"}
SUB_API      = "https://data.sec.gov/submissions/CIK{:010d}.json"
ARCHIVE_ROOT = "https://www.sec.gov/Archives/edgar/data/{}/{}/{}"
HEADERS      = {"User-Agent": "NhauFinance Research tkchirindo@gmail.com"}

def _get_filings(cik):
    r   = requests.get(SUB_API.format(int(cik)), headers=HEADERS, timeout=30)
    rec = r.json()["filings"]["recent"]
    return [
        {
            "form":    rec["form"][i],
            "date":    rec["filingDate"][i],
            "acc":     rec["accessionNumber"][i],
            "primary": rec["primaryDocument"][i],
        }
        for i, form in enumerate(rec["form"]) if form in FORMS
    ]

def _doc_url(cik, acc, primary):
    return ARCHIVE_ROOT.format(cik, acc.replace("-", ""), primary)

def _strip_html(raw):
    soup = BeautifulSoup(raw, "html.parser")
    for tag in soup(["script", "style", "header", "footer", "nav"]):
        tag.decompose()
    return soup.get_text(" ", strip=True)

def run(out_dir="corpus/raw/edgar"):
    collector = BaseCollector(out_dir)
    for name, cfg in COMPANIES.items():
        cik = cfg["cik"]
        print(f"[edgar] {name}")
        try:
            filings = _get_filings(cik)
        except Exception as e:
            print(f"[edgar] submissions error {name}: {e}")
            continue
        for f in filings:
            url = _doc_url(cik, f["acc"], f["primary"])
            if collector.already_seen(url):
                continue
            collector.sleep()
            try:
                r    = requests.get(url, headers=HEADERS, timeout=120)
                text = _strip_html(r.text) if "<html" in r.text[:500].lower() else r.text
                if len(text.split()) < 200:
                    continue
                meta = {
                    "source":    "edgar",
                    "company":   name,
                    "ticker":    cfg["ticker"],
                    "form":      f["form"],
                    "date":      f["date"],
                    "cik":       cik,
                    "accession": f["acc"],
                    "url":       url,
                }
                collector.save(url, text, meta)
            except Exception as e:
                print(f"[edgar] {f['acc']}: {e}")

if __name__ == "__main__":
    run()
