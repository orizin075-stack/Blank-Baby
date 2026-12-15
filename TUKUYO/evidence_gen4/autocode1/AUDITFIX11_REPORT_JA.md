# TUKUYO r19-autocode1 auditfix11｜学習対象の選択と読解器の再利用

2026-12-14・実験版。比較元 auditfix10 のZIP SHA-256 は 0dfaddbccc86f3de7a410e5643887939c9ef16897b418dc14f7490a9550a6a63。Linux / Python 3.12。外部教師は使わず、版ごとに同じ手順で個体を新規作成した。旧版個体の引継ぎは別途実験した。

| 検証項目 | auditfix10 | auditfix11 |
|---|---:|---:|
| 個体が選んだ領域を最初に学習したか | いいえ | はい |
| 最初の採用で保留から解答に変わった件数（未読4件） | 1 | 3 |
| 1例を学習して追加生成なしで正答した類題 | 0/12（全問保留） | 12/12 |
| 採用後の再解答に対応する説明 | なし | 単位・根拠・計算あり |
| 別の4問を自動生成オンで連続して正答 | 4 | 4 |
| その4問で新たに採用した読解器 | 4 | 1 |
| その4問の処理時間の合計 | 17.13秒 | 9.02秒 |

## 実験で確認した変化

1. **学習対象の選択。** 英語の図書問題1問を3回、日本語のクラス人数問題3問を各1回入力。両版で g4-choose の希望は older（日本語の旧コアが読めなかった領域、1.375点）。旧版は遭遇回数で英語の加算だけを選んだ。新版は実個体のSoul・経験・未解決件数に基づく既存の領域評価を使い、日本語の乗算を選んだ。28×4＝112を実際に再解答。英語の問題はこの時点では保留。3件という数は試験用コピーで保留から解答へ変わった件数で、3件すべての正解や永続成長記録を意味しない。
2. **学習した読み方を再利用。** 一人の所持品を二分類で集計する英文で、単一の人名に相当する位置、he/she、合計の聞き方3種を共通化。日本語の等しい集団の積も「全部で」「みんなで」「あわせて」を共通化した。質問の単位、二分類の語、計算の種類は固定。人名は大文字始まりの英単語と除外語による近似で、任意の単語を人名かどうか判定できるわけではない。複数所有者や過去形などを新規の自動生成対象から外した。全読解経路での拒否を保証するものではない。
3. **説明を時点ごとに保持。** g4-solve --auto-code では初回の answer / voice を残し、採用後は post_growth_answer / post_growth_voice / post_growth_route を併記。初回の保留と、再解答での「4＋8＝12冊」を追える。会話の標準出力は従来通り短い答えを表示する。
4. **理由に応じて再試行。** 以前は履歴にあるソースを一律に除外した。新版では、正式な提案が1回だけで、唯一の不採用理由が「既存の記録で新たに解けた問題なし」の場合に限り、同じ形式の異なる未読文の数が増えたとき、同じソースを1回だけ再試験できる。実験では特定の名前だけを読める読解器を手動で先に採用し、未読記録と現在の能力に差を作った。一般化候補が不採用→記録不変ならスキップ→別人・別数値の問題で再試験・採用→43＋8＝51と正答。再試行前後のソースハッシュ一致と前回記録への参照を確認。誤答・撤回・検査失敗などは対象外。同じ問題の再入力では増えないが、表現違いも別の未読文と数えるため、独立した証拠の増加とは限らない。
5. **版表示。** chat起動時の v1022.6.6 と --help の固定表示をリリースレシートの版に合わせた。

## 性能と制約

4問は comic books と textbooks の合計。旧版、新版の順に各1回測定した。初期化と最終監査は除外し、各問でのCLI起動・署名検証・保存・必要時の試験と採用を含めた。初回は4.06秒→5.38秒で、新版の方が遅かった。2問目以降は新版で1.15〜1.28秒。合計約47%短縮の主因は再採用を省けたこと。回帰試験と並行しており、他環境での短縮率を保証しない。類題12問は picture books と storybooks の合計で、学習後の解答時に追加の生成を許さずに測った。いずれも自作の限定的な問題で、未知分野や第三者の非公開評価ではない。

