<a href="https://github.com/radiann-kswg/LustrousTechnica_Instrument"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/brand/LustrousTechnica-Instrument-light.svg"><img src="docs/brand/LustrousTechnica-Instrument.svg" alt="LustrousTechnica Instrument" width="64" align="right"></picture></a>

# K155SeriesStructure — キリル型番 TTL の回路構造

**К155・К131・К555 など、キリル文字の型番を持つソ連・東欧の TTL ロジック IC が、中でどう組まれているかを読むための資料です。型番から入って、トランジスタの組み方（`families/`）とゲートの組み方（`patterns/`）へたどれます。**

回路図は、ロシア語の教材やデータシートを目視して KiCad で描き直し、接続をスクリプトで照合しています。74 系と同じ構造の説明は写さず [7400SeriesStructure](https://github.com/radiann-kswg/7400SeriesStructure) を参照し、К 系の資料で確かめた違いを中心に書いています。

![型番から parts/ に入り、トランジスタレベルの families/ とゲートレベルの patterns/ へ分かれる。74 系と同じ構造は 7400SeriesStructure、ピン配置と定格は K155SeriesCollection で読む](docs/design/images/repo_map.png)

## 何がわかるか

| 知りたいこと | 見る頁 |
| --- | --- |
| К155 の 2 入力 NAND の中身と、各点の電圧 | [`families/ttl_k155/`](families/ttl_k155/README.md) |
| 同じ К155 でも回路が違う 2 つの形 | [`families/ttl_k155/` の К155ЛА2](families/ttl_k155/README.md#к155ла2トランジスタで放電する形) |
| 高速の К131 と、チップ全体を描いた К131ЛР3 | [`families/ttl_k131/`](families/ttl_k131/README.md) |
| ニキシー管用の К155ИД1 が 1 本だけ選ぶ仕組み | [`patterns/06_encoders_decoders/`](patterns/06_encoders_decoders/README.md) |
| 手元の型番から（85 型番） | [`parts/`](parts/README.md) |

ピン配置・真理値表・定格は、[K155SeriesCollection](https://github.com/radiann-kswg/K155SeriesCollection) の各型番の頁と、そこにある資料で確かめてください。

## 74 系との違い

![下側の出力トランジスタを切る 2 つの回路。2 入力 NAND は抵抗 R3 の 1 本、К155ЛА2 はトランジスタ Q5 と抵抗 R4・R5 でベースの電荷を逃がす](docs/design/images/discharge_forms.png)

К155 は 74、К131 は 74H、К555 は 74LS に近いシリーズですが、「74xx に相当」は機能の対応です。中の回路まで同じとは限りません。

| 比べるところ | わかったこと |
| --- | --- |
| К155 の 2 入力 NAND | 抵抗 4 本の値は SN7404 と同じ（4 kΩ・1.6 kΩ・1 kΩ・130 Ω） |
| К155ЛА2 | 下側出力の放電に、74S・74LS の図にあるトランジスタ入りの回路を使う |
| К131 の基本素子 | 74H と同じく、上側出力がダーリントン接続 |
| 集積素子数 | 資料に書かれた数と図を数え比べられる。К131ЛР3 は 30 個で一致 |

## まず読む

![回路図の記号と約束 9 つ。記号の名前、読み方、読む順番を 1 枚にまとめた図](docs/design/images/reading_guide.png)

1. 上の図で記号の読み方を押さえます。
2. [`families/ttl_k155/`](families/ttl_k155/README.md) の 2 入力 NAND を、番号の順に左から追います。
3. 同じ頁の К155ЛА2（下の図）と見比べ、違う 3 か所を確かめます。
4. [`parts/`](parts/README.md) で手元の型番を引きます。「この資料」の欄が空の型番は、74 系の頁で論理の仕組みを読めます。

![К155ЛА2 の内部回路。エミッタを 8 個持つ入力トランジスタが 8 本の入力を受け、出力の下側はトランジスタ Q5 を使って放電する](families/ttl_k155/svg/base_element_la2.svg)

*К155 シリーズの基本素子として教材に載っている、К155ЛА2（8 入力 NAND）の回路*

ラベルの名前が同じ線は、離れていてもつながっています。実型番の図では、ラベルの数字が端子番号です。

## いまの状態

最初の版です。`families/` に К155 と К131 の 4 図、`patterns/` に 1 図があり、すべて `scripts/verify_logic.py` の照合を通っています。原図に作図の誤りとみられる箇所があった К131ЛР3 と К155ИД1 は、違いと理由を各頁に「推定」として書いています。К555 の基本素子は、回路図が見つかっていないので描いていません。残りの範囲は [`docs/DECISIONS.md`](docs/DECISIONS.md#残りの範囲) にあります。

<details>
<summary>構成</summary>

| ディレクトリ | 中身 |
| --- | --- |
| `families/` | シリーズ別の物理構造（トランジスタレベル）。`README.md`・`*.kicad_sch`・`svg/` |
| `patterns/` | 構造の型（ゲートレベル）。番号は 7400SeriesStructure と共通 |
| `parts/` | 型番別の補足と索引。型番の書き方は Collection と同じ原綴り |
| `scripts/`・`lib/` | 図の生成と照合（7400・4000SeriesStructure から写したもの） |
| `docs/design/images/` | この README の概要の図（回路の図ではない）。[約束](docs/design/images/README.md) |

</details>

<details>
<summary>図の再生成と照合</summary>

KiCAD 10 の `kicad-cli` が要ります。リポジトリ直下で次の順に実行し、`verify_logic.py` が 0 failure になることを確かめます。

```
python scripts/gen_sch.py
python scripts/export_svg.py
python scripts/verify_logic.py
```

`verify_logic.py` は、図のネットの分かれ方を原図から書いた照合表と比べ、ゲートレベルの図は全入力を模擬し、資料に集積素子数があるチップは素子を数え、ERC も通します。詳しい規則は [`AGENTS.md`](AGENTS.md) にあります。

</details>

<details>
<summary>ほかの資料との関係</summary>

- [K155SeriesCollection](https://github.com/radiann-kswg/K155SeriesCollection) … 型番の資料。このリポジトリを `structures/` のサブモジュールとして持ちます。
- [7400SeriesStructure](https://github.com/radiann-kswg/7400SeriesStructure) … 74 系の構造。標準 TTL・74H・74LS の説明と、ラッチやカウンタなどの一般論はこちらです。
- [4000SeriesStructure](https://github.com/radiann-kswg/4000SeriesStructure) … CMOS 4000 シリーズの構造。

</details>

## ライセンス

- 本体: [MIT License](LICENSE)
- `SOUL.md`（会話用のキャラクター設定）: CC BY-NC 4.0。条件は [`ROLEPLAY-LICENSE.md`](ROLEPLAY-LICENSE.md)
- 概要の図の書体（マルミーニャ・でんきチップ・ヘッドアップデイジー）: SIL OFL 1.1。画像に描いただけで、フォントのファイルは含みません

ラストラステクニカ・インストゥルメントのロゴ（[`docs/brand/`](docs/brand/README.md)）はこのリポジトリの MIT License の対象に含まず、[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.ja) で提供します。
