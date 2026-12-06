# TUKUYO v1022.8.4 校正付き実個体・日本語時点検証（実験版）

新規のデータ領域で --calibrated-goals を選ぶと、資源を得る作業を選ぶ前に、元の予測・法則モデルの確率・補正後確率・本人の直近成功の記録番号・時間変化の疑い・高信頼表示の判定を残します。過去の40条件で求めた固定係数を使います。時刻は観測件数ではなく休息も含めた個人の行動回数で数えます。学習区間を切り替える行動に以前の区間の成功は使いません。親から継承した公開観測は本人の成功ではありません。モデルと局所経験の統計的独立性は仮定しません。

履歴は calibrated_life に保存され、子自身の署名付きコミットと個体全体の監査に含まれます。calibrated-audit は各判断を結果の観測前の状態から再計算します。高信頼表示は行動の結果や知識の真実性を証明するものではありません。新方式は明示的に選択してください。旧履歴の変換は行いません。

本版専用の新しい実験配布鍵を使いました。旧版の信頼鍵を置き換えないでください。前の版で生まれた実個体の署名鍵とは別物です。旧版cohortのin-place更新は提供していません。以下は本体ディレクトリから、外側の新規ディレクトリを使う例です（Python 3.12・requirements-dev.txt）。

~~~bash
KEY=../TUKUYO_v1022_8_4_EXPERIMENTAL_ANCHOR.txt
DATA=../new-v284-cohort
python -B tools/verify_release.py . --trusted-pubkey-file "$KEY"
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" init --individual-id CAL-284 --blank-learning
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" metabolism-init --families 2 --seed development-38 --reservoir 90000 --regeneration 2200 --max-age 8 --calibrated-goals --world-change-interval 8
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" metabolism-step --ticks 10
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA" metabolism-audit
python -B run_tukuyo.py --runtime-trust-file "$KEY" --data "$DATA/v1022_ecology/runtimes/R000000" calibrated-audit
~~~

日本語の在庫読解では、明日という時点を示した文と過去形が衝突したら保留します。「明日、凛は鉛筆を3本買います」は予定として扱います。数値に必要な助数詞がない場合も例外を投げません。自由な日本語全般に対応したものではありません。以前の実験結果は本版の再測定値ではありません。長時間運転・復元タイムアウトの根因解決・意識を主張しません。

英語の在庫文で at least / at most / over などが示す上下限を初期値そのものにしません。範囲付き在庫の厳密解はこの文法では保留します。
