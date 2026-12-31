"""Reads the name of a schedule that stands inside a sentence.

These are the names that contingency-dsl2procedure writes for the components of a
compound and for what follows a response, such as ``DRL 5-s (2-s limited hold)``.
"""

from __future__ import annotations

import re

from ..vocab_reverse import AMOUNT, COMBINATOR_REVERSE, TIME_UNIT, UNIT_END, time_unit

_TIME = rf"(\d+(?:\.\d+)?)\s*-?\s*({TIME_UNIT}){UNIT_END}"
_PR_STEPS = {
    "線形": "linear", "hodos": "hodos", "指数": "exponential", "幾何": "geometric",
}
_PR_PARAMS = {
    "start": "pr_start", "開始値": "pr_start",
    "step": "pr_increment", "増分": "pr_increment",
    "ratio": "pr_ratio", "比率": "pr_ratio",
}
_ATTACHED = re.compile(
    rf"(?P<hold>(?P<h1>{_TIME})\s+limited\s+hold|リミテッドホールド\s*(?P<h2>{_TIME}))"
    rf"|(?P<timeout>(?P<t1>{_TIME})\s+(?P<en>resetting|non-resetting)\s+timeout"
    rf"|(?P<ja>反応で再開する|反応で再開しない)タイムアウト\s*(?P<t2>{_TIME}))"
    r"|(?P<n1>\d+(?:\.\d+)?)\s+(?P<u1>\w+?)s?\s+removed\s+per\s+response"
    r"|各反応で(?P<n2>\d+(?:\.\d+)?)(?P<u2>\w+?)を除去",
    re.IGNORECASE,
)


def read_schedule_name(name: str) -> dict | None:
    """Read the name of one schedule inside a sentence, such as ``DRL 5-s``.

    ``None`` when the whole name is not understood.
    """
    name = name.strip(" 、,")
    # What is attached to the schedule is the last pair of parentheses.
    m = re.fullmatch(r"(.+?)\s*(?:\(([^()]+)\)|（([^（）]+)）)", name)
    if m:
        attached = _read_attached(m[2] or m[3])
        if attached:
            inner = read_schedule_name(m[1])
            return {**inner, **attached} if inner else None

    m = re.fullmatch(rf"([FVR])([RIT])\s*{AMOUNT}", name, re.IGNORECASE)
    if m:
        ast: dict = {
            "type": "Atomic", "dist": m[1].upper(), "domain": m[2].upper(),
            "value": float(m[3]),
        }
        return {**ast, "time_unit": time_unit(m[4])} if m[4] else ast

    m = re.fullmatch(rf"(DR[LHO])\s*{AMOUNT}", name, re.IGNORECASE)
    if m:
        ast = {"type": "Modifier", "modifier": m[1].upper(), "value": float(m[2])}
        return {**ast, "time_unit": time_unit(m[3])} if m[3] else ast

    m = re.fullmatch(
        r"(?:(\w+)\s+progressive-ratio|(\w+?)漸進比率)(?:\s*\(([^()]+)\))?",
        name, re.IGNORECASE,
    )
    if m:
        step = (m[1] or m[2]).lower()
        ast = {"type": "Modifier", "modifier": "PR", "pr_step": _PR_STEPS.get(step, step)}
        for part in (m[3] or "").split(","):
            key, _, value = part.partition("=")
            if key.strip() in _PR_PARAMS and re.fullmatch(r"\d+(?:\.\d+)?", value.strip()):
                ast[_PR_PARAMS[key.strip()]] = float(value)
            elif part:
                return None  # these parentheses belong to another component
        return ast

    m = re.fullmatch(
        r"Lag\s+(\d+)(?:\s*[(（](?:sequences\s+of\s+)?(\d+)"
        r"(?:\s+responses|反応を1系列とする)[)）])?",
        name, re.IGNORECASE,
    )
    if m:
        return {
            "type": "Modifier", "modifier": "Lag",
            "value": float(m[1]), "length": int(m[2] or 1),
        }

    m = re.fullmatch(
        r"(?:second-order\s+|二次)(.+?)\s*[(（](.+):(?:brief\s+stimulus|簡略刺激)[)）]",
        name, re.IGNORECASE,
    )
    if m:
        overall, unit = read_schedule_name(m[1]), read_schedule_name(m[2])
        if overall and unit:
            return {"type": "SecondOrder", "overall": overall, "unit": unit}
        return None

    m = re.fullmatch(
        r"(?:repeated\s+|反復)(.+?)\s*[(（](\d+)(?:\s+repetitions?|回)[)）]",
        name, re.IGNORECASE,
    )
    if m:
        inner = read_schedule_name(m[1])
        if inner is None:
            return None
        return {
            "type": "Modifier", "modifier": "Repeat", "value": int(m[2]), "inner": inner,
        }

    m = re.fullmatch(
        r"percentile\s+\((?P<t1>\w+)\s+at\s+or\s+(?P<d1>below|above)\s+the\s+"
        r"(?P<r1>\d+(?:\.\d+)?)(?:st|nd|rd|th)\s+percentile(?:,\s*window=(?P<w1>\d+))?\)"
        r"|パーセンタイル（(?P<t2>\w+)の第(?P<r2>\d+(?:\.\d+)?)百分位(?P<d2>以下|以上)"
        r"(?:、ウィンドウ=(?P<w2>\d+))?）",
        name, re.IGNORECASE,
    )
    if m:
        ast = {
            "type": "Modifier", "modifier": "Pctl",
            "pctl_target": m["t1"] or m["t2"],
            "pctl_rank": float(m["r1"] or m["r2"]),
            "pctl_dir": (
                "below" if (m["d1"] or m["d2"]).lower() in ("below", "以下") else "above"
            ),
        }
        window = m["w1"] or m["w2"]
        return {**ast, "pctl_window": int(window)} if window else ast

    for read in (_read_stateful, _read_aversive, _read_trial_based, _read_compound):
        ast = read(name)
        if ast is not None:
            return ast

    kind = {
        "continuous reinforcement": "CRF", "連続強化": "CRF",
        "extinction": "EXT", "消去": "EXT",
    }.get(name.lower())
    return {"type": "Special", "kind": kind} if kind else None


