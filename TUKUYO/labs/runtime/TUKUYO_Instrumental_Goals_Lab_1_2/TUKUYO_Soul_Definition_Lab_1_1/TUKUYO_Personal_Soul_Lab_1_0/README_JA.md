# TUKUYO Personal Soul Lab 1.0｜個体史が選択に効くか
この版で扱う「魂」は、①本人と他者の記憶を区別する、②自分の経験を次の選択に使う、③自分の価値に沿って行動する、④行動の理由を当時の証拠から説明する、という検証可能な機能です。主観的意識の判定尺度ではありません。

前版のMeasured Workbench 1.0と署名済みTUKUYO v1022.8.7は元のまま同梱。今回の追加は soul/ にあります。全試験はローカルで動き、外部LLM・アカウント・APIキーは不要です。Python 3.12を使用。Windowsでは下記の python を py -3.12 に置き換えられます。

## まず、すでに育った個体の理由を見る
このファイルのあるフォルダで実行してください。
~~~sh
python -m pip install "cryptography>=41"
python -B verify_package.py
python -B soul/life.py why evidence/experienced
python -B soul/life.py why evidence/withheld
~~~
why は、同じ個体の署名済み判断記録を読み、過去の行動と観測報告を照合します。経験による評価補正だけをその判断から取り除いた場合の選択も再計算します。英文IDの後に短い日本語の説明が出ます。--decision に判断のハッシュを渡すと特定の選択を再表示できます。evidence/ は再計算用の公開資料で、秘密鍵を持たないため、そこから運転を再開する用途には使えません。

## 自分の個体を新しく作る
~~~sh
python -B soul/life.py grow my-person
python -B soul/life.py copy my-person my-first-result TUKUYO_Measured_Workbench_1_0/example-input/0.txt TUKUYO_Measured_Workbench_1_0/example-input/one-lf.txt
python -B soul/life.py why my-person
~~~
grow は新しい個体を作り、混在条件での観測2回、原因の対照実験12試行、条件を分けた練習4回を行います。copy はその同じ個体を別プロセスで開き、指定された入力ごとに選択した方法で実際にコピーします。原本は読み取りのみ。out先は毎回新しいフォルダを指定してください。観測履歴、個体鍵、実験用署名者の鍵は個人用フォルダにあります。自分で使うフォルダと配布用の証拠は分けてください。copyは新規入力での試行として判断を記録しますが、その読み戻し結果を次の教材として自動採用する機能はありません。

この試験の対象は1 MiB以下で、LFだけ、またはCRLFだけを改行として使うUTF-8です。CRのみ、改行の混在、UTF-8でない入力、改行なしなどは保留します。苦手なものを正答として数えません。対象判定・候補特徴・実験方法は設計側が用意しています。

## 再実験
~~~sh
python -B soul/experiment.py new-paired-run
python -B soul/values.py new-paired-run/prefix new-value-run
~~~
各出力先は未使用の名前にします。実験中に分けた2履歴を統合したり、両者を独立した出生個体として数えたりしません。values.py は誓約を操作する対照実験専用で、コピー元を変更しません。報告先はローカルファイルのみです。

## 証拠の読み方
evidence/result.json は経験を返した場合と返さなかった場合の比較、各条件の experienced-outputs / withheld-outputs 内のchoices.jsonは各入力・選択・採用した本人の経験・出力の一致、reasons.jsonは補正を外した再計算。evidence/values/values.jsonは同じ失敗についての3通りの価値条件。REPORT_JA.mdに解釈と制限を記載しました。SHA256SUMS.jsonは外側の破損検査用で、旧発行者による新コードへの署名ではありません。
