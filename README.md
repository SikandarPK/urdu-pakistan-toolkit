# Urdu & Pakistan Toolkit — MCP Server

Useful Urdu/Pakistan tools for AI agents. No API keys, no external services,
no personal data stored. Built with FastMCP (Python).

## Tools (9)

| Tool | What it does |
|---|---|
| `urdu_clean` | Normalize Arabic-script variants to Urdu letters (ك→ک, ي→ی), remove tatweel/diacritics, fix Urdu punctuation spacing |
| `roman_urdu_to_urdu` | Convert Roman Urdu ("aap kaise hain") to Urdu script (آپ کیسے ہیں) — dictionary + phonetic rules |
| `pk_phone_validate` | Validate/normalize Pakistani mobile format (03XX-XXXXXXX / +92…), format only |
| `cnic_format_validate` | Check CNIC format XXXXX-XXXXXXX-X (13 digits), format only, nothing stored |
| `csv_clean` | Trim cells, remove duplicate/empty rows, pad ragged rows |
| `summarize_text` | Extractive summary — most important original sentences, nothing invented (English + Urdu) |
| `password_strength` | Rule-based strength check, entropy estimate, tips; not stored |
| `amount_in_words` | Amount in lakh/crore words + South Asian grouping (12,34,567) for cheques/invoices |
| `hijri_convert` | Gregorian ↔ Hijri date conversion (tabular calendar; moon-sighting may differ by a day) |

## Run locally

```bash
pip install .
python -m urdu_pakistan_toolkit.server   # HTTP MCP on $PORT (default 8000)
python tests/test_tools.py               # tests
```

## Pricing

Pay-per-call via x402: 0.01 USDC per tool call (MCPize minimum), settled to the
developer's Base wallet. Developer keeps 80%.

## Honesty notes

- Phone/CNIC tools check **format only** — they do not verify existence or identity.
- Roman Urdu conversion is exact for common words; names/rare words are phonetic approximations.
- Hijri conversion uses the tabular calendar; official moon-sighting dates may differ by one day.
- Summaries are extractive: original sentences only.
