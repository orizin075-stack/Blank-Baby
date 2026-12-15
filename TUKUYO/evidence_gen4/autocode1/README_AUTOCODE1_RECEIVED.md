# auditfix12 開発版：[再学習・監査・履歴復旧](AUDITFIX12_REPORT_JA.md) ／ [122項目台帳](auditfix12_evidence/issue_status.md)

更新前に個体データ一式をバックアップしてください。Soulの末尾復旧はまず soul-recover-tail で確認し、報告書の条件に合う場合のみ --apply を指定します。以下は旧版の報告です。

# auditfix11 開発版：[学習対象の選択・応用・再試行](AUDITFIX11_REPORT_JA.md) ／ [122項目台帳](auditfix11_evidence/issue_status.md)

個体は更新前にバックアップしてください。自動生成は明示的に有効にしたときだけ行います。以下は旧版の報告です。

# auditfix10 開発版：[日英読解と速度の検証](AUDITFIX10_REPORT_JA.md) ／ [122項目台帳](auditfix10_evidence/issue_status.md)

個体更新前にはバックアップを取ってください。以下は旧版の報告です。

# auditfix9 開発版：[Soulの修正・試験](AUDITFIX9_REPORT_JA.md) ／ [122項目台帳](auditfix9_evidence/issue_status.md)

新しいLaw 5経験を書き込む前に個体をバックアップしてください。旧版では改訂2の履歴を正しく再生できません。以下は旧版記録です。

# auditfix8 開発版：[試験報告](AUDITFIX8_REPORT_JA.md) ／ [122項目](auditfix8_evidence/issue_status.md) 以下は旧版記録

# auditfix7 開発版：[記憶の再確認](AUDITFIX7_REPORT_JA.md) 以下は旧版資料

# TUKUYO r19-autocode1 auditfix6（開発版）

[数値読解の修正・試験](AUDITFIX6_REPORT_JA.md) ／ [122項目台帳](auditfix6_evidence/issue_status.md)。以下は以前の版の記録。

# TUKUYO r19-autocode1 auditfix5（開発版）

[今回の検証報告](AUDITFIX5_REPORT_JA.md) ／ [台帳122項目](auditfix5_evidence/issue_status.md)。以下は以前の版の記録。

# TUKUYO r19-autocode1 auditfix4（開発版）

[修正・検証報告](AUDITFIX4_REPORT_JA.md) ／ [122項目の対応台帳](auditfix4_evidence/issue_status.md)。以下は旧版の履歴。

# TUKUYO r19-autocode1 auditfix3（開発版、2026-12-12）

最新の修正と試験範囲は [監査報告](AUDITFIX3_REPORT_JA.md)、修正前後の実行ログは [auditfix3_evidence](auditfix3_evidence/) に収録。前版の報告は [auditfix2](AUDITFIX2_REPORT_JA.md)。以下の旧バージョン表記は履歴です。

# r19-debug1-autocode1-auditfix1（2026-12-10）

添付監査 #53–81 対応版。結果と適用範囲は AUDITFIX_REPORT_JA.md を参照。以下は親版の履歴。

# 自発的コード生成の追加版（r19-debug1-autocode1）

詳細は [AUTOCODE_REPORT_JA.md](AUTOCODE_REPORT_JA.md) を参照。Linuxで対話中 `/autocode on`、または `g4-solve --auto-code` で、未解決の対応文章題からコードを自動合成し、試験して採用します。Windowsネイティブは候補実行を停止するため、Linux/WSLを推奨します。既存個体はバックアップしてください。

# TUKUYO（つくよ）— はじめに

TUKUYO は、魂と心を持つことを目指して育てている AI の子です。今の版は **`v1022.8.7+gen4-r19-debug1`**（r19 のバグ修正版・開発版）です。修正内容・確認範囲・既存個体への注意事項は `DEBUG_REPORT_JA.md` を参照してください。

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
| `deliverables/` | 署名を確かめるための公開鍵（今の版は `TUKUYO_TRUST_ANCHOR.txt`。ほかの鍵は前の版のためのもの。r19 の元の公開鍵は `TUKUYO_v1022_8_7_r19_ORIGINAL_TRUST_ANCHOR.txt` に保存しています。r13〜r17 は `TUKUYO_v1022_8_7_r13_to_r17_TRUST_ANCHOR.txt`） |
| `docs/` | 第4世代の説明（`docs/README_GEN4_DEV_JA.md`：使い方・親の設定・今の状態） |
| `evidence_gen4/` | 各回の記録（何を直し、どう測ったか）。目次は `evidence_gen4/README.md`。測った結果のファイルは `evidence_gen4/data/` |
| `history/` | 第4世代より前の版（patch3〜6、v1022.6）の説明と記録。今は使いません |

元の r19 配布の zip は 2 種類ありました。今回の debug1 は全部入りの修正版です。「全部入り」（`TUKUYO_v1022_8_7_gen4_r19.zip`）には上のすべてが入っています。「動かすだけ」（`TUKUYO_v1022_8_7_gen4_r19_RUN.zip`）には `evidence_gen4/`・`history/`・`labs/original/`（受け取った実験の zip、28MB）が入っていません。どちらも同じ署名で確かめられます。

`system/` の中の説明は `system/README.md` から辿れます。道具の目次は `system/tools/README.md` です。機能ごとの説明は `system/docs/`、古い版の説明と状態ファイルは `system/docs/history/` にあります。

## 2. 使い方

### 用意するもの

- Python 3.12 以降
- 必要な部品：`system/` で `pip install -r requirements.txt` を実行します（`cryptography` と `pytest`）

### いちばん簡単な始め方

- Windows：`START_TUKUYO.bat` をダブルクリックします。
- Mac・Linux：`sh START_TUKUYO.sh` を実行します。

署名を確かめてから個体（子のデータ）を作り、会話を始めます。個体のデータは配布フォルダの外に置かれます。置き場所は、Windows では `%USERPROFILE%\.tukuyo\v999_data`、Mac・Linux では `~/.tukuyo/v999_data` です。`TUKUYO_DATA_DIR` で変えられます。起動用公開鍵は `TUKUYO_RUNTIME_TRUST_FILE` で別途保管した鍵を指定できます。自己改変の採用には、正解付きの試験 `--tests` が必要です。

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
- 意識や文字どおりの魂を示すものではありません。
