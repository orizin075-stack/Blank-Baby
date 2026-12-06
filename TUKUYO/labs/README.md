# 魂の実験 1.0〜1.9（目次）

ここにあるのは、adaptive-life の系統が v1022.8.7 の上に積み重ねた実験です。受け取ったときは zip の中に zip が入った形でした（1.9 の中に 1.8、その中に 1.7 …）。今回の融合で、どの段もフォルダとして取り出しました。

- 実験は、融合した本体（`../system/`）の上で動きます。受け取った配布物は、相手の v1022.8.7 の写しを中に抱えていました。その写しは取り出していません。
- 各段のコード・報告・結果をそのまま置いています。変えたのは Workbench の 2 ファイル（`bridge.py` と `check.py`）だけです。どちらも、使う本体の場所を `workbench/locate.py` で探すようにしました。
- 受け取った zip そのもの（`original/TUKUYO_Method_Learning_1_9.zip`、SHA-256 は `original/SHA256.txt`）も置いています。実験で記録した個体のデータ（約 74MB）は、この zip の中にだけあります。

どれも、ローカルのファイルを使う模擬の実験です。外部の LLM・API キー・ネットワークは要りません。意識や文字どおりの魂を示すものではありません。

## 1. 各段で何を確かめたか

| 段 | 問い | 相手の報告の結論 | 場所 |
|---|---|---|---|
| Workbench 1.0 | 「成功した」と教わることと、自分の作業が成功したことを区別できるか | ファイルのコピー方法を、教師の評価ではなく自分の結果（読み戻した中身）から選び直す | `runtime/…/TUKUYO_Measured_Workbench_1_0/` |
| 1.0 Personal Soul | 個体の歴史が次の選択に効くか | 自分の経験と他者の記憶を区別し、当時の証拠から選択の理由を説明する | `runtime/…/TUKUYO_Personal_Soul_Lab_1_0/` |
| 1.1 魂の定義 | どの意味で「魂」と呼ぶか | 定義（`DEFINITION_JA.md`）と、それを再計算できるモデル（`model/soul.py`） | `runtime/…/TUKUYO_Soul_Definition_Lab_1_1/` |
| 1.2 何を引き受けるか | 自分の取りこぼしの経験から、目的を作れるか | 同じ対象で 2 回取りこぼすと、「引き受けて保存できない件数を 0 にする」目的を発行する（12 場面で 70 件中 43 件を保存し、27 件は前もって返した） | `runtime/TUKUYO_Instrumental_Goals_Lab_1_2/` |
| 1.3 相手への影響 | 相手に届いた結果から、自分の方針を見直せるか | 返したことが相手に与える不利益も経験に入れ、「返す・待つ・別枠へ移す」を選び分ける | `lab_1_3_social_revision/` |
| 1.4 自分から調べる | 確かめなかったために分からないことを、自分から調べられるか | 許された予算の中で試験の返却を選び、その結果で次の扱いを変えた（局所の実験として合格） | `lab_1_4_active_inquiry/` |
| 1.5 食い違いを調べる | 試験と本番の食い違いの原因を調べ直せるか | どの条件の違いが試験の結果に効いたか、試験用のデータが本番を代表するかを照合した | `lab_1_5_contrast/` |
| 1.7 連続試運転（1.6 を含む） | 長く続けても記録を読み直せるか。警戒した条件を通常に戻せるか | 連続運転・再開・境界の再試験（1.6 の元の実験は `pilot_1_6_original.py`） | `lab_1_7_endurance/` |
| 1.8 経験と調査の選択 | 配送で残した記録を、次の課題の見積もりに使えるか | 受け取った記録から、調べる項目か見送りかを選ぶ | `lab_1_8_inquiry_bridge/` |
| 1.9 検査方法の経験学習 | 検査が外れた経験から、検査の方法そのものを変えられるか | 2 度目の同じ失敗を防いだ（費用 56 → 29）。ただし、最初から全部を守るだけでも 24 で済む。1 回外れたら止める単純な方針には、平均で届かなかった | `lab_1_9_method_learning/` |
| v1022.8.7 の付属 | 外部の学校（School 1.0）と、8.7 の実験（言い換えから経験を呼び出す） | `school/` と `experiment/`、報告は `REPORT_JA.md` | `v1022_8_7/` |

