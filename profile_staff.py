#!/usr/bin/env python3
"""
Лаб 14, Ажил 5а: staff.csv-ийн профайл — дүрэм бичихээс ӨМНӨ өгөгдлөө судлах.

Ажиллуулах:  python3 profile_staff.py staff.csv

Багана бүрээр: өвөрмөц утгын тоо, хоосон/зөвхөн зайтай утга, эхэнд/төгсгөлд зайтай утга,
ASCII биш ба кирилл биш үсэг агуулсан утга (homoglyph-ийг нүдээр биш кодоор илрүүлэх).
Өвөрмөц утга <= 15 бол бүгдийг давтамжтай нь хэвлэнэ (`cut -d, -f7 staff.csv | sort | uniq -c`-тэй адил).
"""
import csv
import sys
import unicodedata
from collections import Counter

CYRILLIC_NAME_COLS = ("lastname", "firstname", "unit_name", "job_title", "education")


def main(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"Файл: {path} — {len(rows)} өгөгдлийн мөр, {len(rows[0])} багана\n")
    print(f"{'Багана':<12}{'өвөрмөц':>9}{'хоосон':>8}{'зай ±':>7}{'латин үсэг':>12}")
    for col in rows[0]:
        vals = [r[col] for r in rows]
        empty = sum(1 for v in vals if v.strip() == "")
        padded = sum(1 for v in vals if v.strip() and v != v.strip())
        latin = sum(1 for v in vals if any("LATIN" in unicodedata.name(c, "") for c in v))
        print(f"{col:<12}{len(set(vals)):>9}{empty:>8}{padded:>7}{latin:>12}")

    for col in rows[0]:
        counts = Counter(r[col] for r in rows)
        if len(counts) <= 15:
            print(f"\n-- {col}: утга бүрийн давтамж")
            for v, k in sorted(counts.items(), key=lambda x: (-x[1], x[0])):
                print(f"  {k:5} {v!r}")

    print("\n-- Кирилл баганад латин үсэг орсон утгууд (мөр, багана, утга, тэмдэгт)")
    for n, r in enumerate(rows, start=2):
        for col in CYRILLIC_NAME_COLS:
            bad = sorted({c for c in r[col] if "LATIN" in unicodedata.name(c, "")})
            if bad:
                names = ", ".join(f"{c!r} {unicodedata.name(c)}" for c in bad)
                print(f"  Мөр {n}: {col}={r[col]!r} — {names}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 profile_staff.py staff.csv")
    main(sys.argv[1])
