"""Reads a price range out of a customer's question ("từ 15 đến 20 triệu", "dưới 5tr", "khoảng 10 triệu").

Used by the catalog-only answer when the AI advisor is unreachable. Amounts are Vietnamese retail prices in VND.
"""
import re

from app.repositories.product_repository import normalize_text

MILLION = 1_000_000
AROUND_SPREAD = 0.15  # "khoảng 10 triệu" means roughly 8.5 - 11.5 triệu

_NUMBER = r"(\d+(?:[.,]\d+)?)"
_UNIT = r"(?:trieu|tr|m|cu)"
# "15 den 20 trieu", "15-20tr", "15 toi 20 trieu": the unit sits after the second number and applies to both.
_RANGE = re.compile(_NUMBER + r"\s*(?:" + _UNIT + r")?\s*(?:den|toi|-|~)\s*" + _NUMBER + r"\s*" + _UNIT + r"\b")
_UPPER = re.compile(rf"(?:duoi|toi da|khong qua|nho hon|re hon)\s*{_NUMBER}\s*{_UNIT}\b")
_LOWER = re.compile(rf"(?:tren|tu|it nhat|lon hon|hon)\s*{_NUMBER}\s*{_UNIT}\b(?:\s*tro len)?")
_AROUND = re.compile(rf"(?:khoang|tam|co|gan|xap xi|quanh)\s*(?:gia\s*)?{_NUMBER}\s*{_UNIT}\b")
_PLAIN = re.compile(rf"{_NUMBER}\s*{_UNIT}\b")


def _million(text: str) -> int:
    return round(float(text.replace(",", ".")) * MILLION)


def parse_price_range(message: str) -> tuple[int | None, int | None] | None:
    """(min_price, max_price) in VND with None for an open end, or None when the message names no price."""
    text = normalize_text(message)
    if m := _RANGE.search(text):
        low, high = _million(m.group(1)), _million(m.group(2))
        return (min(low, high), max(low, high))
    if m := _UPPER.search(text):
        return (None, _million(m.group(1)))
    if m := _AROUND.search(text):
        centre = _million(m.group(1))
        return (round(centre * (1 - AROUND_SPREAD)), round(centre * (1 + AROUND_SPREAD)))
    if m := _LOWER.search(text):
        return (_million(m.group(1)), None)
    if m := _PLAIN.search(text):  # a lone "10 triệu" is read as a budget around that amount
        centre = _million(m.group(1))
        return (round(centre * (1 - AROUND_SPREAD)), round(centre * (1 + AROUND_SPREAD)))
    return None


def describe_range(low: int | None, high: int | None) -> str:
    """"từ 15 đến 20 triệu", "dưới 5 triệu", "trên 20 triệu" for the reply text."""
    fmt = lambda v: f"{v / MILLION:g}"  # noqa: E731 - tiny local formatter
    if low is not None and high is not None:
        return f"từ {fmt(low)} đến {fmt(high)} triệu"
    if high is not None:
        return f"dưới {fmt(high)} triệu"
    return f"trên {fmt(low or 0)} triệu"
