"""Draw extraction.svg: a made-up Method paragraph, with the passages the package read.

    pip install operantkit-contingency-procedure2dsl operantkit-contingency-dsl-py
    python docs/assets/make_extraction_figure.py
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from contingency_dsl import format_program, from_dict
from contingency_procedure2dsl import extract_all

TEXT = (
    "Four experimentally naive male Long-Evans rats served as subjects. "
    "Responses on the left and right levers were reinforced under a concurrent "
    "VI 30-s VI 60-s schedule with a 2-s changeover delay."
)
MONO = 'font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"'
SUBJECTS, SCHEDULE, COD = ("#ddf4ff", "#0969da"), ("#dafbe1", "#1a7f37"), ("#fbefff", "#8250df")
COLUMNS = 76


def main() -> None:
    report = extract_all(TEXT)
    marks = [None] * len(TEXT)
    passages = [(a.source_text, SUBJECTS) for a in report.annotations]
    passages += [(s.source_text, SCHEDULE) for s in report.schedules]
    passages += [(p.source_text, COD) for p in report.params]
    for passage, color in passages:
        start = TEXT.index(passage)
        marks[start : start + len(passage)] = [color] * len(passage)

    lines, start = [], 0
    while start < len(TEXT):
        end = len(TEXT) if len(TEXT) - start <= COLUMNS else TEXT.rindex(" ", start, start + COLUMNS)
        lines.append((start, end))
        start = end + 1

    program = format_program(from_dict(report.to_program())).splitlines()
    top = 40 + 34 * len(lines)
    height = top + 44 + 26 * len(program)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height}" role="img">',
        f'<rect width="880" height="{height}" rx="12" fill="#f6f8fa"/>',
    ]
    width = 10.7
    for row, (a, b) in enumerate(lines):
        y, i = 48 + 34 * row, a
        while i < b:
            j = i
            while j < b and marks[j] == marks[i]:
                j += 1
            x = 32 + (i - a) * width
            if marks[i]:
                out.append(f'<rect x="{x - 2:.1f}" y="{y - 20}" width="{(j - i) * width + 4:.1f}" height="27" rx="4" fill="{marks[i][0]}"/>')
            color = marks[i][1] if marks[i] else "#57606a"
            out.append(f'<text x="{x:.1f}" y="{y}" {MONO} font-size="17" fill="{color}" textLength="{(j - i) * width:.1f}" xml:space="preserve">{escape(TEXT[i:j])}</text>')
            i = j
    out.append(f'<path d="M440 {top - 2}v18m-7 -7l7 8l7 -8" stroke="#57606a" stroke-width="2" fill="none"/>')
    for row, line in enumerate(program):
        color = SUBJECTS if line.startswith("@") else COD if line.startswith("COD") else SCHEDULE
        out.append(f'<text x="32" y="{top + 44 + 26 * row}" {MONO} font-size="17" font-weight="700" fill="{color[1]}">{escape(line)}</text>')
    out.append("</svg>\n")
    Path(__file__).with_name("extraction.svg").write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
