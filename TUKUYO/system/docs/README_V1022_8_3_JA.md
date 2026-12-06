# TUKUYO v1022.8.3 — 証拠を保つ予測修復と学習予算（実験版）

法則の予測が外れただけでは、環境が変化したとは断定できません。この版は、同じ入力で自分が経験したノイズのない作業結果が逆転した場合に新しい学習区間を開始し、それ以外の説明できない外れは観測を残したまま局所的な予測へ切り替えます。ノイズを含むセンサーの食い違いや、親から渡された暫定観測だけを、個人の確実な時間変化の証拠にはしません。

推論器は、有限の法則モデルと、入力ごとの最近の観測を使う予測を保持します。予測モデル・その予測の外れ・実際に行動へ使った確率は分けて記録します。候補の語彙は引き続き資源確保・学習・検証・予測修復・休息の5種類です。候補と採点則は設計者が作った有限の方式で、実個体のHeartが選択します。

学習を続けて収入がない場合やエネルギーが少ない場合は、実行可能な資源確保を優先する候補を出します。最後の実行可能な仕事が不確実であっても、生存の可能性を残す行動として選ぶ場合があります。その行動は検証済みの知識を意味しません。費用・失敗・報酬・基本代謝・共有資源は従来どおり会計し、生存を保証しません。

## 履歴と互換性

新方式は`resilient_life/`へ記録し、旧`adaptive_life/`と区別します。旧方式は`--adaptive-goals`で継続できます。既存の署名された履歴の意味を新方式へ読み替えません。新方式も全経験のhash鎖・署名コミット・Wholeとの結合、先頭からの再実行監査、親子の復元境界を使います。親から子へ渡すのは署名付きの暫定公開観測だけで、個人のGoal履歴・自伝・秘密鍵は複製しません。親の作業結果を子自身の確実な観測と同一には扱いません。

## 実行

Python 3.12で、ソース外の仮想環境へ`requirements-dev.txt`を入れます。本体と別に渡す公開trust anchorを指定してください。

```bash
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life init --individual-id LIFE-283 --blank-learning
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life metabolism-init --families 2 --seed development-38 --reservoir 90000 --regeneration 2200 --max-age 24 --resilient-goals --world-change-interval 32
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life metabolism-step --ticks 16
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life metabolism-audit
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life/v1022_ecology/runtimes/R000000 resilient-status
python -B run_tukuyo.py --runtime-trust-file ../TUKUYO_v1022_8_3_TRUST_ANCHOR.txt --data ../life/v1022_ecology/runtimes/R000000 resilient-audit
```

`--resilient-goals`はresearch-worldを含みます。旧adaptive/developmental方式との同時指定は拒否します。`--world-change-interval 0`は定常、8〜512は環境側の法則切替間隔です。seedや切替予定は意思決定器に渡しません。`--no-actions`と`--no-research-culture`は対照実験に使えます。実個体数・世代・tickは有限に制限され、外部schedulerが必要です。

## 検証の範囲

開発条件の成績を新規条件への性能と混同しません。未使用条件、旧方式との比較、実runtime、全回帰、配布署名の結果は同版の検証報告と資料を参照してください。STATUSは合格証明ではありません。古い試験結果や資料は履歴です。

新方式は自然言語一般、ソース自己改変、外部AIとの長時間教師対話を新たに実証するものではありません。今回の新規教師呼出しは0です。加速tickを実時間の24時間運転とは数えません。長期のcache/Whole後退・ファイル再出現の根本原因は未解決で、今回その回復基盤を改変していません。自然選択、現実の観測の真実性、主観的意識、文字どおりの魂は未証明です。
