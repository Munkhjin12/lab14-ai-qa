"""AI (Claude) үүсгэсэн тестүүд — validators.py-ийн docstring СПЕЦИФИКАЦИЙН дагуу.
Код спецификациас зөрвөл тест СПЕЦИФИКАЦИЙГ баримтална."""
import pytest
from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
@pytest.mark.parametrize("email", ["a@b.co", "user.name@example.com", "x@mail.example.mn"])
def test_email_valid_basic(email):
    assert is_valid_email(email) is True


def test_email_missing_at_is_invalid():                 # дүрэм 1
    assert is_valid_email("user.example.com") is False


def test_email_two_at_signs_is_invalid():               # дүрэм 1
    assert is_valid_email("a@b@example.com") is False


def test_email_double_at_adjacent_is_invalid():         # дүрэм 1
    assert is_valid_email("a@@example.com") is False


def test_email_no_dot_in_domain_is_invalid():           # дүрэм 2
    assert is_valid_email("user@localhost") is False


def test_email_dot_only_before_at_is_invalid():         # дүрэм 2
    assert is_valid_email("first.last@examplecom") is False


def test_email_empty_local_part_is_invalid():           # дүрэм 3
    assert is_valid_email("@example.com") is False


def test_email_test_com_rejected():                     # дүрэм 4
    assert is_valid_email("user@test.com") is False


def test_email_test_com_uppercase_rejected():           # дүрэм 4 (том үсэг)
    assert is_valid_email("A@TEST.COM") is False


def test_email_domain_starting_with_dot_follows_literal_spec():
    # Дүрэм 2 домэйны аль хэсэгт цэг байхыг хязгаарлаагүй.
    assert is_valid_email("a@.com") is True


def test_email_similar_domain_is_accepted():            # дүрэм 4-ийн зааг
    assert is_valid_email("user@mytest.com") is True


def test_email_empty_string_is_invalid():
    assert is_valid_email("") is False


# ---------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc123", "abcd123"])      # 0..7 тэмдэгт
def test_password_short_is_weak(pw):
    assert password_strength(pw) == "weak"


def test_password_boundary_8_letters_and_digit_is_strong():
    assert password_strength("abcdefg1") == "strong"


def test_password_only_letters_is_medium():
    assert password_strength("abcdefgh") == "medium"


def test_password_only_digits_is_medium():
    assert password_strength("12345678") == "medium"


def test_password_only_symbols_is_medium():
    assert password_strength("!@#$%^&*") == "medium"


def test_password_long_mixed_is_strong():
    assert password_strength("CorrectHorse42Battery") == "strong"


def test_password_short_but_mixed_is_still_weak():
    assert password_strength("ab12") == "weak"
