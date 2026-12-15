# TUKUYO r19-autocode1 auditfix3：不具合の再現、修正、検証（2026-12-12）

対象は auditfix2 の配布ZIP（SHA-256: fdbb02871105267a87de5208daed8402d30187e39a6e6be52eec7e0c3cb1342b）。同じ問題を修正前後で実行した。下記の文章題は外部LLMなし、教師の試験は合成データを使用した。

| 再現した現象 | 前版で起きたこと | 修正／対照試験 |
|---|---|---|
| 所有者・品物・内数を取り違えた証明の受理 | 2人とも6個のとき、2人目の数を問うているのに1人目の6を指定しても検証成功。品物と内数でも再現 | 限定在庫文で、問われた数が原文のどの位置にあるかを検証。正当な3件を受理、違う対象を指す3件を拒否 |
| お釣りと代金が偶然一致するときの検算 | 値と単位だけでは2種類の式を区別できない | 代金180円・支払い360円の試験では、「代金」を返す式を拒否し、「支払い−代金」を受理 |
| 教師の二重計上 | 「Claude」と「 claude 」、または空白だけの教師名と別の名前が、2人分の合意として保存された | 前後の空白を除き、大文字小文字をそろえ、空の識別子を除外。異なる教師2人の通常記憶は保存。学習記録・会話の合意判定でも識別子を照合 |
| 語順・省略が変わると全経路で保留 | 内数・所有者・予定、単価が後に来るお釣り、英語の「一つも渡していない」など、正解が決まる7問を保留 | 元の節から所有者・品物・時点・単価の役割を取り出し、検証側が原文から別に読み直す。比較用12問で数値正答が1から8へ増えた |
| 配布案内の版ずれ | auditfix2 のルートREADME先頭が auditfix1 のまま | 最新の報告・試験記録へのリンクを先頭に追加し、旧記述を履歴と明記 |

## 試験結果

| 試験 | auditfix2 | auditfix3 |
|---|---:|---:|
| 前版から固定した言い換え12問：数値正答／適切な保留／解けるが保留／誤答 | 1／4／7／0 | 8／4／0／0 |
| 12パターン×10組の対照試験：数値正答／適切な保留／解けるが保留／誤答 | 0／60／60／0 | 60／60／0／0 |
| 元の監査28問：元の期待値に一致（保留を含む） | 26/28 | 26/28 |
| 既存G4試験から抽出した244問 | 244/244 | 244/244 |

元の監査28問の2件は「3個は買わなかった」など、特定の数の否定しか確かでないため引き続き保留した。12問は今回の修正に使用した。120件は別の数値や名前を使った同系のパターン試験で、独立第三者の未知ベンチではない。自然言語一般や新しい領域への汎化を示す測定ではない。

新規個体上で16問を2つの公開CLI（g4-solve / think）から別プロセスで実行し32/32一致。Whole監査・Soul同一性監査も成功した。新しい配布ZIPでもCRC・パス重複・再展開後のsystem署名（1,641ファイル）を検査し、同じCLI試験を実行した。署名はauditfix2と同じ開発鍵で、元発行者のリリースではない。試験個体と秘密鍵は同梱していない。

## 限界

今回の原文照合は、対応する在庫・買い物文の範囲に限られる。検証器は根拠の位置を特定できない外部の式や、未対応の形だが数学的には等価な式を保留することがある。また、異なる教師名は異なるサービスや独立した知識源の証明ではない。過去の記憶の遡及修正・外部教師の実通信・全プロジェクト回帰・長期運転は未実施。

## 再現

Linux / Python 3.12。新規展開先の TUKUYO/system から以下を実行する。

    python3 -B tools/verify_release.py . --trusted-pubkey-file ../deliverables/TUKUYO_TRUST_ANCHOR.txt
    export TUKUYO_TEST_RUNTIME_ANCHOR="$(realpath ../deliverables/TUKUYO_TRUST_ANCHOR.txt)"
    python3 -B -m pytest -q -rs -p no:cacheprovider tests/test_r19_auditfix*.py tests/test_g4_parents.py tests/test_g4_growth.py tests/test_g4_think.py tests/test_g4_contamination.py tests/test_codegen.py
    python3 -B ../auditfix3_evidence/issue_probe.py "$PWD/src"
    python3 -B ../auditfix2_evidence/wording_probe.py "$PWD/src"
    python3 -B ../auditfix3_evidence/contrast.py "$PWD/src"
    python3 -B ../auditfix3_evidence/cli.py "$PWD"

修正前後のJSON、今回のpytestログ、変更ファイル一覧は auditfix3_evidence に収録した。前版の報告とログは比較用に保持した。開発用公開鍵ファイルのSHA-256は 7ba6d7cecee83eb5ba1c90e941cce5330baf8ff881618f440a6c4484c46830e4。

今回の重点pytest：90件合格、2件スキップ、失敗0件。スキップはOpenAI・GoogleのSDK未導入による。警告1件はpytestプラグインの非推奨API利用。
