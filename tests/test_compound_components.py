"""The components of a compound survive the round trip through the prose."""

from __future__ import annotations

import pytest
from contingency_dsl import parse, to_dict
from contingency_dsl2procedure import compile_method

from contingency_procedure2dsl import extract_schedule
from contingency_procedure2dsl.extractors.names import read_components

COMPONENTS = [
    "DRL5s", "DRO 0.5-s", "DRL5s LH2s", "PR(linear, start=1, increment=2)", "PR(hodos)",
    "FR2(FI5s)", "FR2(FI5s) LH3s", "Lag 5", "Lag(5, length=4)",
    "Pctl(IRT, 50, window=20)", "Repeat(3, FR10)", "Repeat(2, FR2(FI5s))",
    "VI30s LH5s", "VI 2.5s", "CRF", "EXT", "EXT LH5s",
    "VI30s TO(duration=10s, reset_on_response=true)",
    'VI30s ResponseCost(amount=2, unit="token")',
    "Adj(delay, start=10s, step=1s)", "Adj(ratio, start=5, step=2, min=1, max=40)",
    "Interlocking(R0=16, T=80s)", "Sidman(SSI=20s, RSI=5s)",
    "DiscriminatedAvoidance(CSUSInterval=10s, ITI=3min, mode=fixed, ShockDuration=0.5s)",
    "DiscriminatedAvoidance(CSUSInterval=10s, ITI=3min, mode=response_terminated, MaxShock=2min)",
    "Escape(SafeDuration=5s)", "Escape(SafeDuration=5s, MaxShock=1min)",
    "MTS(comparisons=3, consequence=CRF, incorrect=FT5s, ITI=6s, type=identity)",
    "MTS(comparisons=12, consequence=VR3, incorrect=DRL5s LH2s, ITI=6s)",
    "GoNoGo(responseWindow=5s, consequence=PR(hodos), incorrect=EXT, falseAlarm=FT10s, ITI=6s)",
    "Conc(VI30s, FR5, COD=2s)", "Conc(VI30s, DRL5s, COD=2s, COD(2->1)=5s, FRCO=4)",
    "Conc(VI30s, FR5, PUNISH(changeover)=FR1)", "Conc(VI30s, FR5, PUNISH(1->2)=FR1)",
    "Conc(VI30s, FR5, PUNISH(2)=VI9s)", "Chain(FR5, FI10s, BO=7s)",
    "Overlay(DRL5s, FR1, target=changeover)",
    "Interpolate(FI15min, FI1min, count=16, onset=3min)",
    "Repeat(3, Conc(VI30s, VI60s, COD=2s))", "Repeat(3, Tand(FR5, FI5s))",
    "Tand(PR(hodos), Conc(VR8, FI5s))", "Tand(VI60s, FT8s)", "Chain(FR5, Alt(FR10, FT30s))",
    "Tand(Tand(FR5, Alt(FR2, DRL5s), BO=3s), Tand(VR10, FI9s))",
]


def _plain(node: object) -> object:
    """Without the keys that say nothing."""
    if isinstance(node, dict):
        return {key: _plain(value) for key, value in node.items() if value is not None}
    return [_plain(value) for value in node] if isinstance(node, list) else node


@pytest.mark.parametrize("style", ["jeab", "jaba"])
@pytest.mark.parametrize("frame", ["Mult({0}, FI9s)", "Chain(FR7, {0})", "Conc({0}, {0})"])
@pytest.mark.parametrize("component", COMPONENTS)
def test_a_component_round_trip(component: str, frame: str, style: str) -> None:
    ast = to_dict(parse(frame.format(component)))["schedule"]
    text = compile_method({"type": "Program", "schedule": ast}, style=style).procedure
    result = extract_schedule(text)
    assert result is not None
    assert _plain(result.ast) == _plain(ast)


@pytest.mark.parametrize(
    "text",
    [
        "Responses were reinforced under a concurrent schedule of VI 30 s and FR 5.",
        "Pigeons responded under a concurrent VI 30-s, FR 5 arrangement.",
        "Rats were exposed to a concurrent VI 30-s FR 5 schedule for 2.5 h.",
    ],
)
def test_prose_that_is_not_generated_is_still_read(text: str) -> None:
    result = extract_schedule(text)
    assert result is not None
    assert [c["dist"] + c["domain"] for c in result.ast["components"]] == ["VI", "FR"]


def test_a_list_that_is_not_understood_as_a_whole_is_not_guessed() -> None:
    assert read_components("DRL 5-s something VI 30-s") is None
    assert read_components("concurrent VI 30-s VI 60-s extinction") is None


def test_an_outer_combinator_is_not_replaced_by_an_inner_one() -> None:
    text = "Responses were reinforced under a concurrent chained FR 5 FI 30-s VI 20-s schedule."
    result = extract_schedule(text)
    assert result is not None
    assert result.ast["combinator"] == "Conc"


@pytest.mark.parametrize(
    "text",
    [
        "Responses were reinforced under a concurrent DRL 5 sec (2 s limited hold) VI 2 minutes schedule.",
        "反応は並立 DRL 5 秒（リミテッドホールド 2 秒） VI 2 分スケジュールに従って強化された。",
    ],
)
def test_units_written_out_in_a_list(text: str) -> None:
    result = extract_schedule(text)
    assert result is not None
    assert result.ast["components"] == [
        {"type": "Modifier", "modifier": "DRL", "value": 5.0, "time_unit": "s",
         "limitedHold": 2.0, "limitedHoldUnit": "s"},
        {"type": "Atomic", "dist": "V", "domain": "I", "value": 2.0, "time_unit": "min"},
    ]
