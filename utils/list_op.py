import random
from typing import List, TypeVar,  Dict, Any
import copy


T = TypeVar("T")

def shuffle_list(lst: List[T]) -> List[T]:
    """Return a shuffled copy of the input list (original is unchanged)."""
    new_list = lst.copy()
    random.shuffle(new_list)
    return new_list

def pop_random(lst: List[T]) -> T:
    """Remove and return a random element from the list."""
    if not lst:
        raise ValueError("Cannot pop from an empty list")

    idx = random.randrange(len(lst))
    return lst.pop(idx)

def duplicate_by_field(data, field: str, default=1, deep=False):
    """
    Works with:
    - dicts
    - objects (ORM, classes)
    """

    result = []

    for item in data:
        # Try dict first, then object
        if isinstance(item, dict):
            count = item.get(field, default)
        else:
            count = getattr(item, field, default)

        if not isinstance(count, int) or count < 0:
            raise ValueError(f"{field} must be non-negative int")

        for _ in range(count):
            if deep:
                result.append(copy.deepcopy(item))
            else:
                result.append(item)

    return result

from sqlalchemy.inspection import inspect
import datetime
from enum import Enum

def serialize_value(value):
    if isinstance(value, datetime.datetime):
        return value.isoformat()
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, Enum):
        return value.value
    return value


def to_dict(obj, seen=None):
    if seen is None:
        seen = set()

    if obj in seen:
        return None

    seen.add(obj)

    result = {}
    mapper = inspect(obj)

    # Columns
    for column in mapper.mapper.column_attrs:
        value = getattr(obj, column.key)
        result[column.key] = serialize_value(value)

    # Relationships (SAFE)
    for rel in mapper.mapper.relationships:
        if rel.key not in mapper.unloaded:  # 🔥 prevents DB calls
            value = getattr(obj, rel.key)

            if value is None:
                result[rel.key] = None
            elif rel.uselist:
                result[rel.key] = [to_dict(v, seen) for v in value]
            else:
                result[rel.key] = to_dict(value, seen)

    return result
