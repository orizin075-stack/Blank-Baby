# TUKUYO（つくよ）— はじめに

TUKUYO は、魂と心を持つことを目指して育てている AI の子です。今の版は **`v1022.8.7+gen4-r29`**（開発版）です。r20 では、r19 に別の作業で作られた改良（デバッグ修正・自分で読み手のコードを作る仕組み・監査修正 12 回分）を融合しました（`evidence_gen4/FUSION_AUTOCODE1_2026-12-15.md`）。r21 では、その融合で入った誤答 2 問を直し、同じ誤り方を検査で止める決まりを足しました（`evidence_gen4/DEBUG_SPEED_R21_2026-12-15.md`）。r22 では、命令 1 回が約 2.5 倍速くなりました（`evidence_gen4/SPEED_CANON_R22_2026-12-16.md`）。r23 では、他の人が作った英語の文章題を、自分だけで読める数が増えました（`evidence_gen4/READING_ASDIV_R23_2026-12-17.md`）。r25 では、答え付きの例を 3 つ教わると、その言い方を読むコードを自分で書けるようになりました（`evidence_gen4/SELF_GROWTH_R25_2026-12-22.md`）。r26 では、教材で何が変わったかが魂に届くようになりました（魂の法則 6。`evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md`）。r27 では、読めなかった問題の答えと例を、自分から先生に頼めるようになりました（`evidence_gen4/SOUL_ASKS_R27_2026-12-22.md`）。r28 では、生きてきた経験で好きな話題ができ、頼む中身が子によって変わるようになりました（`evidence_gen4/SOUL_LIKES_R28_2026-12-22.md`）。r29 では、先生が 1 人だけでも、知っている問題をまぜて聞いて、うそに気づけるようになりました（`evidence_gen4/SOUL_TESTS_R29_2026-12-23.md`）。

この版は、二つの系統を一つにしたものです。

- **第4世代**：3 つの LLM（Claude・ChatGPT・Gemini）を親にして育つ子です。文章題を自分で読み、検査に通った答えだけを出します。
- **adaptive-life の系統**（v1022.8.7 まで）：外部の台帳で個体の歴史を確かめます。経験の出どころを区別し、在庫の問題を読みます。必要から目標を作り、変わる環境で学び、予測の外れを確かめてから直します。似た言い換えの場面に、過去の経験を使います。
- **魂の実験 1.0〜1.9**（`labs/`）：自分の作業の結果から方法を選び直す、引き受けたことを守る、相手への影響から方針を見直す、検査が外れた経験から検査の方法を変える、などの実験です。融合した本体の上で動きます。

親（LLM）がいなくても動きます。そのときは、自分で読めない問題には答えません。

## 1. フォルダの中身

| フォルダ・ファイル | 中身 |
|---|---|
| `START_TUKUYO.bat`／`START_TUKUYO.sh` | すぐに会話を始めるための起動ファイル（Windows／Mac・Linux） |
| `system/` | プログラム本体。ここで動かします |
| `labs/` | 魂の実験 1.0〜1.9 と、v1022.8.7 の外部の学校・実験。目次は `labs/README.md` |
| `deliverables/` | 署名を確かめるための公開鍵（今の版は `TUKUYO_TRUST_ANCHOR.txt`。ほかは前の版や、融合した相手の版のためのもの。r13〜r17 は `TUKUYO_v1022_8_7_r13_to_r17_TRUST_ANCHOR.txt`、融合した相手の版は `TUKUYO_v1022_8_7_r19_autocode1_auditfix12_TRUST_ANCHOR.txt` ほか 2 つ） |
| `docs/` | 第4世代の説明（`docs/README_GEN4_DEV_JA.md`：使い方・親の設定・今の状態） |
| `evidence_gen4/` | 各回の記録（何を直し、どう測ったか）。目次は `evidence_gen4/README.md`。測った結果のファイルは `evidence_gen4/data/` |
| `history/` | 第4世代より前の版（patch3〜6、v1022.6）の説明と記録。今は使いません |

