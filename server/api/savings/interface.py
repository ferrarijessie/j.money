from datetime import date
from typing import NotRequired, Optional

from mypy_extensions import TypedDict


class SavingTypeInterface(TypedDict):
    name: str
    active: bool
    recurrent: NotRequired[bool]
    base_value: float
    end_date: NotRequired[Optional[date]]
    user_id: int


class SavingValueInterface(TypedDict):
    value: float
    month: int
    year: int
    type_id: int
    used: bool


class SavingValueUpdateInterface(TypedDict):
    value: float
    used: bool
