"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
from check_staff import (check_uniqueness, check_completeness, check_validity,
                         check_consistency, check_accuracy, check_timeliness,
                         k_anonymity, is_placeholder)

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
    return [why.split()[0] for _, why in found]


# ---------------------------------------------------------------- Uniqueness (U2)
def test_u2_same_id_different_person_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сараа", email="saraa.d@example.edu"))
    assert check_uniqueness(rows) == [(3, "U2 S10001 өөр хүнд давхар олгогдсон (анх мөр 2)")]


def test_u2_exact_duplicate_is_only_u1_not_u2():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == ["U1"]


def test_u2_different_ids_same_name_is_clean():
    rows = rows_of(row(), row(staff_id="S10002", email="bold.b2@example.edu"))
    assert check_uniqueness(rows) == []


# ---------------------------------------------------------------- Completeness
def test_c1_empty_required_email_is_found():
    assert check_completeness(rows_of(row(email=""))) == [(2, "C1 email утгагүй ('')")]


def test_c2_placeholders_in_optional_fields_are_found():
    rows = rows_of(row(room="мэдээлэл байхгүй"), row(room="мэдээлэл байхгvй"),  # латин v
                   row(ext_phone="0"), row(room="-"), row(room=" "))
    assert [n for n, _ in check_completeness(rows)] == [2, 3, 4, 5, 6]


def test_completeness_clean_row_and_empty_optional_are_not_flagged():
    rows = rows_of(row(), row(ext_phone="", room=""), row(ext_phone="0000"))
    assert check_completeness(rows) == []


def test_is_placeholder_does_not_flag_real_values():
    assert not is_placeholder("304") and not is_placeholder("Бат")


# ---------------------------------------------------------------- Validity
def test_validity_bad_email_formats_are_found():
    rows = rows_of(row(email="a.b@example"), row(email="a@@example.edu"),
                   row(email="a.bexample.edu"), row(email="a@example.edu."))
    assert codes(check_validity(rows)) == ["V4"] * 4


def test_validity_multiple_emails_in_cell_is_found():
    rows = rows_of(row(email="a@example.edu; b@example.edu"),
                   row(email="a@example.edu, b@example.edu"),
                   row(email="a@example.edu b@example.edu"))
    assert codes(check_validity(rows)) == ["V3"] * 3


def test_validity_dates_are_found():
    rows = rows_of(row(hire_date="2019/03/15"), row(hire_date="2026-13-01"),
                   row(hire_date="2026-09-02"), row(updated_at="15.03.2025"))
    assert codes(check_validity(rows)) == ["V7", "V7", "V8", "V9"]


def test_validity_phone_room_id_are_found():
    rows = rows_of(row(ext_phone="123"), row(room="30a"), row(staff_id="S1001"))
    assert codes(check_validity(rows)) == ["V5", "V6", "V1"]


def test_validity_clean_values_and_boundaries_pass():
    rows = rows_of(row(), row(room="321а"), row(hire_date="2026-09-01"),  # as-of өдөр = зөв
                   row(ext_phone="", room=""), row(email="bold.b2@example.edu"))
    assert check_validity(rows) == []


def test_validity_skips_placeholders_no_double_count():
    rows = rows_of(row(email="", room="-", ext_phone="0"))
    assert check_validity(rows) == []
    assert codes(check_completeness(rows)) == ["C1", "C2", "C2"]


# ---------------------------------------------------------------- Consistency
def test_cs1_latin_lookalike_letters_in_name_are_found():
    rows = rows_of(row(firstname="Tэмүүлэн"), row(lastname="Эpдэнэ"), row(firstname="Жaргал"))
    assert codes(check_consistency(rows)) == ["CS1"] * 3


def test_cs2_extra_spaces_in_name_are_found():
    rows = rows_of(row(lastname=" Сүх"), row(firstname="Бат "), row(firstname="Бат  Болд"))
    assert codes(check_consistency(rows)) == ["CS2"] * 3


def test_cs3_education_variants_are_found():
    rows = rows_of(*[row(education=e) for e in ("MSc", "магистр", "Магистр ", "Бакалавр.", "Доктор (Ph.D)")])
    assert codes(check_consistency(rows)) == ["CS3"] * 5


def test_consistency_clean_rows_including_hyphen_name_pass():
    rows = rows_of(row(), row(lastname="Бат-Эрдэнэ"), row(education="Доктор"),
                   row(job_title="Ахлах мэргэжилтэн"))
    assert check_consistency(rows) == []


def test_cs4_unknown_job_title_is_found():
    assert codes(check_consistency(rows_of(row(job_title="Захирал")))) == ["CS4"]


# ---------------------------------------------------------------- Accuracy
def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"))
    assert codes(check_accuracy(rows, UNITS)) == ["A2"]


def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == ["A1"]


