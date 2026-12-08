"""Tests for ingest.py, built only from rules.md.

Run from this folder with:   python3 -B -m pytest -v

How the tests work
- Every test gets its own new, empty temporary folder. Its database is a file named
  test.db in that folder, and its log is a file in that folder too. The folder and
  everything in it are deleted when the test ends, whether it passed or failed.
- The tests point ingest.py at those files by changing ingest.DB_PATH and
  ingest.LOG_PATH for the length of one test, then run it the way the README does:
  `ingest.py <csv file>`, by calling ingest.main().
- The books.db and ingestion-log.json in this folder are never opened. A check runs
  around every test to prove they were not created, changed or deleted.
- The tests read the log ingest.py writes (ingestion-log.json): a list with one entry
  per run, holding the counts, the rejected rows and the warnings (rule 15).
"""
import csv
import hashlib
import json
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

import pytest

import ingest

HERE = Path(__file__).resolve().parent
REAL_DB = HERE / "books.db"
REAL_LOG = HERE / "ingestion-log.json"
BOOKS_CSV = HERE / "books.csv"
BATCH2_CSV = HERE / "books-batch2.csv"

COLUMNS = [
    "book_id", "goodreads_book_id", "best_book_id", "work_id", "books_count", "isbn", "isbn13",
    "authors", "original_publication_year", "original_title", "title", "language_code",
    "average_rating", "ratings_count", "work_ratings_count", "work_text_reviews_count",
    "ratings_1", "ratings_2", "ratings_3", "ratings_4", "ratings_5", "image_url", "small_image_url",
]


# ---------------------------------------------------------------------------
# Setup and teardown
# ---------------------------------------------------------------------------

def _fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


@pytest.fixture(autouse=True)
def real_files_untouched():
    """The tests must never touch books.db or ingestion-log.json in this folder."""
    before = (_fingerprint(REAL_DB), _fingerprint(REAL_LOG))
    yield
    assert (_fingerprint(REAL_DB), _fingerprint(REAL_LOG)) == before, \
        "a test changed books.db or ingestion-log.json in the assignment folder"


@pytest.fixture
def work(monkeypatch):
    """A new empty folder with test.db and the test's log in it; removed afterwards."""
    folder = Path(tempfile.mkdtemp(prefix="ingest-test-"))
    monkeypatch.setattr(ingest, "DB_PATH", folder / "test.db")
    monkeypatch.setattr(ingest, "LOG_PATH", folder / "ingestion-log.json")
    try:
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True)
    assert not folder.exists()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def run(csv_path, monkeypatch):
    """Run ingest.py on one file, as `python3 ingest.py <file>` does."""
    monkeypatch.setattr(sys, "argv", ["ingest.py", str(csv_path)])
    ingest.main()


def book(book_id, title, isbn="", isbn13="", **changes):
    """A complete, otherwise-valid CSV row. The ratings add up (Q3)."""
    row = {
        "book_id": str(book_id), "goodreads_book_id": str(book_id), "best_book_id": str(book_id),
        "work_id": str(book_id), "books_count": "1", "isbn": isbn, "isbn13": isbn13,
        "authors": "Test Author", "original_publication_year": "2001.0", "original_title": title,
        "title": title, "language_code": "eng", "average_rating": "3.67", "ratings_count": "15",
        "work_ratings_count": "15", "work_text_reviews_count": "2",
        "ratings_1": "1", "ratings_2": "2", "ratings_3": "3", "ratings_4": "4", "ratings_5": "5",
        "image_url": "https://example.com/m.jpg", "small_image_url": "https://example.com/s.jpg",
    }
    row.update(changes)
    return row


def write_csv(folder, rows, name="input.csv"):
    """Write rows to a CSV file. A row given as a list is written exactly as given."""
    path = folder / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow(r if isinstance(r, list) else [r[c] for c in COLUMNS])
    return path


