"""Tiny helpers to convert between "HH:MM" text and minutes since midnight.

The solver works with whole minutes, while the API talks in "HH:MM" strings.
"""


def to_minutes(hhmm: str) -> int:
    hours, minutes = hhmm.split(":")
    return int(hours) * 60 + int(minutes)


def to_hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"
