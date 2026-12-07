from  pydantic import BaseModel
from typing import List, Optional
import pandas as pd



class HogwartsData(BaseModel):
    """Data model representing a student record from the Hogwarts House classification dataset.
    This Pydantic model validates and parses student metadata and academic scores across
    13 magical subjects (typically loaded from `dataset_train.csv` or `dataset_test.csv`).
    Empty string fields from raw CSV rows are automatically coerced to `None` to handle
    missing grades (`NaN`) and unlabeled test-set targets cleanly.

    Attributes:
        index: Unique zero-based row identifier for the student record.
        hogwarts_house: Target label (`Gryffindor`, `Hufflepuff`, `Ravenclaw`, or `Slytherin`).
            Defaults to `None` when parsing unlabeled test data.
        first_name: Student's given name.
        last_name: Student's family name.
        birthday: Date of birth formatted as `YYYY-MM-DD`.
        best_hand: Dominant wand hand (`Left` or `Right`).
        arithmancy: Grade in Arithmancy, or `None` if missing.
        astronomy: Grade in Astronomy, or `None` if missing.
        herbology: Grade in Herbology, or `None` if missing.
        defense_against_the_dark_arts: Grade in Defense Against the Dark Arts, or `None` if missing.
        divination: Grade in Divination, or `None` if missing.
        muggle_studies: Grade in Muggle Studies, or `None` if missing.
        ancient_runes: Grade in Ancient Runes, or `None` if missing.
        history_of_magic: Grade in History of Magic, or `None` if missing.
        transfiguration: Grade in Transfiguration, or `None` if missing.
        potions: Grade in Potions, or `None` if missing.
        care_of_magical_creatures: Grade in Care of Magical Creatures, or `None` if missing.
        charms: Grade in Charms, or `None` if missing.
        flying: Grade in Flying, or `None` if missing.
    """
    index: int
    hogwarts_house: str | None = None
    first_name: str
    last_name: str
    birthday: str
    best_hand: str
    arithmancy: float | None = None
    astronomy: float | None = None
    herbology: float | None = None
    defense_against_the_dark_arts: float | None = None
    divination: float | None = None
    muggle_studies: float | None = None
    ancient_runes: float | None = None
    history_of_magic: float | None = None
    transfiguration: float | None = None
    potions: float | None = None
    care_of_magical_creatures: float | None = None
    charms: float | None = None
    flying: float | None = None

def load_dataset(path: str) -> pd.DataFrame:
    """Read a CSV file and check it is usable. Raises ValueError with a clear message."""
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        raise ValueError(f"file not found: {path}") from None
    except IsADirectoryError:
        raise ValueError(f"{path} is a directory") from None
    except PermissionError:
        raise ValueError(f"permission denied: {path}") from None
    except pd.errors.EmptyDataError:
        raise ValueError(f"{path} is empty") from None
    if df.empty:
        raise ValueError(f"{path} has no rows")
    return df