def test_accuracy_matching_reference_is_clean():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ---------------------------------------------------------------- Timeliness
def test_t1_stale_record_is_found():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-06"))
    assert codes(check_timeliness(rows)) == ["T1", "T1"]


def test_t1_boundary_2024_09_01_is_not_stale():
    rows = rows_of(row(updated_at="2024-09-01"), row())
    assert check_timeliness(rows) == []


def test_t1_bad_date_is_validity_not_timeliness():
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ---------------------------------------------------------------- k-anonymity
def test_k_anonymity_unique_combo_is_found():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_all_shared_combos_is_empty():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []


def test_name_spaces_are_consistency_only():
    data = rows_of(row(firstname="Ба т"), row(lastname="Бат  Болд"), row(firstname="Бат\tБолд"))
    assert codes(check_consistency(data)) == ["CS2"] * 3
    assert check_validity(data) == []


def test_homoglyphs_are_not_double_counted():
    data = rows_of(row(lastname="Дoрж"), row(firstname="Tэмүүлэн"))
    assert codes(check_consistency(data)) == ["CS1", "CS1"]
    assert check_validity(data) == []


def test_numbers_in_names_break_format():
    data = rows_of(row(firstname="Бат2"), row(lastname="Дорж!"))
    assert codes(check_validity(data)) == ["V2", "V2"]
    assert check_consistency(data) == []


def test_case_and_spacing_of_placeholder():
    data = rows_of(row(room="  МЭДЭЭЛЭЛ  БАЙХГVЙ "), row(unit_name="мэдээлэл байхгvй"))
    assert codes(check_completeness(data)) == ["C2", "C1"]
    assert check_validity(data) == []
    assert check_accuracy(data, UNITS) == []


def test_one_address_with_spaces_is_not_a_list_of_addresses():
    data = rows_of(row(email="a b@example.org"), row(email="u@example.org;"))
    assert codes(check_validity(data)) == ["V4", "V4"]


def test_exact_duplicate_of_a_conflict_only_gets_u1():
    data = rows_of(row(), row(firstname="Сараа"), row(firstname="Сараа"))
    assert [(n, why.split()[0]) for n, why in check_uniqueness(data)] == [(3, "U2"), (4, "U1")]


def test_missing_id_cannot_establish_an_id_conflict():
    data = rows_of(row(staff_id=""), row(staff_id="", firstname="Сараа"))
    assert check_uniqueness(data) == []
    assert codes(check_completeness(data)) == ["C1", "C1"]


def test_dates_require_calendar_validity_and_leading_zero():
    data = rows_of(row(hire_date="2024-02-29"), row(hire_date="2023-02-29"),
                   row(updated_at="2026-9-01"), row(updated_at="20230901"))
    assert codes(check_validity(data)) == ["V7", "V9", "V9"]
    assert check_timeliness(data) == []


def test_room_allows_only_a_lowercase_cyrillic_suffix():
    data = rows_of(row(room="321а"), row(room="321ө"), row(room="321ү"), row(room="321ё"),
                   row(room="321a"), row(room="321А"), row(room="321аб"))
    assert [n for n, why in check_validity(data) if why.startswith("V6 ")] == [6, 7, 8]


def test_no_extra_rules_on_degree_email_or_chronology():
    data = rows_of(row(job_title="Профессор", education="Бакалавр", email="b@other.mn",
                       hire_date="2026-08-20", updated_at="2026-03-01"))
    assert check_consistency(data) == []
    assert check_validity(data) == []


def test_k_anonymity_accepts_alternative_fields_and_preserves_line_numbers():
    data = [(5, row()), (10, row(unit_id="U02")), (19, row(unit_id="U02", education="Доктор"))]
    assert k_anonymity(data, qi=("unit_id",)) == [5]
    assert k_anonymity(data) == [5, 10, 19]
    assert k_anonymity([]) == []


def test_field_order_does_not_define_a_new_person():
    assert codes(check_uniqueness(rows_of(row(), dict(reversed(row().items()))))) == ["U1"]


def test_nonadjacent_id_conflict_reports_first_occurrence():
    data = rows_of(row(), row(staff_id="S10002"), row(lastname="Очир"))
    assert check_uniqueness(data) == [(4, "U2 S10001 өөр хүнд давхар олгогдсон (анх мөр 2)")]


def test_cyrillic_letters_outside_russian_alphabet_are_allowed():
    data = rows_of(row(firstname="Өлзий", lastname="Үүр", room="301ү"),
                   row(firstname="Іван", room="302і"))
    assert check_consistency(data) == []
    assert check_validity(data) == []


def test_missing_reference_and_bad_dates_only_count_once():
    data = rows_of(row(unit_id="-", updated_at="0"), row(unit_name="", hire_date=" "))
    assert codes(check_completeness(data)) == ["C1"] * 4
    assert check_accuracy(data, UNITS) == []
    assert check_validity(data) == []
    assert check_timeliness(data) == []
