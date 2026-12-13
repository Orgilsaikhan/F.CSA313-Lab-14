#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)
# Толь: «2 жилээс илүү шинэчлэгдээгүй бол (< 2024-09-01) хуучирсан»
STALE_BEFORE = date(AS_OF.year - 2, AS_OF.month, AS_OF.day)

REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name", "job_title",
            "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш", "Мэргэжилтэн",
              "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч", "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}

# Нүдэнд кирилл мэт харагддаг латин үсэг (homoglyph) → кирилл. 'v' ↔ 'ү' (толь: «байхгүй»
# заримдаа буруу үсгээр бичигддэг). Зөвхөн ХАРЬЦУУЛАХАД (U2, орлуулагч утга) хэрэглэнэ —
# K1 дүрэм латин үсгийг өөрийг нь зөрчил гэж барина.
_HOMOGLYPHS = str.maketrans({"a": "а", "c": "с", "e": "е", "k": "к", "o": "о", "p": "р",
                             "x": "х", "y": "у", "v": "ү"})
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

STAFF_ID_RE = re.compile(r"S[0-9]{5}")
EMAIL_SPLIT_RE = re.compile(r"[,;\s]+")
EMAIL_RE = re.compile(r"[^@\s,;]+@[^@\s.,;]+(?:\.[^@\s.,;]+)+")   # локал@домэйн.tld
PHONE_RE = re.compile(r"[0-9]{4}")
ROOM_RE = re.compile(r"[0-9]{3}[а-яёөү]?")                       # 3 орон + 1 кирилл жижиг үсэг
DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
NOT_NAME_CHAR_RE = re.compile(r"[^А-ЯЁӨҮа-яёөү\- ]")              # зай-г K2 тусад нь шалгана


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


def normalize(value):
    """Харьцуулах түлхүүр: зай шахаж, жижиг үсэг болгож, латин homoglyph-ийг кирилл болгоно."""
    return " ".join(value.split()).lower().translate(_HOMOGLYPHS)


def is_placeholder(value):
    """Толь «Дутуу утгын тухай»: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' (буруу үсэгтэй ч)."""
    return normalize(value) in PLACEHOLDERS


def present(value):
    """Утга байна уу — Validity/Consistency/Accuracy-г зөвхөн утга байгаа үед шалгана."""
    return not is_placeholder(value)


def parse_date(value):
    """'YYYY-MM-DD' бөгөөд бодит огноо бол date, эс бөгөөс None."""
    if not DATE_RE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def _chars(bad):
    return ", ".join(f"{c!r} {unicodedata.name(c, '?')}" for c in sorted(set(bad)))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1 — бүх талбараараа өмнөх мөртэй ижил (доод хуулбар).
    U2 — нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр). Нэрийг normalize()-оор
    харьцуулна: зай/homoglyph-ийн ялгаа нь «өөр хүн» биш (тэр нь K1/K2)."""
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    owner = {}
    for n, r in rows:
        sid = r["staff_id"]
        if not present(sid):
            continue
        person = (normalize(r["lastname"]), normalize(r["firstname"]))
        if sid not in owner:
            owner[sid] = (n, person)
        elif owner[sid][1] != person:
            first_n = owner[sid][0]
            found.append((n, f"U2 {sid} мөр {first_n}-д өөр хүнд олгогдсон "
                             f"({r['lastname']} {r['firstname']} ≠ мөр {first_n})"))
    return sorted(found)


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1 — заавал талбарт утгагүй/орлуулагч утга.
    C2 — заавал биш талбарт (ext_phone, room) орлуулагч утга; жинхэнэ хоосон '' зөвшөөрнө."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} утгагүй ({r[f]!r})"))
        for f in OPTIONAL:
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга ({r[f]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/муж — зөвхөн утга байгаа үед (орлуулагч нь C1/C2-т аль хэдийн тоологдсон).
    V1 staff_id, V2 нэг нүдэнд олон email, V3 email формат, V4 ext_phone, V5 room,
    V6 огнооны формат/бодит огноо, V7 hire_date as-of-оос хойш."""
    found = []
    for n, r in rows:
        if present(r["staff_id"]) and not STAFF_ID_RE.fullmatch(r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))
        email = r["email"]
        if present(email):
            parts = [p for p in EMAIL_SPLIT_RE.split(email.strip()) if p]
            if len(parts) > 1:
                found.append((n, f"V2 нэг нүдэнд {len(parts)} email ({email!r})"))
            elif not EMAIL_RE.fullmatch(email):
                found.append((n, f"V3 email формат ({email!r})"))
        if present(r["ext_phone"]) and not PHONE_RE.fullmatch(r["ext_phone"]):
            found.append((n, f"V4 ext_phone 4 орон биш ({r['ext_phone']!r})"))
        if present(r["room"]) and not ROOM_RE.fullmatch(r["room"]):
            found.append((n, f"V5 room формат ({r['room']!r})"))
        for f in ("hire_date", "updated_at"):
            if present(r[f]) and parse_date(r[f]) is None:
                found.append((n, f"V6 {f} YYYY-MM-DD бодит огноо биш ({r[f]!r})"))
        hired = parse_date(r["hire_date"])
        if hired and hired > AS_OF:
            found.append((n, f"V7 hire_date {r['hire_date']} > as-of {AS_OF}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """Нэг зүйл нэг л янзаар бичигдсэн үү (бичиг үсэг, ангилал, зай):
    K1 нэрэнд кирилл биш тэмдэгт (латин homoglyph г.м), K2 нэрэнд илүү зай,
    K3 job_title хяналттай жагсаалтаас гадуур, K4 education яг 3 утгын нэг биш.
    (Код 'K' — 'C' нь Completeness-д.)"""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if not present(v):
                continue
            bad = NOT_NAME_CHAR_RE.findall(v)
            if bad:
                found.append((n, f"K1 {f} кирилл биш тэмдэгт: {_chars(bad)} ({v!r})"))
            if v != v.strip() or "  " in v:
                found.append((n, f"K2 {f} илүү зай ({v!r})"))
        if present(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K3 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
        if present(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K4 education яг 'Бакалавр/Магистр/Доктор' биш ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 — unit_id units.csv-д байхгүй. A2 — unit_name нь units.csv[unit_id]-тэй ЯГ таарахгүй."""
    found = []
    for n, r in rows:
        uid, uname = r["unit_id"], r["unit_name"]
        if not present(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} units.csv-д байхгүй"))
        elif present(uname) and uname != units[uid]:
            found.append((n, f"A2 unit_name {uname!r} ≠ units.csv[{uid}] {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 — updated_at < 2024-09-01 (as-of-оос 2 жилээс илүү). Зааг 2024-09-01 нь хуучраагүй."""
    found = []
    for n, r in rows:
        updated = parse_date(r["updated_at"])
        if updated and updated < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} < {STALE_BEFORE}"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд.
    Нийтлэгдэх файлын утгаар (засваргүй) тоолно — бохир бичлэг ч өвөрмөц хослол үүсгэнэ."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
