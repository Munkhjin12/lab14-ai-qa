#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
REQUIRED = ("staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at")
OPTIONAL = ("ext_phone", "room")
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # толь: "< 2024-09-01" бол хуучирсан

# Орлуулагч текстийг танихдаа л төстэй латин үсгийг солино.
HOMOGLYPHS = str.maketrans({"v": "ү", "x": "х", "a": "а", "e": "е", "o": "о"})
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

EMAIL = re.compile(r"[^@,;\s.]+(?:\.[^@,;\s.]+)*@[^@,;\s.]+(?:\.[^@,;\s.]+)+")
EMAIL_SEP = re.compile(r"[;,\s]+")
ISO_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def in_script(char, script):
    return char.isalpha() and script in unicodedata.name(char, "")


def valid_room(value):
    if not re.fullmatch(r"[0-9]{3}.?", value):
        return False
    return len(value) == 3 or (value[3].islower() and in_script(value[3], "CYRILLIC"))


def is_placeholder(value):
    """Хоосон утга, дан зай болон толинд заасан орлуулагчид."""
    clean = " ".join((value or "").split()).casefold().translate(HOMOGLYPHS)
    return clean in PLACEHOLDERS


def parse_date(value):
    """'YYYY-MM-DD' бөгөөд бодит огноо бол date, үгүй бол None."""
    if not value or not ISO_DATE.fullmatch(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def present(r, field):
    """Validity/Consistency шалгалтыг зөвхөн утга байгаа үед хийнэ (толь)."""
    return not is_placeholder(r.get(field, ""))


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил (доод мөр).
    U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр)."""
    found = []
    seen = set()
    owner = {}
    for n, r in rows:
        key = tuple(sorted(r.items()))
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue
        seen.add(key)
        if not all(present(r, f) for f in ("staff_id", "lastname", "firstname")):
            continue
        sid = r["staff_id"]
        person = (r["lastname"].strip(), r["firstname"].strip())
        first_line, first_owner = owner.setdefault(sid, (n, person))
        if first_owner != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон (анх мөр {first_line})"))
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар утгагүй. C2: заавал биш талбарт орлуулагч утга."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r.get(f, "")):
                found.append((n, f"C1 {f} утгагүй ({r.get(f, '')!r})"))
        for f in OPTIONAL:
            v = r.get(f, "")
            if v not in ("", None) and is_placeholder(v):
                found.append((n, f"C2 {f} орлуулагч утга ({v!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат/төрөл/муж. Утга байгаа үед л шалгана."""
    found = []
    for n, r in rows:
        if present(r, "staff_id") and not re.fullmatch(r"S[0-9]{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))
        for f in ("lastname", "firstname"):
            if not present(r, f):
                continue
            value = r[f]
            # Латин үсэг болон зайг CS1, CS2 дангаар нь тоолно.
            if any(in_script(ch, "LATIN") or ch.isspace() for ch in value):
                continue
            if not value.strip("-") or any(ch != "-" and not in_script(ch, "CYRILLIC") for ch in value):
                found.append((n, f"V2 {f} тэмдэгтийн зөрчил ({value!r})"))
        if present(r, "email"):
            email = r["email"]
            parts = EMAIL_SEP.split(email)
            if sum("@" in part for part in parts) > 1:
                found.append((n, f"V3 нэг нүдэнд олон email ({email!r})"))
            elif not EMAIL.fullmatch(email):
                found.append((n, f"V4 email формат ({email!r})"))
        if present(r, "ext_phone") and not re.fullmatch(r"[0-9]{4}", r["ext_phone"]):
            found.append((n, f"V5 ext_phone 4 орон биш ({r['ext_phone']!r})"))
        if present(r, "room") and not valid_room(r["room"]):
            found.append((n, f"V6 room формат ({r['room']!r})"))
        if present(r, "hire_date"):
            d = parse_date(r["hire_date"])
            if d is None:
                found.append((n, f"V7 hire_date формат ({r['hire_date']!r})"))
            elif d > AS_OF:
                found.append((n, f"V8 hire_date as-of огнооноос хойш ({r['hire_date']})"))
        if present(r, "updated_at") and parse_date(r["updated_at"]) is None:
            found.append((n, f"V9 updated_at формат ({r['updated_at']!r})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """CS1 нэрэнд латин үсэг, CS2 нэрэнд илүү зай, CS3 education, CS4 job_title
    хяналттай жагсаалтаас гадуур (бичиглэлийн хувилбар)."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            if not present(r, f):
                continue
            v = r[f]
            if any(in_script(ch, "LATIN") for ch in v):
                found.append((n, f"CS1 {f}-д латин үсэг ({v!r})"))
            if any(ch.isspace() for ch in v):
                found.append((n, f"CS2 {f}-д илүү зай ({v!r})"))
        if present(r, "education") and r["education"] not in EDUCATION:
            found.append((n, f"CS3 education жагсаалтаас гадуур ({r['education']!r})"))
        if present(r, "job_title") and r["job_title"] not in JOB_TITLES:
            found.append((n, f"CS4 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id лавлахад алга. A2 unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        if not present(r, "unit_id"):
            continue
        uid = r["unit_id"]
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад алга ({uid!r})"))
        elif present(r, "unit_name") and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} нэр зөрүүтэй ({r['unit_name']!r} != {units[uid]!r})"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1: updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй)."""
    found = []
    for n, r in rows:
        d = parse_date(r.get("updated_at"))
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 хуучирсан бичлэг (updated_at={r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        score = f"{100 * (total - b) / total:.1f}%" if total else "—"
        print(f"{dim:<14}{b:>15}{score:>9}")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
