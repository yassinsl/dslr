from utils.stats import (
    ft_count,
    ft_max,
    ft_mean,
    ft_min,
    ft_percentile,
    ft_sort,
    ft_std,
)
from utils.data_loader import HogwartsData, load_dataset
from typing import List
import sys


def main(argv: List[str]) -> None:
    """Load the dataset given on the command line and parse it into HogwartsData records."""
    if len(argv) != 2:
        print("Usage: python describe.py <dataset.csv>", file=sys.stderr)
        sys.exit(1)
    try:
        df = load_dataset(argv[1])
        df.columns = [c.lower().replace(" ", "_") for c in df.columns]
        df = df.astype(object).where(df.notna(), None)
        data_records: List[HogwartsData] = [
            HogwartsData(**row) for row in df.to_dict(orient="records")
        ]
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv)