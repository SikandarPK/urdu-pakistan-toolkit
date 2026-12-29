"""Urdu & Pakistan Toolkit — MCP server for MCPize. No API keys needed."""
import os
from fastmcp import FastMCP
from . import tools

mcp = FastMCP(
    "Urdu & Pakistan Toolkit",
    instructions="Useful Urdu/Pakistan text and data tools for AI agents: clean Urdu text, "
                 "convert Roman Urdu to Urdu script, validate Pakistani mobile/CNIC formats, "
                 "clean CSV, summarize text extractively, check password strength, write amounts "
                 "in lakh/crore words, and convert Hijri/Gregorian dates. No personal data is stored.",
)

@mcp.tool()
def urdu_clean(text: str, remove_diacritics: bool = True) -> dict:
    """Clean Urdu text: normalize Arabic-script variants to Urdu letters (ك→ک, ي→ی),
    remove tatweel/diacritics, fix Urdu punctuation spacing. Returns cleaned text + stats."""
    return tools.urdu_clean(text, remove_diacritics)

@mcp.tool()
def roman_urdu_to_urdu(text: str) -> dict:
    """Convert Roman Urdu (e.g. 'aap kaise hain') to Urdu script (آپ کیسے ہیں).
    Dictionary of common words + phonetic rules for the rest."""
    return tools.roman_urdu_to_urdu(text)

@mcp.tool()
def pk_phone_validate(phone: str) -> dict:
    """Validate and normalize a Pakistani mobile number format (03XX-XXXXXXX / +92...).
    Format check only; does not prove the number exists."""
    return tools.pk_phone_validate(phone)

@mcp.tool()
def cnic_format_validate(cnic: str) -> dict:
    """Check Pakistani CNIC format (XXXXX-XXXXXXX-X, 13 digits). Format only,
    nothing stored, does not verify identity."""
    return tools.cnic_format_validate(cnic)

@mcp.tool()
def csv_clean(csv_text: str, remove_duplicates: bool = True, trim_cells: bool = True) -> dict:
    """Clean CSV text: trim cell whitespace, remove duplicate and empty rows,
    pad ragged rows. Returns cleaned CSV + counts."""
    return tools.csv_clean(csv_text, remove_duplicates, trim_cells)

@mcp.tool()
def summarize_text(text: str, max_sentences: int = 3) -> dict:
    """Extractive summary: picks the most important original sentences.
    Nothing is invented or rewritten. Works for English and Urdu text."""
    return tools.summarize_text(text, max_sentences)

@mcp.tool()
def password_strength(password: str) -> dict:
    """Check password strength by rules (length, variety, common patterns)
    with entropy estimate and tips. Not stored anywhere."""
    return tools.password_strength(password)

@mcp.tool()
def amount_in_words(amount: float, currency: str = "PKR") -> dict:
    """Write an amount in words using the lakh/crore system (Pakistan/India/Bangladesh),
    e.g. 1234567 -> 'Twelve lakh thirty-four thousand five hundred sixty-seven rupees only',
    plus South Asian digit grouping 12,34,567. Useful for cheques/invoices."""
    return tools.amount_in_words(amount, currency)

@mcp.tool()
def hijri_convert(date: str, direction: str = "gregorian_to_hijri") -> dict:
    """Convert between Gregorian and Hijri (Islamic) dates, YYYY-MM-DD.
    direction: gregorian_to_hijri or hijri_to_gregorian. Tabular calendar;
    moon-sighting may differ by one day."""
    return tools.hijri_convert(date, direction)

def main() -> None:
    port = int(os.environ.get("PORT", "8000"))
    mcp.run(transport="http", host="0.0.0.0", port=port)

if __name__ == "__main__":
    main()