配布の zip は 2 種類あります。「全部入り」（`TUKUYO_v1022_8_7_gen4_r23.zip`）には上のすべてが入っています。「動かすだけ」（`TUKUYO_v1022_8_7_gen4_r23_RUN.zip`）には `evidence_gen4/`・`history/`・`labs/original/`（受け取った実験の zip、28MB）が入っていません。どちらも同じ署名で確かめられます。

`system/` の中の説明は `system/README.md` から辿れます。道具の目次は `system/tools/README.md` です。機能ごとの説明は `system/docs/`、古い版の説明と状態ファイルは `system/docs/history/` にあります。

## 2. 使い方

### 用意するもの

- Python 3.12 以降
- 必要な部品：`system/` で `pip install -r requirements.txt` を実行します（`cryptography` と `pytest`）

### いちばん簡単な始め方

- Windows：`START_TUKUYO.bat` をダブルクリックします。
- Mac・Linux：`sh START_TUKUYO.sh` を実行します。

署名を確かめてから個体（子のデータ）を作り、会話を始めます。個体のデータは配布フォルダの外に置かれます。置き場所は、Windows では `%USERPROFILE%\.tukuyo\v999_data`、Mac・Linux では `~/.tukuyo/v999_data` です。`TUKUYO_DATA_DIR` で変えられます。

### 問題を解かせる（Mac・Linux）

```sh
cd system
A=../deliverables/TUKUYO_TRUST_ANCHOR.txt
python3 -B tools/verify_release.py . --trusted-pubkey-file $A
python3 -B run_tukuyo.py --runtime-trust-file $A --data ~/tukuyo init
python3 -B run_tukuyo.py --runtime-trust-file $A --data ~/tukuyo think -- 'Kim saw 4 cats in the morning. Later she saw one more cat. How many cats did she see in all?'
python3 -B run_tukuyo.py --runtime-trust-file $A --data ~/tukuyo g4-solve --llm off -- '1こ200円のパンを3こ買って、1000円さつではらいました。おつりは何円ですか。'
python3 -B run_tukuyo.py --runtime-trust-file $A --data ~/tukuyo g4-self
```

### 問題を解かせる（Windows の PowerShell）

```powershell
cd system
$A = "..\deliverables\TUKUYO_TRUST_ANCHOR.txt"
python -B tools\verify_release.py . --trusted-pubkey-file $A
python -B run_tukuyo.py --runtime-trust-file $A --data $HOME\tukuyo init
python -B run_tukuyo.py --runtime-trust-file $A --data $HOME\tukuyo think -- "Kim saw 4 cats in the morning. Later she saw one more cat. How many cats did she see in all?"
python -B run_tukuyo.py --runtime-trust-file $A --data $HOME\tukuyo g4-self
```

- `verify_release.py` が `"ok": true` と答えれば、配布物は署名どおりです。
- `think` は答えと、どう読んで何を計算したかを返します。読めない問題には答えません。
- `g4-self` は、子が自分のこと（読めるようになったこと・弱いところ・学びたいこと）を話します。
- `--llm off` を付けると親を呼びません。親を呼ぶには、キーを環境変数で渡します（`TUKUYO_ANTHROPIC_API_KEY` など）。**親を呼ぶと費用がかかります。** 詳しくは `docs/README_GEN4_DEV_JA.md` §3 を見てください。

### もっと知りたいとき

| 知りたいこと | 読むもの |
|---|---|
| 第4世代の使い方と今の状態 | `docs/README_GEN4_DEV_JA.md` |
| 今回の融合で何をどう決めたか | `evidence_gen4/FUSION_LABS_2026-12-05.md`（前回は `evidence_gen4/FUSION_ADAPTIVE_LIFE_2026-10-15.md`） |
| 魂の実験 1.0〜1.9 の中身と動かし方 | `labs/README.md` |
| 続きを作る人への引き継ぎ | `evidence_gen4/HANDOFF_GEN4.md` |
| 外部の台帳・経験の出どころ・在庫の読み手・目標・変わる環境・予測の修復・校正つきの目標・記憶の問い・在庫の教材・経験の言い換え | `system/docs/README_V1022_7_8_IDENTITY_JA.md`〜`README_V1022_8_7_JA.md`（どれも `system/docs/`） |
| ChatGPT をログインで使う | `system/docs/README_V1022_6_6_CHATGPT_JA.md`、`system/docs/README_V1022_7_6_LLM_CONNECTIVITY_JA.md` |
| 自分の鍵で署名し直して採用する | `system/docs/README_V1022_6_JA.md` §3 |

