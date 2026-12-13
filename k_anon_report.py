#!/usr/bin/env python3
"""
Лаб 14, Ажил 5в (нэмэлт): нийтлэхээс өмнө ерөнхийлөлт k-anonymity-г яаж өөрчлөхийг хэмжинэ.

Ажиллуулах:  python3 k_anon_report.py staff.csv units.csv

check_staff.k_anonymity()-г ерөнхийлсөн баганууд дээр дахин дуудна:
  unit_type   — units.csv-ийн `type` (academic / admin)
  job_group   — албан тушаалын бүлэг (Профессорын бүрэлдэхүүн / Багш / Ажилтан)
  edu_clean   — education-ийн бичлэгийн хувилбаруудыг (MSc, Master, магистр ...) нэгтгэсэн
"""
import sys
from collections import Counter

from check_staff import k_anonymity, load

JOB_GROUP = {
    "Профессор": "Профессорын бүрэлдэхүүн", "Дэд профессор": "Профессорын бүрэлдэхүүн",
    "Ахлах багш": "Багш", "Багш": "Багш", "Туслах багш": "Багш",
}
EDU_CLEAN = {"MSc": "Магистр", "Master": "Магистр", "магистр": "Магистр", "Магистр ": "Магистр",
             "Бакалавр.": "Бакалавр", "Доктор (Ph.D)": "Доктор"}


def main(staff_path, units_path):
    rows = load(staff_path)
    unit_type = {r["unit_id"]: r["type"] for _, r in load(units_path)}
    for _, r in rows:
        r["unit_type"] = unit_type.get(r["unit_id"], "?")
        r["job_group"] = JOB_GROUP.get(r["job_title"], "Ажилтан")
        r["edu_clean"] = EDU_CLEAN.get(r["education"], r["education"])

    variants = [
        ("unit_id", "job_title", "education"),        # нийтлэгдэх файл одоогоор (Ажил 5в-ийн асуулт)
        ("unit_id", "job_title", "edu_clean"),        # зөвхөн бичлэгийн алдааг цэвэрлэвэл
        ("unit_id", "job_group", "edu_clean"),        # албан тушаалыг бүлэглэвэл
        ("unit_type", "job_title", "edu_clean"),      # нэгжийг төрлөөр ерөнхийлвөл
        ("unit_type", "job_group", "edu_clean"),      # хоёуланг нь ерөнхийлвөл
        ("unit_type", "job_group"),                   # боловсролыг хасвал
    ]
    print(f"Нийт мөр: {len(rows)}")
    print(f"{'Хагас таниулагч (QI)':<42}{'k=1 мөр':>9}{'k<5 мөр':>9}{'хамгийн бага k':>16}")
    for qi in variants:
        sizes = Counter(tuple(r[q] for q in qi) for _, r in rows)
        k1 = len(k_anonymity(rows, qi))
        lt5 = sum(1 for _, r in rows if sizes[tuple(r[q] for q in qi)] < 5)
        print(f"{', '.join(qi):<42}{k1:>9}{lt5:>9}{min(sizes.values()):>16}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 k_anon_report.py staff.csv units.csv")
    main(sys.argv[1], sys.argv[2])
