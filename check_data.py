#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн (users.csv) чанарын шалгалт.
AI ашиглаагүй — өөрөө бичсэн.

Ажиллуулах:  python3 check_data.py users.csv [хүлээгдэж_буй_мөрийн_тоо=20]

Шалгалтууд (асуудал бүрийг "Мөр N: ..." хэлбэрээр хэвлэнэ, толгой мөр = 1):
  R  мөрийн тоо        — өгөгдлийн мөр яг N (анхдагч 20) байх ёстой
  H  толгой / багана   — толгой нь name,email,age,country,role; мөр бүр 5 баганатай
  E  хоосон талбар     — хоосон эсвэл зөвхөн зайтай утга
  F  и-мэйлийн формат  — local@domain.tld (нэг '@', зайгүй, домэйнд '.', tld >= 2 үсэг)
  D  и-мэйлийн давхардал — том/жижиг үсэг ялгахгүй (User@x.com == user@x.com)
  A  насны муж         — бүхэл тоо, 0 < age < 120
  P  PII эрсдэл (нэмэлт) — и-мэйлийн домэйн RFC 2606/6761-ийн нөөц домэйн биш
                          (example.com/.net/.org, *.example, *.test, *.invalid, *.localhost)
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
RESERVED = ("example.com", "example.net", "example.org")
RESERVED_TLD = (".example", ".test", ".invalid", ".localhost")


def is_reserved_domain(domain):
    d = domain.lower()
    return d in RESERVED or d.endswith(tuple("." + r for r in RESERVED)) or d.endswith(RESERVED_TLD)


def check(path, expected_rows=20):
    """Асуудлуудыг [(мөрийн_дугаар эсвэл None, код, тайлбар), ...] болгож буцаана."""
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        records = list(enumerate(reader, start=2))

    if header != COLUMNS:
        problems.append((1, "H", f"толгой {header} ≠ {COLUMNS}"))

    if len(records) != expected_rows:
        problems.append((None, "R", f"өгөгдлийн мөр {len(records)}, хүлээгдэж буй {expected_rows}"))

    emails = defaultdict(list)
    for n, rec in records:
        if len(rec) != len(COLUMNS):
            problems.append((n, "H", f"{len(rec)} багана (5 байх ёстой): {rec}"))
            continue
        r = dict(zip(COLUMNS, rec))

        for col in COLUMNS:
            if r[col].strip() == "":
                problems.append((n, "E", f"{col} хоосон"))

        email = r["email"]
        if email.strip():
            if not EMAIL_RE.fullmatch(email):
                problems.append((n, "F", f"email={email!r} — формат буруу"))
            else:
                emails[email.lower()].append(n)
                domain = email.split("@", 1)[1]
                if not is_reserved_domain(domain):
                    problems.append((n, "P", f"email={email!r} — домэйн {domain} нөөц (example.*) домэйн биш, бодит хүний хаяг байж болзошгүй"))

        age = r["age"].strip()
        if age:
            if not re.fullmatch(r"[+-]?\d+", age):
                problems.append((n, "A", f"age={age!r} — бүхэл тоо биш"))
            elif not 0 < int(age) < 120:
                problems.append((n, "A", f"age={int(age)} — мужаас гадуур (0<age<120)"))

    for email, rows in emails.items():
        if len(rows) > 1:
            problems.append((rows[0], "D", f"мөр {', '.join(map(str, rows))}: {email} давхардсан"))

    problems.sort(key=lambda p: (p[0] is not None, p[0] or 0))
    return len(records), problems


def main(argv):
    if len(argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэж_буй_мөрийн_тоо=20]")
    expected = int(argv[2]) if len(argv) == 3 else 20
    count, problems = check(argv[1], expected)
    print(f"Файл: {argv[1]} — өгөгдлийн мөр: {count} (хүлээгдэж буй {expected})")
    for n, code, msg in problems:
        where = f"Мөр {n}" if n is not None else "Файл"
        print(f"  [{code}] {where}: {msg}")
    by_code = defaultdict(int)
    for _, code, _ in problems:
        by_code[code] += 1
    summary = ", ".join(f"{c}={k}" for c, k in sorted(by_code.items())) or "—"
    print(f"Нийт асуудал: {len(problems)} ({summary})")
    print("ЦЭВЭР" if not problems else "АСУУДАЛТАЙ")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