def _read_attached(text: str) -> dict | None:
    """A limited hold, a timeout and a response cost, or ``None`` for other text."""
    out: dict = {}
    for part in re.split(r"、|,\s*", text):
        m = _ATTACHED.fullmatch(part.strip())
        if m is None:
            return None
        if m["hold"]:
            value, unit = re.fullmatch(_TIME, m["h1"] or m["h2"], re.IGNORECASE).groups()
            out["limitedHold"] = float(value)
            out["limitedHoldUnit"] = time_unit(unit)
        elif m["timeout"]:
            value, unit = re.fullmatch(_TIME, m["t1"] or m["t2"], re.IGNORECASE).groups()
            out["timeout"] = {
                "duration": float(value),
                "durationUnit": time_unit(unit),
                "resetOnResponse": (m["en"] or m["ja"]).lower()
                in ("resetting", "反応で再開する"),
            }
        else:
            unit = m["u1"] or m["u2"]
            out["responseCost"] = {
                "amount": float(m["n1"] or m["n2"]),
                "unit": {"トークン": "token", "ポイント": "point"}.get(unit, unit.lower()),
            }
    return out


def read_components(text: str) -> list[dict] | None:
    """Read a list of names separated by spaces, such as ``DRL 5-s VI 30-s``.

    ``None`` unless every word belongs to a name.
    """
    words = _split(text.strip(), " ")
    failed: set[int] = set()

    def read(start: int) -> list[dict] | None:
        if start == len(words):
            return []
        if start in failed:
            return None
        for stop in range(len(words), start, -1):
            ast = read_schedule_name(" ".join(words[start:stop]))
            if ast is not None:
                rest = read(stop)
                if rest is not None:
                    return [ast, *rest]
        failed.add(start)
        return None

    return read(0) or None


def _split(text: str, separators: str) -> list[str]:
    """Split at the separators that are outside parentheses."""
    out, depth = [""], 0
    for char in text:
        if char in separators and depth == 0:
            out.append("")
            continue
        depth += (char in "(（") - (char in ")）")
        out[-1] += char
    return [part.strip() for part in out if part.strip()]


def _inside(name: str, before: str) -> tuple[re.Match, list[str]] | None:
    """``before`` followed by one pair of parentheses: the match and its parts."""
    m = re.match(before + r"\s*[(（]", name, re.IGNORECASE)
    if m is None or name[-1] not in ")）":
        return None
    inner = name[m.end():-1]
    return m, _split(inner, ";" if ";" in inner else ",、")


def _quantity(text: str) -> dict | None:
    m = re.fullmatch(AMOUNT, text.strip(), re.IGNORECASE)
    if m is None:
        return None
    return {"value": float(m[1]), "time_unit": time_unit(m[2])} if m[2] else {"value": float(m[1])}


def _read_labelled(parts: list[str], labels: dict[str, str]) -> dict | None:
    """``10-s CS-US interval`` or ``CS-US 間隔 10-s``, for each part."""
    out = {}
    for part in parts:
        for label, key in labels.items():
            if part.lower().endswith(label.lower()):
                value = _quantity(part[: -len(label)])
            elif part.lower().startswith(label.lower()):
                value = _quantity(part[len(label):])
            else:
                continue
            if value is not None:
                out[key] = value
                break
        else:
            return None
    return out


