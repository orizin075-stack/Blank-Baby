# TUKUYO Inquiry Bridge 1.8
Linux / Python 3.12 / cryptography. 日本語の手順と測定結果は TUKUYO_Inquiry_Bridge_Report_JA.md を参照。

配布時の記録を読む: `python -B verify.py`
新規個体・全比較試験: `python -B install.py ./runtime` のあと `python -B trial.py ./runtime ./work`。

同じ個体で次の判断を1回追加する例（trial完走後、6回の履歴がある分岐）:

    python -B lab.py ./runtime ./work/101-transfer step --task archive --world mixed_A --offer '{"101":4,"110":3}' --expected-step 6
    python -B lab.py ./runtime ./work/101-transfer audit

world は模擬環境の実行用設定。判断の入力には含まれない。offer は調査可能な条件と検査料（整数、仮想単位）。選択された条件だけを試験し、その後、提示された条件ごとに通常経路・保護経路を選んで実処理する。既存個体ではなく、上記の手順で初期化した実験個体を使う。別プロセスから同時に本体だけを直接操作しないこと。
