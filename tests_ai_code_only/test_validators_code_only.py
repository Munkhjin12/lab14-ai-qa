"""AI (Claude)-д ЗӨВХӨН кодыг (docstring-гүй) өгч бичүүлсэн тестүүд.
AI кодын одоогийн үйлдлийг "зөв" гэж үзэн хүлээлтээ тэр дагуу бичсэн."""
import pytest
from validators import is_valid_email, password_strength


def test_email_without_at_is_invalid():
    assert is_valid_email("user.example.com") is False


def test_email_with_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_test_com_is_rejected():
    assert is_valid_email("user@test.com") is False


def test_email_only_at_sign_is_valid():
    # Код зөвхөн "@" байгаа эсэхийг шалгадаг тул True
    assert is_valid_email("@") is True


def test_email_multiple_at_is_valid():
    assert is_valid_email("a@b@example.com") is True


def test_email_no_dot_domain_is_valid():
    assert is_valid_email("user@localhost") is True


def test_email_uppercase_test_com_is_accepted():
    # endswith("@test.com") нь том үсгийг ялгадаг
    assert is_valid_email("A@TEST.COM") is True


@pytest.mark.parametrize("pw,expected", [
    ("", "weak"), ("abc1234", "weak"), ("abcdefgh", "medium"),
    ("12345678", "medium"), ("abcdefg1", "strong"), ("!!!!!!!!", "medium"),
])
def test_password_strength_table(pw, expected):
    assert password_strength(pw) == expected
