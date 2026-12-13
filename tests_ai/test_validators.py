# tests_ai/test_validators.py
import pytest

import validators
from validators import is_valid_email, password_strength


# ---------------------------------------------------------------------------
# is_valid_email: хэвийн (зөв) тохиолдлууд
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "a@b.co",                 # спецификацийн жишээ домэйн (b.co)
        "first.last@mail.example.org",
        "user@test.co",           # test.com биш
        "user@mytest.com",        # test.com биш, өөр домэйн
        "x@a.b.c",                # олон цэгтэй домэйн
    ],
)
def test_valid_emails_return_true(email):
    assert is_valid_email(email) is True


# ---------------------------------------------------------------------------
# Дүрэм 1: '@' яг НЭГ байх ёстой
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "userexample.com",        # '@' байхгүй
        "",                       # хоосон мөр
        "user.example.com",
        "a@@b.co",                # хоёр '@' зэрэгцсэн
        "a@b@c.co",               # хоёр '@' тусдаа
        "@@",
        "a@b.co@",                # төгсгөлд нэмэлт '@'
    ],
)
def test_email_requires_exactly_one_at_sign(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# Дүрэм 2: '@'-ийн ДАРАА дор хаяж нэг '.' байх ёстой
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@localhost",         # домэйнд цэг байхгүй
        "user@example",
        "a.b@c",                  # цэг нь '@'-ийн ӨМНӨ хэсэгт л байна
        "first.last@domain",
    ],
)
def test_email_domain_must_contain_dot(email):
    assert is_valid_email(email) is False


def test_email_dot_only_before_at_is_not_enough():
    # Цэг '@'-ийн өмнө байгаа нь домэйны шаардлагыг хангахгүй
    assert is_valid_email("a.b.c@host") is False


# ---------------------------------------------------------------------------
# Дүрэм 3: '@'-ийн ӨМНӨХ хэсэг хоосон биш байх ёстой
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "@b.co",
        "@example.com",
        "@a.b.c",
    ],
)
def test_email_local_part_must_not_be_empty(email):
    assert is_valid_email(email) is False


def test_email_single_char_local_part_is_valid():
    # Зааг утга: өмнөх хэсэг яг 1 тэмдэгт
    assert is_valid_email("a@b.co") is True


# ---------------------------------------------------------------------------
# Дүрэм 4: test.com домэйныг хүлээж авахгүй
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "a@test.com",
        "first.last@test.com",
    ],
)
def test_email_test_com_domain_is_rejected(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# Дүрмүүдийн хослол
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "email",
    [
        "@test.com",              # хоосон өмнөх хэсэг + test.com
        "a@@test.com",            # олон '@' + test.com
        "@",                      # зөвхөн '@'
        "@localhost",             # хоосон өмнөх хэсэг + цэггүй домэйн
    ],
)
def test_email_multiple_violations_are_false(email):
    assert is_valid_email(email) is False


# ---------------------------------------------------------------------------
# password_strength: 'weak' (урт < 8)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        "",                       # хоосон
        "a",
        "1",
        "abc123",
        "Ab1",
        "abcd123",                # урт = 7 (зааг: 8-аас нэг дор), тоо+үсэгтэй ч weak
        "ABCDEFG",                # урт = 7, зөвхөн үсэг
        "1234567",                # урт = 7, зөвхөн тоо
        "!@#$%^&",                # урт = 7, тэмдэгт
    ],
)
def test_short_passwords_are_weak(pw):
    assert password_strength(pw) == "weak"


def test_length_7_with_digit_and_letter_is_still_weak():
    pw = "abcdef1"
    assert len(pw) == 7
    assert password_strength(pw) == "weak"


# ---------------------------------------------------------------------------
# password_strength: 'medium' (урт >= 8, гэхдээ тоо ЭСВЭЛ үсэг дутуу)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",               # урт = 8, зөвхөн үсэг (тоо дутуу)
        "ABCDEFGH",               # зөвхөн том үсэг
        "AbCdEfGh",               # холимог үсэг, тоогүй
        "12345678",               # урт = 8, зөвхөн тоо (үсэг дутуу)
        "1234567890123",          # урт, зөвхөн тоо
        "abcdefghijklmnop",       # урт, зөвхөн үсэг
        "!@#$%^&*",               # урт = 8, зөвхөн тэмдэгт (тоо ч үсэг ч үгүй)
        "        ",               # 8 хоосон зай
    ],
)
def test_long_passwords_missing_digit_or_letter_are_medium(pw):
    assert password_strength(pw) == "medium"


def test_length_8_letters_only_is_medium_boundary():
    pw = "a" * 8
    assert len(pw) == 8
    assert password_strength(pw) == "medium"


def test_length_8_digits_only_is_medium_boundary():
    pw = "1" * 8
    assert len(pw) == 8
    assert password_strength(pw) == "medium"


# ---------------------------------------------------------------------------
# password_strength: 'strong' (урт >= 8, дор хаяж нэг тоо БА нэг үсэг)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",               # урт = 8 (зааг), 1 тоо + үсэг
        "1bcdefgh",               # тоо эхэнд
        "Abcdef12",
        "password123",
        "P4ssw0rdLong",
        "a1!@#$%^",               # тэмдэгттэй ч тоо, үсэг байна
        "abcdefghijklmnop1",      # урт, төгсгөлд нэг тоо
    ],
)
def test_long_passwords_with_digit_and_letter_are_strong(pw):
    assert password_strength(pw) == "strong"


def test_length_8_with_one_digit_and_one_letter_is_strong_boundary():
    pw = "a1" + "!" * 6
    assert len(pw) == 8
    assert password_strength(pw) == "strong"


# ---------------------------------------------------------------------------
# Тусгай: нэг утга бүр зөвхөн 3 ангилалын нэгэнд орно
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "pw",
    ["", "abc", "abcdefgh", "12345678", "abcd1234", "Zz9!Zz9!Zz9!"],
)
def test_password_strength_returns_only_known_labels(pw):
    assert password_strength(pw) in {"weak", "medium", "strong"}


# ---------------------------------------------------------------------------
# Модулийн интерфейс
# ---------------------------------------------------------------------------
def test_module_exposes_public_functions():
    assert callable(validators.is_valid_email)
    assert callable(validators.password_strength)


# ===========================================================================
# ӨӨРӨӨ НЭМСЭН (AI биш) — спецификаци тодорхойгүй кейсүүд, сонгосон тайлбар.
# AI эдгээрийг «спецификацид заагаагүй» гэж тестлээгүй. Үндэслэл: README «Ажил 2».
# ===========================================================================
@pytest.mark.parametrize("email", ["A@TEST.COM", "a@Test.Com", "user@TEST.com"])
def test_own_test_com_rejected_case_insensitive(email):
    # Дүрэм 4: DNS домэйн том/жижиг үсэг ялгадаггүй (RFC 4343) → TEST.COM == test.com
    assert is_valid_email(email) is False


@pytest.mark.parametrize("email", ["a@.com", "a@b."])
def test_own_literal_rule2_dot_anywhere_after_at(email):
    # Дүрэм 2 зөвхөн «'@'-ийн дараа дор хаяж нэг '.'» — label-ийн бүтэц заагаагүй тул
    # нэмэлт дүрэм зохиохгүй (Тодруулах асуулт)
    assert is_valid_email(email) is True


def test_own_subdomain_of_test_com_is_a_different_domain():
    # Дүрэм 4 «test.com домэйныг» — sub.test.com нь өөр домэйн (Тодруулах асуулт)
    assert is_valid_email("a@sub.test.com") is True
