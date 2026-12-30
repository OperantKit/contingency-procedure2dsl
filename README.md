# contingency-procedure2dsl

:jp: [日本語版 README](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/README.ja.md)

**Take a schedule you can run out of a published Method section.** Give this Python library the text, and it returns an expression, along with the passage it read.

<p align="center"><img src="https://raw.githubusercontent.com/OperantKit/contingency-procedure2dsl/main/docs/assets/extraction.svg" width="880" alt="A Method paragraph in English. The phrases about the rats, the concurrent schedule, and the changeover delay are colored, and the annotations and the expression taken from them are listed below in the same colors"></p>

<p align="center"><i>Matching colors link each passage to what was taken from it. The text was made up for the example, and a <a href="https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/assets/make_extraction_figure.py">script</a> drew the figure from the result.</i></p>

- **A paper becomes a program.** The output is a [contingency-dsl](https://github.com/OperantKit/contingency-dsl) expression, so a replication starts here and not at a blank file.
- **The evidence stays attached.** Each result carries the phrase it came from and a confidence.
- **Conditions come along.** Species, strain, and number of subjects are taken out as annotations.
- **Any number of papers, one form.** Collect procedures, then sort and compare them.
- **Your manuscript stays with you.** It reads by rules on your own computer. There is no API key, and the same text gives the same result.

```bash
pip install operantkit-contingency-procedure2dsl operantkit-contingency-dsl-py
```

Python 3.11 or newer. The second package writes the expression as text. Import this one as `contingency_procedure2dsl`.

## Read the text in the figure

```python
from contingency_dsl import format_program, from_dict
from contingency_procedure2dsl import extract_all

text = (
    "Four experimentally naive male Long-Evans rats served as subjects. "
    "Responses on the left and right levers were reinforced under a concurrent "
    "VI 30-s VI 60-s schedule with a 2-s changeover delay."
)
report = extract_all(text)
print(format_program(from_dict(report.to_program())))
# @species("rat")
# @strain("Long-Evans")
# @n(4)
# @history("naive")
# COD = 2s
# Conc(VI30s, VI60s)

print(report.primary_schedule.source_text)
# concurrent VI 30-s VI 60-s schedule with a 2-s changeover delay
```

It reads Japanese too, as in 「並立 VI 30-s VI 60-s スケジュール」. A paper with several phases or experiments can be taken apart. [What it reads →](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/en/coverage.md)

## Where the expression goes next

| Next step | Package |
|---|---|
| Check the expression | [contingency-dsl-py →](https://github.com/OperantKit/contingency-dsl-py) |
| Run it as a replication | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) |
| Write it back as a Method section, and compare with the paper | [contingency-dsl2procedure →](https://github.com/OperantKit/contingency-dsl2procedure) |

## Read it against the paper

- **A high confidence can still be wrong.** When a Japanese kana comes right before 「並立」 (concurrent), as in 「反応は並立 VI 30-s VI 60-s スケジュールに…」, it takes only `VI 30-s`. With a comma, 「反応は、並立…」, it reads the whole schedule. Compare `source_text` with the original.
- Some wordings are not read. Japanese 「FI 60 秒」 and an English DRL given only by its abbreviation, as in "a DRL 10-s schedule", give no expression.
- What the text does not say cannot be recovered. Compounds nested three or more levels deep come back flat.

## More

- [Confidence, positions in the text, and using a language model where the rules fail](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/en/details.md)
- [Notes for AI coding agents](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/AGENTS.md)

To work on this package, run `pip install -e ".[test]"` and `pytest` in a clone.

To cite this package, use [CITATION.cff](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/CITATION.cff). MIT License. See [LICENSE](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/LICENSE).
