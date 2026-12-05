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
    return math.floor(value * factor + 0.5) / factor"""python-utility-script (continued)

Additional utility functions: file operations, JSON helpers, retry logic,
timing utilities, dict helpers, string chunking, secret masking, parsing,
and a simple demo main block.
"""

# ---------------------------------------------------------------------------
# File helpers
# ---------------------------------------------------------------------------


def ensure_dir(path: str) -> None:
    """إنشاء مجلد إن لم يكن موجودًا (لا يرفع خطأ إذا كان موجودًا)."""
    os.makedirs(path, exist_ok=True)


def read_text(path: str, encoding: str = "utf-8") -> str:
    """قراءة ملف نصي وإرجاعه."""
    with open(path, encoding=encoding) as f:
        return f.read()


def write_text(path: str, content: str, encoding: str = "utf-8") -> None:
    """كتابة نص إلى ملف (ينشئ المجلدات تلقائيًا)."""
    ensure_dir(os.path.dirname(path) or ".")
    with open(path, "w", encoding=encoding) as f:
        f.write(content)


# ---------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------


def json_dumps(obj: Any, indent: int = 2, ensure_ascii: bool = False) -> str:
    """ترتيب JSON مُنسَّق."""
    return json.dumps(obj, indent=indent, ensure_ascii=ensure_ascii)


def json_loads(text: str, default: Any = None) -> Any:
    """فك ترميز JSON مع fallback لقيمة افتراضية."""
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default


# ---------------------------------------------------------------------------
# Retry decorator (lightweight)
# ---------------------------------------------------------------------------


def retry(
    attempts: int = 3,
    delay: float = 0.0,
    exceptions: Tuple[type, ...] = (Exception,),
    final: Optional[Callable[[Exception], None]] = None,
):
    """دالة زينة لإعادة المحاولة (لا تستخدم في main thread الثقيل)."""

    def decorator(func):
        def wrapper(*args, **kwargs):
            last = None
            for _ in range(attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last = e
            if final:
                final(last)
            raise last

        return wrapper

    return decorator


def timed(func):
    """طباعة وقت التنفيذ عند الاستدعاء."""
    import time

    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"⏱ {func.__name__}: {elapsed:.4f}s")
        return result

    return wrapper


# ---------------------------------------------------------------------------
# Dict helpers
# ---------------------------------------------------------------------------


def flatten_dict(
    d: Dict[str, Any], parent_key: str = "", sep: str = ".", ignore_none: bool = True
) -> Dict[str, Any]:
    """تفريغ قاموس مُدرّب إلى مستوى واحد (keys مفصولة بـ sep)."""
    items: List[Tuple[str, Any]] = []
    for key, value in d.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else key
        if isinstance(value, dict):
            items.extend(flatten_dict(value, new_key, sep, ignore_none).items())
        elif value is None and ignore_none:
            continue
        else:
            items.append((new_key, value))
    return dict(items)


def merge_dicts(
    *dicts: Dict[str, Any], override: bool = True
) -> Dict[str, Any]:
    """دمج عدة قواميس. الإعداد الافتراضي: الأحدث يoverride القديم."""
    merged: Dict[str, Any] = {}
    for d in dicts:
        if not isinstance(d, dict):
            continue
        merged.update(d) if override else merged.update({k: v for k, v in d.items() if k not in merged})
    return merged


# ---------------------------------------------------------------------------
# String chunking
# ---------------------------------------------------------------------------


def chunk_string(text: str, size: int, overlap: int = 0) -> List[str]:
    """تقسيم نص إلى قطع بحجم محدد مع تداخل اختياري."""
    if size <= 0:
        raise ValueError("size must be positive")
    text = text or ""
    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if overlap <= 0 or end >= len(text):
            break
        start += size - overlap
    return chunks


# ---------------------------------------------------------------------------
# Secret masking
# ---------------------------------------------------------------------------


def mask_secret(value: str, visible: int = 4, mask: str = "*") -> str:
    """إخفاء جزء من قيمة حساسة (كلمة مرور، Token)."""
    if not value:
        return value
    if len(value) <= visible * 2:
        return mask * len(value)
    prefix = value[:visible]
    suffix = value[-visible:] if visible > 0 else ""
    middle = mask * (len(value) - visible * 2)
    return prefix + middle + suffix


# ---------------------------------------------------------------------------
# Parsers
# ---------------------------------------------------------------------------


def parse_int(value: Any, default: int = 0) -> int:
    """تحليل قيمة إلى int مع fallback."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def parse_float(value: Any, default: float = 0.0) -> float:
    """تحليل قيمة إلى float مع fallback."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def parse_bool(value: Any, true_vals: Optional[Sequence[str]] = None) -> bool:
    """تحليل قيمة إلى bool."""
    if true_vals is None:
        true_vals = ("true", "1", "yes", "y", "on")
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in true_vals
    return bool(value)


# ---------------------------------------------------------------------------
# Demo main block (runs when executed directly)
# ---------------------------------------------------------------------------


def _demo():
    """أمثلة سريعة عند تشغيل الملف مباشرة."""
    # to_snake / to_camel
    print("to_snake:", to_snake_case("helloWorld"))
    print("to_camel:", to_camel_case("hello_world"))

    # slugify
    print("slugify:", slugify("تطبيق أندرويد جميل"))

    # palindrome
    print("is_palindrome:", is_palindrome("أ"))

    # word count
    txt = "مرحبا هذا نص اختبار بعدد الكلمات"
    print("count_words:", count_words(txt))

    # truncate
    print("truncate:", truncate("هذا نص طويل جداً للتقليل منه", 20))

    # safe_filename
    print("safe_filename:", safe_filename("file<name>.txt"))

    # chunk_list
    nums = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    print("chunk_list:", chunk_list(nums, 3))

    # average / median
    data = [10, 20, 30, 40, 50]
    print("average:", average(data))
    print("median:", median(data))

    # sha256
    print("sha256_hex:", sha256_hex("test"))

    # mask_secret
    print("mask_secret:", mask_secret("my-secret-token-12345"))

    # parse_*
    print("parse_int:", parse_int("42", -1))
    print("parse_float:", parse_float("3.14", -1.0))
    print("parse_bool:", parse_bool("yes"))


if __name__ == "__main__":
    _demo()