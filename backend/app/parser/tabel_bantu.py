import csv
import io
from typing import Dict, Any, List


def _clean(s: str) -> str:
    return s.strip() if s else ""


def parse_tabel_bantu(content: bytes) -> Dict[str, Any]:
    text = content.decode("utf-8-sig", errors="replace")
    reader = csv.reader(io.StringIO(text), delimiter=";")
    rows = [r for r in reader if any(c.strip() for c in r)]

    if not rows:
        return {"dosen": [], "errors": ["File kosong"], "preview": []}

    header = [_clean(c) for c in rows[0]]
    data_rows = rows[1:]

    dosen = []
    errors = []
    preview = []

    for idx, row in enumerate(data_rows, start=2):
        cells = [_clean(c) for c in row]
        while len(cells) < len(header):
            cells.append("")
        if not cells[0] and not cells[1]:
            continue
        no = cells[0]
        nama = cells[1] if len(cells) > 1 else ""
        jabatan = cells[2] if len(cells) > 2 else ""
        sks_3 = int(cells[3]) if len(cells) > 3 and cells[3].isdigit() else 0
        sks_2 = int(cells[4]) if len(cells) > 4 and cells[4].isdigit() else 0
        total_sks = int(cells[5]) if len(cells) > 5 and cells[5].isdigit() else (sks_3 + sks_2)

        kode = _derive_kode(nama)

        dosen.append({
            "kode_dosen": kode,
            "nama_dosen": nama,
            "jabatan_fungsional": jabatan,
            "sks_3": sks_3,
            "sks_2": sks_2,
            "total_sks": total_sks,
            "max_sks": 16,
        })
        preview.append({
            "no": no,
            "nama_dosen": nama,
            "jabatan": jabatan,
            "sks_3": sks_3,
            "sks_2": sks_2,
            "total_sks": total_sks,
        })

    # Edge case flag: dosen exceeding max 16 SKS
    for d in dosen:
        if d["total_sks"] > d["max_sks"]:
            errors.append(f"Dosen {d['nama_dosen']} melebihi batas maksimal 16 SKS (total {d['total_sks']})")

    return {"dosen": dosen, "errors": errors, "preview": preview}


def _derive_kode(nama: str) -> str:
    """Derive a short dosen code from name (first letters of each word)."""
    nama = nama.replace(".", " ").replace(",", " ")
    parts = [p for p in nama.split() if p]
    # Skip titles
    titles = {"Ir", "S", "ST", "MT", "M", "Si", "Sc", "Spd", "Msi", "Mpd", "Mie", "Mt", "IpM"}
    filtered = [p for p in parts if p.lower() not in {t.lower() for t in titles}]
    if not filtered:
        filtered = parts
    kode = "".join(p[0].upper() for p in filtered[:3])
    return kode or "DSN"
