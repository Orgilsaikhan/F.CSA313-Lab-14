"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (
    check_accuracy, check_completeness, check_consistency, check_timeliness,
    check_uniqueness, check_validity, k_anonymity,
)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def codes(found):
    """[(мөр, "K1 ..."), ...] → [(мөр, "K1"), ...] — шалтгааны кодыг л харьцуулна."""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness (U2)
def test_u2_same_id_different_person_flags_lower_row():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_same_person_spacing_or_homoglyph_is_not_another_person():
    # 'Бат ' (илүү зай) ба 'Бaт' (латин a) — ижил хүн; тэр нь K1/K2, U2 биш
    rows = rows_of(row(), row(lastname="Бат ", room="305"), row(lastname="Бaт", room="306"))
    assert check_uniqueness(rows) == []


def test_u1_exact_duplicate_is_not_also_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй", "Мэдээлэл  байхгүй"])
def test_c1_required_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


@pytest.mark.parametrize("field,value", [("ext_phone", "0"), ("room", "-"), ("room", " "), ("room", "мэдээлэл байхгvй")])
def test_c2_optional_placeholder_is_found(field, value):
    assert codes(check_completeness(rows_of(row(**{field: value})))) == [(2, "C2")]


def test_completeness_clean_row_and_empty_optional_are_not_flagged():
    # ext_phone, room заавал биш — жинхэнэ хоосон '' зөрчил биш
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email", ["a.b@example.edu; c@example.edu", "a.b@example.edu, c@example.edu",
                                   "a.b@example.edu;c@example.edu", "a.b@example.edu c@example.edu"])
def test_v2_multiple_emails_in_one_cell(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V2")]


@pytest.mark.parametrize("email", ["a.b@example", "a.b@example.edu.", "a.b@@example.edu", "a.bexample.edu"])
def test_v3_bad_email_format(email):
    assert codes(check_validity(rows_of(row(email=email)))) == [(2, "V3")]


@pytest.mark.parametrize("field,value,code", [
    ("staff_id", "S1001", "V1"), ("staff_id", "s10001", "V1"),
    ("ext_phone", "123", "V4"), ("ext_phone", "12345", "V4"),
    ("room", "30", "V5"), ("room", "321a", "V5"),          # латин 'a' — кирилл биш
    ("hire_date", "2019/03/15", "V6"), ("hire_date", "15.03.2019", "V6"), ("hire_date", "2026-13-01", "V6"),
    ("updated_at", "2025-02-30", "V6"),
])
def test_validity_format_violations(field, value, code):
    assert codes(check_validity(rows_of(row(**{field: value})))) == [(2, code)]


def test_v7_hire_date_after_as_of_boundary():
    rows = rows_of(row(hire_date="2026-09-01"), row(hire_date="2026-09-02"))   # зааг: яг as-of OK
    assert codes(check_validity(rows)) == [(3, "V7")]


def test_validity_clean_row_and_valid_variants_are_not_flagged():
    rows = rows_of(row(), row(room="321а"), row(room="304"), row(ext_phone="0123"))   # 'а' кирилл
    assert check_validity(rows) == []


def test_placeholder_is_not_double_counted_in_validity():
    # хоосон email, '0' утас — Completeness-д л тоологдоно
    assert check_validity(rows_of(row(email="", ext_phone="0", room="мэдээлэл байхгүй"))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("name", ["Tэмүүлэн", "Сарангэpэл", "Жaргал"])   # латин T, p, a
def test_k1_latin_homoglyph_in_name(name):
    assert codes(check_consistency(rows_of(row(firstname=name)))) == [(2, "K1")]


@pytest.mark.parametrize("name", [" Сүх", "Номин ", "Нямдорж  ", "Бат  Эрдэнэ"])
def test_k2_extra_spaces_in_name(name):
    assert codes(check_consistency(rows_of(row(lastname=name)))) == [(2, "K2")]


@pytest.mark.parametrize("field,value,code", [
    ("job_title", "Ахлах Багш", "K3"), ("job_title", "Лаборант", "K3"),
    ("education", "магистр", "K4"), ("education", "Магистр ", "K4"), ("education", "MSc", "K4"),
    ("education", "Доктор (Ph.D)", "K4"), ("education", "Бакалавр.", "K4"),
])
def test_k3_k4_outside_controlled_list(field, value, code):
    assert codes(check_consistency(rows_of(row(**{field: value})))) == [(2, code)]


def test_consistency_clean_rows_are_not_flagged():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ"), row(firstname="Өлзий", job_title="Дэд профессор", education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_id():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


@pytest.mark.parametrize("name", ["Программ хангамжийн тэнхим", "Компьютерийн ухааны тэнхим ", "компьютерийн ухааны тэнхим"])
def test_a2_unit_name_not_exactly_matching_reference(name):
    assert codes(check_accuracy(rows_of(row(unit_name=name)), UNITS)) == [(2, "A2")]


def test_accuracy_clean_rows_are_not_flagged():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_record_just_before_boundary():
    assert codes(check_timeliness(rows_of(row(updated_at="2024-08-31")))) == [(2, "T1")]


def test_timeliness_boundary_2024_09_01_is_not_stale():
    rows = rows_of(row(updated_at="2024-09-01"), row(updated_at="2024-09-02"), row())
    assert check_timeliness(rows) == []


# ------------------------------------------------------------------ k-anonymity (5в)
def test_k_anonymity_unique_combination_is_k1():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_combinations_shared_is_empty():
    rows = rows_of(row(), row(staff_id="S10002"))
    assert k_anonymity(rows) == []
