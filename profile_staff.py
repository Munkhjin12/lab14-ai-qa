"""Эх өгөгдлийн утгыг хувиргалгүйгээр багана бүрийг тоолно."""
from collections import Counter
import csv
import sys


def profile(path):
    with open(path, newline="", encoding="utf-8") as file:
        source = csv.DictReader(file)
        counts = {column: Counter() for column in source.fieldnames}
        for row in source:
            for column in counts:
                counts[column][row[column]] += 1

    print("Багана             Нийт   Ялгаатай   Хоосон   Дан зай")
    for column, values in counts.items():
        spaces = sum(n for v, n in values.items() if v.isspace())
        print(f"{column:16} {sum(values.values()):6} {len(values):10} {values['']:8} {spaces:9}")
    for column in ("job_title", "education"):
        print(f"\n{column}")
        for value, n in counts[column].most_common():
            print(f"{n:4} {value!r}")
    print("\nНэрийн талбар болон өрөөний дугаар дахь латин үсэг")
    for column in ("lastname", "firstname", "room"):
        for value, n in counts[column].items():
            letters = [f"{c} U+{ord(c):04X}" for c in value if c.isascii() and c.isalpha()]
            if letters:
                print(f"{column}: {value!r} ({n}) — {', '.join(letters)}")


if __name__ == "__main__":
    profile(sys.argv[1] if len(sys.argv) > 1 else "staff.csv")