def _read_stateful(name: str) -> dict | None:
    found = _inside(name, r"(?:adjusting|調整)")
    if found:
        target = {
            "reinforcement delay": "delay", "強化遅延": "delay",
            "ratio requirement": "ratio", "比率要件": "ratio",
            "reinforcer magnitude": "amount", "強化子量": "amount",
        }.get(found[1][0].lower())
        values = _read_labelled(found[1][1:], {
            "initial value": "adj_start", "初期値": "adj_start",
            "step": "adj_step", "調整幅": "adj_step",
            "lower bound": "adj_min", "下限": "adj_min",
            "upper bound": "adj_max", "上限": "adj_max",
        })
        if target is None or values is None:
            return None
        return {
            "type": "AdjustingSchedule", "adj_target": target,
            "adj_min": None, "adj_max": None, **values,
        }
    m = re.fullmatch(
        r"(?:interlocking|インターロッキング)\s*[(（](?:initial\s+ratio|初期比率)\s+"
        rf"R0=(\d+)[,、]\s*(?:time\s+window|時間窓)\s+T={_TIME}[)）]",
        name, re.IGNORECASE,
    )
    if m:
        return {
            "type": "InterlockingSchedule", "interlock_R0": int(m[1]),
            "interlock_T": {"value": float(m[2]), "time_unit": time_unit(m[3])},
        }
    return None


def _read_aversive(name: str) -> dict | None:
    found = _inside(
        name,
        r"(?:(?P<Sidman>Sidman\s+avoidance|Sidman\s*回避)"
        r"|(?P<DiscrimAv>discriminated\s+avoidance|弁別回避)"
        r"|(?P<Escape>free-operant\s+escape|自由オペラント逃避))",
    )
    if found is None:
        return None
    kind, parts = found[0].lastgroup, found[1]
    params: dict = {}
    if kind == "DiscrimAv":
        mode = {
            "fixed-duration mode": "fixed", "固定持続モード": "fixed",
            "response-terminated mode": "response_terminated",
            "反応終端モード": "response_terminated",
        }.get(parts[0].lower())
        if mode is None:
            return None
        params["mode"] = mode
        parts = parts[1:]
    values = _read_labelled(parts, {
        "shock-shock interval": "SSI", "SS 間隔": "SSI",
        "response-shock interval": "RSI", "RS 間隔": "RSI",
        "CS-US interval": "CSUSInterval", "CS-US 間隔": "CSUSInterval",
        "intertrial interval": "ITI", "試行間間隔": "ITI",
        "safe period": "SafeDuration", "安全期間": "SafeDuration",
        "maximum US duration": "MaxShock", "最大 US": "MaxShock",
        "maximum exposure": "MaxShock", "最大暴露時間": "MaxShock",
        "US duration": "ShockDuration", "US 持続": "ShockDuration",
    })
    if values is None:
        return None
    return {"type": "AversiveSchedule", "kind": kind, "params": {**params, **values}}


_COUNTS = {
    "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9,
}


def _read_trial_based(name: str) -> dict | None:
    found = _inside(
        name,
        r"(?:(?P<identity>identity\s+matching-to-sample|同一見本合わせ)"
        r"|(?P<arbitrary>arbitrary\s+matching-to-sample|任意見本合わせ)"
        r"|(?P<GoNoGo>Go/NoGo\s+discrimination|Go/NoGo\s*弁別))",
    )
    if found is None:
        return None
    kind, parts = found[0].lastgroup, found[1]
    ast: dict = {"type": "TrialBased"}
    if kind == "GoNoGo":
        ast["trial_type"] = "GoNoGo"
    else:
        ast.update(trial_type="MTS", mts_type=kind)
    outcomes = {
        "correct responses": "consequence", "正反応": "consequence",
        "responses on go trials": "consequence", "go 試行での反応": "consequence",
        "incorrect responses": "incorrect", "誤反応": "incorrect",
        "misses": "incorrect", "見逃し": "incorrect",
        "false alarms": "falseAlarm", "誤警報": "falseAlarm",
    }
    for part in parts:
        label, colon, what = part.partition(":")
        if colon and label.lower() in outcomes:
            timeout = re.fullmatch(rf"{_TIME}(?:\s+timeout|のタイムアウト)", what.strip(), re.IGNORECASE)
            outcome = (
                {
                    "type": "Atomic", "dist": "F", "domain": "T",
                    "value": float(timeout[1]), "time_unit": time_unit(timeout[2]),
                }
                if timeout else read_schedule_name(what)
            )
            if outcome is None:
                return None
            ast[outcomes[label.lower()]] = outcome
            continue
        m = re.fullmatch(r"(\w+)\s+comparison\s+stimuli|比較刺激(\d+)個", part)
        if m:
            count = m[1] or m[2]
            if not (count in _COUNTS or count.isdecimal()):
                return None
            ast["comparisons"] = _COUNTS.get(count) or int(count)
            continue
        value = _read_labelled([part], {
            "response window": "window", "反応ウィンドウ": "window",
            "inter-trial interval": "ITI", "試行間間隔": "ITI",
        })
        if value is None:
            return None
        for key, amount in value.items():
            number, unit = ("responseWindow", "responseWindowUnit") if key == "window" else (
                "ITI", "ITI_unit"
            )
            ast[number], ast[unit] = amount["value"], amount.get("time_unit", "s")
    return ast