def db_rows(folder):
    """Every stored book, as dicts. Finds the table that holds the books (Q1: it has book_id)."""
    con = sqlite3.connect(folder / "test.db")
    con.row_factory = sqlite3.Row
    try:
        tables = [t for (t,) in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for t in tables:
            cols = [r[1] for r in con.execute(f'PRAGMA table_info("{t}")')]
            if "book_id" in cols and "isbn13" in cols:
                return [dict(r) for r in con.execute(f'SELECT * FROM "{t}"')]
        raise AssertionError("test.db has no table of books")
    finally:
        con.close()


def stored(folder, book_id):
    """The stored row(s) for one book_id."""
    return [r for r in db_rows(folder) if r["book_id"] is not None and str(r["book_id"]) == str(book_id)]


def log(folder):
    return json.loads((folder / "ingestion-log.json").read_text(encoding="utf-8"))


def last_run(folder):
    return log(folder)[-1]


def rejected_ids(run_entry):
    return {str(r.get("book_id")) for r in run_entry["rejected_rows"]}


def warnings_for(run_entry, book_id):
    return [w for w in run_entry["warnings"] if str(w.get("book_id")) == str(book_id)]


def assert_loaded(folder, book_id, isbn, isbn13):
    rows = stored(folder, book_id)
    assert len(rows) == 1, f"book_id {book_id} should be stored once, found {len(rows)}"
    assert rows[0]["isbn"] == isbn, f"isbn should be {isbn!r}, is {rows[0]['isbn']!r}"
    assert rows[0]["isbn13"] == isbn13, f"isbn13 should be {isbn13!r}, is {rows[0]['isbn13']!r}"
    assert str(book_id) not in rejected_ids(last_run(folder))


def assert_rejected(folder, book_id):
    assert str(book_id) in rejected_ids(last_run(folder)), f"book_id {book_id} should be rejected"
    assert stored(folder, book_id) == [], f"a rejected book (book_id {book_id}) must not be stored"


def assert_warned(folder, book_id, containing=None):
    ws = warnings_for(last_run(folder), book_id)
    assert ws, f"book_id {book_id} should be loaded with a warning"
    if containing:
        assert any(containing in w["warning"].lower() for w in ws), \
            f"book_id {book_id} should have a warning saying '{containing}'; got {[w['warning'] for w in ws]}"


def none(value):
    """Empty ISBNs may be stored as NULL or as empty text."""
    return value in (None, "")


# ---------------------------------------------------------------------------
# One test per example in the rules.md examples table
# ---------------------------------------------------------------------------

def test_example_01_valid_isbn10_loads_and_isbn13_is_calculated(work, monkeypatch):
    run(write_csv(work, [book(1, "The Hunger Games", isbn="0439023483")]), monkeypatch)
    assert_loaded(work, 1, "0439023483", "9780439023481")


def test_example_02_lost_zero_padded_and_scientific_isbn13_rebuilt(work, monkeypatch):
    run(write_csv(work, [book(1, "The Hunger Games", isbn="439023483", isbn13="9.78043902348e+12")]), monkeypatch)
    assert_loaded(work, 1, "0439023483", "9780439023481")
    assert_warned(work, 1)


def test_example_03_hyphens_removed(work, monkeypatch):
    run(write_csv(work, [book(10002, "Salt and Ember", isbn="0-450-19827-8", isbn13="9780450198274")]), monkeypatch)
    assert_loaded(work, 10002, "0450198278", "9780450198274")
    assert_warned(work, 10002)


def test_example_04_spaces_removed(work, monkeypatch):
    run(write_csv(work, [book(10003, "A Field Guide to Quiet Places", isbn=" 162 001 4750 ",
                              isbn13="9781620014752")]), monkeypatch)
    assert_loaded(work, 10003, "1620014750", "9781620014752")
    assert_warned(work, 10003)


def test_example_05_lowercase_x_made_uppercase(work, monkeypatch):
    run(write_csv(work, [book(10004, "Winter Orchard", isbn="031200009x", isbn13="9780312000097")]), monkeypatch)
    assert_loaded(work, 10004, "031200009X", "9780312000097")
    assert_warned(work, 10004)


def test_example_06_isbn13_in_isbn_column_moved_and_isbn10_calculated(work, monkeypatch):
    run(write_csv(work, [book(10005, "An Atlas of Small Kindnesses", isbn="9781982147600")]), monkeypatch)
    assert_loaded(work, 10005, "1982147601", "9781982147600")
    assert_warned(work, 10005)


def test_example_07_979_isbn13_loads_without_isbn10(work, monkeypatch):
    run(write_csv(work, [book(10006, "Notes from the Night Ferry", isbn13="9798351220413")]), monkeypatch)
    rows = stored(work, 10006)
    assert len(rows) == 1
    assert rows[0]["isbn13"] == "9798351220413"
    assert none(rows[0]["isbn"])


def test_example_08_wrong_check_digit_rejected(work, monkeypatch):
    run(write_csv(work, [book(10007, "Small Hours", isbn="1854433017")]), monkeypatch)
    assert_rejected(work, 10007)


def test_example_09_letter_in_the_middle_rejected(work, monkeypatch):
    run(write_csv(work, [book(10008, "The Glass Aviary", isbn="04390A3483")]), monkeypatch)
    assert_rejected(work, 10008)


def test_example_10_eleven_digits_rejected(work, monkeypatch):
    run(write_csv(work, [book(10009, "Borrowed Light", isbn="15287463097")]), monkeypatch)
    assert_rejected(work, 10009)


def test_example_11_one_digit_off_rejected(work, monkeypatch):
    run(write_csv(work, [book(20011, "Made Up Eleven", isbn="0439023484")]), monkeypatch)
    assert_rejected(work, 20011)


def test_example_12_isbn13_wrong_check_digit_rejected(work, monkeypatch):
    run(write_csv(work, [book(20012, "Made Up Twelve", isbn13="9780439023482")]), monkeypatch)
    assert_rejected(work, 20012)


def test_example_13_isbn10_and_isbn13_different_books_rejected(work, monkeypatch):
    run(write_csv(work, [book(10011, "Tides of Marrow Bay", isbn="1555550126", isbn13="9781555550134")]),
        monkeypatch)
    assert_rejected(work, 10011)


def test_example_14_damaged_isbn13_nothing_to_rebuild_from(work, monkeypatch):
    run(write_csv(work, [book(57, "How to Win Friends and Influence People", isbn13="9.78067172365e+12")]),
        monkeypatch)
    rows = stored(work, 57)
    assert len(rows) == 1
    assert none(rows[0]["isbn"]) and none(rows[0]["isbn13"])
    assert_warned(work, 57)


def test_example_15_isbn13_not_an_isbn_dropped_and_rebuilt(work, monkeypatch):
    run(write_csv(work, [book(160, "The Complete Anne of Green Gables", isbn="553609416",
                              isbn13="76783609419.0")]), monkeypatch)
    assert_loaded(work, 160, "0553609416", "9780553609417")
    assert_warned(work, 160)


def test_example_16_isbn_already_belongs_to_another_book_rejected(work, monkeypatch):
    run(write_csv(work, [book(9, "Angels & Demons", isbn="1416524797")], "first.csv"), monkeypatch)
    run(write_csv(work, [book(10013, "Paper Moons", isbn="1416524797")], "second.csv"), monkeypatch)
    assert_rejected(work, 10013)
    assert_loaded(work, 9, "1416524797", "9781416524793")


def test_example_17_duplicate_row_in_same_file_skipped(work, monkeypatch):
    row = book(10001, "The Lantern Keeper's Daughter", isbn="1528746309", isbn13="9781528746304")
    run(write_csv(work, [row, dict(row)]), monkeypatch)
    c = last_run(work)["counts"]
    assert c["loaded"] == 1
    assert c["skipped_already_exists"] == 1
    assert len(stored(work, 10001)) == 1


def test_example_18_known_book_with_changed_counts_updated(work, monkeypatch):
    first = book(14, "1984", isbn="451524934", isbn13="9.78045152494e+12")
    later = book(14, "1984", isbn="451524934", isbn13="9.78045152494e+12",
                 ratings_count="20", work_ratings_count="20", ratings_5="10")
    run(write_csv(work, [first], "first.csv"), monkeypatch)
    run(write_csv(work, [later], "second.csv"), monkeypatch)
    assert last_run(work)["counts"]["updated"] == 1
    rows = stored(work, 14)
    assert len(rows) == 1
    assert rows[0]["isbn13"] == "9780451524935"
    assert str(rows[0]["ratings_count"]) == "20"
    assert str(rows[0]["ratings_5"]) == "10"


def test_example_19_known_book_with_blank_isbns_skipped_and_keeps_isbn(work, monkeypatch):
    run(write_csv(work, [book(25, "Harry Potter and the Deathly Hallows", isbn="0545010225",
                              isbn13="9780545010221")], "first.csv"), monkeypatch)
    run(write_csv(work, [book(25, "Harry Potter and the Deathly Hallows")], "second.csv"), monkeypatch)
    assert last_run(work)["counts"]["skipped_already_exists"] == 1
    assert_loaded(work, 25, "0545010225", "9780545010221")


def test_example_20_scientific_isbn13_that_disagrees_is_rebuilt_with_warning(work, monkeypatch):
    run(write_csv(work, [book(5998, "Wanted", isbn="098870742X", isbn13="9.7809887074e+12")]), monkeypatch)
    assert_loaded(work, 5998, "098870742X", "9780988707429")
    assert_warned(work, 5998, containing="disagree")


def test_example_21_two_lost_zeros_padded(work, monkeypatch):
    run(write_csv(work, [book(30021, "Colt Example Three", isbn="61120081")]), monkeypatch)
    assert_loaded(work, 30021, "0061120081", "9780061120084")
    assert_warned(work, 30021)


def test_example_22_isbn13_with_978_cut_off_rejected(work, monkeypatch):
    run(write_csv(work, [book(30022, "Colt Example Fifteen", isbn="1416913184")]), monkeypatch)
    assert_rejected(work, 30022)


def test_example_23_empty_title_rejected(work, monkeypatch):
    run(write_csv(work, [book(20023, "", isbn="0306406152")]), monkeypatch)
    assert_rejected(work, 20023)


def test_example_24_wrong_number_of_columns_rejected(work, monkeypatch):
    row = book(20024, "Made Up Twenty-Four", isbn="0306406152")
    values = [row[c] for c in COLUMNS][:-1]          # 22 values instead of 23
    run(write_csv(work, [values]), monkeypatch)
    assert_rejected(work, 20024)


# ---------------------------------------------------------------------------
# Running files (rules 14 and 15)
# ---------------------------------------------------------------------------

def data_rows_in(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return sum(1 for _ in csv.reader(f)) - 1


def test_same_file_twice_creates_no_duplicates(work, monkeypatch):
    run(BOOKS_CSV, monkeypatch)
    after_first = db_rows(work)
    run(BOOKS_CSV, monkeypatch)
    after_second = db_rows(work)
    assert len(after_second) == len(after_first)
    second = last_run(work)["counts"]
    assert second["loaded"] == 0
    assert second["updated"] == 0
    assert second["skipped_already_exists"] + second["rejected"] == second["read"]
    ids = [r["book_id"] for r in after_second if r["book_id"] is not None]
    isbns = [r["isbn13"] for r in after_second if r["isbn13"] not in (None, "")]
    assert len(ids) == len(set(ids)), "a book_id is stored more than once"
    assert len(isbns) == len(set(isbns)), "an ISBN-13 is stored more than once"


def test_every_run_appends_to_the_log(work, monkeypatch):
    run(BATCH2_CSV, monkeypatch)
    first = log(work)
    assert len(first) == 1
    run(BATCH2_CSV, monkeypatch)
    run(BOOKS_CSV, monkeypatch)
    runs = log(work)
    assert len(runs) == 3
    assert runs[0] == first[0], "an earlier run in the log was changed"
    assert [r["file"] for r in runs] == ["books-batch2.csv", "books-batch2.csv", "books.csv"]


def test_counts_add_up_to_rows_read(work, monkeypatch):
    for path in (BOOKS_CSV, BOOKS_CSV, BATCH2_CSV):
        run(path, monkeypatch)
        c = last_run(work)["counts"]
        assert c["read"] == data_rows_in(path), f"{path.name}: not every row was read"
        assert c["loaded"] + c["updated"] + c["skipped_already_exists"] + c["rejected"] == c["read"]


def test_same_file_on_empty_database_gives_same_database(work, monkeypatch):
    def contents():
        return sorted(json.dumps(r, sort_keys=True, default=str) for r in db_rows(work))

    run(BOOKS_CSV, monkeypatch)
    first = contents()
    (work / "test.db").unlink()
    run(BOOKS_CSV, monkeypatch)
    assert contents() == first
