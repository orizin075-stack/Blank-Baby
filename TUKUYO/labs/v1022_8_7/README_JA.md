# TUKUYO v1022.8.7 実験版：経験を言い換えから呼び出す
例：「温室の苗に水をやる」で即時利益を選んで二度失敗した個体が、「温室内の苗に水を与える」でも、その二度を根拠に長期利益へ選択を変える。「明日、温室の苗に水をやる」に変えると、時点が異なるため経験を使わない。今回の実装と試験は署名付きの**模擬経験**が対象。教師チャネル・外部観測チャネルは従来通り原文一致で運用する。

## 最初に試す（新しい一時個体・APIキー不要）
Python 3.12で、展開したこのフォルダから実行する。実験は自動で一時個体を作り、既存個体に書き込まない。--key には既に保管している実験配布用の公開鍵を指定できる。下記は同梱鍵を使う例で、単独では署名者本人の確認にはならない。
~~~sh
python -m pip install -r system/requirements.txt
python -B verify_school.py --key EXPERIMENTAL_ANCHOR.txt
python -B experiment/experience_demo.py --system system --key EXPERIMENTAL_ANCHOR.txt
~~~
WindowsでPythonを指定する場合は各行の python を py -3.12 に置き換える。任意の場面を試す例：
~~~sh
python -B experiment/experience_demo.py --system system --key EXPERIMENTAL_ANCHOR.txt --origin "保管庫の鍵を点検する" --probe "保管庫の鍵を検査する。" --probe "保管庫の鍵を交換する"
~~~
結果の eligible は採用した過去の経験件数。source_decisions はその判断記録の指紋。context_match は原文一致／同じ状況／別の状況／解釈できない、の区別。unrecognized は「関連経験を取り出さなかった」という意味であり、個体が判断そのものを保留するとは限らない。全投入例は模擬の失敗で、各署名者は試験内で生成する。所有者の身元や、現実の出来事を証明するものではない。

## どこまで同じ場面とみなすか
模擬世界・個体・判断選択肢・証拠の出所を従来どおり照合し、今回は状況文に限って照合範囲を拡張した。時点、同伴者、安全確認の前後、対象、行動の全5項目で単一の読みが文末まで成立したときだけ、異なる原文を結び付ける。原文も署名対象のまま。知らない語、否定、仮定、余計な文を無視しない。同じ相対時点・名称が現実の同じ時刻や実体を指すとは推定しない。語彙外で原文そのものが一致する場合は従来の挙動を維持する。

証明側は同じ版の語彙を使い、別実装で文末から読み直す。計算の独立検算ができる範囲と、辞書の意味に共通の誤りが残りうる範囲を分けて扱う。歴史的な判断に新しい規則を遡及しない。辞書の意味を変える場合は新しい規則ID・辞書ファイルを作り、旧版を残すこと。

## 再現
gate.py は同じ開始履歴を各設問に複製し、他の設問の判断が混ざらないようにする。未使用の作業場所で実行すること。必要なのは実験データ領域の書き込み権限とPython依存のみ。時点・相手などを追加で組み合わせた別試験も再現できる。
~~~sh
python -B experiment/gate.py system EXPERIMENTAL_ANCHOR.txt work87 new-results.json
python -B experiment/score.py new-results.json
python -B experiment/compositions.py system EXPERIMENTAL_ANCHOR.txt combinations.json
~~~
前版の展開済みsystemもある場合、同じgate.pyを前版に対して別の作業場所で実行し、score.pyに --legacy を渡す。旧版で育った個体の移行試験は以下。
~~~sh
python -B experiment/upgrade.py /path/to/old/system system EXPERIMENTAL_ANCHOR.txt upgrade.json
~~~
本体全回帰は system/ で requirements-dev.txt の依存を導入後、TUKUYO_TEST_RUNTIME_ANCHOR に保管済みの公開鍵の絶対パスを設定し、python -B -m pytest tests -q -n 8 --dist loadscope を実行する。配布物外にデータを置き、PYTHONDONTWRITEBYTECODE=1 を推奨。

## 外部教師と資料
External School 1.0の全ツールは school/ に同梱。教師用の操作例は evidence/External_School_1_0_README_JA.md 内にある（コマンドは配布物直下から実行）。今回の結果は REPORT_JA.md、機械可読の結果は evidence/v8_7/。旧版の実験記録・スコアと今回の測定を混同しない。
