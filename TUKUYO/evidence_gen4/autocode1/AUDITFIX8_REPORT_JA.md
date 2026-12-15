# TUKUYO r19-autocode1 auditfix8｜未解決問題の処理と採用の中断復旧
2026-12-14 開発版。前版auditfix7から変更。台帳1・2・6・7・38の条件を確認した。

## どの程度改善したか

| 試験 | auditfix7 | auditfix8 |
|---|---:|---:|
| 24件でのself-code-grow（3回の中央値、秒） | 14.738 | 8.982 |
| 25件 | 上限で停止 | 全件試験して採用 |
| 異なる形式24件＋該当1件での子プロセス数 | 25 | 1 |
| 採用後確認の直前でSIGKILL、再起動後の有効数 | 1 | 0 |
| 取り消し後の「現在読める」件数 | 1 | 0 |

公開CLIの時間は起動から終了まで。24件で中央値が約39.1%短縮。実行順・並行負荷・ファイルキャッシュは統制していないため、同じ速度向上が他環境でも得られるとは限らない。個別読解の測定（dispatch）は署名個体とは別の一時ストアで3回ずつ。中央値は4.162秒から0.336秒。

## 何を検査したか

署名付きの新規個体に試験用未解決記録をまとめて保存しWholeを同期。既知形式の蔵書問題を登録順の末尾に1件置き、残りは形式外の模擬入力。全件が未知の別課題という試験ではない。採用前後・採用後の読戻しで全入力を処理し、追加10問では既存回答の変更、新規誤答とも0。25件と1,000件では別の数値31+17に48と答え、45+38の83を記録し、取り消し後に別の数値の問題を再び保留した。Whole、G4、Soul identity監査通過。各規模の実測秒数：[(25, 14.2613), (24, 8.9917), (24, 8.3001), (24, 8.9817), (100, 9.5996), (1000, 39.8905)]。

日英4形式×84件で、個別起動を省略する条件と実際の隔離プロセスの照合結果が336/336一致。これは形式一致の検査で、文章題の正答率ではない。生成したコードの全入力に対する事前実行を24件ずつに分ける。各試験プロセスは署名付きストアを一度読み、対象の文法から再生成したソースが完全一致する場合のみ、不一致が確実な形式の個別起動を省略する。手動のコードや由来不明の旧コードは対象外。事前検査で失敗したときの代替探索は最大4件、実提案は1件。失敗注入試験は静的・正例・負例の3条件で次の候補への到達を検査。旧版は3件とも先に停止、新版は全件到達（提案先は不採用を返す模擬処理）。正式な不採用を自動で再提案しない。

採用後の再試験は署名個体の作業コピーで行い、完了後にまとめて反映する。新旧同じ箇所で強制終了し、旧版では未確認の1件が残ってWholeも通ることを再現。新版は反映前なら0件、準備完了後なら再起動で1件だけ復旧し83と正答。物理電源断や全停止地点の検証ではない。取り消し時は新しいself由来の記録のみ再読し、別経路で回答できなければ未解決に戻す。旧版のownに混在した由来不明の履歴や、過去のSoul経験は書き換えない。

## 再現
対象回帰：75 passed, 1 warning in 260.84s (0:04:20)。全システム回帰、実LLM、Windows、長期運転は今回未実施。未解決・未判定19項目に加え、限定確認2、設計・運用18。微小な経験と忘却の丸め（119・120）は未変更。

LinuxでTUKUYO/systemから実行。ログとスクリプトはauditfix8_evidence内。旧版比較はauditfix7のsystemから新版スクリプトの絶対パスを指定。強制終了は試験用子プロセスのみ。
```sh
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1
export TUKUYO_TEST_RUNTIME_ANCHOR="$PWD/../deliverables/TUKUYO_TRUST_ANCHOR.txt"
python -B tools/verify_release.py . --trusted-pubkey-file "$TUKUYO_TEST_RUNTIME_ANCHOR"
python -B -m pytest -q -p no:cacheprovider tests/test_r19_auditfix8.py tests/test_codegen.py tests/test_r19_debugfix.py tests/test_v1022_9_self_code.py tests/test_g4_growth.py tests/test_r19_auditfix7.py tests/test_r19_auditfix6.py tests/test_r19_auditfix4.py::test_reader_fallback
python -B ../auditfix8_evidence/bench.py 25 24 24 24 100
python -B ../auditfix8_evidence/bench.py 1000
python -B ../auditfix8_evidence/dispatch.py
python -B ../auditfix8_evidence/equivalence.py
python -B ../auditfix8_evidence/interrupt.py
```
