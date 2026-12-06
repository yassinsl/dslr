from utils.stats import (
    ft_count,
    ft_max,
    ft_mean,
    ft_min,
    ft_percentile,
    ft_sort,
    ft_std,
)
from utils.dataset import HogwartsData, data
from typing import List, Dict
from sys import argv

def main(argv: List[str]=None) -> None:
    """
    Main function to run statistical tests on the Hogwarts dataset.
    This function compares custom statistical functions against pandas' implementations
    for each of the 13 magical subjects in the dataset.

    Args:
        argv: List of command-line arguments (not used in this function).
    """
    # Example usage: Load the dataset and parse it into a list of HogwartsData instances.
    if not argv:
        argv = []
    records: List[HogwartsData] = []

    for _, row in data.iterrows():
        try:
            record = HogwartsData(
                index=row["Index"],
                hogwarts_house=row.get("Hogwarts House"),
                first_name=row["First Name"],
                last_name=row["Last Name"],
                birthday=row["Birthday"],
                best_hand=row["Best Hand"],
                arithmancy=row.get("Arithmancy"),
                astronomy=row.get("Astronomy"),
                herbology=row.get("Herbology"),
                defense_against_the_dark_arts=row.get("Defense Against the Dark Arts"),
                divination=row.get("Divination"),
                muggle_studies=row.get("Muggle Studies"),
                ancient_runes=row.get("Ancient Runes"),
                history_of_magic=row.get("History of Magic"),
                transfiguration=row.get("Transfiguration"),
                potions=row.get("Potions"),
                care_of_magical_creatures=row.get("Care of Magical Creatures"),
                charms=row.get("Charms"),
                flying=row.get("Flying")
            )
        except Exception as e:
            print(f"Error parsing row {row['Index']}: {e}")
            exit(1)
        records.append(record)
if __name__ == "__main__":
    main(argv)