# Results in detail, and the language-model fallback

:jp: [日本語版](../ja/details.md)

## Results in detail

Extract the schedule, the changeover delay, and the subject details from a Method-section passage:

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

program = report.to_program()  # Program AST dict: schedule + param_decls + program_annotations
print(program["schedule"] == schedule.ast)  # True

print(extract_schedule("The procedure was similar to that of Experiment 1."))  # None
```

For this passage the schedule has confidence `0.90` and was read from characters 130–193 (`schedule.confidence`, `schedule.span`). The program dictionary follows the contingency-dsl AST schema; to print it as contingency-dsl text, pass it to `from_dict` and `format_program` from [contingency-dsl-py](https://github.com/OperantKit/contingency-dsl-py), and to run it, use [contingency-py](https://github.com/OperantKit/contingency-py).

## Optional language-model fallback

Install the `llm` extra, which brings in the `anthropic` client:

```bash
pip install "operantkit-contingency-procedure2dsl[llm]"
```

`extract_all_with_fallback(text)` runs the rules first and sends the text to the Anthropic API only when no schedule is found or its confidence is below a threshold (0.5 by default). It needs the `llm` extra and an API key in the `ANTHROPIC_API_KEY` environment variable (or `api_key=`). The same call on the example passage above does not reach the API, because the rules are confident enough. `extract_schedule_llm` in `contingency_procedure2dsl.extractors.llm` calls the API directly.

The language-model fallback is tested with a stand-in client, not against the live API.
