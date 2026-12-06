# TUKUYO External School 1.0（v1022.8.6用・実験版）
2026-11-24。本体、教師用ツール、実験結果、入力例を一緒に収録した。system/は既に公開したv1022.8.6と同じファイル。外部教師の教材を既存個体の署名付き学習記録に取り込む。新しい入口はschool/にある。

## 最初の1回（Windows PowerShell）
ZIPを展開し、READMEのあるフォルダで実行する。Python 3.12を想定。初めてなら新しい個体を使う。同梱鍵とは別経路で前回の公開鍵を保管している場合は、そちらを指定する。

~~~powershell
py -3.12 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r system/requirements.txt
$key = (Resolve-Path EXPERIMENTAL_ANCHOR.txt).Path
& $py -B verify_school.py --key $key
$data = Join-Path $HOME "tukuyo-school-learner01"
& $py -B system/run_tukuyo.py --runtime-trust-file $key --data $data init --individual-id SCHOOL-01
$target = @("--root", "system", "--key", $key, "--data", $data)
& $py -B school/school.py @target export lesson.json
~~~

## ChatGPT・Claude等を教師にする（ファイル方式・APIキー不要）
1. 出力されたlesson.jsonを外部AIに渡す。「中の設問に答え、指定されたJSONだけ返して」と伝える。個体データや鍵を渡す必要はない。
2. 回答のJSONだけをUTF-8のanswers.jsonとして保存する。lesson_idと各idは変更しない。
3. 下記を実行する。1問でも欠落・誤答・不正な項目があれば教材全体を拒否する。拒否された問題IDをもとに教師に訂正を依頼できる。追加教師の回答があればlearnの末尾に別の回答ファイルを並べられる（最大4件、すべて検算する）。
~~~powershell
& $py -B school/school.py @target learn lesson.json answers.json
& $py -B school/school.py @target assess
~~~
ファイルをもう一度書き出すときは、新しい出力ファイル名を指定する。出題は設計済みの日本語在庫12表現に限る。全問習得済みなら問題は0件となり、教師は不要。別教師の統計的独立性は認定しない。

## Ollamaを教師にする（自動通信）
別途Ollamaを起動し、使用できるモデル名を指定する。新しい個体で書き出したlesson.jsonを使う。
~~~powershell
& $py -B school/school.py ollama lesson.json ollama_answers.json --model YOUR_INSTALLED_MODEL
& $py -B school/school.py @target learn lesson.json ollama_answers.json
~~~
接続の既定値はhttp://localhost:11434。必要なら --endpoint でHTTPSのOllama互換サーバーを指定する。対象は /api/chat の非ストリーミングJSON応答。教師から受信した段階ではまだ学習しない。今回の通信試験はローカルの模擬サーバーによる。実モデル性能やChatGPT APIの疎通試験ではない。

## 外部の数値実験から規則を学ばせる
教師が出した点と、別に用意した照合用の点を使う。学習の形は y = ax + b に限定。入力の重複、照合点の不一致、範囲外の照合点は拒否する。ラベルの違いは、測定者の独立性や現実の真理を保証しない。
~~~powershell
& $py -B school/rules.py @target learn cedar school/examples/teacher_points.json school/examples/check_points.json
& $py -B school/rules.py @target predict cedar 9
& $py -B school/rules.py @target predict cedar 17
~~~
例では9は34、17は範囲外で保留。係数と出典の要約は個体の署名付き学習状態に残る。この予測を使うのはrules.pyの入口で、すべての会話や代謝判断が自動的に新規則を使うわけではない。

## 再現
school/で python -B -m unittest -v test_rules test_school。demo.pyは本体ディレクトリ、公開鍵、新しい出力ディレクトリの3引数。demo_rules.pyは本体、公開鍵、新しい出力JSONの3引数。新規個体を一時的に作り、個体本体は公開しない。evidence/には模擬教師と、このチャットで実際に作成した回答ファイルによる別試行を区別して収録した。
