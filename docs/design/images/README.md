# 概要の図

リポジトリの歩き方と、回路図の読み方を人が読み取るための図です。Claude Design のキャンバス「K155SeriesStructure README 図解」（https://claude.ai/artifact/XiuXBNhUsPimesZRMkRBZ6）で作図し、PNG に書き出しました。

- 回路の図ではありません。回路の図は `families/` と `patterns/` の `svg/` にあり、`scripts/gen_sch.py` の図定義から生成します。ここの図は `gen_sch.py` / `export_svg.py` / `verify_logic.py` の対象外です。
- 正本ではありません。内容の正本は下の表の「対応する箇所」です。食い違ったら正本を正とし、図を直します。
- 図を直すときは、キャンバスのアートボードを直してから書き出し直します。この PNG を画像編集で直しません。
- 件数（型番の数、図の数など）は図に入れていません。増えるたびに図が古くなるためです。

| ファイル | アートボード | 内容 | 対応する箇所 |
|---|---|---|---|
| `repo_map.png` | K155Map | `parts/` が型番から `families/`（トランジスタレベル）と `patterns/`（ゲートレベル）へ案内する。74 系と同じ構造は 7400SeriesStructure、ピン配置などは K155SeriesCollection | `README.md` 冒頭、`docs/DECISIONS.md` K2〜K4・K7 |
| `discharge_forms.png` | K155Discharge | 下側の出力トランジスタを切る回路。抵抗 1 本の形（2 入力 NAND）と、トランジスタを使う形（К155ЛА2）。要点だけの略図 | `families/ttl_k155/README.md` |
| `reading_guide.png` | K155Reading | 回路図の記号と約束 9 つと、読む順番 | `families/` と `patterns/` の各 README |
| `index_marks.png` | K155Marks | 型番の索引の欄の読み分け。「この資料」がある（確かめた）、「74 系の構造」だけがある（未照合）、どちらも空（案内なし）。3 行は索引からの例 | `parts/README.md` |
| `figure_pipeline.png` | K155Pipeline | 図の定義とシンボルから `.kicad_sch` と SVG を作り、`verify_logic.py` で確かめる流れ。比べるのは、トランジスタの図の接続、ゲートの図の動作、集積素子数、ERC | `scripts/`、`AGENTS.md` |

書き出し: 2026-12-24（`index_marks.png`・`figure_pipeline.png` は 2026-12-25）。

## 図の約束

- 図は基板の見た目にそろえています。緑の地が基板、白い字と線がシルク、四隅の金の輪が取付穴です。7400SeriesStructure・4000SeriesStructure の図と同じ約束です。
- 金の線は信号、水色は制御や補足（放電の図では、電荷を逃がす回路）です。色が見えなくても読めるよう、名前・ラベル・矢印でも同じことを示します。
- 太い枠の箱は入口や主役、細い枠の箱は読み物、破線の枠は「ここでは扱わない」範囲か、中身を省いた部分です。
- 文字は図の幅 1128 px に対して 12 px 以上で、ドットをくずさないよう 12 px の倍数にそろえ、2 倍の解像度で書き出します（64 色に減色）。
- 書体は患者長ひっく（hicc）さんのドット文字で、本文がマルミーニャ（x12y12pxMaruMinya）、型番・信号名・ファイル名がでんきチップ（x8y12pxDenkiChip）、大きい型番や値がヘッドアップデイジー（x14y24pxHeadUpDaisy）です。どれも SIL OFL 1.1。フォントのファイルはこのリポジトリに入れず、画像に描くだけです。
- でんきチップにはキリル文字がないので、キリル文字の型番は、小さい字をマルミーニャ、大きい字をヘッドアップデイジーで描きます。
