# 道具の目次（`system/tools/`）

`system/` で `python3 -B tools/道具の名前.py --help` として使います。ふだん使うのは「1. 確かめる」と「2. 第4世代の計測」の道具です。親（LLM）を呼ぶものは、そう書いてあります。ほかはすべて費用 0 です。

## 1. 確かめる・署名する

| 道具 | すること |
|---|---|
| `verify_release.py` | 配布物の署名と manifest を確かめる（`verify_release.py . --trusted-pubkey-file ../deliverables/TUKUYO_TRUST_ANCHOR.txt`） |
| `verify_zip.py`、`verify_release_zip.py`、`strict_zip_preflight.py` | zip を、展開する前と展開したあとに確かめる |
| `claude_patch_sign.py` | 自分の鍵を作り（`keygen`）、配布物を署名し直す（`sign`）。採用の手順は `../docs/README_V1022_6_JA.md` §3 |

## 2. 第4世代の計測と実験（記録は `../../evidence_gen4/`）

| 道具 | すること |
|---|---|
| `g4_measure.py` | 親を使わない計測（例外・壊れた読み・学習した型・ASDiv と MGSM の開発用） |
| `g4_bench.py` | 他の人が作った問題集（ASDiv・MGSM・SVAMP）を読み込む。鍵のかかった test は最終版で 1 回だけ |
| `private_eval.py`、`private_eval_sets.py` | 非公開の日英の問題（開発用と、凍結した本番用） |
| `exactness_probe.py` | 答えが決まらないように書き換えた問題を読まないか |
| `limits_probes.py`、`review_probes.py`、`parent_variation.py`、`fusion_gates.py` | 限界の問題・外部の検証の問題・親の書き方の違い・統合の関所 |
| `soul_assay.py`、`contamination_assay.py`、`growth_experiment.py` | 魂らしさ・親の言葉による汚染・成長の実験 |
| `experience_authenticity_experiment.py`、`goal_formation_experiment.py`、`identity_branch_experiment.py`、`restore_cycles.py` | 経験の出どころ・目標・個体の同一性・復元 100 回 |
| `ecology_long_run.py` | 生態系の長い実行（`--max-ticks`、`--resume`） |
| `realtime_life.py` | 1 体の個体を実時間で動かし続けて確かめる（9.0 の実時間の関所。区切りごとに同じ `--work` でもう一度呼ぶ。記録は `../../evidence_gen4/REALTIME_24H_2026-12-06.md`・`REALTIME_24H_2_2026-12-07.md`。予定外の停止を記録して続ける） |
| `realtime_kill_test.py` | 実時間の個体を、外からでたらめな時刻に何度も止め（SIGKILL）、自分のまま続くかを確かめる（`../../evidence_gen4/REALTIME_24H_2_2026-12-07.md` §0.1） |
| `twins_divergence.py` | 分かれていく双子：最初の経験 1 つだけが違う双子を、模擬の世界で 3 つの条件（環境が選ぶ・魂が選ぶ・魂が選び受け取り方も育つ）で生かし、差が広がるか、意味のある向きに分かれるか、閉じこもらないか、型が生まれるかを測る（`../../evidence_gen4/SOUL_LAW5_TWINS_2026-12-09.md`） |
| `soul_structure_study.py` | 魂の作りが、構造の研究の模型になりうるかを測る：48 の一生を本物の魂の法則で生かし、中身・双子・育ちとの関係・次元の数・順番の効き目・数えるだけの模型やおもちゃとの比べ・魂が行いに効く場所・人が決めた定数を出す（`../../evidence_gen4/SOUL_STRUCTURE_2026-12-08.md`） |
| `self_modify_experiment.py` | 安全な自己改変の最初の実験：固定した 10 の候補（`self_modify_candidates/`）を個体に出し、守る範囲・静的な確かめ・砂場の試し・害の測定・取り消し・書き換えの見抜きを確かめる（`../../evidence_gen4/SELF_MODIFY_2026-12-07.md`） |
| `form_lessons.py` | r25：第三者の問題から、言い方ごとの教材（教える例 3 つ・教えない問題 3 つ・読んではいけない問題）を、決まった手順で作る |
| `lesson_soul_study.py` | r26：教材で変わったことが魂に届くかを測る（条件 K1〜K7a。記録は `../../evidence_gen4/SOUL_LAW6_LESSONS_2026-12-22.md`）。`--quick` は道具の試運転用で、判定には使わない |
| `twins_growing_world.py` | r26：使い尽くせない世界の双子（見るだけ） |
| `wish_study.py` | r27：自分から先生に頼んで学べるかを測る（条件 N1〜N9。記録は `../../evidence_gen4/SOUL_ASKS_R27_2026-12-22.md`）。半分 B は合計だけを見る。`--make --half pool` で、`realtime_life.py --beg-every` 用の先生のノートを作る |
| `likes_study.py` | r28：生きてきた経験の違いが、頼む中身の違いになるかを測る（条件 M1〜M6。記録は `../../evidence_gen4/SOUL_LIKES_R28_2026-12-22.md`） |
| `trust_study.py` | r29：先生が 1 人だけのとき、うそに気づけるかを測る（条件 T1〜T8。記録は `../../evidence_gen4/SOUL_TESTS_R29_2026-12-23.md`） |
| `doubt_study.py` | r30・r31：言いまちがいと裏切りを見分けるかを測る（今は法則 8 と 7 を比べる。条件 H1〜H7、記録は `../../evidence_gen4/SOUL_LAW8_TURNED_2026-12-23.md`。r30 の条件 F1〜F6 を測った形は、版 r30 に入っている） |
| `looking_study.py` | r41：覚えたと喜んだことが、そうではなかったときに見直せるか、見直した分だけ魂と心と行いが直るか、手動で入れた誤った読解器を成長と数えないかを測る。同じ生まれの 100 体で、経験を取り除くと選び方が変わるかも見る（条件 V1〜V11。記録は `../../evidence_gen4/LOOKING_AGAIN_R41_2026-12-26.md`）。魂の働きを止めた子との比較も入っている。古い版は `--old` で指定する |
| `story_study.py` | r44：自分の話が本当か、話したできごとが本当にその子を作ったか、聞いた人がその子の選択を言い当てられるか、約束の前に自分を思いうかべると破る約束が減るかを測る（条件 X1〜X13。記録は `../../evidence_gen4/STORY_R44_2026-12-26.md`）。別の村へ移ったあと、育てた価値観がどれだけ残るかも見る |
| `promises_study.py` | r43：答えが 1 つに決まらない村（約束・迷い・後悔・許し・別れ）で、自分で選ぶか、選んだあとの日々がその子の大事なものを変えるか、理由が本当かを測る（条件 V1〜V13。記録は `../../evidence_gen4/PROMISES_R43_2026-12-26.md`）。手書きのきまり、ほかの村で育った価値観、人が調整した重みとくらべる。本物の LLM の先生の道具の、上限とキーの扱いも確かめる（ふりをする先生で。LLM は呼ばない） |
| `exploring_study.py` | r42：だれも教えない小さな世界で、自分で試して見つけられるか、そのうち何が魂の働きか、人と遊べるかを測る（条件 W1〜W12。記録は `../../evidence_gen4/EXPLORING_R42_2026-12-26.md`）。ふつうの規則・発芽版の探索・動かない魂・正解の数を数えるだけの子との比較、本物の子の記録を生き直す検査、記録をこわす検査、途中停止、先生の画面での遊びが入っている |
| `sprout1_inquiry.py` | 発芽版（Sprout1）の探索。くらべるためだけに、そのまま入れてある |
| `doubting_study.py` | r40：うそに気づいたあと、その先生に前に教わったことを疑い直すか、別の先生が来たときに直せるか、うそつきが 2 人目でも本当の教えをなくさないかを測る。言葉の表を作り直すのも、これ（条件 U1〜U10。記録は `../../evidence_gen4/DOUBTS_AGAIN_R40_2026-12-25.md`）。半分 B は合計だけを見る |
| `making_study.py` | r39：子が例を自分で作り、先生が答えだけを教えるとき、人が例を書くときと同じだけ覚えるか、手間がどれだけ減るかを測る（条件 O1〜O10。記録は `../../evidence_gen4/OWN_EXAMPLES_R39_2026-12-25.md`）。半分 B は合計だけを見る |
| `sense_study.py` | r38：常識に合わない答えに気づくか、本当の答えを疑わないかを測る。常識の表を作り直すのも、これ（条件 S1〜S10。記録は `../../evidence_gen4/SENSE_R38_2026-12-25.md`）。半分 B は合計だけを見る |
| `notice_study.py` | r37：うれしくさせてからだます先生（4 種類）に気づくか、正直な先生を疑わないかを測る（条件 N1〜N10。記録は `../../evidence_gen4/NOTICES_R37_2026-12-24.md`） |
| `glad_study.py` | r36：うれしさが「何を聞くか」だけを、しばらく動かすか、理由を正しく言うかを測る（条件 G1〜G10。記録は `../../evidence_gen4/GLADNESS_R36_2026-12-24.md`） |
| `heart_study.py` | r35：気持ちが魂についていくか、だまされたあとの行動が変わって元にもどるかを測る（条件 E1〜E8。記録は `../../evidence_gen4/HEART_LAW2_R35_2026-12-24.md`） |
| `again_study.py` | r32・r34：教わったことをもう一度聞いて、まちがいに気づくかを測る（条件 J1〜J7 と K1〜K8。記録は `../../evidence_gen4/SOUL_ASKS_AGAIN_R32_2026-12-23.md` と `SOUL_ASKS_AGAIN_TO_THE_END_R34_2026-12-24.md`） |
| `llm_sensei.py` | r43：本物の LLM を、新しい子の先生にする（`LLM_SENSEI.*` がこれを呼ぶ。**親を呼ぶ。費用がかかる**）。使う人のパソコンで、上限（ドル）を決めてから動かす。キーはどこにも書かない。`--estimate` は見こみだけ、`--replay` は記録からの生き直し（どちらも費用なし。説明は `../../OSHIEKATA.txt` の 4） |
| `teach_me.py` | r33：先生になって教える人のための起動（`TEACH_TUKUYO.*` がこれを呼ぶ。説明は `../../OSHIEKATA.txt`） |
| `form_study.py` | r25：3 つの例から自分で読み手を書けるかを測る（条件 L1〜L5。記録は `../../evidence_gen4/SELF_GROWTH_R25_2026-12-22.md`）。半分 B は合計だけを見る |
| `g4_contamination_probe.py` | 親が問題集を覚えていないかの探針（**親を呼ぶ。費用がかかる**） |
| `llm_eval.py`、`llm_eval_sets.json`、`mock_llm_provider.py` | LLM が足すものを測る（patch1。模擬の LLM つき） |
| `chatgpt_connect.py` | ChatGPT のログイン（`../docs/README_V1022_6_6_CHATGPT_JA.md`） |

