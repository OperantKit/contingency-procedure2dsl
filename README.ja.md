# contingency-procedure2dsl

:gb: [English README](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/README.md)

**論文の Method 節から、走らせられるスケジュールを取り出します。** 文章を渡すと式が返り、論文のどこを読んだかまで分かる Python のライブラリです。

<p align="center"><img src="https://raw.githubusercontent.com/OperantKit/contingency-procedure2dsl/main/docs/assets/extraction.svg" width="880" alt="英語の Method 節の文章。ラットを述べた句、並立スケジュールを述べた句、切替遅延を述べた句に色が付き、その下に取り出した注釈と式が同じ色で並ぶ"></p>

<p align="center"><i>同じ色が、読んだ箇所と取り出したものの対応です。文章は例のために作り、読み取りの結果から<a href="https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/assets/make_extraction_figure.py">スクリプト</a>で描きました。</i></p>

- **論文が、プログラムになります。** 出てくるのは [contingency-dsl](https://github.com/OperantKit/contingency-dsl) の式。追試は、打ち直しではなくここから始められます。
- **根拠が残ります。** どの句から読み取ったかと、読み取りの確信度が付きます。
- **条件も一緒に。** 種も系統も匹数も、注釈として取り出します。
- **何本でも同じ形に。** 手続きを集めて、比べたり並べたりできます。
- **原稿を外に送りません。** 読み取りは手元の規則だけ。API キーも要らず、同じ文章からは同じ結果が出ます。

```bash
pip install operantkit-contingency-procedure2dsl operantkit-contingency-dsl-py
```

Python 3.11 以上で使えます。2 つ目は式を文字列に書き出すパッケージです。import 名は `contingency_procedure2dsl` です。

## 図と同じ文章を、読ませてみる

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

日本語の「並立 VI 30-s VI 60-s スケジュール」も読みます。複数のフェーズや実験を含む論文は、分けて取り出せます。[読めるもの →](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/ja/coverage.md)

## 取り出した式の行き先

| 次にすること | パッケージ |
|---|---|
| 式を検査する | [contingency-dsl-py →](https://github.com/OperantKit/contingency-dsl-py) |
| 走らせて追試する | [operantkit-cli →](https://github.com/OperantKit/operantkit-cli) |
| もう一度 Method 節にして、元の論文と見比べる | [contingency-dsl2procedure →](https://github.com/OperantKit/contingency-dsl2procedure) |

## 論文と見比べてください

- **確信度が高くても、読み違えることがあります。** 「反応は並立 VI 30-s VI 60-s スケジュールに…」のように「並立」の直前に仮名が続くと、`VI 30-s` だけを取り出します (「反応は、並立…」なら読めます)。`source_text` を原文と比べてください。
- 読めない書き方もあります。日本語の「FI 60 秒」や、英語の「a DRL 10-s schedule」のように略語だけの DRL からは、式が出ません。
- 文章に書かれていないことは取り戻せません。3 段以上入れ子になった複合スケジュールは、平らな形で返ります。

## さらに詳しく

- [確信度、文章の中の位置、規則で読めないときに言語モデルを使う方法](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/docs/ja/details.md)
- [AI のコーディングエージェント向けの案内](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/AGENTS.md)

開発するときは、clone した中で `pip install -e ".[test]"` と `pytest` を実行します。

引用には [CITATION.cff](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/CITATION.cff) を使ってください。MIT ライセンスです。[LICENSE](https://github.com/OperantKit/contingency-procedure2dsl/blob/main/LICENSE) を参照してください。
