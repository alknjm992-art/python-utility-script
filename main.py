"""python-utility-script

مجموعة دوال مساعدة (بدون مكتبات خارجية) لتنظيف النصوص، الأرقام، القوائم،
والملفات. كل الدوال docstrings مدعومة، والملف مُختبر بواسطة test_main.py.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import string
from datetime import date, datetime
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

__all__ = [
    "to_snake_case",
    "to_camel_case",
    "slugify",
    "is_palindrome",
    "count_words",
    "count_chars",
    "strip_html",
    "truncate",
    "safe_filename",
    "chunk_list",
    "flatten",
    "unique",
    "dedupe_by",
    "group_by",
    "sort_by_key",
    "sum_by",
    "average",
    "median",
    "mode",
    "std_dev",
    "clamp",
    "scale",
    "percent_change",
    "round_half_up",
    "random_string",
    "random_int_inclusive",
    "sha256_hex",
    "file_size",
    "ensure_dir",
    "read_text",
    "write_text",
    "json_dumps",
    "json_loads",
    "retry",
    "timed",
    "flatten_dict",
    "merge_dicts",
    "chunk_string",
    "mask_secret",
    "parse_int",
    "parse_float",
    "parse_bool",
]

WORD_RE = re.compile(r"[A-Za-z\u0600-\u06FF]+")
CAMEL_RE = re.compile(r"(?<!^)(?=[A-Z])")
HTML_RE = re.compile(r"<[^>]+>")
MULTI_SPACE_RE = re.compile(r"\s+")
NON_SLUG_RE = re.compile(r"[^\w\u0600-\u06FF-]+")


def to_snake_case(text: str) -> str:
    """تحويل نص CamelCase أو جملة إلى snake_case."""
    if not text:
        return ""
    spaced = CAMEL_RE.sub("_", text.strip())
    cleaned = NON_SLUG_RE.sub("_", spaced)
    parts = [p for p in cleaned.split("_") if p]
    return "_".join(parts).lower()


def to_camel_case(text: str) -> str:
    """تحويل نص snake_case إلى camelCase."""
    parts = [p for p in to_snake_case(text).split("_") if p]
    if not parts:
        return ""
    head, *tail = parts
    return head + "".join(p.capitalize() for p in tail)


def slugify(text: str, max_len: int = 60) -> str:
    """تحويل نص إلى slug صالح للروابط (يدعم العربية)."""
    if not text:
        return ""
    lowered = text.strip().lower()
    slug = NON_SLUG_RE.sub("-", lowered)
    slug = re.sub(r"-{2,}", "-", slug).strip("-")
    if max_len > 0:
        slug = slug[:max_len].rstrip("-")
    return slug


def is_palindrome(text: str) -> bool:
    """فحص إن النص متماثل (يتجاهل المسافات وحالة الأحرف)."""
    letters = [c.lower() for c in text if c.isalnum()]
    return letters == letters[::-1]


def count_words(text: str) -> int:
    """عدد الكلمات في النص (عربي/إنجليزي)."""
    return len(WORD_RE.findall(text or ""))


def count_chars(text: str, ignore_spaces: bool = False) -> int:
    """عدد الأحرف، مع خيار تجاهل المسافات."""
    if not text:
        return 0
    if ignore_spaces:
        return sum(1 for c in text if not c.isspace())
    return len(text)


def strip_html(text: str) -> str:
    """إزالة وسوم HTML من النص."""
    if not text:
        return ""
    return MULTI_SPACE_RE.sub(" ", HTML_RE.sub(" ", text)).strip()


def truncate(text: str, length: int = 80, suffix: str = "...") -> str:
    """قص النص لطول محدد مع إضافة لاحقة."""
    if text is None:
        return ""
    if length <= 0:
        return ""
    if len(text) <= length:
        return text
    keep = max(0, length - len(suffix))
    return text[:keep] + suffix


def safe_filename(name: str, replacement: str = "_") -> str:
    """تنظيف اسم ملف من الرموز الخطرة."""
    if not name:
        return "untitled"
    cleaned = NON_SLUG_RE.sub(replacement, name.strip())
    cleaned = cleaned.strip(replacement)
    return (cleaned or "untitled")[:120]


def chunk_list(items: Sequence[Any], size: int) -> List[List[Any]]:
    """تقسيم قائمة إلى مجموعات بحجم محدد."""
    if size <= 0:
        raise ValueError("size must be positive")
    data = list(items)
    return [data[i : i + size] for i in range(0, len(data), size)]


def flatten(items: Iterable[Iterable[Any]]) -> List[Any]:
    """تسليط قائمة القوائم إلى قائمة واحدة."""
    out: List[Any] = []
    for group in items:
        for item in group:
            out.append(item)
    return out


def unique(items: Iterable[Any]) -> List[Any]:
    """إزالة التكرار مع الحفاظ على الترتيب."""
    seen = set()
    out = []
    for item in items:
        marker = item if isinstance(item, (str, int, float, bool, tuple)) else repr(item)
        if marker in seen:
            continue
        seen.add(marker)
        out.append(item)
    return out


def dedupe_by(items: Iterable[Any], key: Callable[[Any], Any]) -> List[Any]:
    """إزالة التكرار حسب دالة مفتاح."""
    seen = set()
    out = []
    for item in items:
        marker = key(item)
        if marker in seen:
            continue
        seen.add(marker)
        out.append(item)
    return out


def group_by(items: Iterable[Any], key: Callable[[Any], Any]) -> Dict[Any, List[Any]]:
    """تجميع العناصر في قاموس حسب المفتاح."""
    groups: Dict[Any, List[Any]] = {}
    for item in items:
        groups.setdefault(key(item), []).append(item)
    return groups


def sort_by_key(items: Iterable[Any], key: Callable[[Any], Any], reverse: bool = False) -> List[Any]:
    """ترتيب آمن حسب مفتاح مع fallback للخطأ."""
    data = list(items)
    try:
        return sorted(data, key=key, reverse=reverse)
    except TypeError:
        return sorted(data, key=lambda x: str(key(x)), reverse=reverse)


def sum_by(items: Iterable[Dict[str, Any]], field: str) -> float:
    """جمع قيمة حقل رقمي داخل قائمة قواميس."""
    total = 0.0
    for row in items:
        try:
            total += float(row.get(field, 0) or 0)
        except (TypeError, ValueError):
            continue
    return total


def average(values: Sequence[float]) -> float:
    """متوسط حسابي لقائمة أرقام."""
    if not values:
        return 0.0
    return sum(values) / len(values)


def median(values: Sequence[float]) -> float:
    """الوسيط الإحصائي."""
    if not values:
        return 0.0
    data = sorted(values)
    mid = len(data) // 2
    if len(data) % 2 == 1:
        return float(data[mid])
    return (data[mid - 1] + data[mid]) / 2.0


def mode(values: Sequence[Any]) -> Optional[Any]:
    """القيمة الأكثر تكرارًا."""
    if not values:
        return None
    counts: Dict[Any, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return max(counts.items(), key=lambda pair: pair[1])[0]


def std_dev(values: Sequence[float]) -> float:
    """الانحراف المعياري (مجتمع)."""
    if len(values) < 2:
        return 0.0
    mean = average(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    return math.sqrt(variance)


def clamp(value: float, low: float, high: float) -> float:
    """تقييد قيمة بين حدين."""
    if low > high:
        low, high = high, low
    return max(low, min(high, value))


def scale(value: float, src_min: float, src_max: float, dst_min: float, dst_max: float) -> float:
    """تحويل قيمة من مجال إلى مجال آخر."""
    if src_max == src_min:
        return dst_min
    ratio = (value - src_min) / (src_max - src_min)
    return dst_min + ratio * (dst_max - dst_min)


def percent_change(old: float, new: float) -> float:
    """نسبة التغير المئوية."""
    if old == 0:
        return 0.0
    return ((new - old) / abs(old)) * 100.0


def round_half_up(value: float, digits: int = 2) -> float:
    """تقريب لأقرب قيمة (نصف لأعلى)."""
    factor = 10 ** digits
    return math.floor(value * factor + 0.5) / factor