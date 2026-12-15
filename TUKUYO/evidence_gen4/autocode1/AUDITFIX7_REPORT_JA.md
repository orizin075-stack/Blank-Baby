# TUKUYO auditfix7 開発版：記憶の再確認（台帳20）
元の回答への支持回数だけが増え、異議フラグが消えなかった。新しい規則では、異なる教師IDが2つ以上一致する有効な合議が元の答えについて2回連続すると再び参照できる。途中の別回答への合議で連続回数を消す。重複IDだけの申告は無効。異議の履歴は保持する。旧データは新規則での再確認0回から開始する。
模擬回答を用いた記憶APIの試験。毎回ストアを開き直した。2回の合議は同じ教師の組でも成立し、独立した情報源や事実の正しさを保証しない。実LLM・全回帰は未実施。
再試験：systemで PYTHONPATH=src python -B -m pytest -q -p no:cacheprovider tests/test_r19_auditfix7.py tests/test_g4_contamination.py tests/test_r19_auditfix6.py
結果：40 passed, 1 warning in 10.09s