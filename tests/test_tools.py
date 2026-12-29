import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from urdu_pakistan_toolkit import tools as t

def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), name, detail)
    assert cond, name

r = t.urdu_clean("يہ كتاب بہت اچھی ہے ۔")
check("urdu_clean", "یہ کتاب" in r["cleaned"] and " ۔" not in r["cleaned"], r["cleaned"])

r = t.roman_urdu_to_urdu("aap kaise hain, mera naam Sikandar hai")
check("roman_urdu", r["urdu"].startswith("آپ کیسے ہیں"), r["urdu"])

r = t.pk_phone_validate("+92 345 1234567")
check("pk_phone intl", r["valid_format"] and r["national_format"] == "0345-1234567", str(r))
r = t.pk_phone_validate("12345")
check("pk_phone invalid", r["valid_format"] is False)

r = t.cnic_format_validate("12345-1234567-1")
check("cnic", r["valid_format"] and r["formatted"] == "12345-1234567-1")
r = t.cnic_format_validate("123")
check("cnic invalid", r["valid_format"] is False)

r = t.csv_clean("name, city\n Ali , Lahore \nAli,Lahore\n\nSara,Karachi")
check("csv", r["rows_after"] == 3 and r["duplicate_rows_removed"] == 1 and r["empty_rows_removed"] == 1, r["cleaned_csv"])

text = ("Pakistan is a country in South Asia. Its capital is Islamabad. "
        "Urdu is the national language of Pakistan. Millions of people speak Urdu every day. "
        "The weather in Mansehra is cold in winter. Tea is popular across Pakistan.")
r = t.summarize_text(text, 2)
check("summarize", r["sentences_out"] == 2 and len(r["summary"]) > 20, r["summary"])

r = t.password_strength("password123")
check("password weak", r["strength"] in ("very weak", "weak", "fair"), r["strength"])
r = t.password_strength("Correct-Horse-Battery-Staple-9!")
check("password strong", r["score_out_of_7"] >= 6, str(r))

r = t.amount_in_words(1234567, "PKR")
check("amount words", "lakh" in r["in_words"].lower() and r["south_asian_grouping"] == "12,34,567", str(r))
r = t.amount_in_words(1500.50)
check("amount paisa", "paisa" in r["in_words"], r["in_words"])

r = t.hijri_convert("2026-12-29")
check("hijri", r["hijri"].startswith("1448-"), str(r))
back = t.hijri_convert(r["hijri"], "hijri_to_gregorian")
check("hijri roundtrip", back["gregorian"] == "2026-12-29", str(back))

print("ALL TESTS PASSED")
