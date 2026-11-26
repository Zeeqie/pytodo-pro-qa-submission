"""White-box unit tests for pytodo-pro/helpers.py, one test per TC-WB-001..032.

Expected results come from the spec (docstrings, README, UI messages), as
written in the TestCases sheet of PyTodo_QA_Master.xlsx. A failing test is a
finding about the app; expected values are never adjusted to the code.
Fixed clock: today = 2026-11-05, now = 2026-11-05 12:00:00.
"""
from datetime import date, datetime

import pytest

import helpers  # from ../pytodo-pro, put on sys.path by conftest.py

TODAY = date(2026, 11, 5)
NOW = datetime(2026, 11, 5, 12, 0, 0)

pytestmark = pytest.mark.whitebox


def check(actual, expected):
    assert actual == expected, f"expected {expected!r}, actual {actual!r}"


# ---------------------------------------------------------------- compute_urgency (U1)

@pytest.mark.compute_urgency
def test_tc_wb_001_urgency_empty_no_today():
    """TC-WB-001 (basis path P1): compute_urgency('') with today omitted -> 'No due date'."""
    check(helpers.compute_urgency(""), "No due date")


@pytest.mark.compute_urgency
def test_tc_wb_002_urgency_none():
    """TC-WB-002 (basis path P2): compute_urgency(None, today=2026-11-05) -> 'No due date'."""
    check(helpers.compute_urgency(None, today=TODAY), "No due date")


@pytest.mark.compute_urgency
def test_tc_wb_003_urgency_yesterday():
    """TC-WB-003 (basis path P3, today-1): '2026-11-04' -> 'Overdue'."""
    check(helpers.compute_urgency("2026-11-04", today=TODAY), "Overdue")


@pytest.mark.compute_urgency
def test_tc_wb_004_urgency_today():
    """TC-WB-004 (BVA today): '2026-11-05' -> 'Due Today' (helpers.py:19)."""
    check(helpers.compute_urgency("2026-11-05", today=TODAY), "Due Today")


@pytest.mark.compute_urgency
def test_tc_wb_005_urgency_tomorrow():
    """TC-WB-005 (basis path P4, today+1): '2026-11-06' -> 'Due Soon'."""
    check(helpers.compute_urgency("2026-11-06", today=TODAY), "Due Soon")


@pytest.mark.compute_urgency
def test_tc_wb_006_urgency_plus2():
    """TC-WB-006 (BVA today+2): '2026-11-07' -> 'Due Soon'."""
    check(helpers.compute_urgency("2026-11-07", today=TODAY), "Due Soon")


@pytest.mark.compute_urgency
def test_tc_wb_007_urgency_plus3():
    """TC-WB-007 (basis path P5, today+3): '2026-11-08' -> 'Upcoming'."""
    check(helpers.compute_urgency("2026-11-08", today=TODAY), "Upcoming")


@pytest.mark.compute_urgency
def test_tc_wb_008_urgency_invalid_format():
    """TC-WB-008 (invalid format): '05/11/2026' -> raises ValueError (input contract YYYY-MM-DD)."""
    with pytest.raises(ValueError):
        actual = helpers.compute_urgency("05/11/2026", today=TODAY)
        pytest.fail(f"expected ValueError, actual return value {actual!r}")


# ---------------------------------------------------------------- is_valid_password (U2)

@pytest.mark.is_valid_password
def test_tc_wb_009_password_none():
    """TC-WB-009 (basis path P1): is_valid_password(None) -> False."""
    check(helpers.is_valid_password(None), False)


@pytest.mark.is_valid_password
def test_tc_wb_010_password_len7():
    """TC-WB-010 (basis path P2, length 7): 'Abcdefg' -> False."""
    check(helpers.is_valid_password("Abcdefg"), False)


@pytest.mark.is_valid_password
def test_tc_wb_011_password_len8():
    """TC-WB-011 (BVA length 8): 'Abcdefgh' -> True (helpers.py:44 'at least 8')."""
    check(helpers.is_valid_password("Abcdefgh"), True)


@pytest.mark.is_valid_password
def test_tc_wb_012_password_len9():
    """TC-WB-012 (BVA length 9): 'Abcdefghi' -> True."""
    check(helpers.is_valid_password("Abcdefghi"), True)


@pytest.mark.is_valid_password
def test_tc_wb_013_password_empty():
    """TC-WB-013 (BVA length 0): '' -> False."""
    check(helpers.is_valid_password(""), False)


# ---------------------------------------------------------------- is_valid_username (U3)

@pytest.mark.is_valid_username
def test_tc_wb_014_username_none():
    """TC-WB-014 (basis path P1/C1): is_valid_username(None) -> False."""
    check(helpers.is_valid_username(None), False)


