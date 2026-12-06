# TUKUYO v1022.8.6 — 日英の数量読解と在庫教材（実験版）

v1022.8.5を土台に、参考版 v1022.8.2+gen4-r12 の日英読解、数量の役割を扱う reader_units、曖昧量の検査、小数を含む学習済み文型の復元を取り込みました。個体・代謝・内省・復元は8.5方式を使います。データ領域は新規作成を推奨。旧版の鍵やデータを上書きする必要はありません。

在庫の販売・入荷・寄付などの言い換えは、付属のローカル教材で学習できます。1表現につき数値の異なる2例を使います。既定状態に教材を混ぜていません。

~~~bash
python -B tools/verify_release.py . --trusted-pubkey-file "$KEY"
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" init
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" dialogue-learn examples/inventory_course_ja.json
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" llm-ask '1箱に13個入りが4箱あります。6個寄付しました。残りは何個？'
~~~

KEYは添付の実験用公開鍵、DATAは本体外の新規ディレクトリ。外部LLMの設定は不要です。以下は親版のリリース履歴です。
