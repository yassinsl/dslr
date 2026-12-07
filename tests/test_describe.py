import importlib
import math
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

TRAIN = ROOT / "datasets" / "dataset_train.csv"
TEST = ROOT / "datasets" / "dataset_test.csv"

# CSV header -> HogwartsData field, written out by hand so the test
# does not reuse describe.py's own renaming logic.
FIELDS = {
    "Index": "index",
    "Hogwarts House": "hogwarts_house",
    "First Name": "first_name",
    "Last Name": "last_name",
    "Birthday": "birthday",
    "Best Hand": "best_hand",
    "Arithmancy": "arithmancy",
    "Astronomy": "astronomy",
    "Herbology": "herbology",
    "Defense Against the Dark Arts": "defense_against_the_dark_arts",
    "Divination": "divination",
    "Muggle Studies": "muggle_studies",
    "Ancient Runes": "ancient_runes",
    "History of Magic": "history_of_magic",
    "Transfiguration": "transfiguration",
    "Potions": "potions",
    "Care of Magical Creatures": "care_of_magical_creatures",
    "Charms": "charms",
    "Flying": "flying",
}
COURSES = list(FIELDS)[6:]
HEADER = ",".join(FIELDS)
GOOD_ROW = "0,Ravenclaw,Tamara,Hsu,2000-03-30,Left," + ",".join(
    str(float(i)) for i in range(1, 14)
)


@pytest.fixture(scope="module")
def describe():
    """Import describe.py. If the import is broken, every test reports why."""
    return importlib.import_module("describe")


@pytest.fixture
def records(describe, monkeypatch):
    """Collect every HogwartsData that main() builds."""
    built = []
    real = describe.HogwartsData

    def spy(**kwargs):
        record = real(**kwargs)
        built.append(record)
        return record

    monkeypatch.setattr(describe, "HogwartsData", spy)
    return built


def run_main(describe, *args) -> int:
    """Call describe.main like the command line does; return the exit code."""
    try:
        describe.main(["describe.py", *map(str, args)])
    except SystemExit as exit:
        return exit.code
    return 0


def write_csv(tmp_path: Path, *lines: str) -> Path:
    path = tmp_path / "data.csv"
    path.write_text("\n".join(lines) + "\n")
    return path


def same(got, expected) -> bool:
    """CSV value vs record field: a missing cell must become None."""
    if pd.isna(expected):
        return got is None
    if isinstance(expected, float):
        return math.isclose(got, expected)
    return got == expected


# ---- command-line arguments -------------------------------------------------

@pytest.mark.parametrize("args", [(), ("a.csv", "b.csv")], ids=["none", "two"])
def test_wrong_argument_count_prints_usage(describe, capsys, args):
    assert run_main(describe, *args) == 1
    assert "Usage: python describe.py <dataset.csv>" in capsys.readouterr().err


# ---- unusable files ---------------------------------------------------------

def test_missing_file(describe, capsys, tmp_path):
    path = tmp_path / "nope.csv"
    assert run_main(describe, path) == 1
    assert capsys.readouterr().err.strip() == f"Error: file not found: {path}"


def test_directory(describe, capsys, tmp_path):
    assert run_main(describe, tmp_path) == 1
    assert capsys.readouterr().err.strip() == f"Error: {tmp_path} is a directory"


def test_empty_file(describe, capsys, tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("")
    assert run_main(describe, path) == 1
    assert capsys.readouterr().err.strip() == f"Error: {path} is empty"


def test_header_only(describe, capsys, tmp_path):
    path = write_csv(tmp_path, HEADER)
    assert run_main(describe, path) == 1
    assert capsys.readouterr().err.strip() == f"Error: {path} has no rows"


@pytest.mark.parametrize(
    "row",
    [
        GOOD_ROW.replace(",1.0,", ",abc,", 1),  # grade is not a number
        GOOD_ROW.replace("Tamara", ""),  # required first name missing
    ],
    ids=["text-grade", "missing-first-name"],
)
def test_invalid_row_is_an_error(describe, capsys, tmp_path, row):
    path = write_csv(tmp_path, HEADER, row)
    assert run_main(describe, path) == 1
    assert capsys.readouterr().err.startswith("Error:")


# ---- parsing ----------------------------------------------------------------

def test_one_row_maps_every_column(describe, records, tmp_path):
    path = write_csv(tmp_path, HEADER, GOOD_ROW)
    assert run_main(describe, path) == 0
    assert len(records) == 1
    record = records[0]
    assert record.index == 0
    assert record.hogwarts_house == "Ravenclaw"
    assert record.first_name == "Tamara"
    assert record.last_name == "Hsu"
    assert record.birthday == "2000-03-30"
    assert record.best_hand == "Left"
    for i, course in enumerate(COURSES, start=1):
        assert getattr(record, FIELDS[course]) == float(i), course


def test_empty_grade_becomes_none(describe, records, tmp_path):
    path = write_csv(tmp_path, HEADER, GOOD_ROW.replace(",1.0,", ",,", 1))
    assert run_main(describe, path) == 0
    assert records[0].arithmancy is None
    assert records[0].astronomy == 2.0


@pytest.mark.parametrize("dataset", [TRAIN, TEST], ids=["train", "test"])
def test_dataset_records_match_csv(describe, records, capsys, dataset):
    assert run_main(describe, dataset) == 0
    assert capsys.readouterr().err == ""

    expected = pd.read_csv(dataset)
    assert len(records) == len(expected)
    for record, (_, row) in zip(records, expected.iterrows()):
        for column, field in FIELDS.items():
            got = getattr(record, field)
            assert same(got, row[column]), (
                f"row {row['Index']} {column}: got {got!r}, csv {row[column]!r}"
            )


def test_test_dataset_has_no_house(describe, records):
    assert run_main(describe, TEST) == 0
    assert all(r.hogwarts_house is None for r in records)


@pytest.mark.parametrize("course", COURSES)
def test_missing_grades_are_none_not_nan(describe, records, course):
    assert run_main(describe, TRAIN) == 0
    values = [getattr(r, FIELDS[course]) for r in records]
    assert not any(v is not None and math.isnan(v) for v in values)
    assert values.count(None) == pd.read_csv(TRAIN)[course].isna().sum()


# ---- run as a script --------------------------------------------------------

def run_script(*args) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "describe.py", *map(str, args)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_script_on_train_dataset():
    result = run_script(TRAIN)
    assert result.returncode == 0, result.stderr


def test_script_without_argument():
    result = run_script()
    assert result.returncode == 1, result.stderr
    assert "Usage:" in result.stderr


def test_script_on_missing_file(tmp_path):
    result = run_script(tmp_path / "nope.csv")
    assert result.returncode == 1, result.stderr
    assert "Error: file not found" in result.stderr


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
