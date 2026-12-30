"""What follows an error in ``MTS`` and ``GoNoGo`` survives the round trip."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict
from contingency_dsl2procedure import compile_method

from contingency_procedure2dsl import extract_schedule
from contingency_procedure2dsl.extractors.schedule import extract_gonogo

ERRORS = [
    "incorrect=EXT",
    "incorrect=FT10s",
    "incorrect=EXT, falseAlarm=FT10s",
    "incorrect=FT500ms, falseAlarm=EXT",
    "incorrect=FT5s, falseAlarm=FT10s",
    "incorrect=RR 5, falseAlarm=EXT",
]


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize("errors", ERRORS)
def test_gonogo_errors_round_trip(errors: str, style: str) -> None:
    source = f"GoNoGo(responseWindow=5s, consequence=CRF, {errors}, ITI=10s)"
    ast = to_dict(parse(source))
    result = extract_schedule(compile_method(ast, style=style).procedure)
    assert result is not None
    for key in ("incorrect", "falseAlarm", "consequence"):
        assert result.ast[key] == ast["schedule"][key], key


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize("consequence", ["CRF", "EXT", "VR 3", "VI 30-s", "FI 500-ms"])
@pytest.mark.parametrize("errors", ["incorrect=FT5s", "incorrect=EXT, falseAlarm=FT10s"])
def test_gonogo_consequence_round_trip(consequence: str, errors: str, style: str) -> None:
    source = f"GoNoGo(responseWindow=5s, consequence={consequence}, {errors}, ITI=10s)"
    ast = to_dict(parse(source))
    result = extract_schedule(compile_method(ast, style=style).procedure)
    assert result is not None
    assert result.ast["trial_type"] == "GoNoGo"
    for key in ("incorrect", "falseAlarm", "consequence"):
        assert result.ast[key] == ast["schedule"][key], key


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize("incorrect", ["EXT", "CRF", "FT5s", "FR 3", "VI 30-s", "RR 5"])
def test_mts_incorrect_round_trip(incorrect: str, style: str) -> None:
    source = f"MTS(comparisons=3, consequence=CRF, incorrect={incorrect}, ITI=5s)"
    ast = to_dict(parse(source))
    result = extract_schedule(compile_method(ast, style=style).procedure)
    assert result is not None
    assert result.ast["incorrect"] == ast["schedule"]["incorrect"]


@pytest.mark.parametrize("nogo", ["NoGo", "No-Go"])
@pytest.mark.parametrize(
    "text",
    [
        "A Go/NoGo discrimination procedure was used. Responses during the 5-s response "
        "window on Go trials produced a reinforcer (continuous reinforcement). "
        "{0} trials without a response were followed by a 3-s timeout. "
        "Responses on {0} trials were followed by a 10-s timeout.",
        "Go/NoGo 弁別手続きを使用した。Go 試行の 5-s 反応時間内の反応に対して強化子が呈示された"
        "（連続強化）。{0} 試行での無反応に対しては3-sのタイムアウトが設定された。"
        "{0} 試行での反応には10-sのタイムアウトが設定された。",
    ],
)
def test_a_correct_withhold_is_not_read_as_a_miss(text: str, nogo: str) -> None:
    result = extract_gonogo(text.format(nogo))
    assert result is not None
    assert result.ast["incorrect"] == {"type": "Special", "kind": "EXT"}
    assert result.ast["falseAlarm"]["value"] == 10.0