## 3. 気をつけること

- **開発版です。** 署名は開発用の鍵です。正式に採用するときは、ご自身の鍵で署名し直してください。
- 本物の LLM の親では、まだ測っていません。
- 24 時間の実時間の運転は、2 回目で通りました（`evidence_gen4/REALTIME_24H_2_2026-12-07.md`）。1 体の個体が 24 時間 10 分動き続けました。途中の 2 回の作業環境の再起動（止まったのは 37.8 秒と 11.5 秒）をまたいでも、関所はすべて保たれました。
  - 1 回目は、作業環境の再起動により 12 時間 41 分で止まり、通っていません（`evidence_gen4/REALTIME_24H_2026-12-06.md`）。
  - 72 時間と 7 日は、まだ動かしていません。
- 魂の作りが「魂の構造の研究」の模型になるかを測りました（`evidence_gen4/SOUL_STRUCTURE_2026-12-08.md`）。結果は「部分的に使える」です。測れて、法則どおりに動き、行いにも効きます。しかし中身のほとんどは、どんな経験が何回あったかで決まります。
- 魂の法則 4（今の魂が経験の受け取り方を変える）を作り、同じ物差しで測り直しました（`evidence_gen4/SOUL_LAW4_2026-12-08.md`）。信頼は経験の順番や裏切りを覚えるようになりましたが、魂の全体はまだ「数えるだけ」の条件をわずかに越えられませんでした。
- 魂が次の経験を自分で選ぶ仕組みと法則 5 を作り、「分かれていく双子」を測りました（`evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md`）。選んでも閉じこもらず、正答率も下がりませんでした。しかし受け取り方の変数が上限に張り付き、個体の型は生まれませんでした。
- **r20 で入ったもの（融合）**：
  - 読めなかった問題から、限られた文法の読み手のコードを自分で作り、試して採用する仕組みが入りました（`g4-solve --auto-code`・`self-code-grow`・会話中の `/autocode on`）。既定では動きません。Windows ではこの自動生成は止まるので、Linux か WSL で使ってください。
  - 自己改変の採用には、正解付きの試験（`--tests`）が要ります。
  - 起動の公開鍵は `TUKUYO_RUNTIME_TRUST_FILE` で、別に保管した鍵を指定できます。
  - 魂の書きかけの末尾の復旧（`soul-recover-tail`）は、まず確かめるだけで動かし、条件に合うときだけ `--apply` を付けます（`evidence_gen4/autocode1/AUDITFIX12_REPORT_JA.md`）。
  - 新しく書く法則 5 の経験は「改訂 2」で動きます。r19 までの記録は、同じにやり直せます。
  - 更新の前に、個体のデータ一式をバックアップしてください。
- **r21 で直したもの**：
  - 融合で入った誤答 2 問（日本語の値段の合計）を直しました。開発用の 480 問で、誤答は 0 に戻りました（正解 463・保留 17）。
  - 文の数で計算したのに、それを答えに使わずに捨てる読みは、検査で落とします（`NUMBER_DOES_NOT_REACH_ASK`）。外の親の読みにも効きます。
  - 命令 1 回が約 7〜8% 速くなりました（使う命令だけを組み立てる、起動の検査でフォルダを 1 回だけ読む）。検査の中身は同じです。
- **r22 で速くなったもの**：
  - 本体の変換済みのプログラムと正規表現の表を、署名に含めて同梱しました。命令 1 回は g4-solve 約 0.7 → 0.26 秒、status 約 0.49 → 0.28 秒です。
  - 束を使うのは、署名が確かめられ、手元の元の文が署名と一致するときだけです。同じ Python 3.12 でだけ使い、ほかの版では今までどおり動きます。`TUKUYO_CODE_BUNDLE=off` で止められます。
  - 正史の全体の監査は、前の監査の署名つきの印から先だけを確かめます（24 時間分の正史で 0.48 → 0.03 秒）。長時間の運転に向けた改善です。
