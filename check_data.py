#!/usr/bin/env python3
"""
Лаб 14, Ажил 4: synthetic хэрэглэгчийн өгөгдлийн чанарын шалгалт.

Ажиллуулах:  python3 check_data.py users.csv
Шалгах зүйлс: мөрийн тоо, багануудын толгой, хоосон талбар, и-мэйлийн формат,
и-мэйлийн давхардал (том/жижиг үсэг ялгахгүй), насны муж 0 < age < 120 (бүхэл тоо).
Мөрийн дугаар: толгой мөр = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-тай адил).
Асуудал олдвол exit code 1, цэвэр бол 0.
"""
import csv
import re
import sys
from collections import defaultdict

EXPECTED_COLUMNS = ["name", "email", "age", "country", "role"]
EXPECTED_ROWS = 20
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")


def check(path):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        rows = [(n, r) for n, r in enumerate(reader, start=2)]

    if header != EXPECTED_COLUMNS:
        problems.append(f"Мөр 1: толгой {header} != {EXPECTED_COLUMNS}")

    print(f"Мөрийн тоо: {len(rows)} (хүлээгдэж буй {EXPECTED_ROWS})")
    if len(rows) != EXPECTED_ROWS:
        problems.append(f"Мөрийн тоо {len(rows)} — {EXPECTED_ROWS} байх ёстой")

    emails = defaultdict(list)
    for n, r in rows:
        if len(r) != len(EXPECTED_COLUMNS):
            problems.append(f"Мөр {n}: {len(r)} багана — {len(EXPECTED_COLUMNS)} байх ёстой")
            continue
        rec = dict(zip(EXPECTED_COLUMNS, r))

        for col, val in rec.items():
            if val.strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон")

        email = rec["email"].strip()
        if email:
            if not EMAIL_RE.fullmatch(email):
                problems.append(f"Мөр {n}: email={email!r} — формат буруу")
            emails[email.lower()].append(n)

        age = rec["age"].strip()
        if age:
            try:
                a = int(age)
            except ValueError:
                problems.append(f"Мөр {n}: age={age!r} — бүхэл тоо биш")
            else:
                if not 0 < a < 120:
                    problems.append(f"Мөр {n}: age={a} — мужаас гадуур")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    for p in problems:
        print(p)
    print(f"ДҮН: {len(problems)} асуудал" if problems else "ДҮН: асуудал олдсонгүй")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Хэрэглээ: python3 check_data.py users.csv")
    sys.exit(1 if check(sys.argv[1]) else 0)
