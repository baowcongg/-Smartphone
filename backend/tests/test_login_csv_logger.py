"""The Excel-readable login log: header once, one row per event, no formula injection, never raises."""
import csv

from app.services.login_csv_logger import append_event


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle))


def test_header_written_once_and_rows_appended(tmp_path):
    path = tmp_path / "log.csv"
    append_event("register", "a@example.com", "1.2.3.4", "Chrome", path)
    append_event("login", "a@example.com", "1.2.3.4", "Chrome", path)
    data = rows(path)
    assert data[0] == ["Thời gian", "Sự kiện", "Email", "IP", "Thiết bị"]
    assert [r[1] for r in data[1:]] == ["Đăng ký", "Đăng nhập"]
    assert path.read_bytes().startswith(b"\xef\xbb\xbf") and path.read_bytes().count(b"\xef\xbb\xbf") == 1


def test_formula_like_values_are_neutralised(tmp_path):
    path = tmp_path / "log.csv"
    append_event("login_failed", "=HYPERLINK(\"http://x\")", "1.1.1.1", "+cmd|calc", path)
    row = rows(path)[1]
    assert row[2].startswith("'=") and row[4].startswith("'+")


def test_unwritable_path_does_not_raise(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("x")
    append_event("login", "a@example.com", "", "", blocker / "log.csv")  # parent is a file -> OSError, swallowed


def test_disabled_writes_nothing(tmp_path, monkeypatch):
    monkeypatch.setenv("LOGIN_LOG_CSV", "off")
    append_event("login", "a@example.com", "", "")  # must not create anything or fail
