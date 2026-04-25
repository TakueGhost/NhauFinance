from pathlib import Path
from datetime import date

SENDER = {
    "name":  "Takudzwa Chirindo",
    "title": "M.S. Data Analytics Candidate",
    "inst":  "George Washington University",
    "email": "tkchirindo@gmail.com",
    "phone": "+1-240-351-7339",
    "links": "GitHub: github.com/TakueGhost | LinkedIn: linkedin.com/in/takudzwa-chirindo",
}

BANKS = {
    "SARB": {
        "full":    "South African Reserve Bank",
        "country": "South Africa",
        "dept":    "Research Department",
        "email":   "research@resbank.co.za",
        "items": [
            "Monetary Policy Committee (MPC) statements and minutes (all available years)",
            "Governor speeches and public addresses",
            "Monetary Policy Review publications",
            "Financial Stability Review publications",
            "Quarterly Bulletin research articles",
        ],
        "act": "Protection of Personal Information Act and open research data provisions",
    },
    "CBN": {
        "full":    "Central Bank of Nigeria",
        "country": "Nigeria",
        "dept":    "Research Department",
        "email":   "research@cbn.gov.ng",
        "items": [
            "Monetary Policy Committee communiqués and personal statements (all available years)",
            "Governor speeches and public addresses",
            "Economic and Financial Review publications",
            "Financial Stability Report publications",
            "CBN Annual Report and Statement of Accounts",
        ],
        "act": "Freedom of Information Act (2011)",
    },
    "CBK": {
        "full":    "Central Bank of Kenya",
        "country": "Kenya",
        "dept":    "Research Centre",
        "email":   "research@centralbank.go.ke",
        "items": [
            "Monetary Policy Committee press releases and minutes (all available years)",
            "Governor speeches and public statements",
            "Financial Sector Stability Report publications",
            "Monthly Economic Review publications",
            "Annual Bank Supervision Report",
        ],
        "act": "Access to Information Act (2016)",
    },
    "RBZ": {
        "full":    "Reserve Bank of Zimbabwe",
        "country": "Zimbabwe",
        "dept":    "Economics Department",
        "email":   "economics@rbz.co.zw",
        "items": [
            "Monetary Policy Statements (all available years, including mid-term reviews)",
            "Governor speeches and public addresses",
            "Financial Stability Report publications",
            "Monthly Economic Review publications",
            "Banking Sector Report",
        ],
        "act": "Freedom of Information Act (Chapter 10:33)",
    },
    "BOG": {
        "full":    "Bank of Ghana",
        "country": "Ghana",
        "dept":    "Research Department",
        "email":   "research@bog.gov.gh",
        "items": [
            "Monetary Policy Committee press releases and statements (all available years)",
            "Governor speeches and public addresses",
            "Monetary Policy Report publications",
            "Financial Stability Report publications",
            "Bank of Ghana Annual Report",
        ],
        "act": "Right to Information Act (2019)",
    },
}

_TEMPLATE = """\
{today}

{dept}
{bank_full}
{country}
Email: {bank_email}

Dear {dept},

Re: Formal Data Request for Academic NLP Research — NhauFinance

My name is {name}, and I am a graduate student in the {title} program at {inst} \
(expected May 2027). I am writing to formally request access to publicly available \
and internally archived textual publications from {bank_full} for use in an academic \
research project.

PROJECT BACKGROUND

I am developing NhauFinance, a domain-adapted financial language model for African \
markets. The project involves continued pretraining of FinBERT (ProsusAI/finbert, \
110M parameters) on a curated corpus of African corporate and central bank text, \
targeting four downstream tasks: central bank communication sentiment classification \
(Hawkish / Neutral / Dovish), financial distress detection, corporate event detection, \
and African financial named-entity recognition. The model and all benchmark test sets \
will be released publicly on HuggingFace (TakueGhost/NhauFinance) and GitHub \
(github.com/TakueGhost/NhauFinance) under an open research licence.

DATA REQUEST

I respectfully request the following materials from {bank_full}, in machine-readable \
format (plain text, HTML, or PDF) where available:

{items}

Where possible, I request coverage from 2000 to the present. Earlier records are \
equally welcome and will be incorporated.

INTENDED USE

All requested materials will be used solely for academic NLP research. Documents will \
be tokenised, deduplicated, and used to train a text model. No raw documents will be \
redistributed in any form. I am happy to enter into a data use agreement, supply a \
formal research protocol, or provide any additional documentation upon request.

This request is made in the spirit of the {act}.

Thank you for your time and for supporting academic research on African financial \
markets. I would be grateful for confirmation of receipt and an indication of what \
materials can be provided and in what timeframe.

Respectfully,

{name}
{title}
{inst}
{email} | {phone}
{links}\
"""

def generate(out_dir="corpus/raw/cb_requests"):
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    today = date.today().strftime("%B %d, %Y")
    for code, bank in BANKS.items():
        items = "\n".join(f"  {i+1}. {item}" for i, item in enumerate(bank["items"]))
        body  = _TEMPLATE.format(
            today=today,
            dept=bank["dept"],
            bank_full=bank["full"],
            country=bank["country"],
            bank_email=bank["email"],
            name=SENDER["name"],
            title=SENDER["title"],
            inst=SENDER["inst"],
            email=SENDER["email"],
            phone=SENDER["phone"],
            links=SENDER["links"],
            items=items,
            act=bank["act"],
        )
        out = Path(out_dir) / f"request_{code}.txt"
        out.write_text(body)
        print(f"[request] {out}")

if __name__ == "__main__":
    generate()
