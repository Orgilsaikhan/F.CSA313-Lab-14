# tests_ai_code_only/test_validators.py
import pytest

import validators


# ---------------------------------------------------------------------------
# is_valid_email
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "email",
    [
        "user@example.com",
        "a@b",                      # хамгийн богино хүчинтэй хэлбэр (зөвхөн "@" шалгана)
        "first.last@sub.domain.org",
        "user+tag@example.com",
        "user@test.com.mn",         # "@test.com"-оор төгсөөгүй
        "user@sub.test.com",        # "@test.com" биш, "sub.test.com"
        "user@mytest.com",          # "@mytest.com" нь "@test.com"-оор төгсөхгүй
        "USER@TEST.COM",            # том жижиг үсэг мэдрэмтгий
        "user@test.co",
        "user@test.com ",           # төгсгөлийн зайтай бол endswith биелэхгүй
        "@",                        # одоогийн хэрэгжилтээр True (мэдэгдэж буй сул тал)
    ],
)
def test_is_valid_email_accepts(email):
    assert validators.is_valid_email(email) is True


@pytest.mark.parametrize(
    "email",
    [
        "",                         # хоосон мөр
        "plainaddress",
        "user.example.com",
        "user#example.com",
        " ",
    ],
)
def test_is_valid_email_rejects_missing_at(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize(
    "email",
    [
        "user@test.com",
        "@test.com",                # зааг: зөвхөн дагавар
        "a@test.com",
        "first.last@test.com",
    ],
)
def test_is_valid_email_rejects_test_com_domain(email):
    assert validators.is_valid_email(email) is False


@pytest.mark.parametrize("bad_input", [None, 123, 4.5])
def test_is_valid_email_non_string_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        validators.is_valid_email(bad_input)


# ---------------------------------------------------------------------------
# password_strength
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "pw",
    [
        "",                 # хоосон
        "a",
        "1234567",          # 7 тэмдэгт, зөвхөн тоо
        "abcdefg",          # 7 тэмдэгт, зөвхөн үсэг
        "abc1234",          # 7 тэмдэгт, тоо+үсэг (зааг: 8-аас нэгээр бага)
        "Ab1!xyz",          # 7 тэмдэгт
    ],
)
def test_password_strength_weak_when_shorter_than_8(pw):
    assert validators.password_strength(pw) == "weak"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefg1",         # яг 8 тэмдэгт, тоо+үсэг (зааг)
        "12345678a",
        "Password1",
        "p4ssw0rdLonger",
        "ПарольАБВ1234",    # кирилл үсэг + тоо
    ],
)
def test_password_strength_strong_with_digit_and_alpha(pw):
    assert validators.password_strength(pw) == "strong"


@pytest.mark.parametrize(
    "pw",
    [
        "abcdefgh",         # яг 8, зөвхөн үсэг (зааг)
        "ABCDEFGH",
        "abcdefghijklmnop",
    ],
)
def test_password_strength_medium_alpha_only(pw):
    assert validators.password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "12345678",         # яг 8, зөвхөн тоо (зааг)
        "0000000000",
    ],
)
def test_password_strength_medium_digits_only(pw):
    assert validators.password_strength(pw) == "medium"


@pytest.mark.parametrize(
    "pw",
    [
        "!@#$%^&*",         # тоо ч үсэг ч байхгүй
        "        ",         # 8 зай
        "!@#$%^&*()_+",
    ],
)
def test_password_strength_medium_symbols_only(pw):
    assert validators.password_strength(pw) == "medium"


def test_password_strength_symbols_do_not_count_as_alpha_or_digit():
    assert validators.password_strength("!!!!!!!1") == "medium"
    assert validators.password_strength("!!!!!!!a") == "medium"


def test_password_strength_length_boundary_changes_result():
    assert validators.password_strength("abc1234") == "weak"     # 7
    assert validators.password_strength("abc12345") == "strong"  # 8


@pytest.mark.parametrize("bad_input", [None, 12345678, 3.14])
def test_password_strength_non_string_raises_type_error(bad_input):
    with pytest.raises(TypeError):
        validators.password_strength(bad_input)