@pytest.mark.is_valid_username
def test_tc_wb_015_username_len2():
    """TC-WB-015 (basis path P2/C2, length 2): 'ab' -> False."""
    check(helpers.is_valid_username("ab"), False)


@pytest.mark.is_valid_username
def test_tc_wb_016_username_len3():
    """TC-WB-016 (basis path P3/C4, length 3): 'abc' -> True."""
    check(helpers.is_valid_username("abc"), True)


@pytest.mark.is_valid_username
def test_tc_wb_017_username_len20():
    """TC-WB-017 (BVA max length 20): 'abcdefghijklmnopqrst' -> True."""
    value = "abcdefghijklmnopqrst"
    assert len(value) == 20
    check(helpers.is_valid_username(value), True)


@pytest.mark.is_valid_username
def test_tc_wb_018_username_len21():
    """TC-WB-018 (condition path C3, length 21): 'abcdefghijklmnopqrstu' -> False."""
    value = "abcdefghijklmnopqrstu"
    assert len(value) == 21
    check(helpers.is_valid_username(value), False)


@pytest.mark.is_valid_username
def test_tc_wb_019_username_underscore():
    """TC-WB-019 (condition path C5): 'qa_bob' -> True."""
    check(helpers.is_valid_username("qa_bob"), True)


@pytest.mark.is_valid_username
def test_tc_wb_020_username_hyphen():
    """TC-WB-020 (condition path C6): 'qa-bob' -> False."""
    check(helpers.is_valid_username("qa-bob"), False)


@pytest.mark.is_valid_username
def test_tc_wb_021_username_surrounding_spaces():
    """TC-WB-021 (surrounding spaces, path C6): ' qa_bob ' -> False (the unit does not strip)."""
    check(helpers.is_valid_username(" qa_bob "), False)


@pytest.mark.is_valid_username
def test_tc_wb_022_username_non_ascii_letter():
    """TC-WB-022 (non-ASCII letter): 'josé_1' -> True (é is a letter under the literal spec wording)."""
    check(helpers.is_valid_username("josé_1"), True)


# ---------------------------------------------------------------- completed_in_last_n_days (U4)

@pytest.mark.completed_in_last_n_days
def test_tc_wb_023_completed_none():
    """TC-WB-023 (basis path P1): completed_at_str=None -> False."""
    check(helpers.completed_in_last_n_days(None, now=NOW), False)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_024_completed_empty():
    """TC-WB-024 (no value): completed_at_str='' -> False."""
    check(helpers.completed_in_last_n_days("", now=NOW), False)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_025_completed_4_days_ago():
    """TC-WB-025 (basis path P2): '2026-11-01 12:00:00', now 2026-11-05 12:00:00 -> True."""
    check(helpers.completed_in_last_n_days("2026-11-01 12:00:00", now=NOW), True)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_026_completed_long_ago_real_clock():
    """TC-WB-026 (basis path P3, now omitted): '2000-01-01 00:00:00' -> False."""
    check(helpers.completed_in_last_n_days("2000-01-01 00:00:00"), False)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_027_completed_6d23h59m59s():
    """TC-WB-027 (BVA 6d 23h 59m 59s ago): '2026-10-29 12:00:01' -> True."""
    check(helpers.completed_in_last_n_days("2026-10-29 12:00:01", now=NOW), True)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_028_completed_exactly_7_days():
    """TC-WB-028 (BVA exactly 7d 0s ago): '2026-10-29 12:00:00' -> True (inclusive, helpers.py:63-65)."""
    check(helpers.completed_in_last_n_days("2026-10-29 12:00:00", now=NOW), True)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_029_completed_7d_plus_1s():
    """TC-WB-029 (BVA 7d 0h 0m 1s ago): '2026-10-29 11:59:59' -> False."""
    check(helpers.completed_in_last_n_days("2026-10-29 11:59:59", now=NOW), False)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_030_completed_future():
    """TC-WB-030 (condition path P4, 1 s in the future): '2026-11-05 12:00:01' -> False."""
    check(helpers.completed_in_last_n_days("2026-11-05 12:00:01", now=NOW), False)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_031_completed_age_zero():
    """TC-WB-031 (age 0 s): '2026-11-05 12:00:00' -> True (assumption A-1: age 0 is within the last N days)."""
    check(helpers.completed_in_last_n_days("2026-11-05 12:00:00", now=NOW), True)


@pytest.mark.completed_in_last_n_days
def test_tc_wb_032_completed_invalid_format():
    """TC-WB-032 (invalid format): '2026-10-29' -> raises ValueError (input contract YYYY-MM-DD HH:MM:SS)."""
    with pytest.raises(ValueError):
        actual = helpers.completed_in_last_n_days("2026-10-29", now=NOW)
        pytest.fail(f"expected ValueError, actual return value {actual!r}")
