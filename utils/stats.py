def is_nan(x: float) -> bool:
    """
    Check if a given float value is NaN (Not a Number).
    """
    return x != x
def clean(values: list[float]) -> list[float]:
    """
    Clean a list of float values by replacing NaN values with None.
    """
    return [None if is_nan(value) else value for value in values]

def ft_count(values: list[float]) -> int:
    """
    Count the number of non-NaN values in a list of float values.
    """
    if not values:
        return 0
    return sum(1 for value in values if not is_nan(value))
def ft_mean(values: list[float]) -> float | None:
    """
    Calculate the mean of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    count = ft_count(values)
    if count == 0:
        return None
    return sum(value for value in values if value is not None) / count

def ft_min(values: list[float]) -> float:
    """
    Calculate the minimum of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    if not values:
        return float('nan')
    return min(values)

def ft_max(values: list[float]) -> float:
    """
    Calculate the maximum of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    if not values:
        return float('nan')
    return max(values)
def ft_std(values: list[float]) -> float | None:
    """
    Calculate the standard deviation of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    count = ft_count(values)
    if count < 2:
        return None
    mean = ft_mean(values)
    variance = sum((value - mean) ** 2 for value in values if value is not None) / (count - 1)
    return variance ** 0.5
def ft_sort(values: list[float]) -> list[float]:
    """
    Sort a list of float values in ascending order, ignoring NaN values.
    """
    values = clean(values)
    return sorted(value for value in values if value is not None)
def ft_percentile(values: list[float], p: float) -> float:
    """
    Calculate the p-th percentile of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    if not values:
        return float('nan')
    # Sort the values and calculate the index for the p-th percentile