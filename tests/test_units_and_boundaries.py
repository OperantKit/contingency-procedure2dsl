"""Time units written as words, and names next to Japanese kana."""

from __future__ import annotations

import pytest

from contingency_procedure2dsl import extract_all, extract_schedule


def _ast(text: str) -> dict:
    result = extract_schedule(text)
    assert result is not None, text
    return result.ast


@pytest.mark.parametrize(
    ("written", "unit"),
    [
        ("60-s", "s"), ("60 s", "s"), ("60 sec", "s"), ("60-second", "s"), ("60 seconds", "s"),
        ("60 秒", "s"), ("60秒", "s"), ("60 秒間", "s"),
        ("60-ms", "ms"), ("60 msec", "ms"), ("60 milliseconds", "ms"), ("60 ミリ秒", "ms"),
        ("60-min", "min"), ("60 minutes", "min"), ("60-minute", "min"), ("60 分", "min"),
    ],
)
@pytest.mark.parametrize("name", ["FI", "VT", "variable-interval", "固定時隔"])
@pytest.mark.parametrize("after", ["", " schedule", "スケジュール"])
def test_the_unit_is_read_as_written(name: str, written: str, unit: str, after: str) -> None:
    ast = _ast(f"{name} {written}{after}")
    assert (ast["value"], ast["time_unit"]) == (60.0, unit)


@pytest.mark.parametrize("text", ["FR 5 schedule", "FR 5 second-order", "VR 20 sessions", "固定比率 5 分"])
def test_a_ratio_has_no_unit(text: str) -> None:
    assert "time_unit" not in _ast(text)


@pytest.mark.parametrize("before", ["反応をFI 60 秒で強化した。", "反応を FI 60 秒で強化した。"])
def test_an_abbreviation_can_follow_kana(before: str) -> None:
    ast = _ast(before)
    assert (ast["dist"], ast["domain"], ast["value"], ast["time_unit"]) == ("F", "I", 60.0, "s")


@pytest.mark.parametrize("before", ["反応は", "反応は、", "その後に", ""])
@pytest.mark.parametrize(("name", "code"), [("並立", "Conc"), ("多元", "Mult"), ("タンデム", "Tand")])
def test_a_combinator_can_follow_kana(before: str, name: str, code: str) -> None:
    ast = _ast(f"{before}{name} VI 30-s VI 60 秒 スケジュールによって強化した。")
    assert ast["combinator"] == code
    assert [c["value"] for c in ast["components"]] == [30.0, 60.0]


@pytest.mark.parametrize("text", ["非並立 VI 30-s VI 60-s", "混合液 VI 30-s VI 60-s", "再並立 VI 30-s VI 60-s"])
def test_a_combinator_inside_another_word_is_not_read(text: str) -> None:
    assert _ast(text)["type"] == "Atomic"


@pytest.mark.parametrize(
    ("text", "name", "value", "unit"),
    [
        ("Responses were reinforced under a DRL 10-s schedule.", "DRL", 10.0, "s"),
        ("DRO 2 minutes was in effect.", "DRO", 2.0, "min"),
        ("a DRH 5 schedule", "DRH", 5.0, None),
        ("反応はDRL 10 秒スケジュールで強化した。", "DRL", 10.0, "s"),
        ("低反応率分化強化 (DRL) 10-sスケジュール", "DRL", 10.0, "s"),
        ("他行動分化強化 (DRO) 500-msスケジュール", "DRO", 500.0, "ms"),
    ],
)
def test_differential_reinforcement_by_its_abbreviation(
    text: str, name: str, value: float, unit: str | None
) -> None:
    ast = _ast(text)
    assert (ast["type"], ast["modifier"], ast["value"]) == ("Modifier", name, value)
    assert ast.get("time_unit") == unit


def test_a_mention_without_a_value_is_not_a_schedule() -> None:
    assert extract_schedule("The DRL schedule was in effect for 10 sessions.") is None


def test_an_abbreviated_drl_does_not_displace_the_other_schedules() -> None:
    assert _ast("a VI 30-s schedule, then a DRL 5-s schedule")["dist"] == "V"
    assert _ast("concurrent VI 30-s VI 60-s schedule, then DRL 5-s")["combinator"] == "Conc"


@pytest.mark.parametrize(
    "text",
    ["切替遅延は 2 分とした。", "2 分の切替遅延を置いた。", "A 2-minute changeover delay was used."],
)
def test_parameters_read_the_same_units(text: str) -> None:
    (param,) = extract_all(text).params
    assert (param.ast["name"], param.ast["value"], param.ast["time_unit"]) == ("COD", 2.0, "min")
