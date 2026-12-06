
import math
import sys
from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.stats import (  # noqa: E402
    ft_count,
    ft_max,
    ft_mean,
    ft_min,
    ft_percentile,
    ft_sort,
    ft_std,
)

TOLERANCE = 1e-6
DATASET = ROOT / "datasets" / "dataset_train.csv"

COURSES = [
    "Arithmancy",
    "Astronomy",
    "Herbology",
    "Defense Against the Dark Arts",
    "Divination",
    "Muggle Studies",
    "Ancient Runes",
    "History of Magic",
    "Transfiguration",
    "Potions",
    "Care of Magical Creatures",
    "Charms",
    "Flying",
]

PERCENTILES = [25, 50, 75]

DATA = pd.read_csv(DATASET)


def column(course: str) -> tuple[list[float], pd.Series]:
    """Return the raw values (NaN kept) as a plain list, and the pandas Series."""
    series = DATA[course]
    return series.tolist(), series


def assert_close(name: str, course: str, got, expected: float) -> None:
    assert got is not None, f"{name}({course}) returned None, pandas = {expected}"
    assert not math.isnan(got), f"{name}({course}) returned NaN, pandas = {expected}"
    diff = abs(got - expected)
    assert diff < TOLERANCE, (
        f"{name}({course}): got {got!r}, pandas {expected!r}, diff {diff:.3e}"
    )


def test_all_13_courses_present():
    assert len(COURSES) == 13
    missing = [c for c in COURSES if c not in DATA.columns]
    assert not missing, f"courses missing from {DATASET.name}: {missing}"


@pytest.mark.parametrize("course", COURSES)
def test_count(course):
    values, series = column(course)
    assert ft_count(values) == series.count()


@pytest.mark.parametrize("course", COURSES)
def test_mean(course):
    values, series = column(course)
    assert_close("ft_mean", course, ft_mean(values), series.mean())


@pytest.mark.parametrize("course", COURSES)
def test_std(course):
    values, series = column(course)
    assert_close("ft_std", course, ft_std(values), series.std())  # ddof=1


@pytest.mark.parametrize("course", COURSES)
def test_min(course):
    values, series = column(course)
    assert_close("ft_min", course, ft_min(values), series.min())


@pytest.mark.parametrize("course", COURSES)
def test_max(course):
    values, series = column(course)
    assert_close("ft_max", course, ft_max(values), series.max())


@pytest.mark.parametrize("course", COURSES)
def test_sort(course):
    values, series = column(course)
    got = ft_sort(values)
    expected = series.dropna().sort_values().tolist()
    assert len(got) == len(expected), (
        f"ft_sort({course}): {len(got)} values, pandas {len(expected)}"
    )
    worst = max(abs(g - e) for g, e in zip(got, expected))
    assert worst < TOLERANCE, f"ft_sort({course}): max diff {worst:.3e}"


@pytest.mark.parametrize("p", PERCENTILES, ids=lambda p: f"{p}%")
@pytest.mark.parametrize("course", COURSES)
def test_percentile(course, p):
    values, series = column(course)
    # pandas default interpolation is "linear", same as describe()
    assert_close(f"ft_percentile[{p}]", course, ft_percentile(values, p), series.quantile(p / 100))


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
