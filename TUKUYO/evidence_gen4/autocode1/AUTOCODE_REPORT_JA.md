# TUKUYO r19-debug1-autocode1

## 追加した仕組み

- `system/src/tukuyo_g4/codegen.py`: 署名済みの未読問題記録を読み、反復して出会った問題を優先する。既知の狭い文法から数値の位置、単位、加算・乗算の式を抽出し、問題ごとの正規表現と FPL を返す Python ソースを生成する。既存候補ファイルを選択するだけではない。外部 LLM・ネットワークは不要。
- 正解付き固定回帰問題、数値を変えた保留問題、実際の未読問題、拒否すべき入力を試験する。候補単体の正答検査と既存の `self_code.propose`（静的検査、コピー上での試験、採用条件、署名保存、採用後試験と取り消し）を通過した場合だけ採用する。保留問題は同じ文法と算術の仮定に基づくため、意味解釈の独立した証明ではない。
- 1回の呼び出しで候補1件まで、採用済み8件まで、未解決の異なる記録24件以下の場合に限る。同じソースの再試行・取り消し後の自動再採用をしない。上限を超えた場合は停止する。
- `g4-solve --auto-code`、`self-code-grow`、`g4-reflect --act --auto-code`、対話中の `/autocode on` と `/autocode off` を追加。通常動作は既定で変更しない。環境変数 `TUKUYO_AUTO_CODE=1` でも有効化できる。対話モードの自動生成対象は対応文法に一致する文章題のみ。その他の対話は従来経路を使う。
- 初回失敗の結果は保持し、採用後の再回答は `post_growth_answer` に記録する。採用したコードは個体の `g4/self_code.json` に署名付きで保存される。採用を取り消すには `self-code-take-back` を使う。

## 検証

Linux / Python 3.13。新規個体で英語加算 45+38=83、別プロセスで未経験数値 31+17=48、whole-audit成功、日本語乗算 28×4=112 を実測。最終版に対し追加テスト11件（2件の生成・一般化、8件の対象外拒否、1件の実個体での両文法の採用、別数値、監査、取り消し、再採用拒否を含む）が通過。旧デバッグ回帰11件、旧自己改変の静的検査・資源制限2件も通過。一括25件中24件の進捗表示が成功した後、最後の旧自己改変統合試験中に時間上限に達したため、その1件は未完了扱い。全試験は未実行。

## 限界

自由なプログラムの発明、任意の関数、汎用アルゴリズム、未知言語の理解は未実装。数値を一般化する限定的なプログラム合成であり、語彙と文法の範囲は人が設計したもの。英語は限定された分類の合計、日本語は限定された単位の1集団あたりの個数×集団数。日常言語の意味判断を保証しない。既存の安全制約は維持し、OS・ファイル・ネットワーク・署名対象・魂の法則を生成コードから変更できない設計。OSレベルの完全な隔離を保証するものではない。Windowsネイティブでは既存の実行制限がないので自動生成・採用は停止（Linux/WSL推奨。WSL/macOSは実機未検証）。通常のWindows対話は別。新しい開発用鍵で再署名、前版の公開鍵を保存。既存個体の実データ移行、長期連続運転、世代継承、対話モードの実機総合試験は未実施。元の魂の数式や既存個体データは変更していない。

## 使用例（Linux/WSL、system/から）

```sh
A=../deliverables/TUKUYO_TRUST_ANCHOR.txt
D=~/tukuyo-autocode-test
python3 -B run_tukuyo.py --runtime-trust-file "$A" --data "$D" init
python3 -B run_tukuyo.py --runtime-trust-file "$A" --data "$D" g4-solve --llm off --auto-code -- '1クラス28人のクラスが4クラスあります。全部で何人ですか。'
python3 -B run_tukuyo.py --runtime-trust-file "$A" --data "$D" self-code-status
python3 -B run_tukuyo.py --runtime-trust-file "$A" --data "$D" whole-audit
python3 -B run_tukuyo.py --runtime-trust-file "$A" --data "$D" self-code-take-back
```

テスト再実行: `TUKUYO_TEST_RUNTIME_ANCHOR="$(realpath ../deliverables/TUKUYO_TRUST_ANCHOR.txt)" python3 -B -m pytest -q -p no:cacheprovider tests/test_codegen.py tests/test_r19_debugfix.py tests/test_v1022_9_self_code.py`。
