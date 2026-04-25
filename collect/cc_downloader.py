import requests
import json
import gzip
import io
import re
import trafilatura
from collect.base import BaseCollector

ARCHIVE   = "CC-MAIN-2024-10"
CDX       = f"https://index.commoncrawl.org/{ARCHIVE}-index"
WARC_ROOT = "https://data.commoncrawl.org/"

AF_DOMAINS = [
    "businessday.ng",     "guardian.ng",          "nairametrics.com",   "thisdaylive.com",
    "moneyweb.co.za",     "fin24.com",             "businesstech.co.za", "dailymaverick.co.za",
    "mg.co.za",           "bdlive.co.za",          "iol.co.za",          "businessinsider.co.za",
    "theafricareport.com","businessdailyafrica.com","standardmedia.co.ke","nation.africa",
    "herald.co.zw",       "dailynews.co.zw",       "techzim.co.zw",
    "graphic.com.gh",     "businessghana.com",     "myjoyonline.com",
]

FIN_RE = re.compile(
    r"\b(central bank|monetary policy|interest rate|inflation|exchange rate"
    r"|bond market|equity|JSE|NSE|GSE|ZSE|earnings|GDP|fiscal|treasury|yield"
    r"|MPC|repo rate|banking sector|currency|devaluation|forex|credit rating)\b",
    re.IGNORECASE,
)

def _scan_cdx(domain, collector):
    page = 0
    while True:
        collector.sleep()
        r = requests.get(CDX, params={
            "url":    f"*.{domain}/*",
            "output": "json",
            "fl":     "url,filename,offset,length,status,mime",
            "filter": ["status:200", "mime:text/html"],
            "limit":  1000,
            "page":   page,
        }, timeout=30)
        if r.status_code != 200 or not r.text.strip():
            break
        lines = [json.loads(l) for l in r.text.strip().splitlines() if l]
        yield from lines
        if len(lines) < 1000:
            break
        page += 1

def _fetch_warc(row):
    start = int(row["offset"])
    end   = start + int(row["length"]) - 1
    r = requests.get(
        WARC_ROOT + row["filename"],
        headers={"Range": f"bytes={start}-{end}"},
        timeout=60,
    )
    buf = io.BytesIO(r.content)
    with gzip.open(buf) as gz:
        raw = gz.read()
    # WARC format: warc-header CRLFCRLF http-header CRLFCRLF body
    parts = raw.decode("utf-8", errors="replace").split("\r\n\r\n", 2)
    return parts[2] if len(parts) == 3 else ""

def run(out_dir="corpus/raw/cc"):
    collector = BaseCollector(out_dir)
    for domain in AF_DOMAINS:
        print(f"[cc] {domain}")
        for row in _scan_cdx(domain, collector):
            url = row["url"]
            if collector.already_seen(url):
                continue
            try:
                html = _fetch_warc(row)
                text = trafilatura.extract(
                    html,
                    include_comments=False,
                    include_tables=False,
                    no_fallback=False,
                    favor_precision=True,
                )
                if not text or len(text.split()) < 80 or not FIN_RE.search(text):
                    continue
                meta = {
                    "source":  "cc",
                    "archive": ARCHIVE,
                    "domain":  domain,
                    "url":     url,
                }
                collector.save(url, text, meta)
            except Exception as e:
                print(f"[cc] {url}: {e}")

if __name__ == "__main__":
    run()
