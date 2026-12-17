"""Эх файлыг өөрчлөхгүйгээр нийтлэх талбарын гурван хувилбарыг харьцуулна."""
from collections import Counter

from check_staff import k_anonymity, load


def compare():
    types = {unit["unit_id"]: unit["type"] for _, unit in load("units.csv")}
    rows = [(n, dict(row, type=types[row["unit_id"]])) for n, row in load("staff.csv")]
    print(f"Нийт {len(rows)} мөр")
    scenarios = [
        ("unit_id", "job_title", "education"),
        ("type", "job_title", "education"),
        ("type", "job_title"),
    ]
    for fields in scenarios:
        groups = Counter(tuple(row[f] for f in fields) for _, row in rows)
        single = k_anonymity(rows, fields)
        print(f"\n{', '.join(fields)}")
        print(f"Бүлэг = {len(groups)}, хамгийн бага бүлэг = {min(groups.values())}")
        print(f"k=1 мөр = {len(single)} ({len(single) / len(rows):.1%})")
        if single:
            print("Мөрийн дугаар =", ", ".join(map(str, single)))


if __name__ == "__main__":
    compare()
