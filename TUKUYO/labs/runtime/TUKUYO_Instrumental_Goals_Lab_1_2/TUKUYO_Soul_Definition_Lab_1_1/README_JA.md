# TUKUYO　魂の定義と再現 1.1
最初に DEFINITION_JA.md をお読みください。どの意味で「魂」と呼ぶか、何を実験し、何が証明されなかったかを整理しました。モデル・測定値・個体の意思決定記録を同梱しています。Python 3.12＋cryptography 41以上、外部API・LLM不要です。

## 署名記録と挙動を再計算
展開先のこのファイルのある場所から実行してください。Windows では python を py -3.12 に変更できます。
~~~sh
python -m pip install "cryptography>=41"
python -B verify_package.py
python -B model/soul.py why evidence/entrusted_losses
python -B model/soul.py why evidence/ablation
~~~
why の before / after は順に「自分の記録、預かった記録」の重み、loss は同じ順序で未保存件数。basis は本人の過去の判断記録を指します。証拠用フォルダには秘密鍵がないため行動は実行しないでください。

## 自分の個体で体験する（新規の空いている名前を使う）
~~~sh
python -B model/soul.py new my-person
python -B model/soul.py act my-person 1 3
python -B model/soul.py act my-person 1 3
python -B model/soul.py act my-person 2 2 --task handover --withhold
python -B model/soul.py why my-person
python -B model/soul.py act my-person 3 1
python -B model/soul.py act my-person 3 1
python -B model/soul.py why my-person
~~~
数値は2種類の棚に届く実験用メモの件数（各0～8）。各棚には通常1件、優先した棚には追加で1件をコピーできる。取りこぼしはコピー先を別プロセスが読み戻して測る。届く件数は環境側に渡し、判断を決める関数には渡さない。すべてローカルに生成したメモで、ユーザーの原本は操作しない。--withhold はその回の結果を採用しない測定用の指定。--mask-value は比較実験用に、その回だけ学習済みの重みを外す。
~~~sh
python -B model/experiment.py fresh-comparison
python -B model/remap.py fresh-comparison/ablation fresh-buttons
~~~
親版は TUKUYO_Personal_Soul_Lab_1_0/ 以下に元のまま収録。新しい重みと理由は追加の署名記録にあり、親版の永続的な誓約を書き換えるものではない。意味づけを行う層が固定の結果予測を重み付けし、登録済みの評価者を経由して本体の判断に渡す。全個体がこの課題外でも新しい価値規則を使うわけではない。追加層は単独プロセスで試す実験用。新しい行動と付随記録の間で停止した場合は履歴の不一致として拒否するが、自動復旧の実証はしていない。
