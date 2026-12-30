# 結果の詳しい見方と、言語モデルによる補助

:gb: [English](../en/details.md)

## 結果の詳しい見方

Method 節の一節から、スケジュール、切り替え遅延、被験体の情報を取り出します。

```python
from contingency_procedure2dsl import extract_all, extract_schedule

text = (
    "Four experimentally naive male Long-Evans rats served as subjects. "
    "Responses on the left and right levers were reinforced under a concurrent "
    "VI 30-s VI 60-s schedule with a 2-s changeover delay."
)
report = extract_all(text)
schedule = report.primary_schedule
print(schedule.ast["combinator"])  # Conc
print([(c["dist"] + c["domain"], c["value"]) for c in schedule.ast["components"]])  # [('VI', 30.0), ('VI', 60.0)]
print(schedule.source_text)  # concurrent VI 30-s VI 60-s schedule with a 2-s changeover delay
print([(p.ast["name"], p.ast["value"]) for p in report.params])  # [('COD', 2.0)]
print([(a.ast["keyword"], a.ast["positional"]) for a in report.annotations])
# [('species', 'rat'), ('strain', 'Long-Evans'), ('n', 4), ('history', 'naive')]

program = report.to_program()  # Program の AST の dict: schedule + param_decls + program_annotations
print(program["schedule"] == schedule.ast)  # True

print(extract_schedule("The procedure was similar to that of Experiment 1."))  # None
```

この一節では、スケジュールの確信度は `0.85` で、130〜193 文字目から読み取られています (`schedule.confidence`、`schedule.span`)。program の辞書は contingency-dsl の AST スキーマに従います。contingency-dsl のテキストとして出力するには [contingency-dsl-py](https://github.com/OperantKit/contingency-dsl-py) の `from_dict` と `format_program` に渡し、実行するには [contingency-py](https://github.com/OperantKit/contingency-py) を使います。

## 任意の言語モデルによる補助

`llm` の追加指定で `anthropic` のクライアントを入れます。

```bash
pip install "operantkit-contingency-procedure2dsl[llm]"
```

`extract_all_with_fallback(text)` はまず規則で読み、スケジュールが見つからないか確信度がしきい値 (既定は 0.5) より低いときだけ、文章を Anthropic の API に送ります。`llm` の追加指定と、環境変数 `ANTHROPIC_API_KEY` (または `api_key=`) の API キーが必要です。上の例の一節に同じ呼び出しをしても、規則の確信度が十分なので API には届きません。`contingency_procedure2dsl.extractors.llm` の `extract_schedule_llm` は API を直接呼びます。

言語モデルによる補助のテストは代わりのクライアントで行っていて、実際の API に対しては行っていません。
