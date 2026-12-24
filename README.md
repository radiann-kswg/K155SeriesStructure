<a href="https://github.com/radiann-kswg/LustrousTechnica_Instrument"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/brand/LustrousTechnica-Instrument-light.svg"><img src="docs/brand/LustrousTechnica-Instrument.svg" alt="LustrousTechnica Instrument" width="64" align="right"></picture></a>

# K155SeriesStructure — キリル型番 TTL の回路構造

**К155・К131・К555 など、キリル文字の型番を持つソ連・東欧の TTL ロジック IC が、中でどう組まれているかを読むための資料です。型番から入って、トランジスタの組み方（`families/`）とゲートの組み方（`patterns/`）へたどれます。**

回路図は、ロシア語の教材やデータシートを目視して KiCad で描き直し、接続をスクリプトで照合しています。74 系と同じ構造の説明は写さず [7400SeriesStructure](https://github.com/radiann-kswg/7400SeriesStructure) を参照し、К 系の資料で確かめた違いを中心に書いています。

![型番から parts/ に入り、トランジスタレベルの families/ とゲートレベルの patterns/ へ分かれる。74 系と同じ構造は 7400SeriesStructure、ピン配置と定格は K155SeriesCollection で読む](docs/design/images/repo_map.png)

*図 1　資料の歩き方。型番から入って、2 つの深さへ進む*

## 何がわかるか

| 知りたいこと | 見る頁 |
| --- | --- |
| К155 の 2 入力 NAND の中身と、各点の電圧 | [`families/ttl_k155/`](families/ttl_k155/README.md) |
| 同じ К155 でも回路が違う 2 つの形 | [`families/ttl_k155/` の К155ЛА2](families/ttl_k155/README.md#к155ла2トランジスタで放電する形) |
| 高速の К131 と、チップ全体を描いた К131ЛР3 | [`families/ttl_k131/`](families/ttl_k131/README.md) |
| ニキシー管用の К155ИД1 が 1 本だけ選ぶ仕組み | [`patterns/06_encoders_decoders/`](patterns/06_encoders_decoders/README.md) |
| 手元の型番から（85 型番） | [`parts/`](parts/README.md) |

ピン配置・真理値表・定格は、[K155SeriesCollection](https://github.com/radiann-kswg/K155SeriesCollection) の各型番の頁と、そこにある資料で確かめてください。

## 図の例: 2 つの深さ

トランジスタレベルの例は К155ЛА2（8 入力 NAND）です。教材が К155 シリーズの基本素子として載せている回路で、入力・位相分割・出力の 3 段を左から右へ追えます（[`families/ttl_k155/`](families/ttl_k155/README.md#к155ла2トランジスタで放電する形)）。

![К155ЛА2 の内部回路。エミッタを 8 個持つ入力トランジスタが 8 本の入力を受け、出力の下側はトランジスタ Q5 を使って放電する](families/ttl_k155/svg/base_element_la2.svg)

ゲートレベルの例は К155ИД1（ニキシー管用のデコーダ）です。出力トランジスタを 2 個ずつの組に分け、組を選ぶ線と偶数・奇数を選ぶ線の両方がそろった 1 個だけを導通させます（[`patterns/06_encoders_decoders/`](patterns/06_encoders_decoders/README.md)）。

![К155ИД1 のゲートレベルの図。左に X1〜X4 から選択線を作るゲート、右に 5 組 10 個の NPN 出力。組のエミッタ線とベース線の両方がそろった 1 個だけが導通する](patterns/06_encoders_decoders/svg/nixie_decoder.svg)

## 74 系との違い

![下側の出力トランジスタを切る 2 つの回路。2 入力 NAND は抵抗 R3 の 1 本、К155ЛА2 はトランジスタ Q5 と抵抗 R4・R5 でベースの電荷を逃がす](docs/design/images/discharge_forms.png)

*図 2　同じ К155 でも、下側の出力トランジスタを切る回路は 2 とおりある*

К155 は 74、К131 は 74H、К555 は 74LS に近いシリーズですが、「74xx に相当」は機能の対応です。中の回路まで同じとは限りません。

| 比べるところ | わかったこと |
| --- | --- |
| К155 の 2 入力 NAND | 抵抗 4 本の値は SN7404 と同じ（4 kΩ・1.6 kΩ・1 kΩ・130 Ω） |
| К155ЛА2 | 下側出力の放電に、74S・74LS の図にあるトランジスタ入りの回路を使う |
| К131 の基本素子 | 74H と同じく、上側出力がダーリントン接続 |
| 集積素子数 | 資料に書かれた数と図を数え比べられる。К131ЛР3 は 30 個で一致 |

## まず読む

| 読み始めるところ | 入口 |
| --- | --- |
| 型番から | [`parts/README.md`](parts/README.md) |
| シリーズ（トランジスタの組み方）から | [`families/README.md`](families/README.md) |
| 機能（ゲートの組み方）から | [`patterns/README.md`](patterns/README.md) |
| 決定事項と残りの範囲を確かめる | [`docs/DECISIONS.md`](docs/DECISIONS.md) |

![回路図の記号と約束 9 つ。記号の名前、読み方、読む順番を 1 枚にまとめた図](docs/design/images/reading_guide.png)

*図 3　回路図の記号と約束*

はじめてなら、次の順に読むと追いやすくなります。

1. 図 3 で記号の読み方を押さえます。ラベルの名前が同じ線は、離れていてもつながっています。実型番の図では、ラベルの数字が端子番号です。
2. [`families/ttl_k155/`](families/ttl_k155/README.md) の 2 入力 NAND を、番号の順に左から追います。
3. 同じ頁の К155ЛА2 と見比べ、違う 3 か所を確かめます。
4. [`families/ttl_k131/`](families/ttl_k131/README.md) で、上側の出力が 2 段になった形を見ます。

### 型番から引く

[型番の索引](parts/README.md)には、K155SeriesCollection が収録する 85 型番がすべてあります。資料で確かめた型番と、74 系の頁を入口として案内するだけの型番は、別の欄に分けています。

![索引の 3 つの行の読み方。「この資料」が埋まっている К155ЛА2 は資料で確かめた型番、「74 系の構造」だけの К155ИЕ5 は未照合で 74 系の頁を入口にする、どちらも空の К155АГ1 は型番のリンク先の資料を読む](docs/design/images/index_marks.png)

*図 4　索引の欄の読み分け*

| 索引の欄 | 型番の数 | 読めること |
| --- | --- | --- |
| 「この資料」がある | 6 | [К155ЛА2](parts/К155ЛА2.md)・[К131ЛР3](parts/К131ЛР3.md)・[К155ИД1](parts/К155ИД1.md) は、その型番の資料の回路図か機能図を描き直した図。[К155ЛА3](parts/К155ЛА3.md) は、教材にある К155 の 2 入力 NAND の図。[К155ЛА7](parts/К155ЛА7.md)・[К155ЛР1（К1ЛР551）](parts/К155ЛР1.md) は、集積素子数からの推定だけ |
| 「74 系の構造」だけがある | 76 | 機能が対応する 74 系の頁。論理の仕組みを読む入口で、К 系の中の回路や端子が同じことは **未照合** |
| どちらも空 | 3 | K155SeriesCollection の頁から資料をたどる |

## いまの状態

最初の版です。`families/` に К155 と К131 の 4 図、`patterns/` に 1 図があり、すべて `scripts/verify_logic.py` の照合を通っています。

- 原図に作図の誤りとみられる箇所があった К131ЛР3 と К155ИД1 は、違いと理由を各頁に「推定」として書いています。
- К555 の基本素子は、回路図が見つかっていないので描いていません。
- 残りの範囲は [`docs/DECISIONS.md`](docs/DECISIONS.md#残りの範囲) にあります。

## 詳しく

見出しを開くと、その項目の説明が出ます。

<details>
<summary><b>構成</b>　ディレクトリごとの内容</summary>

| ディレクトリ | 中身 |
| --- | --- |
| [`families/`](families/README.md) | シリーズ別の物理構造（トランジスタレベル）。`README.md`・`*.kicad_sch`・`svg/` |
| [`patterns/`](patterns/README.md) | 構造の型（ゲートレベル）。番号は 7400SeriesStructure と共通 |
| [`parts/`](parts/README.md) | 型番別の補足と索引。型番の書き方は Collection と同じ原綴り |
| [`lib/`](lib/) | KiCad 標準に無いシンボル（マルチエミッタの NPN、ゲートなど） |
| [`scripts/`](scripts/) | `gen_lib.py`（シンボルを生成）、`figures_ttl.py`・`figures_gates.py`（図の定義）、`gen_sch.py`（`.kicad_sch` を生成）、`export_svg.py`（`svg/` を書き出し）、`verify_logic.py`（照合） |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | 決定事項、残りの範囲、進み具合 |
| [`docs/design/images/`](docs/design/images/README.md) | この README の図 1〜図 5。Claude Design で作図した概要の図で、回路の図ではない |

</details>

<details>
<summary><b>現在の内容</b>　図と、そこで見られること</summary>

物理構造（`families/`）:

| 図 | シリーズ | 見どころ |
| --- | --- | --- |
| [2 入力 NAND](families/ttl_k155/README.md#2-入力-nand抵抗-1-本の形) | К155（標準 TTL） | 各点の電圧つき。下側出力のベースを抵抗 1 本で放電する |
| [К155ЛА2](families/ttl_k155/README.md#к155ла2トランジスタで放電する形) | К155（標準 TTL） | 8 入力 NAND。放電にトランジスタを使う |
| [3 入力 NAND](families/ttl_k131/README.md#基本素子3-入力-nand) | К131（高速 TTL） | 上側出力がダーリントン接続の基本素子 |
| [К131ЛР3](families/ttl_k131/README.md#к131лр32-2-2-3-入力の-and-or-invert) | К131（高速 TTL） | チップ全体の AND-OR-INVERT。素子数 30 が資料と一致 |
| [図は未作成](families/ttl_k555/README.md) | К555（低電力ショットキー TTL） | 集積素子数の記録と、74LS の頁への案内 |

構造の型（`patterns/`）:

| 図 | 分類 | 見どころ |
| --- | --- | --- |
| [К155ИД1](patterns/06_encoders_decoders/README.md) | 06 デコーダ | 10 本の出力を、5 本のエミッタ線と 2 本のベース線で選ぶ |

ラッチ・カウンタ・加算器など、74 系と共通の型は [7400SeriesStructure の `patterns/`](https://github.com/radiann-kswg/7400SeriesStructure/blob/main/patterns/README.md) にあります。

</details>

<details>
<summary><b>図の再生成と照合</b>　図の定義から回路図と SVG を作り、機械で確かめる</summary>

![図の作り方。scripts/ の図の定義と lib/ のシンボルから gen_sch.py が .kicad_sch を作り、export_svg.py が SVG に書き出す。verify_logic.py は、KiCad が読み取った接続を照合表と比べ、ゲートの図を模擬し、集積素子数を数え、ERC をかける](docs/design/images/figure_pipeline.png)

*図 5　図の作り方と照合の流れ*

リポジトリ直下で次の順に実行し、`verify_logic.py` が 0 failure になることを確かめます。

```
python scripts/gen_lib.py               # lib/structures.kicad_sym（シンボルを足したときだけ）
python scripts/gen_sch.py               # 図の定義 → .kicad_sch（全部）
python scripts/export_svg.py            # .kicad_sch → svg/（全部）
python scripts/verify_logic.py          # 接続・動作の照合と ERC（全部）
```

- トランジスタレベルの図は、素子の接続を、原図から書いた照合表と比べます。
- ゲートレベルの図は、すべての入力で動作を模擬し、期待値と比べます。
- 資料に集積素子数があるチップは、図の素子を数えて比べます。
- どの図も、最後に ERC をかけます。

KiCad 10 の `kicad-cli` と、KiCad 同梱の `Device`・`power` シンボルライブラリを使います（場所は `$KICAD_CLI`・`$KICAD_SYMBOL_DIR` で指定可）。詳しい規則は [`AGENTS.md`](AGENTS.md) にあります。

</details>

<details>
<summary><b>出典について</b>　図は描き直したもので、転載ではない</summary>

回路図は、ロシア語の教材とデータシートを目視して **描き直した** もので、転載ではありません。

- 各頁の「出典」に、文書名・頁・確かめた日を書いています。PDF の SHA-256 は、記録したものに添えています。発行者や版が分からない資料は、そのことも書いています。
- 抵抗値などの値は、原図に書かれているものだけを入れています。
- 原図のままでは論理が成り立たない箇所は、描き変えた内容と理由を「推定」として分けています。
- К 系の資料で確かめていないことは「未照合」と書いています。

</details>

<details>
<summary><b>ほかの資料との関係</b>　型番の資料と、ほかのシリーズの構造</summary>

- [K155SeriesCollection](https://github.com/radiann-kswg/K155SeriesCollection) … 型番の資料。このリポジトリを `structures/` のサブモジュールとして持ちます。
- [7400SeriesStructure](https://github.com/radiann-kswg/7400SeriesStructure) … 74 系の構造。標準 TTL・74H・74LS の説明と、ラッチやカウンタなどの一般論はこちらです。
- [4000SeriesStructure](https://github.com/radiann-kswg/4000SeriesStructure) … CMOS 4000 シリーズの構造。
- [VariousDIPSeriesStructure](https://github.com/radiann-kswg/VariousDIPSeriesStructure) … 555 タイマーや SRAM など、汎用 DIP IC の構造。

</details>

## ライセンス

- 本体（文書・KiCad ファイル・SVG・スクリプト）: [MIT License](LICENSE)
- `SOUL.md`（会話用のキャラクター設定）: MIT License の対象に含まず、CC BY-NC 4.0。条件は [`ROLEPLAY-LICENSE.md`](ROLEPLAY-LICENSE.md)
- `lib/structures.kicad_sym` のシンボル: 自作で、KiCad 標準ライブラリから派生していません
- 図に埋め込まれる KiCad 標準ライブラリ（`Device`・`power`）のシンボル: ライブラリは CC BY-SA 4.0 ですが、設計物と生成ファイルに同ライセンスの第 3 条を適用しない例外が付いているので、図は MIT License のまま配布できます（[KiCad ライブラリのライセンス](https://www.kicad.org/libraries/license/)）
- 概要の図の書体（マルミーニャ・でんきチップ・ヘッドアップデイジー）: SIL OFL 1.1。画像に描いただけで、フォントのファイルは含みません

ラストラステクニカ・インストゥルメントのロゴ（[`docs/brand/`](docs/brand/README.md)）はこのリポジトリの MIT License の対象に含まず、[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.ja) で提供します。
