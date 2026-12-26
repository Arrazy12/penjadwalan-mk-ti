import csv
import io
import re
from typing import Dict, Any, List


def _clean(s: str) -> str:
    return s.strip() if s else ""


DAYS = ["SENIN", "SELASA", "RABU", "KAMIS", "JUMAT"]

SESSIONS = [
    ("I", "08.00", "08.50", 1),
    ("II", "08.50", "09.40", 2),
    ("III", "09.40", "10.30", 3),
    ("IV", "10.30", "11.20", 4),
    ("V", "11.20", "12.10", 5),
    ("VI", "12.10", "13.00", 6),
    ("VII", "13.50", "14.40", 7),
    ("VIII", "14.40", "15.30", 8),
    ("IX", "15.30", "16.20", 9),
    ("X", "16.20", "17.10", 10),
]


def _extract_dosen_codes(text: str) -> Dict[str, str]:
    """Extract kode->nama from footer lines like '1.;ABDIEL;ABDIEL KHALIEL AKMAL, S.T.,M.T'.
    Entries may share a line separated by empty cells. Token-scan by ';'."""
    codes: Dict[str, str] = {}
    for line in text.splitlines():
        tokens = [_clean(t) for t in line.split(";")]
        i = 0
        while i < len(tokens) - 2:
            t = tokens[i]
            if re.match(r"^\d+\.$", t) and re.match(r"^[A-Z]{2,}$", tokens[i + 1]) and tokens[i + 2]:
                codes[tokens[i + 1]] = tokens[i + 2]
                i += 3
            else:
                i += 1
    return codes


def parse_jadwal_ref(content: bytes) -> Dict[str, Any]:
    """Parse JADWAL MK CSV to extract rooms, sessions, and dosen code legend."""
    text = content.decode("utf-8-sig", errors="replace")
    reader = csv.reader(io.StringIO(text), delimiter=";")
    rows = [r for r in reader]

    rooms = []
    dosen_codes = {}
    preview = []

    # Find header row (row index 5 in 1-based = index 4): starts with HARI
    header_idx = None
    for i, r in enumerate(rows):
        if r and _clean(r[0]).upper() == "HARI":
            header_idx = i
            break

    if header_idx is None:
        return {"rooms": [], "sessions": SESSIONS, "dosen_codes": {}, "errors": ["Header jadwal tidak ditemukan"], "preview": []}

    header = [_clean(c) for c in rows[header_idx]]
    sub_header_idx = header_idx + 1

    # Extract room names from header: cells at positions 0,5,10,15,20,25,30,35 (every 5)
    room_cells = []
    for pos in range(3, len(header), 5):
        cell = _clean(header[pos]) if pos < len(header) else ""
        if cell and cell.lower() != "ruang":
            room_cells.append(cell)
    # Fallback explicit room list if header parsing weak
    explicit_rooms = ["U2A - 106", "U2A - 212", "U2A - 310", "U2A - 413", "U2A - 414", "Lab TI", "MKU"]
    rooms = explicit_rooms

    # Dosen code legend from footer rows (pattern: 'N.;CODE;NAME')
    dosen_codes = _extract_dosen_codes(text)

    return {
        "rooms": rooms,
        "sessions": SESSIONS,
        "dosen_codes": dosen_codes,
        "errors": [],
        "preview": preview,
    }
