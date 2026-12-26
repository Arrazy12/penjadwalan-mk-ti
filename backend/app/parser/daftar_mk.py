import csv
import io
import re
from typing import List, Dict, Any, Tuple

DELIMITER = ";"


def _clean(s: str) -> str:
    return s.strip() if s else ""


def _split_sks(sks_raw: str) -> Tuple[int, int]:
    """'2+1' -> (2, 1); '3' -> (3, 0); '' -> (0, 0)"""
    sks_raw = _clean(sks_raw)
    if not sks_raw:
        return 0, 0
    if "+" in sks_raw:
        parts = sks_raw.split("+")
        return int(parts[0].strip()), int(parts[1].strip())
    try:
        return int(sks_raw), 0
    except ValueError:
        return 0, 0


def _dosen_names(cell: str) -> List[str]:
    """Each KELAS cell holds a single dosen name (titles may contain commas).
    Return the trimmed cell as one name, or empty list if blank."""
    cell = _clean(cell)
    return [cell] if cell else []


def parse_daftar_mk(content: bytes) -> Dict[str, Any]:
    text = content.decode("utf-8-sig", errors="replace")
    reader = csv.reader(io.StringIO(text), delimiter=DELIMITER)
    rows = [r for r in reader if any(c.strip() for c in r)]

    if not rows:
        return {"mata_kuliah": [], "errors": ["File kosong"], "preview": []}

    header = [_clean(c) for c in rows[0]]
    data_rows = rows[1:]

    mata_kuliah = []
    errors = []
    current_semester = None
    preview = []
    used_codes = set()

    for idx, row in enumerate(data_rows, start=2):
        cells = [_clean(c) for c in row]
        # Pad to header length
        while len(cells) < len(header):
            cells.append("")

        semester_raw = cells[0] if len(cells) > 0 else ""
        nama_mk = cells[1] if len(cells) > 1 else ""
        sks_raw = cells[2] if len(cells) > 2 else ""
        kelas_cells = cells[3:6] if len(cells) > 6 else cells[3:]

        if semester_raw:
            current_semester = semester_raw
        if not current_semester:
            errors.append(f"Baris {idx}: semester tidak diketahui dan tidak ada referensi sebelumnya")
            continue
        if not nama_mk:
            continue

        sks_teori, sks_praktikum = _split_sks(sks_raw)
        is_praktikum = sks_praktikum > 0

        # Derive kode MK from name (first letters uppercased, no spaces)
        kode_mk = re.sub(r"[^A-Za-z0-9]", "", nama_mk).upper()[:8] or "MK"
        # Different names can share the same 8-character prefix; keep codes unique.
        base, n = kode_mk, 2
        while kode_mk in used_codes:
            kode_mk = f"{base}{n}"
            n += 1
        used_codes.add(kode_mk)

        mk = {
            "kode_mk": kode_mk,
            "nama_mk": nama_mk,
            "sks_teori": sks_teori,
            "sks_praktikum": sks_praktikum,
            "semester": current_semester,
            "is_praktikum": is_praktikum,
            "kelas": [],
        }
        for idx, kc in enumerate(kelas_cells):
            letter = "ABC"[idx] if idx < 3 else "A"
            for nama_dosen in _dosen_names(kc):
                mk["kelas"].append({"nama_dosen": nama_dosen, "kelas": letter})

        mata_kuliah.append(mk)
        preview.append({
            "semester": current_semester,
            "mata_kuliah": nama_mk,
            "sks": sks_raw,
            "sks_teori": sks_teori,
            "sks_praktikum": sks_praktikum,
            "kelas": "; ".join(kc for kc in kelas_cells if kc),
        })

    return {"mata_kuliah": mata_kuliah, "errors": errors, "preview": preview}
