"""Reverse vocabulary: natural language terms → DSL components.

Inverts the mapping from contingency-dsl2procedure's vocabulary.py.
Supports both JEAB (English) and JABA (Japanese) terminology.
"""

from __future__ import annotations

import re

# --- Distribution: full name → code ---

DISTRIBUTION_REVERSE: dict[str, str] = {
    # English
    "fixed": "F", "variable": "V", "random": "R",
    # Japanese
    "固定": "F", "変動": "V", "ランダム": "R",
}

# --- Domain: full name → code ---

DOMAIN_REVERSE: dict[str, str] = {
    # English
    "ratio": "R", "interval": "I", "time": "T",
    # Japanese
    "比率": "R", "時隔": "I", "時間": "T",
}

# --- Combinator: full name → code ---

COMBINATOR_REVERSE: dict[str, str] = {
    # English
    "concurrent": "Conc", "chained": "Chain", "alternative": "Alt",
    "conjunctive": "Conj", "tandem": "Tand", "multiple": "Mult",
    "mixed": "Mix", "overlay": "Overlay", "interpolated": "Interpolate",
    # Japanese
    "並立": "Conc", "連鎖": "Chain", "二択": "Alt",
    "連言": "Conj", "タンデム": "Tand", "多元": "Mult",
    "混合": "Mix", "重畳": "Overlay", "挿入": "Interpolate",
}

# --- Special schedule: full name → kind ---

SPECIAL_REVERSE: dict[str, str] = {
    "extinction": "EXT", "消去": "EXT",
    "continuous reinforcement": "CRF", "連続強化": "CRF",
    "crf": "CRF", "ext": "EXT",
}

# --- Time units ---

_TIME_UNIT_REVERSE: dict[str, str] = {
    "milliseconds": "ms", "millisecond": "ms", "msec": "ms", "ms": "ms", "ミリ秒": "ms",
    "seconds": "s", "second": "s", "secs": "s", "sec": "s", "s": "s", "秒": "s",
    "minutes": "min", "minute": "min", "mins": "min", "min": "min", "分": "min",
}
TIME_UNIT = "|".join(sorted(_TIME_UNIT_REVERSE, key=len, reverse=True))

# Word boundaries against Latin letters and digits only. ``\b`` finds none
# between a Latin letter and kana or kanji, which Japanese prose writes without
# a space ("反応をFI 60-sスケジュール").
WORD_START = r"(?<![A-Za-z0-9_])"
# Keeps the `s` of `schedule` from being read as a unit, and `second-order`.
UNIT_END = r"(?![A-Za-z0-9_]|-order)"

# A number and, in the second group, the unit if there is one.
AMOUNT = rf"(\d+(?:\.\d+)?)(?:\s*-?\s*({TIME_UNIT}){UNIT_END})?"


def time_unit(written: str) -> str:
    """Return the DSL unit (``ms``, ``s``, ``min``) of a unit as written."""
    return _TIME_UNIT_REVERSE[written.lower()]


# --- Abbreviation pattern ---
# Matches: FR5, VI 30-s, VR 20, FI30s, VI30-s, VI 2 minutes, FI 60 秒, etc.
ABBREV_PATTERN = re.compile(
    rf"{WORD_START}([FVR])([RIT])\s*{AMOUNT}",
    re.IGNORECASE,
)

# --- Full name pattern ---
# Matches: "fixed-ratio 5", "variable-interval 30-s", "固定比率 5", etc.
_dist_names = "|".join(re.escape(k) for k in DISTRIBUTION_REVERSE)
_domain_names = "|".join(re.escape(k) for k in DOMAIN_REVERSE)
FULL_NAME_PATTERN = re.compile(
    rf"({_dist_names})[\-\s]*({_domain_names})"
    rf"\s*(?:\([A-Z]{{2}}\))?\s*{AMOUNT}",
    re.IGNORECASE,
)

# --- Parameter patterns ---
PARAM_PATTERNS: dict[str, re.Pattern] = {
    "COD": re.compile(
        rf"(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s+changeover\s+delay"
        rf"|切替遅延\s*(?:が|は|の)?\s*(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})"
        rf"|(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s*の?\s*切替遅延",
        re.IGNORECASE,
    ),
    "LH": re.compile(
        rf"(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s+limited\s+hold"
        rf"|リミテッドホールド\s*(?:が|は|の)?\s*(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})"
        rf"|(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s*の?\s*リミテッドホールド",
        re.IGNORECASE,
    ),
    "BO": re.compile(
        rf"(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s+blackout"
        rf"|ブラックアウト\s*(?:が|は|の)?\s*(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})"
        rf"|(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s*の?\s*ブラックアウト",
        re.IGNORECASE,
    ),
    "RD": re.compile(
        rf"(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s+delay\s+was\s+imposed\b"
        rf"|(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s+(?:reinforcement\s+)?delay\b"
        rf"|(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT})\s*の?\s*(?:強化)?遅延\s*(?:が|を)",
        re.IGNORECASE,
    ),
}

# FRCO is count-based (no time unit), handled separately from PARAM_PATTERNS
FRCO_PATTERN = re.compile(
    r"(?:fixed-ratio\s+)?(\d+)(?:-response)?\s+(?:fixed-ratio\s+)?changeover"
    r"|(\d+)\s*(?:反応)?\s*の?\s*固定比率切替",
    re.IGNORECASE,
)