選択は既存の g4-choose に従い、選んだ領域に試せる候補がなければ別領域の候補を検討する。自動生成の明示的な有効化、または self-code-grow 等の実行が必要。正式提案は1回の呼出しに1件、事前検査4件、有効読解器8件まで。静的検査・隔離試験・採用後の再検証を維持。候補の試験には生成と共通の文法仮定があり、一般的な意味理解を証明してはいない。選択と再試行情報は正式な提案時に署名対象の履歴の synthesis に保存する。常駐学習、汎用コードの書換え、主観意識の証明は今回の成果に含めない。

## 互換性と試験結果

- auditfix10で作った実験個体の採用履歴と有効な読解器の一覧が引継ぎ前後で一致。16＋8＝24を解答し、取り消し後は同じ問題で再採用しなかった。旧形式の自動採用・拒否履歴がある個体では、撤回したコードを別の形で復活させないよう、新たな合成も従来の字面固定に限定する。類題12問の転移結果はこの制限を受けない新規個体での値。既存個体の更新前にデータをバックアップすること。
- 1,000件の未読記録（うち対象1件）すべてを比較し、13.51秒で採用。取り消し後の成長表示と3監査を確認。生成パターンの事前判定と別プロセスでの動作は4形式×84件で一致。
- SIGKILLで採用後検査開始時に停止→未確定読解器0件。PREPARED後に停止→再起動時に有効1件・履歴1件・正答83。後者は3監査とも合格。
- 対象回帰531件（280.07秒）と別枠のSoul Law 5の10件（5.67秒）は全件成功。各実行の警告1件はanyioのpytestプラグインの非推奨API。全システム試験、実LLM、長期稼働は未実施。
- 台帳の #8・#11・#12・#13・#17 は上記条件で確認。未解決・未判定は12件→7件。旧履歴の破損、ログ末尾の部分破損、再学習時の競合、学習方法の監査、異常な復元法則番号、未確認の正答の計上、取り消し時のSoul再評価が残る。別途、設計・運用18件、限定確認2件。

## 再現方法

system から実行。OLD は前版の system の絶対パス。アンカーは実験用で、配布検証には別保管の公開鍵を使う。旧版測定は旧版の system から環境変数を同様に設定し、新版の trial.py と throughput.py を絶対パスで指定。実行記録は auditfix11_evidence、配布署名は system 内のみを対象とする。

```sh
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1
export TUKUYO_TEST_RUNTIME_ANCHOR="$PWD/../deliverables/TUKUYO_TRUST_ANCHOR.txt"
python -B ../auditfix11_evidence/trial.py
python -B ../auditfix11_evidence/retry.py
python -B ../auditfix11_evidence/throughput.py
python -B ../auditfix11_evidence/upgrade.py "$OLD"
python -B ../auditfix8_evidence/interrupt.py
python -B ../auditfix8_evidence/bench.py 1000
python -B ../auditfix8_evidence/equivalence.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_v1022_9_3_soul_law5.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_r19_auditfix11.py tests/test_codegen.py tests/test_v1022_9_self_code.py tests/test_r19_auditfix8.py tests/test_r19_debugfix.py tests/test_g4_growth.py tests/test_g4_voice.py tests/test_g4_soul.py tests/test_g4_life.py tests/test_g4_self.py tests/test_r19_auditfix9.py tests/test_r19_auditfix10.py tests/test_g4_reader*.py tests/test_g4_forms*.py tests/test_g4_review.py tests/test_g4_measure_fixes.py tests/test_g4_core.py tests/test_g4_limits.py tests/test_g4_fusion_v1022_7_7.py tests/test_g4_think.py tests/test_r19_auditfix.py tests/test_r19_auditfix2.py tests/test_r19_auditfix6.py tests/test_v1022_8_episodic_reasoning.py tests/test_v1022_8_0_readers.py tests/test_v1022_8_0_r11_units.py tests/test_v1022_8_2_r10_readers.py tests/test_r19_auditfix4.py::test_reader_fallback
```
