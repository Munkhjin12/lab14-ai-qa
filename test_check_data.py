"""Багана, давхардал, формат, насны зааг болон мөрийн дугаар."""
import csv
from pathlib import Path

import pytest

from check_data import check, EXPECTED_COLUMNS

ROOT = Path(__file__).parent


def sample(tmp_path, **changes):
    data = [[f"User {i}", f"u{i}@example.org", "30", "MN", "viewer"] for i in range(20)]
    for field, value in changes.items():
        data[0][EXPECTED_COLUMNS.index(field)] = value
    path = tmp_path / "sample.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(EXPECTED_COLUMNS)
        writer.writerows(data)
    return path


@pytest.mark.parametrize("age", ["1", "119"])
def test_age_within_bounds(tmp_path, age):
    assert check(sample(tmp_path, age=age)) == []


@pytest.mark.parametrize("age", ["0", "120", "-1", "3.5", "1_0"])
def test_invalid_age(tmp_path, age):
    issues = check(sample(tmp_path, age=age))
    assert len(issues) == 1 and issues[0].startswith("Мөр 2: age=")


@pytest.mark.parametrize("field", EXPECTED_COLUMNS)
def test_each_blank_field_is_reported_once(tmp_path, field):
    assert check(sample(tmp_path, **{field: "  "})) == [f"Мөр 2: {field} хоосон"]


@pytest.mark.parametrize("email", ["u..0@example.org", ".u0@example.org", "u0@-example.org",
                                   "u0@example", "u0@@example.org", "u0 @example.org"])
def test_invalid_address(tmp_path, email):
    issues = check(sample(tmp_path, email=email))
    assert len(issues) == 1 and "формат буруу" in issues[0]


def test_case_insensitive_duplicate(tmp_path):
    assert check(sample(tmp_path, email="U19@EXAMPLE.ORG")) == [
        "Мөр 2, 21: u19@example.org давхардсан"
    ]


def test_reader_reports_both_shape_and_field_problems(tmp_path):
    path = sample(tmp_path)
    text = path.read_text().replace("name,email", "user,email", 1)
    path.write_text(text.replace("30,MN,viewer", "120,MN,viewer,extra", 1))
    problems = check(path)
    assert len(problems) == 3
    assert "толгой" in problems[0] and "6 багана" in problems[1] and "age=120" in problems[2]


def test_all_intentional_errors_detected():
    issues = check(ROOT / "users-bad.csv")
    assert len(issues) == 12
    assert sum("давхардсан" in s for s in issues) == 2
    assert sum("age=" in s for s in issues) == 4
    assert sum("хоосон" in s for s in issues) == 3
    assert sum("формат буруу" in s for s in issues) == 2
    assert issues[0].startswith("Мөрийн тоо 10")


def test_csv_versions():
    assert check(ROOT / "prompts/users-v1.csv") == ["Мөр 10, 20: lucas.silva@gmail.invalid давхардсан"]
    assert check(ROOT / "users.csv") == []
    with (ROOT / "users.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            assert row["email"].split("@")[1] in {"example.org", "example.net", "example.com"}
            assert 18 <= int(row["age"]) <= 70
            assert row["role"] in {"admin", "editor", "viewer"}