`runtime/` は、実験 1.3〜1.9 が使う土台です。中身は 1.2 の木（1.2 ＞ 1.1 ＞ 1.0 ＞ Workbench 1.0）と、1.5 の `service.py` です。相手のインストールの手順（1.8 の `install.py`）が作るものと同じ形にしました。

## 2. 融合した本体で動かしたもの（2026-12-05）

| 動かしたもの | 結果 |
|---|---|
| Workbench 1.0 の例（教師の評価「成功」、3 回） | 1・2 回目は文字のコピーで、改行が変わって失敗。3 回目に、自分の 2 回の結果からバイトのコピーに変えて 3 ファイルとも一致。署名の読み直しと全体の監査は合格 |
| 1.9 の方針の比較（32 seed × 5 環境 × 6 方針、69,120 ステップの模擬計算） | 相手の公開した結果（`arena_result.json`）と完全に一致 |
| 1.9 の実個体での比較（2 つの履歴 × 4 条件） | 費用と選んだ方法が、相手の公開値（`native_result.json`）とすべて一致（例：同じ外れの再発 56 → 29、本番が回復 17、検査費を上げる 24）。全体の監査と判断の再計算は合格 |
| 1.9 の停止と再開（更新の途中で強制終了） | 記録 2 → 3 → 4 件、使った番号の再投入は拒否。相手と同じ |
| 8.6 の在庫の教材 | 教材を学ぶ前は答えない。学んだあとは「13 個入り 4 箱から 6 個寄付」に 46 |
| 8.7 の言い換えからの経験の呼び出し | 「温室内の苗に水を与える」は同じ場面として過去の 2 件を使い、長期の利益を選んだ。「明日、温室の苗に水をやる」は別の場面、言い換えが読めない文は使わない。相手の報告と同じ |
| 受け取った配布物そのものの検証（`original/` の zip を展開して、相手の `verify19.py --arena` と 1.8 の `verify.py`） | どちらも合格 |

## 3. 使い方

`labs/` のある配布物（`TUKUYO/`）の中で、Python 3.12 と `cryptography` を用意して動かします。本体の署名は `../deliverables/TUKUYO_TRUST_ANCHOR.txt` で確かめられます。

Workbench（自分のファイルでコピーの方法を学ばせる）：

```sh
cd runtime/TUKUYO_Instrumental_Goals_Lab_1_2/TUKUYO_Soul_Definition_Lab_1_1/TUKUYO_Personal_Soul_Lab_1_0/TUKUYO_Measured_Workbench_1_0
python -B workbench/practice.py --input example-input/0.txt example-input/1.txt example-input/2.txt --out ~/my-copy-lab --rounds 3 --advice success
```

1.9（土台を作ってから、相手の再現の手順どおり）：

```sh
python -B make_base.py ~/lab-base                     # 土台：runtime と 1.8 を写し、本体の場所を書く
cd lab_1_9_method_learning
python -B -c "from arena import run; import json; print(run()==json.load(open('arena_result.json')))"
python -B prepare.py ~/lab-base ~/lab-live
python -B live_trial.py ~/lab-base ~/lab-live > ~/native_new.json
python -B continuity.py ~/lab-base ~/lab-live
```

8.7 の経験の呼び出し：

```sh
cd v1022_8_7
python -B experiment/experience_demo.py --system ../../system --key ../../deliverables/TUKUYO_TRUST_ANCHOR.txt
```

**相手の検証の道具について。** 各段の `verify.py`・`verify19.py`・`verify_workbench.py`・`verify_package.py` は、受け取った配布物のバイトをそのまま確かめるものです。相手の本体の写しと相手の鍵、入れ子の zip、記録のデータまで確かめます。ここに取り出したフォルダでは通りません（写しと記録のデータを入れていないためです）。確かめるときは、`original/` の zip を空のフォルダに展開して、各報告の「再現」の手順で実行してください。
