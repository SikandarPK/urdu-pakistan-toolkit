"""Pure, dependency-free tools. No external API, no key, no data stored."""
import csv, io, math, re, unicodedata
from collections import Counter

# ---------- Urdu text cleaning ----------
_ARABIC_TO_URDU = str.maketrans({
    "ك": "ک", "ي": "ی", "ى": "ی", "ة": "ۃ", "ؤ": "ؤ",
    "ە": "ہ", "ھ": "ھ", "ٱ": "ا", "ٰ": "ا",
})
_DIACRITICS = re.compile(r"[\u064b-\u0652\u0670]")
_TATWEEL = "ـ"

def urdu_clean(text: str, remove_diacritics: bool = True) -> dict:
    if not isinstance(text, str) or not text.strip():
        return {"error": "text is required"}
    original = text
    t = unicodedata.normalize("NFC", text).translate(_ARABIC_TO_URDU)
    t = t.replace(_TATWEEL, "")
    if remove_diacritics:
        t = _DIACRITICS.sub("", t)
    # Urdu punctuation spacing: no space before ، ۔ ؟ ! ؛ :
    t = re.sub(r"\s+([،۔؟!؛:])", r"\1", t)
    t = re.sub(r"([،؛:])(?=\S)", r"\1 ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t).strip()
    # digits to Urdu digits option kept in stats only
    return {"cleaned": t, "changed": t != original,
            "characters_before": len(original), "characters_after": len(t),
            "words": len(t.split())}

# ---------- Roman Urdu -> Urdu script (dictionary + rules) ----------
_WORDS = {
 "aap":"آپ","mein":"میں","main":"میں","hai":"ہے","hain":"ہیں","ho":"ہو","tha":"تھا","thi":"تھی","the":"تھے",
 "aur":"اور","ya":"یا","lekin":"لیکن","magar":"مگر","kyun":"کیوں","kya":"کیا","kab":"کب","kahan":"کہاں","kaise":"کیسے",
 "yeh":"یہ","ye":"یہ","woh":"وہ","wo":"وہ","is":"اس","us":"اس","mera":"میرا","meri":"میری","mere":"میرے",
 "aapka":"آپ کا","aapki":"آپ کی","hamara":"ہمارا","hum":"ہم","tum":"تم","mujhe":"مجھے","aapko":"آپ کو",
 "nahi":"نہیں","nahin":"نہیں","bhi":"بھی","toh":"تو","to":"تو","se":"سے","ko":"کو","ka":"کا","ki":"کی","ke":"کے",
 "par":"پر","pe":"پر","tak":"تک","baad":"بعد","pehle":"پہلے","abhi":"ابھی","aaj":"آج","kal":"کل","roz":"روز",
 "kaam":"کام","paisa":"پیسہ","paise":"پیسے","ghar":"گھر","school":"اسکول","bacha":"بچہ","bachay":"بچے",
 "aadmi":"آدمی","aurat":"عورت","dost":"دوست","bhai":"بھائی","behen":"بہن","maa":"ماں","baap":"باپ",
 "acha":"اچھا","achha":"اچھا","bohat":"بہت","bahut":"بہت","zyada":"زیادہ","kam":"کم","bara":"بڑا","chota":"چھوٹا",
 "naya":"نیا","purana":"پرانا","sahi":"صحیح","galat":"غلط","asli":"اصلی","sacha":"سچا","jhoota":"جھوٹا",
 "karna":"کرنا","karo":"کرو","karta":"کرتا","karti":"کرتی","karte":"کرتے","kiya":"کیا","kar":"کر",
 "hona":"ہونا","hoga":"ہوگا","hogi":"ہوگی","jana":"جانا","jao":"جاؤ","aana":"آنا","aao":"آؤ","aaya":"آیا",
 "dena":"دینا","lena":"لینا","dekhna":"دیکھنا","sunna":"سننا","bolna":"بولنا","likhna":"لکھنا","parhna":"پڑھنا",
 "samajh":"سمجھ","shukriya":"شکریہ","meharbani":"مہربانی","salam":"سلام","assalam":"السلام","walaikum":"وعلیکم",
 "pakistan":"پاکستان","urdu":"اردو","english":"انگریزی","mohabbat":"محبت","zindagi":"زندگی","waqt":"وقت",
 "din":"دن","raat":"رات","subah":"صبح","shaam":"شام","saal":"سال","mahina":"مہینہ","hafta":"ہفتہ",
 "khaana":"کھانا","paani":"پانی","chai":"چائے","roti":"روٹی","bazaar":"بازار","sheher":"شہر","gaon":"گاؤں",
 "kitab":"کتاب","mobile":"موبائل","computer":"کمپیوٹر","video":"ویڈیو","tasveer":"تصویر","kahani":"کہانی",
 "madad":"مدد","masla":"مسئلہ","jawab":"جواب","sawal":"سوال","baat":"بات","khabar":"خبر","tareeqa":"طریقہ",
 "mushkil":"مشکل","aasan":"آسان","zaroor":"ضرور","shayad":"شاید","bilkul":"بالکل","sirf":"صرف","har":"ہر",
 "sab":"سب","koi":"کوئی","kuch":"کچھ","jab":"جب","tab":"تب","agar":"اگر","phir":"پھر","warna":"ورنہ",
 "chahiye":"چاہیے","sakta":"سکتا","sakti":"سکتی","sakte":"سکتے","wala":"والا","wali":"والی","wale":"والے",
 "bana":"بنا","banao":"بناؤ","banaya":"بنایا","rakho":"رکھو","rakhna":"رکھنا","bhejo":"بھیجو","bhejna":"بھیجنا",
 "online":"آن لائن","free":"مفت","muft":"مفت","kamai":"کمائی","rozgar":"روزگار","naukri":"نوکری",
 "naam":"نام","shehar":"شہر","mulk":"ملک","log":"لوگ","insan":"انسان","dil":"دل","aankh":"آنکھ",
 "khush":"خوش","khushi":"خوشی","gham":"غم","umeed":"امید","sabr":"صبر","shukar":"شکر","dua":"دعا",
 "mehnat":"محنت","kamyabi":"کامیابی","kamyab":"کامیاب","muqaddar":"مقدر","qismat":"قسمت","naseeb":"نصیب",
}
_DIGRAPHS = [("chh","چھ"),("kh","کھ"),("gh","گھ"),("jh","جھ"),("th","تھ"),("dh","دھ"),("bh","بھ"),("ph","پھ"),("sh","ش"),("ch","چ"),("zh","ژ")]
_LETTERS = {"a":"ا","b":"ب","c":"ک","d":"د","e":"ے","f":"ف","g":"گ","h":"ہ","i":"ی","j":"ج","k":"ک","l":"ل","m":"م","n":"ن","o":"و","p":"پ","q":"ق","r":"ر","s":"س","t":"ٹ","u":"و","v":"و","w":"و","x":"کس","y":"ی","z":"ز"}

def _roman_word(w: str) -> str:
    lw = w.lower()
    if lw in _WORDS:
        return _WORDS[lw]
    out, i = "", 0
    # word-initial vowel needs alif carrier handled by letter map (a->ا, e->ے, i->ی, o/u->و)
    while i < len(lw):
        matched = False
        for dg, ur in _DIGRAPHS:
            if lw.startswith(dg, i):
                out += ur; i += len(dg); matched = True; break
        if matched:
            continue
        ch = lw[i]
        if lw.startswith("aa", i): out += "آ"; i += 2; continue
        if lw.startswith("ee", i): out += "ی"; i += 2; continue
        if lw.startswith("oo", i): out += "و"; i += 2; continue
        if lw.startswith("ai", i): out += "ے"; i += 2; continue
        if lw.startswith("au", i): out += "و"; i += 2; continue
        out += _LETTERS.get(ch, ch); i += 1
    return out

def roman_urdu_to_urdu(text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        return {"error": "text is required"}
    parts = re.split(r"(\s+|[.,!?;:])", text.strip())
    known = total = 0
    out = []
    for p in parts:
        if re.fullmatch(r"[A-Za-z']+", p or ""):
            total += 1
            if p.lower() in _WORDS: known += 1
            out.append(_roman_word(p))
        elif p == ".": out.append("۔")
        elif p == ",": out.append("،")
        elif p == "?": out.append("؟")
        else: out.append(p)
    return {"urdu": "".join(out), "words": total,
            "dictionary_words": known,
            "note": "Dictionary + rule based conversion. Common words are exact; names and rare words are phonetic approximations — review before publishing."}

# ---------- Pakistan phone / CNIC format validation (format only) ----------
def pk_phone_validate(phone: str) -> dict:
    if not isinstance(phone, str) or not phone.strip():
        return {"error": "phone is required"}
    raw = phone.strip()
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("0092"): digits = digits[2:]
    if digits.startswith("92") and len(digits) == 12:
        national = "0" + digits[2:]
    elif digits.startswith("0") and len(digits) == 11:
        national = digits
    elif len(digits) == 10 and digits.startswith("3"):
        national = "0" + digits
    else:
        return {"valid_format": False, "input": raw,
                "reason": "Expected Pakistani mobile: 03XX-XXXXXXX, +92 3XX XXXXXXX, or 0092 form."}
    if not re.fullmatch(r"03\d{9}", national):
        return {"valid_format": False, "input": raw,
                "reason": "Mobile numbers start 03 and have 11 digits nationally."}
    prefix = national[:4]
    networks = {"030": "Mobilink/Jazz range", "031": "Zong range", "032": "Warid/Jazz range",
                "033": "Ufone range", "034": "Telenor range", "035": "SCO range"}
    return {"valid_format": True, "national_format": f"{national[:4]}-{national[4:]}",
            "international_format": "+92" + national[1:],
            "prefix_range_note": networks.get(prefix[:3], "Unknown prefix range") +
            " (original allocation only; number portability means current network may differ)",
            "note": "Format check only. Does not prove the number exists or belongs to anyone."}

def cnic_format_validate(cnic: str) -> dict:
    if not isinstance(cnic, str) or not cnic.strip():
        return {"error": "cnic is required"}
    digits = re.sub(r"\D", "", cnic)
    if len(digits) != 13:
        return {"valid_format": False, "digits_found": len(digits),
                "reason": "CNIC format is 13 digits: XXXXX-XXXXXXX-X."}
    formatted = f"{digits[:5]}-{digits[5:12]}-{digits[12]}"
    gender_digit = int(digits[12])
    return {"valid_format": True, "formatted": formatted,
            "last_digit_parity": "odd" if gender_digit % 2 else "even",
            "note": "Format check only, nothing stored. Does not verify identity or that the card exists. Do not share real CNIC numbers with AI tools."}

# ---------- CSV cleaner ----------
def csv_clean(csv_text: str, remove_duplicates: bool = True, trim_cells: bool = True) -> dict:
    if not isinstance(csv_text, str) or not csv_text.strip():
        return {"error": "csv_text is required"}
    try:
        rows = list(csv.reader(io.StringIO(csv_text)))
    except Exception as e:
        return {"error": f"Could not parse CSV: {e}"}
    if not rows:
        return {"error": "No rows found"}
    width = max(len(r) for r in rows)
    cleaned, seen, dupes, empty = [], set(), 0, 0
    for r in rows:
        cells = [(c.strip() if trim_cells else c) for c in r] + [""] * (width - len(r))
        if all(not c for c in cells):
            empty += 1; continue
        key = tuple(cells)
        if remove_duplicates and key in seen:
            dupes += 1; continue
        seen.add(key); cleaned.append(cells)
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(cleaned)
    return {"cleaned_csv": buf.getvalue(), "rows_before": len(rows), "rows_after": len(cleaned),
            "columns": width, "duplicate_rows_removed": dupes, "empty_rows_removed": empty,
            "header": cleaned[0] if cleaned else []}

# ---------- Extractive summarizer ----------
_STOP = set("the a an and or but if then else of at by for with about into through after over between out against during without before under around among is are was were be been being have has had do does did will would shall should can could may might must i you he she it we they this that these those am an as to in on".split())
def summarize_text(text: str, max_sentences: int = 3) -> dict:
    if not isinstance(text, str) or len(text.strip()) < 80:
        return {"error": "Provide at least a paragraph (80+ characters) to summarize."}
    max_sentences = max(1, min(int(max_sentences or 3), 10))
    sentences = [s.strip() for s in re.split(r"(?<=[.!?۔؟])\s+", text.strip()) if len(s.strip()) > 20]
    if len(sentences) <= max_sentences:
        return {"summary": " ".join(sentences), "sentences_in": len(sentences),
                "sentences_out": len(sentences), "method": "extractive (original sentences, nothing invented)"}
    freq = Counter(w for w in re.findall(r"[a-zA-Z\u0600-\u06FF]+", text.lower()) if w not in _STOP and len(w) > 2)
    def score(s):
        words = [w for w in re.findall(r"[a-zA-Z\u0600-\u06FF]+", s.lower()) if w not in _STOP]
        return sum(freq[w] for w in words) / math.sqrt(max(len(words), 1))
    ranked = sorted(range(len(sentences)), key=lambda i: score(sentences[i]), reverse=True)[:max_sentences]
    chosen = [sentences[i] for i in sorted(ranked)]
    return {"summary": " ".join(chosen), "sentences_in": len(sentences),
            "sentences_out": len(chosen), "method": "extractive (original sentences, nothing invented)"}

# ---------- Password strength ----------
def password_strength(password: str) -> dict:
    if not isinstance(password, str) or not password:
        return {"error": "password is required"}
    checks = {
        "at_least_12_chars": len(password) >= 12,
        "lowercase": bool(re.search(r"[a-z]", password)),
        "uppercase": bool(re.search(r"[A-Z]", password)),
        "digit": bool(re.search(r"\d", password)),
        "symbol": bool(re.search(r"[^A-Za-z0-9]", password)),
        "no_common_pattern": not re.search(r"(123|abc|password|qwerty|111|000)", password.lower()),
        "no_repeated_run": not re.search(r"(.)\1\1", password),
    }
    pool = (26 if checks["lowercase"] else 0) + (26 if checks["uppercase"] else 0) + \
           (10 if checks["digit"] else 0) + (32 if checks["symbol"] else 0)
    entropy = round(len(password) * math.log2(pool), 1) if pool else 0
    score = sum(checks.values())
    label = ["very weak","very weak","weak","fair","good","strong","strong","excellent"][score]
    tips = []
    if not checks["at_least_12_chars"]: tips.append("Use at least 12 characters — a passphrase of 4+ random words is best.")
    if not checks["symbol"]: tips.append("Add a symbol.")
    if not checks["no_common_pattern"]: tips.append("Avoid common patterns like 123, abc or 'password'.")
    if not checks["no_repeated_run"]: tips.append("Avoid repeating the same character 3+ times.")
    return {"strength": label, "score_out_of_7": score, "length": len(password),
            "estimated_entropy_bits": entropy, "checks": checks, "tips": tips,
            "note": "Checked locally by rules only; the password is not stored or sent anywhere by this tool. Never share real passwords."}

# ---------- South Asian number words (lakh/crore) ----------
_ONES = ["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"]
_TENS = ["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]
def _below100(n):
    return _ONES[n] if n < 20 else _TENS[n//10] + (("-" + _ONES[n%10]) if n % 10 else "")
def _below1000(n):
    return (_ONES[n//100] + " hundred" + ((" " + _below100(n%100)) if n % 100 else "")) if n >= 100 else _below100(n)
def amount_in_words(amount: float, currency: str = "PKR") -> dict:
    try:
        value = float(amount)
    except (TypeError, ValueError):
        return {"error": "amount must be a number"}
    if value < 0 or value > 999_999_999_999:
        return {"error": "amount must be between 0 and 999,999,999,999"}
    whole = int(value); paisa = round((value - whole) * 100)
    if paisa == 100: whole += 1; paisa = 0
    if whole == 0:
        words = "zero"
    else:
        parts = []
        for scale, name in [(10**9, "arab"), (10**7, "crore"), (10**5, "lakh"), (10**3, "thousand")]:
            if whole >= scale:
                parts.append(_below1000(whole // scale) + " " + name); whole %= scale
        if whole: parts.append(_below1000(whole))
        words = " ".join(parts)
    cur = {"PKR": "rupees", "INR": "rupees", "BDT": "taka", "USD": "dollars"}.get(str(currency).upper(), str(currency).upper())
    result = f"{words} {cur}"
    if paisa: result += f" and {_below100(paisa)} paisa"
    # South Asian digit grouping e.g. 12,34,567
    s = str(int(value)); grouped = s
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]; groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:]); head = head[:-2]
        if head: groups.insert(0, head)
        grouped = ",".join(groups + [tail])
    return {"amount": value, "currency": str(currency).upper(),
            "south_asian_grouping": grouped, "in_words": result.capitalize() + " only",
            "system": "lakh/crore (Pakistan/India/Bangladesh)"}

# ---------- Tabular Hijri <-> Gregorian ----------
def _gregorian_to_jd(y, m, d):
    a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3
    return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045
def _jd_to_gregorian(jd):
    a = jd + 32044; b = (4 * a + 3) // 146097; c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461; e = c - (1461 * d) // 4; m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1; month = m + 3 - 12 * (m // 10); year = 100 * b + d - 4800 + m // 10
    return year, month, day
_ISLAMIC_EPOCH = 1948440  # 1 Muharram 1 AH (civil/tabular)
def _islamic_to_jd(y, m, d):
    return d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 + math.floor((3 + 11 * y) / 30) + _ISLAMIC_EPOCH - 1
_HIJRI_MONTHS = ["Muharram","Safar","Rabi al-awwal","Rabi al-thani","Jumada al-awwal","Jumada al-thani","Rajab","Shaban","Ramadan","Shawwal","Dhu al-Qadah","Dhu al-Hijjah"]
def hijri_convert(date: str, direction: str = "gregorian_to_hijri") -> dict:
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", str(date).strip())
    if not m:
        return {"error": "date must be YYYY-MM-DD"}
    y, mo, d = map(int, m.groups())
    if direction == "gregorian_to_hijri":
        jd = _gregorian_to_jd(y, mo, d)
        hy = math.floor((30 * (jd - _ISLAMIC_EPOCH)) / 10631) + 1
        hm = min(12, math.ceil((jd - (29 + _islamic_to_jd(hy, 1, 1))) / 29.5) + 1)
        hd = jd - _islamic_to_jd(hy, hm, 1) + 1
        return {"gregorian": f"{y:04d}-{mo:02d}-{d:02d}",
                "hijri": f"{hy:04d}-{hm:02d}-{hd:02d}",
                "hijri_long": f"{hd} {_HIJRI_MONTHS[hm-1]} {hy} AH",
                "note": "Tabular (arithmetic) Islamic calendar. Moon-sighting dates in Pakistan may differ by one day."}
    elif direction == "hijri_to_gregorian":
        if not (1 <= mo <= 12 and 1 <= d <= 30):
            return {"error": "Hijri month 1-12, day 1-30"}
        gy, gm, gd = _jd_to_gregorian(_islamic_to_jd(y, mo, d))
        return {"hijri": f"{y:04d}-{mo:02d}-{d:02d}",
                "hijri_long": f"{d} {_HIJRI_MONTHS[mo-1]} {y} AH",
                "gregorian": f"{gy:04d}-{gm:02d}-{gd:02d}",
                "note": "Tabular (arithmetic) Islamic calendar. Moon-sighting dates in Pakistan may differ by one day."}
    return {"error": "direction must be gregorian_to_hijri or hijri_to_gregorian"}
