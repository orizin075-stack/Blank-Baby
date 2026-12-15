# TUKUYO r19-autocode1 auditfix9｜微小な経験と忘却・履歴再計算

2026-12-14 開発版。親版 auditfix8 のZIP SHA-256：e51cde3869accf5bfb573b08192cdfa58d51d96a888566ba5f90b5a586cd4fac。台帳 #33、#34、#101、#119、#120 の5件を下記条件で確認。未解決・未判定は19→14件。ほかに限定確認2件、設計・運用課題18件。全122件の再試験ではない。

## 変化の実測

| 条件 | auditfix8 | auditfix9 |
|---|---:|---:|
| 重要度0.00001、評価+1の発見10万回後の新奇性・自立性（初期0.5） | 0.5 | 0.5200000000005751 |
| 中立経験10万回後の主題の重み（初期0.25） | 0.000249 | 約2.83184×10⁻⁸⁸ |
| 評価−1、重要度0.5の発見後の新奇性・自立性 | 0.51 | 0.5 |
| 気質を固定した対照と練習先が異なる組数 | 0/3,240 | 18/3,240 |
| 旧履歴1,200件の再計算、5回の中央値 | 585.38 ms | 225.63 ms |

6桁丸めで1回分の変化0.0000002が消え、重みの減衰も途中で止まった。新しいLaw 5の気質・主題・中核価値・愛着は途中で6桁に丸めない。主題の乗算が浮動小数点の下限で変化しなくなれば0とする。信頼カウンタ等の丸めは維持。負またはゼロの評価を受けた発見と学習は、気質の上昇につなげない。重要度ゼロは公開経路では従来から拒否し、今回内部シミュレーションでも無作用に統一。#119の元の実験は重要度ゼロなので、忘却の比較には有効な中立経験（評価0、重要度0.1）を使用。理論値は0.25 × (0.998)^100000、相対誤差は10⁻¹²未満。

10万回試験はファイルに書き込まない状態遷移であり、長期運転時間でも実観測でもない。練習先はG4の選択関数を使用。自己正答の仮定値9段階と練習回数9段階の81条件から2個を取り、計算と文章題に割り振った全3,240組。各個体内で気質3変数だけを0.5に戻す対照と比較した。例：計算0.4・16回、文章題0.5・8回では固定時は計算、経験後は文章題を選択。差が大きい例を事後抽出。変化は約0.56%の組に限られ、実際の学習成果・生存率の向上や主観的意識を示す実験ではない。

## 互換性と復旧

新規Law 5イベントはハッシュ計算前に law5_revision: 2 を入れる。無印の旧記録は旧式で再計算。法則1〜4は既存の指紋検査を通過。未対応の改訂タグは全履歴監査と再構築で拒否する。既に丸めで失われた過去の変化を遡って補わない。**新版で書き込む前に個体ディレクトリごと退避すること。旧版に戻す場合は旧版のバックアップを使う。**

旧版の試験個体で25件を記録。新版で3件追加し、旧履歴の先頭バイト列を維持。別プロセスで試験用のSOUL_COREを削除して再構築し、ファイル全体が一致。各段階でSoul identity、Whole、G4、Heartが正常。さらに試験用コピーで履歴記録直後、コア一時ファイル書込み中、Heart反映前の3か所で子プロセスをSIGKILL。再起動後は3/3で期待状態、重複反映なし、監査通過。これは全体チェックポイントの100回復元試験とは別。

再計算ではその場で作った再生専用の状態を更新し、直前の計算済みハッシュを引き継ぐ。通常の予測計算は入力を複製する。80主題と8関係先を含む同一の合成旧履歴で、準備1回のあと各5回測定。入力・最終状態・全遷移のSHA-256一致。短縮率約61.5%は temporal_identity._replay の範囲。設定した試験以外の速度、全体の起動・対話速度には外挿しない。compare.py の経過時間は負荷条件が異なるため速度比較に使用していない。

## 再現方法

Linux、Python 3.12。結果：89 passed, 1 warning in 87.08s (0:01:27)。警告はanyioのpytest用プラグインの非推奨API。全体回帰、実LLM、実時間24時間、物理電源断は今回未試験。

TUKUYO/system をカレントにして実行。Eは新版のauditfix9_evidenceの絶対パス。旧版も使う場合は、旧版systemで環境変数を設定し直し、Eだけ新版のパスを指定する。Dは試験専用の新しい一時ディレクトリを用い、旧新版で同じ場所を指定する。既存個体を指定しない。

```sh
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/src" TUKUYO_TEST_RUNTIME_ANCHOR="$PWD/../deliverables/TUKUYO_TRUST_ANCHOR.txt"
E="$(realpath ../auditfix9_evidence)"
D="$(mktemp -d)"
# 旧版での準備（新版のEを指定）
python -B "$E/upgrade.py" seed "$D/migration"
python -B "$E/bench.py" "$D/benchmark"
# 以下2本は旧版と新版それぞれで実行
python -B "$E/compare.py"
python -B "$E/choice.py"
# 新版で実行
python -B "$E/upgrade.py" upgrade "$D/migration"
python -B "$E/upgrade.py" restore "$D/migration"
python -B "$E/crash.py" "$D/migration"
python -B "$E/bench.py" "$D/benchmark"
python -B -m pytest -q -p no:cacheprovider tests/test_r19_auditfix9.py tests/test_g4_soul.py tests/test_v1022_9_3_soul_law5.py tests/test_v1022_9_2_soul_law4.py tests/test_v1022_9_1_soul_structure_study.py tests/test_g4_life.py tests/test_r19_auditfix.py tests/test_r19_auditfix4.py
```

配布検証は展開後のsystemに対し、別保管の公開鍵で tools/verify_release.py を実行。署名対象はsystem内のマニフェスト列挙ファイル。報告書・実験ログは署名範囲外。差分のSHA-256はauditfix9_evidence/changed_files.jsonに収録。
