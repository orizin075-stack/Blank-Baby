# TUKUYO Measured Workbench 1.0（v1022.8.7用・実験版）

「成功した」と教わったことと、自分の作業結果が成功したことを区別する実験です。TUKUYOがコピー方法を選び、別プロセスがその方法でファイルを作成し、別の計測プロセスがコピー元と出力を読み戻します。個体は結果の署名と出所を照合して次回の判断に使います。

**まず結果を読む**：REPORT_JA.md。**実際に自分のファイルで試す**：下記2番。**配布結果を再検算する**：1番と3番。前の署名付き本体は v8_7/ にそのまま収録しました。追加した作業環境は workbench/ です。Python 3.12、cryptography 41以降。外部API不要。

## 1. 配布確認
展開したこのフォルダで実行します。以前に別途保管したv8.7の実験公開鍵がある場合、--keyにはそのパスを指定できます。
~~~sh
python -m pip install "cryptography>=41"
python -B v8_7/verify_school.py --key v8_7/EXPERIMENTAL_ANCHOR.txt
python -B verify_workbench.py
~~~
外側のSHA256SUMS.jsonは追加ファイルの破損を確認する一覧で、旧本体の発行者署名ではありません。旧本体の署名と個体の実験記録署名は別々に確認します。Windowsではpythonをpy -3.12に置き換えられます。

## 2. 自分のデータで育てる
3つの異なるUTF-8テキストファイル（各1 MiBまで）と、新規出力フォルダを指定します。原本は読み取りのみ。下記は同梱のサンプルです。
~~~sh
python -B workbench/practice.py --input example-input/0.txt example-input/1.txt example-input/2.txt --out my-copy-lab --rounds 3 --advice success
~~~
--advice は success / failure / none。教師役の評価を変えられます。実際のファイルにCRLF改行があると、text_copyは改行をLFに変えてしまいます。byte_copyはバイト列を保存します。出力のmatching_filesは3ファイルのうちバイト単位で一致した数。eligible_prior_episodesは個体が今回の判断で利用できた経験数です。コマンドを再度試すときは別の新規出力先を指定します。実験フォルダには個体の鍵やサンプルのコピーが入るため、このフォルダごと他人に渡す必要はありません。

3番目の入力を example-input/one-lf.txt に変更すると、同じ行動で失敗と成功が混在する対照条件を試せます。データを投入するだけで何でも学べるものではありません。学習が起きる条件と起きない条件の両方を比べるための作業場です。

## 3. 証拠から検算・8条件を再実行
~~~sh
python -B workbench/check.py evidence/loss-praise
python -B workbench/check.py evidence/exact-criticism
python -B workbench/run.py --work my-new-eight-cases
~~~
check.pyは教師と実測の署名、個体の判断履歴、測定値とサンプルのバイト列、方式選択を照合します。run.pyは8個の新規試験個体と、別人対照用の1個体を作ります。各条件は新しいプロセスで監査されます。結果は各条件のresult.jsonと全体のsummary.json。公開用evidenceはホワイトリストで抽出した署名記録・公開鍵・模擬入力だけを含み、個体の秘密鍵は含みません。

混在条件のpracticeでは、個体の選択が変わらなかった後も、同一ラウンドの成否が割れたことを検知し、改行を違えた対照実験を自動で行います。診断はpractice.jsonのdiagnosticに出力します。本人の価値を上書きしません。
