import re
import hashlib
import io
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Optional

MONTHS = {
    'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
    'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
}

HSBC_SKIP_KEYWORDS = {
    "statement of account",
    "account number",
    "account name",
    "account type",
    "ifsc code",
    "micr code",
    "opening balance",
    "closing balance",
    "continued on next page",
}

_DATE_RE = re.compile(r'^(\d{2}[A-Za-z]{3}\d{4})')
_AMOUNT_PAIR_RE = re.compile(r'([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s*$')
_AMOUNT_SINGLE_RE = re.compile(r'([\d,]+\.\d{2})\s*$')
_DATE_LINE_RE = re.compile(
    r'^(\d{2}/\d{2}/\d{4})\s+(.+?)\s+([\d,]+\.\d{2})\s+([\d,]+\.\d{2})\s*$'
)


def parse_amount(s: str) -> Optional[Decimal]:
    if not s:
        return None
    cleaned = re.sub(r'[,\s]', '', s)
    try:
        return Decimal(cleaned)
    except InvalidOperation:
        return None


def parse_date(s: str) -> Optional[date]:
    s = s.strip()
    # DDMMMYYYY  e.g. "04Feb2026"
    m = re.match(r'^(\d{2})([A-Za-z]{3})(\d{4})$', s)
    if m:
        day, mon_str, year = int(m.group(1)), m.group(2).lower(), int(m.group(3))
        mon = MONTHS.get(mon_str)
        if mon:
            try:
                return date(year, mon, day)
            except ValueError:
                return None
    # DD/MM/YYYY
    m = re.match(r'^(\d{2})/(\d{2})/(\d{4})$', s)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    return None


def compute_hash(txn: dict) -> str:
    key = (
        f"{txn['date'].isoformat()}"
        f"|{txn['amount']}"
        f"|{txn['type']}"
        f"|{txn['description']}"
        f"|{txn.get('balance', '')}"
    )
    return hashlib.sha256(key.encode()).hexdigest()


def _should_skip(line: str) -> bool:
    lower = line.lower()
    return any(kw in lower for kw in HSBC_SKIP_KEYWORDS)


def parse_hsbc_text(text: str) -> list[dict]:
    """
    Parse HSBC composite statement text.
    Date pattern: DDMMMYYYY at start of line (e.g. "04Feb2026").
    Two trailing decimals on a transaction line are (amount, balance).
    Type inferred from balance change vs previous balance.
    """
    lines = [l.rstrip() for l in text.split('\n')]
    transactions = []
    prev_balance: Optional[Decimal] = None
    i = 0

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if not stripped or _should_skip(stripped):
            i += 1
            continue

        date_match = _DATE_RE.match(stripped)
        if not date_match:
            i += 1
            continue

        date_str = date_match.group(1)
        txn_date = parse_date(date_str)
        if not txn_date:
            i += 1
            continue

        rest = stripped[len(date_str):].strip()

        desc_parts = []
        amount: Optional[Decimal] = None
        balance: Optional[Decimal] = None

        pair = _AMOUNT_PAIR_RE.search(rest)
        if pair:
            amount = parse_amount(pair.group(1))
            balance = parse_amount(pair.group(2))
            desc_text = rest[:pair.start()].strip()
            if desc_text:
                desc_parts.append(desc_text)
        else:
            single = _AMOUNT_SINGLE_RE.search(rest)
            if single:
                balance = parse_amount(single.group(1))
                desc_text = rest[:single.start()].strip()
                if desc_text:
                    desc_parts.append(desc_text)
            else:
                if rest:
                    desc_parts.append(rest)
                j = i + 1
                while j < len(lines):
                    next_line = lines[j].strip()
                    if not next_line or _DATE_RE.match(next_line):
                        break
                    if _should_skip(next_line):
                        j += 1
                        continue
                    pair = _AMOUNT_PAIR_RE.search(next_line)
                    if pair:
                        amount = parse_amount(pair.group(1))
                        balance = parse_amount(pair.group(2))
                        desc_text = next_line[:pair.start()].strip()
                        if desc_text:
                            desc_parts.append(desc_text)
                        i = j
                        break
                    else:
                        desc_parts.append(next_line)
                    j += 1

        if balance is None:
            i += 1
            continue

        description = " ".join(p for p in desc_parts if p).strip()
        if not description:
            description = "UNKNOWN"

        if prev_balance is not None:
            delta = balance - prev_balance
            if amount is None:
                amount = abs(delta)
            txn_type = "C" if delta > 0 else "D"
        else:
            txn_type = "D" if amount else "C"
            if amount is None:
                amount = Decimal("0")

        prev_balance = balance

        txn = {
            "date": txn_date,
            "description": description,
            "amount": amount,
            "type": txn_type,
            "balance": balance,
        }
        txn["hash"] = compute_hash(txn)
        transactions.append(txn)
        i += 1

    return transactions


def parse_generic_pdf_text(text: str) -> list[dict]:
    """
    Fallback for generic bank PDFs.
    Expects lines: DD/MM/YYYY  description  amount  balance
    """
    transactions = []
    prev_balance: Optional[Decimal] = None

    for line in text.split('\n'):
        m = _DATE_LINE_RE.match(line.strip())
        if not m:
            continue
        txn_date = parse_date(m.group(1))
        if not txn_date:
            continue

        description = m.group(2).strip()
        amount = parse_amount(m.group(3))
        balance = parse_amount(m.group(4))

        if not all([txn_date, amount, balance]):
            continue

        if prev_balance is None:
            txn_type = "D"  # no prior balance context; default to debit
        else:
            txn_type = "C" if balance > prev_balance else "D"
        prev_balance = balance

        txn = {
            "date": txn_date,
            "description": description,
            "amount": amount,
            "type": txn_type,
            "balance": balance,
        }
        txn["hash"] = compute_hash(txn)
        transactions.append(txn)

    return transactions


def parse_pdf(file_bytes: bytes, password: str = "") -> list[dict]:
    """Main entry point. Try HSBC parser first, fall back to generic."""
    import pdfplumber

    with pdfplumber.open(io.BytesIO(file_bytes), password=password or None) as pdf:
        pages = []
        for page in pdf.pages:
            text = page.extract_text(layout=True) or ""
            pages.append(text)
    full_text = "\n".join(pages)

    transactions = parse_hsbc_text(full_text)
    if not transactions:
        transactions = parse_generic_pdf_text(full_text)

    return transactions