## 3. v1022.7〜8.2 の系統の道具（説明は `../docs/`）

| 道具 | すること |
|---|---|
| `identity_ledger_admin.py`、`identity_ledger_verifier.py` | 外部の台帳を作る・確かめる |
| `v1022_7_9_experience_verifier.py` | 魂の学習の厳格な出どころを、外から読み直す |
| `v1022_8_quantity_verifier.py` | 在庫の読み手の別の検査器を、単独で動かす |
| `v1022_7_1_truth_verifier.py`、`v1022_7_2_grounded_verifier.py`、`v1022_7_3_*`、`v1022_7_evidence_verifier.py`、`v1022_7_7_*` | v1022.7.1〜7.7（意味の真偽・観測装置・証拠による判断・証拠に縛られた魂・経験による魂）の検証器と実験 |

## 4. それより前の版の道具（今は使わない）

v1015〜v1021 の長時間・証人・挑戦の道具（`v1015_*`、`realtime_witness.py`、`recovery_stress.py`、`run_runtime_ecology.py`、`population_campaign.py`、`longrun_fusion.py`、`research_lineage.py`）、v9xx の道具（`v946_*`、`v958_*`、`v966_*`、`blind_gap_authority.py`、`capability_authority.py`、`external_actor.py`、`mock_grounding_attack.py`、`run_dialogue_school.py`、`stdlib_test_runner.py`）。テストと、昔の結果の再現に使います。説明は `../docs/history/` にあります。
