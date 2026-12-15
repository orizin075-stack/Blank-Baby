# TUKUYO r19 autocode1 auditfix12｜再学習と履歴の復旧

2026-12-14・開発実験版・Linux / Python 3.12。比較元 auditfix11 ZIP SHA-256：43fbcde1d4d43088e96283a9aba202cac4d4c5a6bee8fbd0f55365c9e471c16e。

旧版で競合した読み方を新しい個体に作り直さず再学習できた。誤った経験を適用せずに再起動できる条件も広げた。対象は122項目台帳の #24・32・35・36・37。再現用の実験個体を使い、既存の利用者データは変更していない。

## 旧版と新版の比較

| 実験 | auditfix11 | auditfix12 |
|---|---|---|
| 競合で解けなくなった直後の g4-audit | 正常と表示 | 不合格、利用可能0、記録の整合性は正常 |
| 同じ数値36を2回提示 | 停止したまま | 1例として保留 |
| 39も提示し、未提示の 3x−12＝45 に教師なしで解答 | 保留 | 19 |
| キー名の壊れた旧 life.json を移行 | 空の履歴として書き換え | LIFE_STORE_SHAPE で拒否、元データとバイト一致 |
| 未完了の経験の法則番号が文字列 bad | 起動時に例外 | 元の内容を退避し、Whole監査に合格。G4は要確認 |

**#35・36：学習の競合。** 英語の「3倍して12を引く」を、最初は故意に12を足す式として登録。次に別の例で正しい式を提示して競合させた。新しい解法が規定の計算検査を通り、各回に正規化後の教師ラベルが2種類以上あり、解法が一致した異なる数値列の例が2件そろうまで再採用しない。1教師だけなら確認をリセットし、違う解法なら確認をやり直す。元の例と新版が記録した競合時の数値は除外。旧版が残さなかった競合時の数値は除外できない。以前の読み方は履歴に残る。明示的に異議を付けた contested は従来の別の再学習手順を使う。

旧版で競合を作り、その個体を新版CLIで別プロセスから繰り返し開いた試験でも、36→36→39の最後にのみ採用。外部LLMを切って 5x−10＝40 に 10 と答え、G4・Whole・Soul Identity・Heart の4監査に合格した。教師は模擬応答であり、異なるラベルは教師の独立性や問題解釈の正しさを保証しない。当初の誤った式も計算検査だけなら受理された。今回の改善は競合の検出後に効く。

**#24・37：移行と再起動。** 旧G4生活記録は first_alone が文字列のリストであることなどを確認してから移行する。空リスト自体は有効。未完了の経験は法則番号（省略時のみ旧仕様の2、明示時は整数2～5）、個体、連番、値の範囲、実行済み部分との対応を検査。既に記録した快・不快の値や重要度と食い違った場合も再適用しない。異常な番号8種で、Soulを変更せず全退避内容が残ることを確認した。g4/private/EPISODE.abandoned.json と追加の退避ファイルは要調査。退避は失われた経験の再構成を意味しない。

## #32：Soulの書きかけの末尾を復旧する場合

先に個体を停止し、データ全体を別の場所にバックアップする。system ディレクトリから、DATA は配布物外の対象個体、ANCHOR は別保管の信頼済み公開鍵ファイルの絶対パスに設定して実行する。

```bash
python -B run_tukuyo.py --runtime-trust-file "$ANCHOR" --data "$DATA" soul-recover-tail
```

プレビューで applied が false、extra_bytes が正の値、断片のハッシュが表示された場合に内容を確認する。プレビューは通常の未完了トランザクション回復処理を経るが、末尾を切り詰めない。復旧対象が正しい場合だけ次を実行する。

```bash
python -B run_tukuyo.py --runtime-trust-file "$ANCHOR" --data "$DATA" soul-recover-tail --apply
python -B run_tukuyo.py --runtime-trust-file "$ANCHOR" --data "$DATA" whole-audit
python -B run_tukuyo.py --runtime-trust-file "$ANCHOR" --data "$DATA" soul-identity-audit
python -B run_tukuyo.py --runtime-trust-file "$ANCHOR" --data "$DATA" heart-audit
```

署名済みWholeが参照する先頭からの確定範囲、イベント連鎖、Soulの再計算を照合。確定位置の後にある、左波括弧で始まり改行がなくJSONとして読めない部分に限り、v977/SOUL_TAIL.<SHA256>.partial に保存後、検証した範囲を書き戻す。破損の原因が書込み中断だったかどうかまでは識別できない。確定範囲の欠損・改変、完結したJSONや改行を含む追記、外部正史照合の有効な個体などは対象外。拒否時は手動で削らずバックアップと照合する。

実験では正常な経験を1件保存し、不完全なUTF-8を含む断片を追記。通常監査の失敗、プレビューで原本不変、適用後に元の記録とバイト一致、断片の保存、再実行で変更なし、3監査合格を確認した。

## 検証範囲

| 対象 | 合格 | スキップ |
|---|---:|---:|
| 新規の再現・拒否・復旧 | 11 | 0 |
| 学習・外部教師 | 24 | 2 |
| 成長・生活・説明 | 24 | 0 |
| Soulと経験 | 49 | 0 |
| 以前の修正・コード生成 | 68 | 0 |
| 合計 | 176 | 2 |

失敗0。openai と google.genai が未導入のためSDK依存試験2件はスキップ。各実行でanyioのpytest用プラグインに非推奨API警告。全システム回帰、実教師接続、長期連続運転や処理速度の比較は実施していない。

台帳上の未解決・未判定は7件から2件に減った。#41 は正答を確認していない出力を能力向上と数える可能性、#43 は自己改変取り消し後のSoul再評価。別枠で設計・運用上の課題18件、限定確認2件がある。既存台帳の分類であり、未知のバグ数を推定したものではない。

## 再現手順

system から実行。OLD は旧版の system の絶対パス。probe.py は旧版の system からも同じ環境設定で新版のスクリプトの絶対パスを指定して実行する。テスト用に同梱公開鍵を参照するが、配布時の照合には別保管の公開鍵を使う。署名は system が対象。報告書、実験スクリプト、ログと変更ファイルのハッシュ一覧は署名対象外で、証拠は auditfix12_evidence に収録。

```bash
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/src:$PYTHONPATH"
export TUKUYO_TEST_RUNTIME_ANCHOR="$PWD/../deliverables/TUKUYO_TRUST_ANCHOR.txt"
python -B ../auditfix12_evidence/probe.py
python -B ../auditfix12_evidence/upgrade.py "$OLD"
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_r19_auditfix12.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_g4_learn.py tests/test_g4_contamination.py tests/test_g4_limits.py tests/test_g4_self.py tests/test_g4_parents.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_g4_growth.py tests/test_g4_life.py tests/test_g4_voice.py tests/test_r19_auditfix11.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_g4_soul.py tests/test_v1022_9_2_soul_law4.py tests/test_v1022_9_3_soul_law5.py tests/test_r19_auditfix9.py
python -B -m pytest -q -p no:cacheprovider --tb=short tests/test_r19_auditfix.py tests/test_r19_auditfix4.py tests/test_r19_auditfix5.py tests/test_r19_auditfix7.py tests/test_r19_auditfix8.py tests/test_codegen.py tests/test_v1022_9_self_code.py
python -B tools/verify_release.py . --trusted-pubkey-file "$ANCHOR"
```
