from collect.cc_downloader    import run as run_cc
from collect.edgar_downloader import run as run_edgar
from collect.imf_downloader   import run as run_imf
from collect.jse_sens         import run as run_jse
from collect.request_template import generate as gen_requests

STEPS = [
    ("Common Crawl CC-MAIN-2024-10",    run_cc),
    ("EDGAR 20-F / 6-K filings",        run_edgar),
    ("JSE SENS disclosures",            run_jse),
    ("IMF Article IV + REO/SSA",        run_imf),
    ("Institutional request templates", gen_requests),
]

if __name__ == "__main__":
    print("=== NhauFinance — corpus collection ===\n")
    for i, (label, fn) in enumerate(STEPS, 1):
        print(f"[{i}/{len(STEPS)}] {label}")
        fn()
        print()
    print("=== done — run process/clean.py next ===")
