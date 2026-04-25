import requests
import re
import tempfile
from pathlib import Path
from bs4 import BeautifulSoup
from collect.base import BaseCollector
from collect.pdf_utils import extract_pdf_text

IMF_BASE = "https://www.imf.org"
HEADERS  = {"User-Agent": "NhauFinance Research tkchirindo@gmail.com"}

SSA_COUNTRIES = [
    "Nigeria", "South Africa", "Kenya", "Zimbabwe", "Ghana",
    "Ethiopia", "Tanzania", "Zambia", "Mozambique", "Rwanda",
]

SEEDS = {
    "reo_ssa": f"{IMF_BASE}/en/Publications/REO/SSA",
    "reo_afr": f"{IMF_BASE}/en/Publications/REO/AFR",
    "art4_ssa": (
        f"{IMF_BASE}/en/Publications/Search"
        "?q=article+iv+sub-saharan+africa"
        "&sort=date"
        "&f:series=[Article+IV+Staff+Country+Reports]"
        "&f:department=[African+Department]"
    ),
}

_PDF_RE = re.compile(
    r'https?://[^\s"\'<>]+\.(?:pdf|ashx)(?:\?[^\s"\'<>]*)?',
    re.IGNORECASE,
)
_PUB_RE = re.compile(
    r'/en/Publications/(?:CR|WP|REO|SDN)/Issues/\d{4}/\d{2}/\d{2}/[^\s"\'<>/?#]+'
)

def _find_pdfs(url):
    r    = requests.get(url, headers=HEADERS, timeout=30)
    soup = BeautifulSoup(r.text, "html.parser")
    out  = set(_PDF_RE.findall(r.text))
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if re.search(r'\.(pdf|ashx)', h, re.IGNORECASE):
            out.add(h if h.startswith("http") else IMF_BASE + h)
    return out

def _pub_pages(url):
    r   = requests.get(url, headers=HEADERS, timeout=30)
    out = set()
    for m in _PUB_RE.finditer(r.text):
        h = m.group()
        out.add(IMF_BASE + h if not h.startswith("http") else h)
    return out

def _dl_pdf(url):
    r   = requests.get(url, headers=HEADERS, timeout=120, stream=True)
    tmp = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    for chunk in r.iter_content(8192):
        tmp.write(chunk)
    tmp.flush()
    return tmp.name

def run(out_dir="corpus/raw/imf"):
    collector = BaseCollector(out_dir)
    pdf_urls  = set()

    for key, seed in SEEDS.items():
        print(f"[imf] seed {key}")
        collector.sleep()
        try:
            pdf_urls.update(_find_pdfs(seed))
            for pp in list(_pub_pages(seed))[:30]:
                collector.sleep()
                pdf_urls.update(_find_pdfs(pp))
        except Exception as e:
            print(f"[imf] seed error {key}: {e}")

    for country in SSA_COUNTRIES:
        collector.sleep()
        q   = requests.utils.quote(f"{country} article iv")
        url = (
            f"{IMF_BASE}/en/Publications/Search?q={q}"
            "&f:series=[Article+IV+Staff+Country+Reports]"
        )
        try:
            pdf_urls.update(_find_pdfs(url))
            for pp in list(_pub_pages(url))[:5]:
                collector.sleep()
                pdf_urls.update(_find_pdfs(pp))
        except Exception as e:
            print(f"[imf] {country}: {e}")

    print(f"[imf] {len(pdf_urls)} PDFs found")
    for purl in pdf_urls:
        if collector.already_seen(purl):
            continue
        collector.sleep()
        try:
            tmp  = _dl_pdf(purl)
            text = extract_pdf_text(tmp)
            Path(tmp).unlink(missing_ok=True)
            if not text or len(text.split()) < 200:
                continue
            collector.save(purl, text, {"source": "imf", "url": purl})
        except Exception as e:
            print(f"[imf] {purl}: {e}")

if __name__ == "__main__":
    run()
