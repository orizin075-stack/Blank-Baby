# TUKUYO r19-autocode1 auditfix10｜日英文章題の読解・検算速度
2026-12-14 開発版。対象は auditfix9（ZIP SHA-256 14c7a57da4a11a6308b480580ef6352cee3519e765c71b6075b0d758dec24e9b）。外部LLMを使わずに検証した。

## 結果

正答は数値が一致した件数。必要な保留は答えが定まらない、あるいは指定の読みでは確定すべきでない問題で回答を控えた件数。誤答には保留すべき問題に数値を返した場合も含む。

| 対象 | 版 | 正答 | 必要な保留 | 答えられるのに保留 | 誤答 |
|---|---|---:|---:|---:|---:|
| 既存260問 | 旧・新とも |171|89|0|0|
| 開発用72問 | 旧 |19|12|29|12|
| 開発用72問 | 新 |48|24|0|0|
| 追加24問 | 旧 |9|7|7|1|
| 追加24問 | 新 |13|8|3|0|

- 既存260問：1.272秒 → 0.659秒（48.2%短縮）。5本の英語読解試験ファイルのリストから重複を除いたもの。
- 開発用72問：0.148秒 → 0.044秒（70.3%短縮）。同じ18形式を4組の名前・物品・数値で変化させた。修正に使用したため、未知問題の一般正答率には使えない。
- 追加24問：英語の時点・所有者対応を実装した後に作成。第三者の非公開試験ではない。「今日は90個で昨日より15個多い」を一文で書いた場合、無人称の在庫比較、ownsによる比較の3件は保留した。これらを解けたとは数えていない。

比較は同一環境で各版の api.solve(llm='off', learn=False) を個体データなしで実行。各集合1回の準備後、5回の合計処理時間の中央値を比較。全回で問い・期待値・回答と保留理由が各版内で同一であることを確認した。コマンド起動、外部通信、個体保存の時間は含まない。速度は測定環境依存。

## 改良点

- 昨日と今日の在庫を別に扱う。現在の観測に昨日の購入を再加算しない。昨日の観測だけでは今日の在庫を確定しない。昨日との差が与えられれば増減方向を逆にして過去値を求める。対応範囲は一人・一種類の物品・少数の明示的な日付と出来事。生成側は全文一致、検証側は文を分割して演算と原文位置を再構築する。同値の別の日付への差し替えや、増加量0で符号だけを変えた証明も拒否。
- 同じ一人を he と she の両方で追ってしまう英語在庫問題を保留する。名前だけから人物の性別を決めない。複数人や任意の表現で指示対象を解決できる保証はない。
- 既存の日英試験で失敗した8件は、旧版でも該当グループ80件中8件の失敗を再現。日本語の不定量は、独立した再解析で質問の答えだけが一意に確定し、根拠と入力が一致する場合に限って扱う。日本語の「1つ」「もう1つ」は原文位置で実数値と区別。英語の単価は通貨／品物で返す。週と各晩・台数と車輪の対応を文中の対象に結び付けた。
- 英語の根拠照合では、文字位置の索引を検算ごとに一度作る。非ASCIIの大文字・小文字の同一視には従来の処理を残した。数値抽出は解答1回の中だけで再利用し、呼出元には独立したリストを返す。読みの選択時に検算済みなら同一の候補に限り結果を再利用。質問間で解答を共有しない。

## 試験範囲と再現

対象回帰：441 passed, 1 warning in 64.62s (0:01:04)。警告はanyioのpytestプラグインの非推奨API。既存260問と回帰試験は重なるため合算しない。新規個体で4問×2経路（g4-solve・think）の期待値が一致し、G4・Soul identity・Whole監査にも通過。全システム回帰、実LLMや長期生命実験は今回の対象外。台帳 #3・#4 は上記範囲で確認し、未解決・未判定12件、設計・運用18件、限定確認2件が残る。

Linux・Python 3.12、TUKUYO/systemから実行。旧版の比較では、旧版のsystemで実行し、Eだけ新版の実験フォルダを絶対パスで指定。署名検証は別保管の公開鍵を利用。報告・測定結果はsystem外にあり署名対象外。

```sh
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1
export TUKUYO_TEST_RUNTIME_ANCHOR="$PWD/../deliverables/TUKUYO_TRUST_ANCHOR.txt"
E="$(realpath ../auditfix10_evidence)"
python -B "$E/bench.py" base
python -B "$E/bench.py" extra
python -B "$E/challenge.py"
python -B "$E/runtime.py"
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_r19_auditfix10.py tests/test_g4_reader*.py tests/test_g4_forms*.py tests/test_g4_review.py tests/test_g4_measure_fixes.py tests/test_g4_core.py tests/test_g4_limits.py tests/test_g4_fusion_v1022_7_7.py tests/test_g4_think.py tests/test_r19_auditfix.py tests/test_r19_auditfix2.py tests/test_r19_auditfix6.py tests/test_v1022_8_episodic_reasoning.py tests/test_v1022_8_0_readers.py tests/test_v1022_8_0_r11_units.py tests/test_v1022_8_2_r10_readers.py tests/test_r19_auditfix4.py::test_reader_fallback
```