def _read_compound(name: str) -> dict | None:
    """A compound with parameters: ``(concurrent FR 5 VI 9-s; 2-s changeover delay)``."""
    if name[0] not in "(（" or len(_split(name, " ")) != 1:
        return None
    inner = name[1:-1]
    parts = _split(inner, ";" if ";" in inner else "、")
    if not parts:
        return None
    first, *rest = parts
    for full_name, code in COMBINATOR_REVERSE.items():
        if not first.lower().startswith(f"{full_name.lower()} "):
            continue
        components = read_components(first[len(full_name):])
        params = _read_compound_params(rest)
        if components is None or len(components) < 2 or params is None:
            return None
        ast = {"type": "Compound", "combinator": code, "components": components}
        return {**ast, "params": params} if params else ast
    return None


def _read_compound_params(parts: list[str]) -> dict | None:
    out: dict = {}
    pair = r"from\s+component\s+(\d+)\s+to\s+component\s+(\d+)"
    pair_ja = r"成分(\d+)→成分(\d+)の"
    for part in parts:
        def match(pattern: str, part: str = part) -> re.Match | None:
            return re.fullmatch(pattern, part, re.IGNORECASE)

        value = _read_labelled([part], {
            "base changeover delay": "base", "基本切替遅延": "base",
            "changeover delay": "COD", "切替遅延": "COD",
            "blackout between components": "BO", "成分間のブラックアウト": "BO",
        })
        if value:
            if "base" in value:
                out.setdefault("COD", {})["base"] = value["base"]
            else:
                out.update(value)
        elif m := match(rf"{_TIME}\s+changeover\s+delay\s+{pair}"):
            out.setdefault("COD", {}).setdefault("directional", []).append({
                "from": int(m[3]), "to": int(m[4]), "value": float(m[1]),
                "time_unit": time_unit(m[2]),
            })
        elif m := match(rf"{pair_ja}切替遅延\s+{_TIME}"):
            out.setdefault("COD", {}).setdefault("directional", []).append({
                "from": int(m[1]), "to": int(m[2]), "value": float(m[3]),
                "time_unit": time_unit(m[4]),
            })
        elif m := match(r"(\d+)(?:-response\s+fixed-ratio\s+changeover|反応の固定比率切替)"):
            out["FRCO"] = {"value": float(m[1])}
        elif m := match(r"(.+?)\s+punished\s+under\s+(.+)|(.+?)を\s*(.+?)\s*で罰"):
            what, schedule = m[1] or m[3], read_schedule_name(m[2] or m[4])
            if schedule is None:
                return None
            punish = out.setdefault("PUNISH", {})
            if what.lower() in ("changeover responses", "切替反応"):
                punish["changeover"] = schedule
            elif n := re.fullmatch(rf"changeovers\s+{pair}|{pair_ja}切替", what):
                punish.setdefault("directional", []).append({
                    "from": int(n[1] or n[3]), "to": int(n[2] or n[4]), "schedule": schedule,
                })
            elif n := re.fullmatch(r"responses\s+on\s+component\s+(\d+)|成分(\d+)への反応", what):
                punish.setdefault("component", []).append({
                    "component": int(n[1] or n[2]), "schedule": schedule,
                })
            else:
                return None
        elif match(r"punishment\s+of\s+changeover\s+responses\s+only|罰は切替反応だけ"):
            out["target"] = "changeover"
        elif m := match(r"block\s+of\s+(\d+)\s+reinforcers|(\d+)強化のブロック"):
            out["count"] = {"value": float(m[1] or m[2])}
        elif m := match(rf"onset\s+after\s+{_TIME}|{_TIME}\s*経過後に開始"):
            out["onset"] = {"value": float(m[1] or m[3]), "time_unit": time_unit(m[2] or m[4])}
        else:
            return None
    return out
