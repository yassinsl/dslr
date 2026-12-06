def is_nan(x: float) -> bool:
    """
    Check if a given float value is NaN (Not a Number).
    """
    return x != x


def clean(values: list[float]) -> list[float]:
    """
    Return the values with every missing entry (NaN or None) removed.
    """
    return [value for value in values if value is not None and not is_nan(value)]


def ft_count(values: list[float]) -> int:
    """
    Count the number of non-missing values in a list of float values.
    """
    count = 0
    for _ in clean(values):
        count += 1
    return count


def ft_sum(values: list[float]) -> float:
    """
    Sum the non-missing values in a list of float values.
    """
    total = 0.0
    for value in clean(values):
        total += value
    return total


def ft_mean(values: list[float]) -> float | None:
    """
    Calculate the mean of a list of float values, ignoring NaN values.
    """
    count = ft_count(values)
    if count == 0:
        return None
    return ft_sum(values) / count


def ft_min(values: list[float]) -> float:
    """
    Calculate the minimum of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    if not values:
        return float('nan')
    smallest = values[0]
    for value in values[1:]:
        if value < smallest:
            smallest = value
    return smallest


def ft_max(values: list[float]) -> float:
    """
    Calculate the maximum of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    if not values:
        return float('nan')
    largest = values[0]
    for value in values[1:]:
        if value > largest:
            largest = value
    return largest


def ft_std(values: list[float]) -> float | None:
    """
    Calculate the sample standard deviation (ddof=1, like pandas)
    of a list of float values, ignoring NaN values.
    """
    values = clean(values)
    count = ft_count(values)
    if count < 2:
        return None
    mean = ft_mean(values)
    squared = 0.0
    for value in values:
        squared += (value - mean) ** 2
    return (squared / (count - 1)) ** 0.5


def _merge(left: list[float], right: list[float]) -> list[float]:
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged

def _merge_sort(values: list[float]) -> list[float]:
    if len(values) <= 1:
        return values
    middle = len(values) // 2
    return _merge(_merge_sort(values[:middle]), _merge_sort(values[middle:]))


def ft_sort(values: list[float]) -> list[float]:
    """
    Sort a list of float values in ascending order, dropping NaN values.
    """
    return _merge_sort(clean(values))

def ft_percentile(values: list[float], p: float) -> float:
    """
    Calculate the p-th percentile of a list of float values, ignoring NaN values.
    Uses linear interpolation between the two closest ranks (pandas' default).
    """
    sorted_values = ft_sort(values)
    n = len(sorted_values)

    if n == 0:
        return float('nan')
    position = (n - 1) * p / 100
    lower_index = int(position)
    fraction = position - lower_index
    if lower_index + 1 >= n:
        return sorted_values[lower_index]
    lower_value = sorted_values[lower_index]
    upper_value = sorted_values[lower_index + 1]
    return lower_value + (upper_value - lower_value) * fraction