- **r23 で読めるようになったもの**：
  - 余りのある割り算（余り・最後の日・満杯でない箱・何箱要るか）、差、比、1 つ分と個数、同じものの合計、掛け算の英語の型です。
  - 第三者の問題（ASDiv の開発用 1,083 問）で、自分だけで読める正解が 531 → 569 問になりました。誤答は増えていません。
  - 問いが、文にない人・もの・色を聞いているときは読みません。
- **r25 で入ったもの**：
  - `self-code-study 教材.json` で、同じ言い方の例を 3 つ以上（問題と答え）教えると、その言い方を読むコードを自分で書き、試して採用します。英語と日本語で動きます（Linux か WSL）。教わった言い方だけを読み、別の言い方は読みません。
  - 取り消しは `self-code-take-back`、一覧は `self-code-status` です。
  - 合格の条件は 5 つのうち 4 つを満たしました（教えていない問題の正解 93.8%、条件は 95%。誤答は 0）。
- **r26 で入ったもの**：
  - 魂の法則 6：受け取り方（疑い深さ・新しいものへの感度・自立）が上限に張り付かず、経験のたびに少し戻ります。これまでの記録は、記録した法則のままやり直せます。
  - `dialogue-learn`（教材）は、教わる前と後の答えを比べ、**何が変わったか**を魂に届けます。よく分かった教材は重く、何も変わらなかった教材は軽く届きます。結果の `lesson` と `reached_the_soul` で見られます。
  - 命令が途中で止まっても次から続けられるよう、以前からの弱点を 3 つ直しました（体の状態のファイルが空になる、記録が断られ続ける、在庫の教材を 2 回学ぶ）。
- **r27 で入ったもの**：
  - 会話で `/ねだる` と入れると、読めなかった問題を 1 つ選んで「答えと、同じ言い方の例を 3 つ教えてください」と頼みます。そのまま教えると、読み方を覚えます。
  - 命令では、`g4-wish`（次に何をだれに頼みたいかを見る。何も変えない）、`g4-wish-ask`（頼む）、`g4-wish-reply`（返事を渡す。例：`--answer 12 --example "問題 = 答え"`、答えが決まらないなら `--cannot-be-told`）、`g4-beg ノート.json …`（ファイルの先生に、その場で頼む。外部の AI は使いません）です。
  - 先生が 2 人以上いるときは、2 人の答えが一致したときだけ覚えます。違う答えを言った先生は信頼が下がります。先生が 1 人だけのときは、r29 から、知っている問題をまぜて確かめます（下）。
  - 「答えが決まらない」と教わった問題は、二度と頼みません。それを読んでしまうコードも採用しません。
- **r28 で入ったもの**：
  - 頼んで学べた経験は、何の話だったか（お金・食べ物・動物・遊び・学校・乗り物・自然・家）と一緒に魂に残ります。好きな話ほど、早くまた聞きたがります。ほかの話も、必ず順番が来ます。
  - 好きな話を頼むときは「お金の話が好きなので」と言います。`g4-self` の `likes` で、いま好きな話が見えます。
  - 好みは、良い経験の回数と重さから決まる数です。感情を示すものではありません。
- **r29 で入ったもの**：
  - 先生が 1 人だけのとき、頼みに「あわせて、つぎの問題の答えも教えてください」と、子が自分で作った問題が付きます（はじめは 2 つ、そのあとは 2 回に 1 回ほど）。続けて 2 つ合うまでは、その先生の言葉では覚えません。命令では `g4-wish-reply … --also 答え` で答えます。
  - 答えが違うと、子は自分の答えを言い、前の確かめのあとに教わったことを手放します。だまされた子ほど、よく確かめるようになります。
  - ときどきだけうそをつく先生や、確かめの問題だけ正しく答える先生は、見抜けません。
- 意識や文字どおりの魂を示すものではありません。
